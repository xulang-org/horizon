(function () {
  var el = document.getElementById("ext-status");
  if (el) {
    el.textContent = "injected-by-horizon-sample-ext";
  }
  window.__ext_loaded = true;
})();
