/* This small synchronous script runs before CSS to avoid a theme flash. */
(function () {
  var theme;
  try {
    theme = localStorage.getItem("ca-theme");
  } catch (_) {}
  if (theme !== "light" && theme !== "dark") {
    theme = window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
  }
  document.documentElement.dataset.theme = theme;
  document.documentElement.classList.add("js-enabled");
})();
