document.addEventListener("DOMContentLoaded", function () {
  var toggle = document.querySelector(".site-nav-toggle");
  var menu = document.getElementById("site-nav-menu");
  if (!toggle || !menu) return;

  toggle.addEventListener("click", function () {
    var expanded = toggle.getAttribute("aria-expanded") === "true";
    toggle.setAttribute("aria-expanded", String(!expanded));
    menu.classList.toggle("is-open", !expanded);
  });
});
