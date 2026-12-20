(function () {
  "use strict";
  var D = window.GTB;
  var body = document.getElementById("lb-body");
  var state = { f: "all", oracle: false, open: null };
  var LABEL = {
    pile_axial: "Pile axial capacity", pile_group: "Pile groups", retaining_wall: "Retaining walls",
    seepage: "Seepage", shallow_bearing: "Shallow bearing capacity",
    shallow_settlement: "Settlement", slope_stability: "Slope stability"
  };

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function fmtInt(n) { return Number(n).toLocaleString("en-US"); }
  function fmtP(p) { return p < 0.001 ? "p < 0.001" : "p " + p.toFixed(p < 0.01 ? 3 : 2); }
  function group(r) {
    if (r.kind === "oracle") return "oracle";
    if (/TellusHive|agent/i.test(r.condition) || r.agent === "python") return "agent";
    if (r.agent === "vote") return "vote";
    return "direct";
  }

  function render() {
    if (!D) { body.innerHTML = '<tr><td colspan="14" class="empty">The leaderboard data did not load.</td></tr>'; return; }
    var rows = D.rows.filter(function (r) {
      var g = group(r);
      if (g === "oracle") return state.oracle && (state.f === "all" || state.f === "vote");
      return state.f === "all" || state.f === g;
    });
    if (!rows.length) { body.innerHTML = '<tr><td colspan="14" class="empty">No rows match this filter.</td></tr>'; return; }
    var html = "", rank = 0;
    rows.forEach(function (r, i) {
      var key = r.name + "|" + r.condition;
      var isOracle = r.kind === "oracle";
      if (!isOracle) rank += 1;
      var open = state.open === key;
      var cells = D.methods.map(function (m) {
        var v = r.by_method && r.by_method[m];
        if (!v) return '<td class="heat">&ndash;</td>';
        var pct = 100 * v[0] / v[1];
        return '<td class="heat" style="background:rgba(var(--heat),' + (0.02 + 0.24 * Math.pow(pct / 100, 3)).toFixed(3) +
          ')" title="' + esc(LABEL[m]) + ": " + v[0] + "/" + v[1] + '">' + Math.round(pct) + "</td>";
      }).join("");
      var src = r.source === "community"
        ? '<a class="badge badge--community" href="https://github.com/' + esc(r.contributor) + '" onclick="event.stopPropagation()">@' + esc(r.contributor) + "</a>"
        : '<span class="badge">' + (r.source === "maintainer" ? "maintainer run" : "paper") + "</span>";
      var cond = esc(r.condition.replace(/, [\d,]+ tok$/, "")) + (isOracle ? " <em>(upper bound)</em>" : "");
      html += '<tr class="row' + (open ? " row--open" : "") + (i === 0 && !isOracle ? " row--lead" : "") + '" data-key="' + esc(key) + '">' +
        '<td class="num">' + (isOracle ? "&ndash;" : rank) + "</td>" +
        '<td class="sticky model"><button type="button" class="rowbtn" aria-expanded="' + open + '" aria-controls="d' + i + '">' + esc(r.name) + "</button></td>" +
        '<td class="cond">' + cond + "</td>" +
        '<td class="num">' + esc(r.max_tokens) + "</td>" +
        '<td class="num">' + r.correct + "/" + r.n + "</td>" +
        '<td class="acc"><strong>' + r.pct.toFixed(1) + '</strong><span class="ci">(' + r.ci95[0].toFixed(1) + "&ndash;" + r.ci95[1].toFixed(1) + ")</span>" +
          '<span class="acc__bar" aria-hidden="true"><b style="left:' + r.ci95[0] + "%;width:" + (r.ci95[1] - r.ci95[0]) + '%"></b><i style="width:' + r.pct + '%"></i></span></td>' +
        cells + '<td class="src">' + src + "</td></tr>";
      if (open) {
        var vs = r.vs ? "<p><strong>vs baseline:</strong> +" + r.vs.gained + " / &minus;" + r.vs.lost + " problems (" + fmtP(r.vs.p) + ", exact McNemar).</p>" : "";
        var link = r.issue ? ' <a href="' + esc(r.issue) + '">Read the submission</a>.' : "";
        var tag = r.source === "community" ? "<p><strong>Community row, not verified.</strong> Listed as reported; it has not been re-graded.</p>" : "";
        html += '<tr class="detail" id="d' + i + '"><td colspan="14">' + tag + "<p>" + esc(r.notes || "") + link + "</p>" + vs + "</td></tr>";
      }
    });
    body.innerHTML = html;
  }

  function toggle(tr) {
    var k = tr.getAttribute("data-key");
    state.open = state.open === k ? null : k;
    render();
    var again = body.querySelector('tr[data-key="' + CSS.escape(k) + '"] .rowbtn');
    if (again) again.focus();
  }
  body.addEventListener("click", function (e) {
    var tr = e.target.closest("tr.row");
    if (tr && !e.target.closest("a")) toggle(tr);
  });

  var seg = Array.prototype.slice.call(document.querySelectorAll(".seg button"));
  function pick(b, focus) {
    seg.forEach(function (o) { o.setAttribute("aria-checked", String(o === b)); o.tabIndex = o === b ? 0 : -1; });
    if (focus) b.focus();
    state.f = b.getAttribute("data-f"); state.open = null; render();
  }
  seg.forEach(function (b, i) {
    b.tabIndex = i === 0 ? 0 : -1;
    b.addEventListener("click", function () { pick(b, false); });
    b.addEventListener("keydown", function (e) {
      var j = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: seg.length - 1 }[e.key];
      if (j === undefined) return;
      e.preventDefault();
      pick(seg[(j + seg.length) % seg.length], true);
    });
  });
  document.getElementById("show-oracle").addEventListener("change", function (e) { state.oracle = e.target.checked; render(); });

  // method bars
  if (D) {
    var hb = D.holdout_by_method, max = 0;
    var ms = D.methods.slice().sort(function (a, b) { return hb[b] - hb[a]; });
    ms.forEach(function (m) { max = Math.max(max, hb[m]); });
    document.getElementById("method-bars").innerHTML = ms.map(function (m) {
      return '<li><span class="lbl">' + LABEL[m] + '</span><span class="trk"><i style="width:' + (100 * hb[m] / max) + '%"></i></span><span class="n">' + hb[m] + "</span></li>";
    }).join("");
    document.querySelectorAll("[data-k]").forEach(function (el) { el.textContent = fmtInt(D[el.getAttribute("data-k")]); });
  }

  // reveal answer
  var rv = document.getElementById("reveal"), ans = document.getElementById("answer");
  rv.addEventListener("click", function () {
    var show = ans.hidden; ans.hidden = !show;
    rv.setAttribute("aria-expanded", String(show));
    rv.textContent = show ? "Hide the graded answer" : "Show the graded answer";
  });

  // copy buttons
  document.querySelectorAll(".copy").forEach(function (b) {
    b.addEventListener("click", function () {
      var txt = document.getElementById(b.getAttribute("data-copy")).innerText;
      var label = b.querySelector("span");
      var done = function (ok) {
        label.textContent = ok ? "Copied" : "Select and copy";
        b.setAttribute("data-done", String(ok));
        setTimeout(function () { label.textContent = "Copy"; b.removeAttribute("data-done"); }, 1600);
      };
      if (navigator.clipboard) navigator.clipboard.writeText(txt).then(function () { done(true); }, function () { done(false); });
      else done(false);
    });
  });

  render();
})();
