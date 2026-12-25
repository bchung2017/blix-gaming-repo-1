/* Dragon Flight — native bridge (Capacitor only, no-op on the web).
 *
 * Loaded before the game code. In the native app Capacitor injects
 * window.Capacitor before page scripts run; on the web it is undefined
 * and everything below silently does nothing, so the same www/ folder
 * still works in a plain browser.
 *
 * What it does:
 * 1. Haptics — the game calls navigator.vibrate(pattern), which iOS
 *    ignores. We translate those calls to Capacitor Haptics:
 *      number <= 25ms (coin pickup)  -> light impact
 *      number  > 25ms                -> heavy impact
 *      array pattern (crash tumble) -> warning notification
 *    The game's Settings > Haptics toggle still gates the calls,
 *    because the game only calls vibrate() when the toggle is on.
 * 2. Status bar — hidden during play, web view overlaid, so the game
 *    is truly full-screen like the artifact.
 */
(function () {
  'use strict';

  function init() {
    var Cap = window.Capacitor;
    if (!Cap || !Cap.Plugins) return false;

    var Haptics = Cap.Plugins.Haptics;
    if (Haptics) {
      var original = null;
      try {
        if (navigator.vibrate) original = navigator.vibrate.bind(navigator);
      } catch (e) { /* ignore */ }

      navigator.vibrate = function (pattern) {
        try {
          if (Array.isArray(pattern)) {
            Haptics.notification({ type: 'WARNING' }).catch(function () {});
          } else if (typeof pattern === 'number' && pattern > 25) {
            Haptics.impact({ style: 'HEAVY' }).catch(function () {});
          } else if (pattern) {
            Haptics.impact({ style: 'LIGHT' }).catch(function () {});
          }
          return true;
        } catch (e) {
          return original ? original(pattern) : false;
        }
      };
    }

    var StatusBar = Cap.Plugins.StatusBar;
    if (StatusBar) {
      try {
        StatusBar.setOverlaysWebView({ overlay: true }).catch(function () {});
        StatusBar.hide().catch(function () {});
      } catch (e) { /* ignore */ }
    }
    return true;
  }

  if (!init()) {
    // Capacitor injects its bridge very early, but retry briefly in case
    // of load-order differences across iOS versions.
    var tries = 0;
    var timer = setInterval(function () {
      tries += 1;
      if (init() || tries >= 10) clearInterval(timer);
    }, 100);
  }
})();
