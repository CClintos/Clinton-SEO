/* Send LCP, INP and CLS field data to GA4 through gtag.
 * Loads Google's web-vitals library, attribution build (Apache-2.0,
 * https://github.com/GoogleChrome/web-vitals). The library is loaded, not copied here.
 *
 * Setup: add after your GA4 tag. Check the client's privacy and consent setup first.
 * Better: self-host the library file at an exact version and change LIB.
 * GA4: register debug_target and metric_rating as custom dimensions to report on them.
 */
(function () {
  if (window.__seoWebVitals) return;
  window.__seoWebVitals = true;

  var LIB = 'https://unpkg.com/web-vitals@5/dist/web-vitals.attribution.iife.js';

  function send(metric) {
    if (typeof window.gtag !== 'function') return;
    var a = metric.attribution || {};
    // Which element: INP, LCP and CLS each name it differently.
    var target = a.interactionTarget || a.target || a.largestShiftTarget || '';
    window.gtag('event', metric.name, {
      value: metric.delta,           // deltas add up correctly per metric_id
      metric_id: metric.id,
      metric_value: metric.value,
      metric_delta: metric.delta,
      metric_rating: metric.rating,
      debug_target: String(target).slice(0, 100)
    });
  }

  function register() {
    var v = window.webVitals;
    if (!v) return;
    v.onLCP(send);
    v.onINP(send);
    v.onCLS(send);
  }

  if (window.webVitals) { register(); return; }
  var s = document.createElement('script');
  s.src = LIB;
  s.async = true;
  s.onload = register;
  document.head.appendChild(s);
})();
