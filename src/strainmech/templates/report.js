(function () {
  var views = Array.prototype.slice.call(document.querySelectorAll(".view"));
  var links = Array.prototype.slice.call(document.querySelectorAll(".side nav a"));
  function show() {
    var name = (location.hash || "#overview").slice(1);
    if (!document.getElementById("view-" + name)) name = "overview";
    views.forEach(function (v) { v.classList.toggle("on", v.id === "view-" + name); });
    links.forEach(function (a) {
      if (a.getAttribute("href") === "#" + name) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    window.scrollTo(0, 0);
  }
  window.addEventListener("hashchange", show);
  show();

  var tip = document.getElementById("tip");
  function place(e) {
    var x = Math.min(e.clientX + 12, window.innerWidth - tip.offsetWidth - 8);
    var y = e.clientY + 14;
    if (y + tip.offsetHeight > window.innerHeight - 6) y = e.clientY - tip.offsetHeight - 10;
    tip.style.left = Math.max(6, x) + "px";
    tip.style.top = Math.max(6, y) + "px";
  }
  document.addEventListener("mousemove", function (e) {
    var el = e.target.closest ? e.target.closest("[data-tip]") : null;
    if (!el) { tip.style.display = "none"; return; }
    tip.textContent = el.getAttribute("data-tip");
    tip.style.display = "block";
    place(e);
  });
  document.addEventListener("mouseleave", function () { tip.style.display = "none"; });

  // Phenotype table: one MP-system filter active at a time.
  document.addEventListener("click", function (e) {
    var button = e.target.closest ? e.target.closest("button.filter") : null;
    if (!button) return;
    var box = button.closest(".phenotable");
    var key = button.getAttribute("data-system");
    var rows = box.querySelectorAll("tbody tr");
    var shown = 0;
    Array.prototype.forEach.call(box.querySelectorAll("button.filter"), function (b) {
      b.setAttribute("aria-pressed", b === button ? "true" : "false");
    });
    Array.prototype.forEach.call(rows, function (row) {
      var on = key === "all" || (" " + row.getAttribute("data-systems") + " ").indexOf(" " + key + " ") !== -1;
      row.hidden = !on;
      if (on) shown += 1;
    });
    box.querySelector(".count").textContent = key === "all"
      ? "Showing all " + rows.length + " terms."
      : "Showing " + shown + " of " + rows.length + " terms.";
  });

  function go(el) {
    var target = document.getElementById(el.getAttribute("data-goto"));
    if (!target) return;
    target.scrollIntoView({ behavior: "smooth", block: "center" });
    target.classList.add("flash");
    setTimeout(function () { target.classList.remove("flash"); }, 1600);
  }
  document.addEventListener("click", function (e) {
    var el = e.target.closest ? e.target.closest("[data-goto]") : null;
    if (el) go(el);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Enter") return;
    var el = e.target.closest ? e.target.closest("[data-goto]") : null;
    if (el) go(el);
  });
})();
