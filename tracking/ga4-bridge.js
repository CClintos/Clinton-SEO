/*! GA4 bridge for the detection snippets (written for Clinton-SEO, not from a third party)
 *  Use ONLY on sites WITHOUT Google Tag Manager that already load the GA4 gtag.js snippet.
 *  Load this FIRST, then the detection snippet(s) you need (tracking/snippets/*.js).
 *
 *  Forwards dataLayer events to GA4:
 *    *_submitted (form success)  -> generate_lead      once per submission (3 s guard, or submission_id)
 *    phone_click                 -> phone_click        call INTENT, not a completed call; no number sent
 *    file_download               -> brochure_download  renamed so it never double counts GA4 Enhanced
 *                                                      Measurement's own file_download (or set downloads: 'skip')
 *
 *  Leads are only counted when the submission was accepted:
 *    - The plugin snippets (Contact Form 7, WPForms, Gravity Forms, Elementor) and generic-ajax-form only push
 *      after the plugin shows its success state, so their events count unless they carry accepted: false.
 *    - Any other *_submitted event must carry accepted: true, set by your own code only after the server
 *      answered 2xx AND its JSON said the lead was accepted. A "silent 200" spam reject must push
 *      accepted: false (or nothing), so bots never inflate generate_lead.
 *  Consent Mode: when the page uses gtag('consent', ...), nothing is sent until analytics_storage is
 *  granted; events wait in a queue and are sent once consent is granted. No consent commands = send normally.
 *
 *  thank_you_page_view is NOT mapped to generate_lead on purpose: use either a form snippet or the
 *  thank-you page snippet for one form, never both, or every lead is counted twice.
 *  Options (set before loading): window.ga4BridgeConfig = { downloads: 'rename' | 'skip', guardMs: 3000 }
 *  After install: test in GA4 DebugView, mark generate_lead as a key event, then record qualified
 *  and won leads in the lead register (references/16). */
(function () {
  if (window.__clintonGa4Bridge) return;
  window.__clintonGa4Bridge = true;
  window.dataLayer = window.dataLayer || [];

  var cfg = window.ga4BridgeConfig || {};
  var GUARD_MS = typeof cfg.guardMs === 'number' ? cfg.guardMs : 3000;
  var TRUSTED = /^(contact_form_7|wpforms_form|gravity_form|elementor_form|form)_submitted$/;
  var REJECTED = /^(rejected|spam|error|invalid|failed)$/i;

  var consentSeen = false, granted = false, queue = [], lastFired = {};

  function now() { return new Date().getTime(); }

  function send(name, params) {
    if (typeof window.gtag !== 'function') return;   // GA4 not loaded: do nothing, never break the page
    if (consentSeen && !granted) { queue.push([name, params]); return; }
    window.gtag('event', name, params);
  }

  function flush() {
    var q = queue; queue = [];
    for (var i = 0; i < q.length; i++) send(q[i][0], q[i][1]);
  }

  function consentCommand(item) {
    // gtag() pushes an arguments object; tests and some CMPs push a plain array.
    if (!item || typeof item !== 'object' || item.length === undefined || item[0] !== 'consent') return false;
    var state = item[2] || {};
    if (state.analytics_storage !== undefined) {
      consentSeen = true;
      granted = state.analytics_storage === 'granted';
      if (granted) flush();
    }
    return true;
  }

  function accepted(e, item) {
    if (item.accepted === false || REJECTED.test(String(item.submission_status || ''))) return false;
    if (item.accepted === true) return true;
    return TRUSTED.test(e);
  }

  function firstTime(e, item) {
    var key = item.submission_id ? 'id:' + item.submission_id : e + '|' + (item.form_id || '');
    var t = now();
    if (!item.submission_id && lastFired[key] && t - lastFired[key] < GUARD_MS) return false;
    if (item.submission_id && lastFired[key]) return false;
    lastFired[key] = t;
    return true;
  }

  function handle(item) {
    try {
      if (consentCommand(item)) return;
      if (!item || typeof item !== 'object' || !item.event) return;
      var e = String(item.event);
      var base = { page_path: item.page_path || window.location.pathname };
      if (/(^|_)submitted$/.test(e)) {
        if (!accepted(e, item) || !firstTime(e, item)) return;
        base.form_id = item.form_id || '';
        base.form_name = item.form_name || '';
        base.lead_source_event = e;
        send('generate_lead', base);
      } else if (e === 'phone_click') {
        send('phone_click', base);                   // no phone number sent to GA4 (privacy)
      } else if (e === 'file_download') {
        if (cfg.downloads === 'skip') return;        // Enhanced Measurement already records downloads
        base.file_name = item.file_name || '';
        send('brochure_download', base);
      }
    } catch (err) { /* never throw back into the page */ }
  }

  var queued = window.dataLayer.slice ? window.dataLayer.slice() : [];
  for (var i = 0; i < queued.length; i++) handle(queued[i]);

  var original = window.dataLayer.push;
  window.dataLayer.push = function () {
    var result = original.apply(window.dataLayer, arguments);
    for (var i = 0; i < arguments.length; i++) handle(arguments[i]);
    return result;
  };
})();
