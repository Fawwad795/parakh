/* Turns deck-data.js into the slides. No result is written in here: a value that is missing shows as pending. */
window.fillDeck = function (slides) {
  "use strict";
  var D = window.DECK, W = "no one two three four five six seven eight nine ten eleven twelve".split(" ");
  var esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var none = function (v) { return v === null || v === undefined; };
  var word = function (n) { return W[n] || String(n); }, cap = function (t) { return t.charAt(0).toUpperCase() + t.slice(1); };
  var pending = function (t, style) { return '<span class="pending" style="' + (style || "") + '">' + (t || "result pending") + "</span>"; };
  var num = function (v) { return none(v) ? "" : String(+(+v).toFixed(2)); };
  var err = function (v) { var t = num(v); return t.indexOf(".") < 0 ? t + ".0" : t; };   /* an average: 0.0, 0.5 */
  var pct = function (v) { return Math.round(100 * v + 1e-9) + "%"; };
  var urdu = function (t) { return /[\u0600-\u06ff]/.test(t); };
  var text = function (t) { return urdu(t) ? '<span class="ur" style="line-height:1.9">' + esc(t) + "</span>" : esc(t); };
  var sum = function (a) { return a.reduce(function (x, y) { return x + y; }, 0); };

  var M = D.models, ran = M.filter(function (m) { return !none(m.error_per_page); }), failed = M.filter(function (m) { return m.failed; });
  ran.sort(function (a, b) { return a.error_per_page - b.error_per_page || (a.wrong_passed || 0) - (b.wrong_passed || 0) || (a.usd_per_1000 || 0) - (b.usd_per_1000 || 0); });
  var order = ran.concat(M.filter(function (m) { return ran.indexOf(m) < 0; }));
  var best = ran[0], ties = best ? ran.filter(function (m) { return m.error_per_page === best.error_per_page && m.wrong_passed === best.wrong_passed; }) : [];
  var state = function (m) { return m.failed ? "did not run" : m.not_run ? "not run" : "result pending"; };
  var tested = D.run ? ran.length : M.length;   /* titles count the models that finished, or the planned ones before a run */
  var P = ["math", "urdu"], NAME = { math: "Maths", urdu: "Urdu" };
  var exact = best && best.error_per_page === 0;
  /* wrong answers on both pages, so a share can be told as a count */
  var wrongs = sum(P.map(function (p) { return D.human[p].marks.filter(function (m, i) { return m < D.max[i]; }).length; }));
  var passed = function (v) { var n = v * wrongs; return Math.abs(n - Math.round(n)) < .02 ? Math.round(n) + " of " + wrongs : pct(v); };
  var blind = P.map(function (p) { return sum(D.max) - sum(D.human[p].marks); }), blindMean = sum(blind) / 2;

  var F = {
    countword: word(tested), Countword: cap(word(tested)),
    answer: best ? "<b style='font-weight:600'>" + esc(best.name) + "</b> comes closest, " + err(best.error_per_page) + " marks off per page." : "The answer: " + pending(),
    t_results: !best ? "Which Model Marks Closest to Me?" : ties.length > 1 ? cap(word(ties.length)) + " Models Tie for the Closest Marks" : exact ? esc(best.name) + " Gave Exactly My Marks" : esc(best.name) + " Marks Closest to Me",
    pick: exact && ties.length === 1 ? "<b style='font-weight:600'>" + esc(best.name) + "</b> gave my mark on all " + 2 * D.max.length + " questions, so I would start there and keep a person on the doubtful pages." : best ? "I would start with <b style='font-weight:600'>" + esc(best.name) + "</b> and keep a person on the doubtful pages." : "The model I would use: " + pending()
  };

  /* maths against Urdu */
  var both = ran.filter(function (m) { return !none(m.error_math) && !none(m.error_urdu); });
  var gap = sum(both.map(function (m) { return m.error_urdu - m.error_math; }));
  F.t_subjects = !both.length ? "Is Urdu Harder to Grade Than Maths?" : Math.abs(gap) < 1e-9 ? "Maths and Urdu Come Out Level" : gap > 0 ? "Urdu Costs More Marks Than Maths" : "Maths Costs More Marks Than Urdu";

  /* the two pages, with the student's mistakes circled */
  F.quizzes = P.map(function (p, k) {
    var h = D.human[p], x = k * 556;
    var rings = h.mistakes.map(function (m, j) {
      return '<ellipse class="ring" data-step="' + (j + 2) + '" cx="' + m.ring[0] + '" cy="' + m.ring[1] + '" rx="' + m.ring[2] + '" ry="' + m.ring[3] + '"/>';
    }).join("");
    var notes = h.mistakes.map(function (m, j) {
      return '<div data-step="' + (j + 2) + '" class="slip"><img src="img/' + p + "_1_" + m.crop + '.jpg" alt="' + esc(m.alt) + '"><span>' + (m.key ? 'Key: <span class="chip key' + (urdu(m.key) ? ' ur">' + esc(m.key) : '">' + m.key) + "</span>" : m.note) + "</span></div>";
    }).join("");
    return '<div class="at" style="left:' + x + 'px;top:0;width:532px;height:486px"><img class="at page" src="img/' + p + '_1.jpg" alt="The answered ' + NAME[p] + ' quiz" style="left:0;top:4px;width:296px">' +
      '<svg class="at" style="left:0;top:4px;overflow:visible" width="296" height="430" viewBox="0 0 296 430">' + rings + "</svg>" +
      '<p class="at" style="left:0;top:442px;width:532px;font-size:24px"><b style="font-weight:600">' + h.title + "</b>, my mark: <span class=\"chip mark\">" + sum(h.marks) + " out of " + sum(D.max) + "</span></p>" +
      '<div class="at" style="left:316px;top:4px;width:212px"><span class="chip bad" data-step="2">Wrong Answers</span>' + notes + "</div></div>";
  }).join("") + '<svg class="at" style="left:541px;top:4px" width="2" height="474" aria-hidden="true"><path d="M1 0V474" stroke="#8b8d94" stroke-width="1.5" stroke-dasharray="7 6"/></svg>';   /* the dashed line between the two quizzes */

  /* the blind grader, worked out from my own marks */
  var row = function (label, cells, total, at, style) {
    return "<tr" + (at ? ' data-step="' + at + '"' : "") + ' style="' + (style || "") + '"><td>' + label + "</td>" + cells.map(function (c) { return "<td>" + c + "</td>"; }).join("") + "<td><b>" + total + "</b></td></tr>";
  };
  F.errortable = '<table class="book num"><tr><th></th>' + D.max.map(function (m, i) { return "<th>Q" + (i + 1) + "</th>"; }).join("") + "<th>Total</th></tr>" +
    row("Full marks for everyone (<i>m&#770;</i>)", D.max, sum(D.max)) +
    P.map(function (p, k) {
      var gaps = D.max.map(function (m, i) { return m - D.human[p].marks[i]; });
      return row(NAME[p] + ", my marks (<i>m</i>)", D.human[p].marks, sum(D.human[p].marks), 2, "background:var(--human)") + row(NAME[p] + ", gap |<i>m&#770;</i> − <i>m</i>|", gaps, blind[k], 3);
    }).join("") + "</table>";
  F.blind = "Giving everyone full marks, without reading the page, is only " + num(blind[0]) + " marks off on maths and " + num(blind[1]) + " on Urdu. A useful model must beat that and get close to 0, on right and wrong answers alike.";

  /* models */
  var big = Math.max.apply(null, M.map(function (m) { return m.size_gb || 0; }));
  var LOGOS = ["Google", "Meta", "Qwen", "Thinking Machines"];   /* img/logo-<name>.png, each company's own */
  var logo = function (c) { return LOGOS.indexOf(c) < 0 ? "" : '<img class="logo" alt="" src="img/logo-' + c.toLowerCase().replace(/ /g, "-") + '.png">'; };
  F.models = '<table class="book at" style="left:0;top:4px;width:1088px;font-size:23px;line-height:' + (M.length > 7 ? 1.12 : 1.4) + '"><tr><th style="width:330px">Model</th><th style="width:280px">Published by</th><th>Download Size</th><th style="width:160px">GPU used</th></tr>' + M.map(function (m, i) {
    return '<tr><td><span class="no">' + (i + 1) + "</span>" + esc(m.name) + (m.failed || m.not_run ? " <i>(" + state(m) + ")</i>" : "") + "</td><td>" + (m.maker ? esc(m.maker) + logo(m.maker) : pending("to fill in", "font-size:18px;padding:0 8px")) + "</td><td>" +
      (m.size_gb ? '<span class="size" style="width:' + 170 * m.size_gb / big + 'px"></span>' + Math.round(m.size_gb) + " GB" : pending("to fill in", "font-size:18px;padding:0 8px")) + "</td><td>" +
      (m.gpu ? esc(m.gpu.replace("-", " ")) : pending("to fill in", "font-size:18px;padding:0 8px")) + "</td></tr>";
  }).join("") + "</table>";

  /* results chart */
  var svg = function (h, inner) { return '<svg class="at" style="left:0;top:0" width="1088" height="' + h + '" viewBox="0 0 1088 ' + h + '" font-size="22" fill="#26272b">' + inner + "</svg>"; };
  var H = 398, top = 44, rows = order.length, rh = Math.min(48, (H - top - 64) / rows), x0 = 230;   /* the bars start at x0, after the logo and the name */
  var SHORT = { "muse-glimmer-1.5-30b": "M-Glimmer" };   /* a shorter name for the chart. The table before it has the full one */
  var lim = best ? Math.ceil(Math.max(blindMean, Math.max.apply(null, ran.map(function (m) { return m.error_per_page; }))) + .5) : sum(D.max), sc = (1060 - x0) / lim;
  var axis = function (y, step, px) {
    var t = ""; for (var v = 0; v <= lim; v += step) t += '<text x="' + (px(v)) + '" y="' + (y + 26) + '" text-anchor="middle" font-size="19">' + v + "</text>"; return t;
  };
  var CROWN = '<svg class="crown" data-step="AT" viewBox="0 0 28 24" aria-hidden="true"><path d="M4.2 17.5 2.5 7.2l6.3 4.3L14 3.6l5.2 7.9 6.3-4.3-1.7 10.3z"/><path d="M4.5 21.3h19"/><circle cx="2.5" cy="6" r="1.7"/><circle cx="14" cy="2.6" r="1.7"/><circle cx="25.5" cy="6" r="1.7"/></svg>';   /* for the closest marks. It comes in with the bars */
  /* the release date of the crowned model, beside its result */
  var since = function (m, x, y, at) { return ties.indexOf(m) >= 0 && m.released ? '<text data-step="' + at + '" x="' + x + '" y="' + y + '" font-size="19" font-style="italic" fill="#6a6c74">Released ' + esc(m.released) + "</text>" : ""; };
  /* crown, logo and name for each row of a chart. The crown comes in at the given step */
  var names = function (rowHeight, width, at) {
    return order.map(function (m, i) {
      var on = ties.indexOf(m) >= 0, name = esc(SHORT[m.key] || m.name);
      return '<span class="at who6" style="top:' + (top + i * rowHeight) + "px;width:" + width + "px;height:" + rowHeight + 'px">' + (on ? CROWN.replace("AT", at) : "") + logo(m.maker) + (on ? "<b>" + name + "</b>" : "<span>" + name + "</span>") + "</span>";
    }).join("");
  };
  F.results = svg(H, order.map(function (m, i) {
    var y = top + i * rh, c = y + rh / 2, w = (m.error_per_page || 0) * sc, on = ties.indexOf(m) >= 0;
    return (none(m.error_per_page) ? '<rect x="' + x0 + '" y="' + (y + 5) + '" width="' + (1060 - x0) + '" height="' + (rh - 10) + '" rx="3" fill="none" stroke="#8b8d94" stroke-dasharray="6 5" stroke-width="1.3"/><text x="' + (x0 + 24) + '" y="' + (c + 7) + '" font-style="italic" fill="#5c5e65">' + state(m) + "</text>" :
        '<rect class="bar" data-step="3" style="transform-box:fill-box" x="' + x0 + '" y="' + (y + 6) + '" width="' + Math.max(w, 1) + '" height="' + (rh - 12) + '" fill="' + (on ? "#0f4f4f" : "#e6e0f3") + '" stroke="#4a4d55"/><text data-step="3" x="' + (x0 + w + 10) + '" y="' + (c + 7) + '" class="halo">' + err(m.error_per_page) + "</text>" + since(m, x0 + w + 50, c + 7, 3));
  }).join("") + '<path d="M' + x0 + " " + top + "V" + (top + rows * rh) + 'H1070" fill="none" stroke="#26272b" stroke-width="1.5"/>' + axis(top + rows * rh, lim > 5 ? 2 : 1, function (v) { return x0 + v * sc; }) +
    '<text x="' + (x0 + lim * sc / 2) + '" y="' + (top + rows * rh + 54) + '" text-anchor="middle" font-weight="600">Mark error per page - Averaged</text><text transform="translate(17 ' + (top + rows * rh / 2) + ') rotate(-90)" text-anchor="middle" font-weight="600">Model</text>' +
    '<g data-step="2"><path d="M' + (x0 + blindMean * sc) + " " + (top - 8) + "V" + (top + rows * rh) + '" stroke="#b3382f" stroke-width="2" stroke-dasharray="7 5"/><text x="' + (x0 + blindMean * sc) + '" y="' + (top - 16) + '" text-anchor="middle" fill="#b3382f">full marks for everyone: ' + err(blindMean) + "</text></g>") + names(rh, x0 - 14, 3);

  /* maths against Urdu */
  var lim2 = both.length ? Math.ceil(Math.max.apply(null, both.map(function (m) { return Math.max(m.error_math, m.error_urdu); })) + .5) : sum(D.max), sx = 540 / lim2, r2 = Math.min(46, (H - top - 64) / rows);
  var dot = function (x, y, kind) { return '<circle cx="' + x + '" cy="' + y + '" r="8.5" fill="' + (kind === "urdu" ? "#0f4f4f" : "#fff") + '" stroke="#0f4f4f" stroke-width="2.5"/>'; };
  lim = lim2; x0 = 262;
  F.subjects = svg(H, dot(x0 + 8, 16, "math") + '<text x="' + (x0 + 26) + '" y="23">Maths</text>' + dot(x0 + 128, 16, "urdu") + '<text x="' + (x0 + 146) + '" y="23">Urdu</text><text x="966" y="23" text-anchor="middle">Marked too high</text>' + order.map(function (m, i) {
    var c = top + i * r2 + r2 / 2, a = x0 + m.error_math * sx, b = x0 + m.error_urdu * sx, ok = both.indexOf(m) >= 0;
    return (ok ? '<g data-step="2"><path d="M' + a + " " + c + "H" + b + '" stroke="#4a4d55" stroke-width="2"/>' + dot(a, c, "math") + (a === b ? '<path d="M' + a + " " + (c - 8.5) + "a8.5 8.5 0 0 1 0 17z" + '" fill="#0f4f4f"/>' : dot(b, c, "urdu")) + "</g>" + since(m, Math.max(a, b) + 20, c + 7, 2) :
        '<text x="' + (x0 + 24) + '" y="' + (c + 7) + '" font-style="italic" fill="#5c5e65">' + state(m) + "</text>") +
      '<text x="966" y="' + (c + 7) + '" text-anchor="middle"' + (none(m.wrong_passed) ? ' font-style="italic" fill="#5c5e65">' + (state(m) === "result pending" ? "pending" : state(m)) : ' data-step="2">' + passed(m.wrong_passed)) + "</text>" +
      '<path d="M' + x0 + " " + (top + i * r2 + r2) + 'H1070" stroke="#dcdde0"/>';
  }).join("") + '<path d="M' + x0 + " " + top + "V" + (top + rows * r2) + "H" + (x0 + 550) + '" fill="none" stroke="#26272b" stroke-width="1.5"/>' + axis(top + rows * r2, lim2 > 5 ? 2 : 1, function (v) { return x0 + v * sx; }) +
    '<text x="' + (x0 + lim2 * sx / 2) + '" y="' + (top + rows * r2 + 54) + '" text-anchor="middle" font-weight="600">Mark error per page</text><text transform="translate(17 ' + (top + rows * r2 / 2) + ') rotate(-90)" text-anchor="middle" font-weight="600">Model</text>') + names(r2, x0 - 20, 2);

  /* our own run: a wrong answer that models copied out as the right one. One dot for each photo of the page. */
  var fix = D.repair, fixed = fix ? fix.models.filter(function (m) { return m.years.indexOf(fix.key) >= 0; }).length : 0;
  F.t_mistakes = fix && fixed ? cap(word(fixed)) + " of " + cap(word(fix.models.length)) + " Models Fixed a Wrong Answer" : "Open Models Can Quietly Fix a Wrong Answer";
  var mark = function (hit) { return '<svg width="24" height="20" viewBox="0 0 24 20"><circle cx="12" cy="10" r="7.5" fill="' + (hit === fix.key ? "#b3382f" : hit === fix.wrote ? "#ddeedd" : "#fff") + '" stroke="' + (hit === fix.key ? "#b3382f" : hit === fix.wrote ? "#0f4f4f" : "#8b8d94") + '" stroke-width="2"/></svg>'; };
  var ours = fix ? '<div class="fix"><div><p class="cap"><b>Our run.</b> Asked only to copy the page:</p><img class="page" src="img/' + fix.img + '.jpg" alt="My answer on the quiz page: ' + esc(fix.wrote) + '">' +
    "<p>I answered " + esc(fix.wrote) + " on the quiz page.<br>The key says " + esc(fix.key) + '.</p></div><div><p class="cap">' + mark(fix.key) + " copied as " + esc(fix.key) + "\u2002" + mark(fix.wrote) + " as " + esc(fix.wrote) + "\u2002" + mark("") + ' as another year</p><div class="tries">' +
    fix.models.map(function (m) { return "<span>" + esc(m.name) + "</span><span>" + m.years.map(mark).join("") + "</span>"; }).join("") + '</div><span class="chip note">Dots: the original photo, a tilted copy, a dim and blurred copy.</span></div></div>' : "";

  /* without that, the marks that differed most */
  var slips = (D.slips || []).slice(0, 2);
  F.slips = ours || '<div class="two">' + [0, 1].map(function (k) {
    var s = slips[k];
    if (!s) return D.run && !slips.length ? (k ? "" : "<p style='margin:0'>In our run, no mark differed from mine on these pages.</p>") : D.run ? "" : '<div><p class="cap">Our run, example ' + (k + 1) + "</p>" + pending("result pending", "display:grid;height:204px") + "</div>";
    return '<div><p class="cap">' + esc(s.model) + ", " + NAME[s.quiz] + " Q" + s.q + '</p><img class="page" src="img/' + s.quiz + "_1_q" + s.q + '.jpg" alt="The student\'s answer" style="max-width:100%;max-height:112px;display:block;margin:6px 0">' +
      '<p style="margin:0;font-size:23px">Model read: ' + (s.read ? text(s.read) : "<i>nothing</i>") + "<br>It gave <b>" + (none(s.mark) ? "no mark" : num(s.mark)) + "</b>, I gave <b>" + num(s.human) + "</b>, out of " + num(s.max) + "</p></div>";
  }).join("") + "</div>";

  /* scale */
  var S = D.scale || {}, cell = function (label, v) { return "<div><span>" + label + "</span>" + (none(v) ? pending("pending") : "<b>" + esc(v) + "</b>") + "</div>"; };
  F.scale = '<div class="cells">' + cell("GPUs", S.gpus) + cell("Time", S.time) + cell("Cost", S.cost) + cell("Answers sent to a teacher", S.teacher) + "</div>";

  if (window.setUpBackdrop) window.setUpBackdrop(slides[0]);
  if (window.setUpCover) window.setUpCover(slides[0]);
  slides.forEach(function (s) {
    Array.prototype.forEach.call(s.querySelectorAll("[data-fill]"), function (e) { e.innerHTML = F[e.dataset.fill]; });
  });
};
