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

  function go(el) {
    var target = document.getElementById(el.getAttribute("data-goto"));
    if (!target) return;
    target.scrollIntoView({ behavior: "smooth", block: target.classList.contains("node") ? "center" : "start" });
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
