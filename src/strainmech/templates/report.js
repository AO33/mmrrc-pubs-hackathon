(function () {
  var views = Array.prototype.slice.call(document.querySelectorAll(".view"));
  var siteLinks = Array.prototype.slice.call(document.querySelectorAll("header.top nav a"));
  var toc = document.querySelector(".side .toc");
  var current = null, headings = [];

  // Routes: #view, or #view:section for a heading inside it.
  function route() {
    var parts = (location.hash || "#overview").slice(1).split(":");
    var name = document.getElementById("view-" + parts[0]) ? parts[0] : "overview";
    return { view: name, section: parts[1] || "" };
  }
  function slugify(text) {
    return text.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 48) || "section";
  }
  // The sidebar lists the headings of the page on show: parts, sections and figures.
  function buildToc(view, name) {
    headings = [];
    var used = {};
    var html = "", underH2 = false;
    Array.prototype.forEach.call(view.querySelectorAll("h1, h2, .figure > h3"), function (el) {
      var text = el.textContent.trim();
      if (!text) return;
      if (!el.id) {
        var key = slugify(text), id = key, i = 2;
        while (used[id]) id = key + "-" + i++;
        used[id] = true;
        el.id = name + "--" + id;
      }
      // A figure heading is indented only under a section heading, not directly under the title or a part.
      var level = el.tagName === "H1" ? "top" : el.classList.contains("part") ? "part" : el.tagName === "H2" ? "h2" : underH2 ? "h3" : "h2";
      underH2 = level === "h2" && el.tagName === "H2" ? true : level === "top" || level === "part" ? false : underH2;
      headings.push(el);
      html += '<a class="' + level + '" href="#' + name + ":" + el.id.slice(name.length + 2) + '" data-target="' + el.id + '">' +
        text.replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</a>";
    });
    toc.innerHTML = (name !== "overview" && name !== "models" && name !== "methods"
      ? '<a class="back" href="#models">‹ All models</a>' : "") + '<span class="group">On this page</span>' + html;
    spy();
  }
  function show() {
    var r = route();
    if (r.view !== current) {
      current = r.view;
      views.forEach(function (v) { v.classList.toggle("on", v.id === "view-" + r.view); });
      siteLinks.forEach(function (a) {
        var on = a.getAttribute("href") === "#" + r.view || (a.getAttribute("href") === "#models" && !/^(overview|methods)$/.test(r.view));
        if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
      });
      buildToc(document.getElementById("view-" + r.view), r.view);
      if (!r.section) window.scrollTo(0, 0);
    }
    if (r.section) {
      var target = document.getElementById(r.view + "--" + r.section);
      if (target) target.scrollIntoView({ block: "start" });
    }
  }
  // Scrollspy: the current section is the last heading above the top fifth of the window.
  function spy() {
    var line = window.innerHeight * 0.2, active = headings[0];
    headings.forEach(function (el) { if (el.getBoundingClientRect().top <= line) active = el; });
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) active = headings[headings.length - 1];
    Array.prototype.forEach.call(toc.querySelectorAll("a[data-target]"), function (a) {
      var on = active && a.getAttribute("data-target") === active.id;
      if (on) {
        a.setAttribute("aria-current", "location");
        var box = toc.parentNode, top = a.offsetTop, bottom = top + a.offsetHeight;
        if (top < box.scrollTop || bottom > box.scrollTop + box.clientHeight) box.scrollTop = top - box.clientHeight / 3;
      } else a.removeAttribute("aria-current");
    });
  }
  var spying = false;
  window.addEventListener("scroll", function () {
    if (spying) return;
    spying = true;
    requestAnimationFrame(function () { spying = false; spy(); });
  }, { passive: true });
  // Sidebar links scroll to their heading and record it in the address without a history entry each.
  toc.addEventListener("click", function (e) {
    var a = e.target.closest("a[data-target]");
    if (!a) return;
    e.preventDefault();
    history.replaceState(null, "", a.getAttribute("href"));
    document.getElementById(a.getAttribute("data-target")).scrollIntoView({ block: "start" });
  });
  // The header is sticky: keep the sidebar and heading offsets below it.
  var header = document.querySelector("header.top");
  function measure() { document.documentElement.style.setProperty("--header-h", header.offsetHeight + "px"); }
  window.addEventListener("resize", measure);
  measure();
  window.addEventListener("hashchange", show);
  show();

  // Models page: search, filters and sortable columns.
  var browse = document.querySelector(".modelbrowse");
  function filterModels() {
    if (!browse) return;
    var q = browse.querySelector(".model-search").value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    var want = {};
    Array.prototype.forEach.call(browse.querySelectorAll('button.filter[aria-pressed="true"]'), function (b) {
      want[b.getAttribute("data-group")] = b.getAttribute("data-value");
    });
    var rows = browse.querySelectorAll("tbody tr"), shown = 0;
    Array.prototype.forEach.call(rows, function (row) {
      var text = row.getAttribute("data-search");
      var on = q.every(function (w) { return text.indexOf(w) !== -1; }) &&
        (!want.curation || want.curation === "all" || row.getAttribute("data-curated") === want.curation) &&
        (!want.type || want.type === "all" || row.getAttribute("data-type") === want.type);
      row.hidden = !on;
      if (on) shown++;
    });
    browse.querySelector(".count").textContent = shown === rows.length ? "Showing all " + rows.length + " models."
      : shown === 0 ? "No models match." : "Showing " + shown + " of " + rows.length + " models.";
  }
  if (browse) {
    var modelSearch = browse.querySelector(".model-search");
    modelSearch.addEventListener("input", filterModels);
    var sortBy = function (th) {
      var ths = Array.prototype.slice.call(th.parentNode.children), col = ths.indexOf(th);
      var dir = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
      ths.forEach(function (t) { t.setAttribute("aria-sort", "none"); });
      th.setAttribute("aria-sort", dir);
      var numeric = th.classList.contains("num"), body = browse.querySelector("tbody");
      Array.prototype.slice.call(body.rows).sort(function (a, b) {
        var x = a.cells[col].getAttribute("data-sort"), y = b.cells[col].getAttribute("data-sort");
        var c = numeric ? (+x) - (+y) : x.localeCompare(y);
        return dir === "ascending" ? c : -c;
      }).forEach(function (r) { body.appendChild(r); });
    };
    Array.prototype.forEach.call(browse.querySelectorAll("th.sortable"), function (th) {
      th.addEventListener("click", function () { sortBy(th); });
      th.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); sortBy(th); } });
    });
  }
  // Tabs (human-disease matrices on the overview): one panel at a time; arrow keys move between tabs.
  Array.prototype.forEach.call(document.querySelectorAll('[role="tablist"]'), function (list) {
    var tabs = Array.prototype.slice.call(list.querySelectorAll('[role="tab"]'));
    function select(tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.setAttribute("aria-pressed", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
      });
    }
    list.addEventListener("click", function (e) {
      var tab = e.target.closest('[role="tab"]');
      if (tab) { e.stopPropagation(); select(tab); }
    });
    list.addEventListener("keydown", function (e) {
      var i = tabs.indexOf(document.activeElement);
      if (i < 0 || (e.key !== "ArrowRight" && e.key !== "ArrowLeft")) return;
      var next = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
      select(next); next.focus(); e.preventDefault();
    });
  });

  // The search box in the top bar opens the Models page and searches there.
  var topSearch = document.querySelector(".top-search");
  if (topSearch && browse) {
    topSearch.addEventListener("input", function () {
      if (route().view !== "models") location.hash = "#models";
      browse.querySelector(".model-search").value = topSearch.value;
      filterModels();
    });
    topSearch.addEventListener("keydown", function (e) {
      if (e.key !== "Enter") return;
      var first = browse.querySelector("tbody tr:not([hidden]) a");
      if (first) { topSearch.value = ""; location.hash = first.getAttribute("href"); }
    });
  }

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
      var box = button.closest(".phenotable, .modelbrowse");
      var group = button.getAttribute("data-group");
      // Clicking the active filter again turns it off: the group goes back to "all".
      var off = button.getAttribute("aria-pressed") === "true" && button.getAttribute("data-value") !== "all";
      Array.prototype.forEach.call(box.querySelectorAll('button.filter[data-group="' + group + '"]'), function (b) {
        var on = off ? b.getAttribute("data-value") === "all" : b === button;
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      if (box.classList.contains("modelbrowse")) filterModels(); else applyFilters(box);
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

  // Phenotype tables: filter, order and export the rows of one model.
  Array.prototype.slice.call(document.querySelectorAll(".ptable")).forEach(function (box) {
    var body = box.querySelector("tbody");
    var rows = Array.prototype.slice.call(body.rows);
    var search = box.querySelector("input[type=search]");
    var count = box.querySelector(".count");
    function value(name) { var el = box.querySelector("[name=" + name + "]"); return el ? el.value : ""; }
    function apply() {
      var words = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      var sources = {};
      Array.prototype.forEach.call(box.querySelectorAll("input[name=source]"), function (c) { sources[c.value] = c.checked; });
      var status = value("status"), system = value("system"), stock = value("stock");
      var onlyNew = box.querySelector("input[name=new]");
      onlyNew = onlyNew && onlyNew.checked;
      var shown = 0;
      rows.forEach(function (tr) {
        var d = tr.dataset;
        var ok = sources[d.source] !== false && (!status || d.status === status) && (!onlyNew || d.new === "1");
        if (ok && system) ok = d.systems.split("|").indexOf(system) >= 0;
        if (ok && stock) ok = stock === "none" ? !d.stocks : d.stocks.split("|").indexOf(stock) >= 0;
        if (ok && words.length) {
          if (!tr._text) tr._text = tr.textContent.toLowerCase();
          ok = words.every(function (w) { return tr._text.indexOf(w) >= 0; });
        }
        tr.hidden = !ok;
        if (ok) shown++;
      });
      count.textContent = shown === rows.length ? rows.length + " rows" : shown + " of " + rows.length + " rows";
    }
    function order() {
      var key = value("sort");
      var sorted = rows.slice();  // "rows" keeps the order the page was written in: body system, then phenotype
      if (key === "label") sorted.sort(function (a, b) { return a.dataset.label < b.dataset.label ? -1 : a.dataset.label > b.dataset.label ? 1 : 0; });
      if (key === "year") sorted.sort(function (a, b) { return (+b.dataset.year || 0) - (+a.dataset.year || 0); });
      sorted.forEach(function (tr) { body.appendChild(tr); });
    }
    box.addEventListener("input", apply);
    box.addEventListener("change", function (e) { if (e.target.name === "sort") order(); apply(); });
    box.querySelector(".dl").addEventListener("click", function () {
      function text(el) { return el ? el.textContent.replace(/\s+/g, " ").trim() : ""; }
      var lines = [["phenotype", "mp_id", "status", "genotype_and_context", "quote_or_basis", "paper", "source", "stocks_cited"].join("\t")];
      Array.prototype.forEach.call(body.rows, function (tr) {
        if (tr.hidden) return;
        var c = tr.cells, link = c[4].querySelector("a[href*=pubmed]");
        lines.push([text(c[0].querySelector("b")), text(c[1]), tr.dataset.status.toLowerCase(), text(c[2]), text(c[3]),
          link ? link.href : text(c[4].querySelector("a")), text(c[4].querySelector(".chip")), tr.dataset.stocks.replace(/\|/g, "; ")].join("\t"));
      });
      var link = document.createElement("a");
      link.href = URL.createObjectURL(new Blob([lines.join("\n") + "\n"], { type: "text/tab-separated-values" }));
      link.download = box.dataset.name + "_phenotypes.tsv";
      document.body.appendChild(link);
      link.click();
      link.remove();
    });
  });
})();
