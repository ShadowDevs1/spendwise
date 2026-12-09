/* Theme switching: light / dark / system (T22). Until Phase 5 the choice is kept in this
   browser only (localStorage); Phase 5 syncs it with Profile.theme. */
(function () {
  var KEY = "sw-theme";
  var root = document.documentElement;
  var mq = window.matchMedia("(prefers-color-scheme: dark)");

  function stored() {
    try { return localStorage.getItem(KEY) || "light"; } catch (e) { return "light"; }
  }
  function apply(pref) {
    var dark = pref === "dark" || (pref === "system" && mq.matches);
    root.classList.toggle("dark", dark);
    root.dataset.themePreference = pref;
    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      btn.setAttribute("aria-pressed", dark ? "true" : "false");
      btn.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
    });
  }
  window.addEventListener("DOMContentLoaded", function () {
    apply(stored());
    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var next = root.classList.contains("dark") ? "light" : "dark";
        try { localStorage.setItem(KEY, next); } catch (e) { /* private mode: ignore */ }
        apply(next);
      });
    });
  });
  mq.addEventListener("change", function () { if (stored() === "system") apply("system"); });
})();
