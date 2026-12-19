/*! GA4 bridge for the detection snippets (written for Clinton-SEO, not from a third party)
 *  Use ONLY on sites WITHOUT Google Tag Manager that already load the GA4 gtag.js snippet.
 *  Load this FIRST, then the detection snippet(s) you need (tracking/snippets/*.js).
 *  Forwards dataLayer events to GA4:
 *    any *_submitted / form_submitted event  -> generate_lead   (form success)
 *    phone_click                             -> phone_click     (call INTENT, not a completed call)
 *    file_download                           -> file_download
 *  thank_you_page_view is NOT mapped to generate_lead on purpose: use either a form snippet or the
 *  thank-you page snippet for one form, never both, or every lead is counted twice.
 *  After install: test in GA4 DebugView, mark generate_lead as a key event, then record qualified
 *  and won leads in the lead register (references/16). */
(function () {
  if (window.__clintonGa4Bridge) return;
  window.__clintonGa4Bridge = true;
  window.dataLayer = window.dataLayer || [];

  function send(name, params) {
    if (typeof window.gtag !== 'function') return;   // GA4 not loaded: do nothing, never break the page
    window.gtag('event', name, params);
  }

  function handle(item) {
    try {
      if (!item || typeof item !== 'object' || !item.event) return;
      var e = String(item.event);
      var base = { page_path: item.page_path || window.location.pathname };
      if (/(^|_)submitted$/.test(e)) {
        base.form_id = item.form_id || '';
        base.form_name = item.form_name || '';
        base.lead_source_event = e;
        send('generate_lead', base);
      } else if (e === 'phone_click') {
        send('phone_click', base);                   // no phone number sent to GA4 (privacy)
      } else if (e === 'file_download') {
        base.file_name = item.file_name || '';
        send('file_download', base);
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
