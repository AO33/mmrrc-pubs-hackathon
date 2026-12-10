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

  // Plain tooltips (data-tip): short text that follows the pointer.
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
    if (!el || card.contains(e.target)) { tip.style.display = "none"; return; }
    tip.textContent = el.getAttribute("data-tip");
    tip.style.display = "block";
    place(e);
  });
  document.addEventListener("mouseleave", function () { tip.style.display = "none"; });

  // Rich tooltips (data-tipref="<template id>"): anchored to the element and
  // interactive, so links and quotes inside them can be reached and selected.
  var card = document.getElementById("tipcard");
  var owner = null, hideTimer = null;
  function openCard(el) {
    var src = document.getElementById(el.getAttribute("data-tipref"));
    if (!src) return;
    clearTimeout(hideTimer);
    if (owner === el) return;
    owner = el;
    card.innerHTML = src.innerHTML;
    card.style.display = "block";
    var r = el.getBoundingClientRect();
    var x = Math.min(r.left, window.innerWidth - card.offsetWidth - 10);
    var y = r.bottom + 6;
    if (y + card.offsetHeight > window.innerHeight - 8) y = Math.max(8, r.top - card.offsetHeight - 6);
    card.style.left = Math.max(8, x) + "px";
    card.style.top = y + "px";
  }
  function closeSoon() {
    clearTimeout(hideTimer);
    hideTimer = setTimeout(function () { card.style.display = "none"; owner = null; }, 220);
  }
  document.addEventListener("mouseover", function (e) {
    var el = e.target.closest ? e.target.closest("[data-tipref]") : null;
    if (el) { tip.style.display = "none"; openCard(el); }
    else if (card.contains(e.target)) clearTimeout(hideTimer);
  });
  document.addEventListener("mouseout", function (e) {
    var from = e.target.closest ? e.target.closest("[data-tipref], #tipcard") : null;
    var to = e.relatedTarget && e.relatedTarget.closest ? e.relatedTarget.closest("[data-tipref], #tipcard") : null;
    if (from && from !== to) closeSoon();
  });
  document.addEventListener("focusin", function (e) {
    var el = e.target.closest ? e.target.closest("[data-tipref]") : null;
    if (el) openCard(el);
    else if (!card.contains(e.target)) closeSoon();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { card.style.display = "none"; owner = null; }
  });
  window.addEventListener("scroll", function (e) {
    // Scrolling the page closes the card; scrolling inside a long card does not.
    if (e.target && e.target.nodeType === 1 && card.contains(e.target)) return;
    card.style.display = "none"; owner = null;
  }, true);

  // Phenotype table: one active button per filter group (source, MP system);
  // a row shows when it matches both. Detail rows follow their phenotype row.
  var PAGE = 25;
  function applyFilters(box, keepPage) {
    var want = {};
    Array.prototype.forEach.call(box.querySelectorAll('button.filter[aria-pressed="true"]'), function (b) {
      want[b.getAttribute("data-group")] = b.getAttribute("data-value");
    });
    var rows = Array.prototype.slice.call(box.querySelectorAll("tbody tr.pheno"));
    var matching = rows.filter(function (row) {
      var on = true;
      [["system", "data-systems"], ["source", "data-sources"]].forEach(function (g) {
        var v = want[g[0]];
        if (v && v !== "all" && (" " + row.getAttribute(g[1]) + " ").indexOf(" " + v + " ") === -1) on = false;
      });
      return on;
    });
    var pages = Math.max(1, Math.ceil(matching.length / PAGE));
    var page = keepPage ? Math.min(+box.getAttribute("data-page") || 0, pages - 1) : 0;
    box.setAttribute("data-page", page);
    var visible = matching.slice(page * PAGE, (page + 1) * PAGE);
    rows.forEach(function (row) {
      var on = visible.indexOf(row) !== -1;
      row.hidden = !on;
      var detail = row.nextElementSibling;
      if (detail && detail.classList.contains("detail")) {
        detail.hidden = !on || row.getAttribute("aria-expanded") !== "true";
      }
    });
    var first = page * PAGE + 1, last = page * PAGE + visible.length;
    var what = matching.length === rows.length ? rows.length + " phenotypes" : matching.length + " of " + rows.length + " phenotypes";
    box.querySelector(".count").textContent = matching.length === 0
      ? "No phenotypes match."
      : pages === 1 ? "Showing " + (matching.length === rows.length ? "all " : "") + what + "."
      : "Showing " + first + "–" + last + " of " + what + ".";
    box.querySelector(".page-prev").disabled = page === 0;
    box.querySelector(".page-next").disabled = page >= pages - 1;
    box.querySelector(".page-prev").hidden = box.querySelector(".page-next").hidden = pages === 1;
  }
  function showRow(box, row) {
    // Clear the filters and turn to the page holding this row.
    Array.prototype.forEach.call(box.querySelectorAll("button.filter"), function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-value") === "all" ? "true" : "false");
    });
    var rows = Array.prototype.slice.call(box.querySelectorAll("tbody tr.pheno"));
    box.setAttribute("data-page", Math.floor(rows.indexOf(row) / PAGE));
    applyFilters(box, true);
  }
  Array.prototype.forEach.call(document.querySelectorAll(".phenotable"), function (box) {
    if (box.querySelector(".pager")) applyFilters(box);
  });
  function expand(row, open) {
    var detail = row.nextElementSibling;
    if (!row.classList.contains("opens") || !detail || !detail.classList.contains("detail")) return;
    row.setAttribute("aria-expanded", open ? "true" : "false");
    detail.hidden = !open;
  }
  document.addEventListener("click", function (e) {
    var button = e.target.closest ? e.target.closest("button.filter") : null;
    if (button) {
      var box = button.closest(".phenotable");
      var group = button.getAttribute("data-group");
      // Clicking the active filter again turns it off: the group goes back to "all".
      var off = button.getAttribute("aria-pressed") === "true" && button.getAttribute("data-value") !== "all";
      Array.prototype.forEach.call(box.querySelectorAll('button.filter[data-group="' + group + '"]'), function (b) {
        var on = off ? b.getAttribute("data-value") === "all" : b === button;
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      applyFilters(box);
      return;
    }
    var turn = e.target.closest ? e.target.closest(".page-prev, .page-next") : null;
    if (turn) {
      var pbox = turn.closest(".phenotable");
      var step = turn.classList.contains("page-next") ? 1 : -1;
      pbox.setAttribute("data-page", (+pbox.getAttribute("data-page") || 0) + step);
      applyFilters(pbox, true);
      pbox.scrollIntoView({ block: "start" });
      return;
    }
    // Clicking anywhere on a phenotype row that has details opens or closes them,
    // except on links, buttons, or while selecting text.
    var row = e.target.closest ? e.target.closest("tr.pheno.opens") : null;
    if (!row) return;
    var onControl = e.target.closest("a, button");
    var selecting = window.getSelection && String(window.getSelection()).length > 0;
    if (onControl || selecting) return;
    expand(row, row.getAttribute("aria-expanded") !== "true");
  });

  function go(el) {
    var target = document.getElementById(el.getAttribute("data-goto"));
    if (!target) return;
    // A phenotype lives in the phenotype table: clear the filters, open its row.
    var table = target.closest(".phenotable");
    if (table) {
      target = target.closest("tr");
      showRow(table, target);
      expand(target, true);
    }
    target.scrollIntoView({ behavior: "smooth", block: "center" });
    target.classList.add("flash");
    setTimeout(function () { target.classList.remove("flash"); }, 1600);
  }
  document.addEventListener("click", function (e) {
    var el = e.target.closest ? e.target.closest("[data-goto]") : null;
    if (el) go(el);
  });
  document.addEventListener("keydown", function (e) {
    if ((e.key === "Enter" || e.key === " ") && e.target.matches && e.target.matches("tr.pheno.opens")) {
      e.preventDefault();
      expand(e.target, e.target.getAttribute("aria-expanded") !== "true");
      return;
    }
    if (e.key !== "Enter") return;
    var el = e.target.closest ? e.target.closest("[data-goto]") : null;
    if (el) go(el);
  });
})();
