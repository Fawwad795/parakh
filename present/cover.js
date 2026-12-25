/* The cover: a page slides in, a line of light reads down it, and a red pen marks it. Then the second page does the same,
   the first one comes back clean, and it all starts again.
   Every mark comes from deck-data.js and is the human's own. The whole film is one function of time, so seek(t) shows any moment. */
window.setUpCover = function (slide) {
  "use strict";
  var D = window.DECK, W = 1240, H = 1800, RED = "#b3382f";

  /* where each mark goes, in page units: a free spot beside the answer. [centre x, centre y, size], and when the light has passed it */
  var PAGES = {
    math: { alt: "The answered maths quiz, marked in red", total: [1060, 277, 38],
      spots: [[516, 540, 58, 580], [1060, 495, 84, 585], [512, 725, 72, 850], [1112, 742, 76, 855], [1000, 985, 78, 1075], [1050, 1490, 150, 1560]] },
    urdu: { alt: "The answered Urdu quiz, marked in red", total: [150, 271, 36],
      spots: [[655, 400, 74, 455], [690, 550, 72, 615], [700, 712, 74, 775], [872, 899, 54, 935], [860, 1054, 60, 1100], [350, 1672, 140, 1720]] }
  };
  /* hand-drawn shapes: strokes through points, one unit high and centred on 0,0 */
  var SHAPE = {
    tick: [[[-.52, .02], [-.36, .2], [-.2, .46], [-.02, .1], [.26, -.28], [.62, -.56]]],
    cross: [[[-.46, -.44], [-.1, -.1], [.2, .2], [.48, .47]], [[.45, -.48], [.13, -.1], [-.17, .18], [-.47, .44]]],
    0: [[[.1, -.48], [-.24, -.28], [-.28, .2], [0, .48], [.27, .2], [.24, -.3], [.02, -.48]]],
    1: [[[-.12, -.32], [.06, -.5], [.05, 0], [.03, .5]]],
    2: [[[-.26, -.3], [0, -.5], [.24, -.28], [.02, .1], [-.3, .47], [0, .43], [.32, .46]]],
    3: [[[-.24, -.42], [.04, -.5], [.24, -.3], [.12, -.08], [-.06, -.02], [.18, .04], [.29, .24], [.08, .48], [-.28, .4]]],
    4: [[[.06, -.5], [-.1, -.2], [-.32, .13], [0, .13], [.34, .1]], [[.15, -.18], [.13, .15], [.1, .52]]],
    5: [[[-.16, -.46], [-.2, -.08], [.08, -.12], [.27, .12], [.12, .42], [-.26, .42]], [[-.15, -.46], [.05, -.47], [.26, -.5]]],
    6: [[[.2, -.5], [-.1, -.28], [-.28, .12], [-.12, .46], [.17, .4], [.24, .14], [.02, .02], [-.24, .2]]],
    7: [[[-.27, -.44], [0, -.45], [.29, -.47], [.12, -.05], [-.06, .5]]],
    8: [[[.2, -.34], [-.05, -.5], [-.2, -.28], [.05, -.02], [.24, .26], [0, .5], [-.24, .26], [.02, -.02], [.21, -.32]]],
    9: [[[.24, -.3], [.02, -.5], [-.24, -.28], [-.05, -.04], [.22, -.26], [.2, .1], [.08, .5]]]
  };
  var clamp = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };
  var inOut = function (p) { p = clamp(p); return p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; };
  var out = function (p) { return 1 - Math.pow(1 - clamp(p), 4); };
  var random = function (seed) { return function () { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }; };

  /* a smooth line through the points, with a slightly unsteady hand and changing pressure */
  function stroke(points, x, y, size, rnd) {
    var p = points.map(function (q) { return [x + size * (q[0] + (rnd() - .5) * .05), y + size * (q[1] + (rnd() - .5) * .05)]; });
    var line = [], n = p.length, k, i, base = 5.5 + size * .055;
    for (i = 0; i < n - 1; i++) for (k = 0; k < 10; k++) {
      var a = p[Math.max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Math.min(n - 1, i + 2)], t = k / 10;
      line.push([0, 1].map(function (j) {
        return .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t);
      }));
    }
    line.push(p[n - 1]);
    var bump = rnd() * 6, len = 0;
    line.forEach(function (q, j) {
      var u = j / (line.length - 1);
      if (j) len += Math.hypot(q[0] - line[j - 1][0], q[1] - line[j - 1][1]);
      q[2] = base * (.62 + .5 * Math.sin(Math.PI * Math.min(1, u * 1.15 + .1)) + .09 * Math.sin(u * 9 + bump));
    });
    return { line: line, time: .14 + len / 760 };
  }
  /* the outline of the first part of a stroke, as one filled shape */
  function outline(line, part) {
    var m = part * (line.length - 1), last = Math.floor(m), pts = line.slice(0, last + 1);
    if (last < line.length - 1) { var a = line[last], b = line[last + 1], f = m - last; pts.push([0, 1, 2].map(function (j) { return a[j] + (b[j] - a[j]) * f; })); }
    if (pts.length < 2) return "";
    var left = [], right = [];
    pts.forEach(function (q, j) {
      var a = pts[Math.max(0, j - 1)], b = pts[Math.min(pts.length - 1, j + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, w = q[2] / 2;
      left.push((q[0] - dy / l * w).toFixed(1) + " " + (q[1] + dx / l * w).toFixed(1)); right.unshift((q[0] + dy / l * w).toFixed(1) + " " + (q[1] - dx / l * w).toFixed(1));
    });
    var r = pts[pts.length - 1][2] / 2, r0 = pts[0][2] / 2;
    return "M" + left.join("L") + "A" + r + " " + r + " 0 0 0 " + right[0] + "L" + right.slice(1).join("L") + "A" + r0 + " " + r0 + " 0 0 0 " + left[0] + "Z";
  }

  var NS = "http://www.w3.org/2000/svg", stage = document.createElement("div"), film = [], END = 0;
  stage.className = "film";
  function build(name, begin, reading, seed) {
    var P = PAGES[name], marks = D.human[name].marks, rnd = random(seed), el = document.createElement("div"), svg = document.createElementNS(NS, "svg");
    el.className = "sheet";
    el.innerHTML = '<img src="img/' + name + '_1.jpg" alt="' + P.alt + '"><i class="light"></i>';
    svg.setAttribute("viewBox", "0 0 " + W + " " + H); svg.setAttribute("fill", RED); svg.setAttribute("aria-hidden", "true");
    el.appendChild(svg); stage.appendChild(el);
    var strokes = [], pen = begin;
    function draw(shape, x, y, size, notBefore) {
      pen = Math.max(pen + .12, notBefore);
      SHAPE[shape].forEach(function (pts) {
        var s = stroke(pts, x, y, size, rnd), path = document.createElementNS(NS, "path");
        svg.appendChild(path); strokes.push({ line: s.line, from: pen, time: s.time, path: path, at: -1 }); pen += s.time + .07;
      });
    }
    function digits(value, x, y, size, notBefore) {
      String(value).split("").forEach(function (c, j, all) { draw(c, x + (j - (all.length - 1) / 2) * size * .7, y, size, notBefore); });
    }
    marks.forEach(function (m, q) {
      var s = P.spots[q], when = begin + reading * s[3] / H;
      if (m === 0) draw("cross", s[0], s[1], s[2], when); else if (m === D.max[q] && m === 1) draw("tick", s[0], s[1], s[2], when); else digits(m, s[0], s[1], s[2], when);
    });
    digits(marks.reduce(function (a, b) { return a + b; }, 0), P.total[0], P.total[1], P.total[2], begin + reading + .45);
    return { el: el, svg: svg, light: el.querySelector(".light"), strokes: strokes, begin: begin, reading: reading, done: pen };
  }
  var READ = 2.2;   /* seconds the light takes to read one page */
  var one = build("math", 1.4, READ, 41), swap = one.done + .6, two = build("urdu", swap + 1.3, READ, 97);
  END = two.done + .3;
  var AGAIN = 1.3, HOLD = 1.6, BACK = 1.2, LOOP = END + HOLD + BACK;   /* both pages marked, a pause, then back to a clean first page */

  function seek(t) {
    var a = out(t / 1.3), c = inOut((t - END - HOLD) / BACK), b = inOut((t - swap) / 1.35) * (1 - c);
    one.el.style.opacity = clamp(t / .5);
    one.el.style.transform = "translate3d(" + (70 * (1 - a) - 48 * b).toFixed(2) + "px," + (8 * b).toFixed(2) + "px,0) rotate(" + (1.2 * (1 - a) - 1.6 * b).toFixed(3) + "deg)";
    two.el.style.opacity = clamp((t - swap) / .35) * clamp((1 - c) * 5);
    one.svg.style.opacity = 1 - c;   /* the red marks fade while the page comes back */
    two.el.style.transform = "translate3d(" + (560 * (1 - b)).toFixed(2) + "px,0,0) rotate(" + (2.4 * (1 - b)).toFixed(3) + "deg)";
    [one, two].forEach(function (s) {
      var p = (t - s.begin) / s.reading;
      s.light.style.opacity = p <= 0 || p >= 1 ? 0 : Math.min(1, p * 12, (1 - p) * 12);
      s.light.style.transform = "translate3d(0," + (clamp(p) * 100).toFixed(3) + "%,0)";
      s.strokes.forEach(function (k) {
        var u = clamp((t - k.from) / k.time); u = u * u * (3 - 2 * u);
        if (u !== k.at) { k.at = u; k.path.setAttribute("d", u ? outline(k.line, u) : ""); }
      });
    });
  }
  slide.querySelector(".body").appendChild(stage);
  seek(END);   /* the pane picture and the PDF show the finished pages */

  var t = 0, before = 0, frame = 0, still = window.matchMedia("(prefers-reduced-motion:reduce)");
  function tick(now) { t += Math.min(50, now - before) / 1000; before = now; if (t >= LOOP) t = AGAIN + t - LOOP; seek(t); frame = requestAnimationFrame(tick); }
  function stop() { cancelAnimationFrame(frame); frame = 0; }
  slide.addEventListener("enter", function () {
    stop(); if (still.matches) return seek(END);
    t = 0; seek(0);
    var pics = Array.prototype.map.call(stage.querySelectorAll("img"), function (i) { return i.decode ? i.decode().catch(function () {}) : 0; });
    Promise.all(pics).then(function () { if (slide.classList.contains("on") && !frame) { before = performance.now(); frame = requestAnimationFrame(tick); } });
  });
  slide.addEventListener("leave", function () { stop(); seek(END); });
  slide.film = { seek: function (s) { stop(); seek(s); }, end: END, loop: LOOP };
};
