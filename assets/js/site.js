(function () {
  var LEVELS = ["prebronze", "bronze", "silver", "gold"];

  // Level names in the language of the page, in the same order as LEVELS
  var names = (document.body.dataset.levels || "PreBronze,Bronze,Silver,Gold").split(",");

  function levelClass(text) {
    var i = names.indexOf(text.trim());
    return i > -1 ? "level-" + LEVELS[i] : null;
  }

  var content = document.querySelector(".content");
  if (content) {
    // "Natural Turn (PreBronze)" -> title plus level badge
    var levelSuffix = new RegExp("^(.*?)\\s*\\((" + names.join("|") + ")\\)\\s*$");
    content.querySelectorAll("h1, h2").forEach(function (h) {
      var m = h.innerHTML.match(levelSuffix);
      if (m) h.innerHTML = m[1] + ' <span class="level ' + levelClass(m[2]) + '">' + m[2] + "</span>";
    });

    content.querySelectorAll("table").forEach(function (table) {
      var wrap = document.createElement("div");
      wrap.className = "table-wrap";
      table.parentNode.insertBefore(wrap, table);
      wrap.appendChild(table);

      table.querySelectorAll("tbody tr").forEach(function (tr) {
        var cells = tr.querySelectorAll("td");
        if (!cells.length) return;
        if ([].every.call(cells, function (td) { return !td.textContent.trim(); })) {
          tr.className = "spacer";
          return;
        }
        // Syllabus tables mark level sections with a literal "### Bronze" cell
        var first = cells[0];
        var m = first.textContent.trim().match(/^#{1,6}\s*(.+)$/);
        if (m) {
          first.textContent = m[1];
          tr.className = "level-row " + (levelClass(m[1]) || "");
        }
      });
    });
  }

  // Close the other dropdown when one opens, and close on outside click
  var menus = document.querySelectorAll(".menu");
  menus.forEach(function (menu) {
    menu.addEventListener("toggle", function () {
      if (menu.open) menus.forEach(function (o) { if (o !== menu) o.open = false; });
    });
  });
  document.addEventListener("click", function (e) {
    menus.forEach(function (m) { if (!m.contains(e.target)) m.open = false; });
  });

  // Figure search on the home page
  var input = document.getElementById("q");
  var list = document.getElementById("results");
  if (!input || !window.FIGURES) return;
  var active = -1;

  function render() {
    var q = input.value.trim().toLowerCase();
    active = -1;
    if (!q) { list.hidden = true; list.innerHTML = ""; return; }
    var words = q.split(/\s+/);
    var hits = window.FIGURES.filter(function (f) {
      var hay = (f.t + " " + f.d).toLowerCase();
      return words.every(function (w) { return hay.indexOf(w) > -1; });
    }).slice(0, 40);
    list.innerHTML = hits.length
      ? hits.map(function (f) {
          return '<li><a href="' + f.u + '"><span>' + f.t.replace(/</g, "&lt;") + "</span><small>" + f.d + "</small></a></li>";
        }).join("")
      : '<li class="empty">' + list.dataset.empty + ' “' + input.value.replace(/</g, "&lt;") + "”</li>";
    list.hidden = false;
  }

  function move(step) {
    var links = list.querySelectorAll("a");
    if (!links.length) return;
    if (active > -1) links[active].classList.remove("active");
    active = (active + step + links.length) % links.length;
    links[active].classList.add("active");
    links[active].scrollIntoView({ block: "nearest" });
  }

  input.addEventListener("input", render);
  input.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown") { e.preventDefault(); move(1); }
    else if (e.key === "ArrowUp") { e.preventDefault(); move(-1); }
    else if (e.key === "Enter") {
      var a = list.querySelectorAll("a")[Math.max(active, 0)];
      if (a) window.location = a.href;
    } else if (e.key === "Escape") { input.value = ""; render(); }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && document.activeElement !== input) { e.preventDefault(); input.focus(); }
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest(".search")) list.hidden = true;
  });
  input.addEventListener("focus", render);
})();
