/* The cover's background: a dim dot grid whose dots ease away from the cursor and settle back, over a soft glow.
   At rest the dots are a plain drawing. The canvas takes over only while something moves, then stops drawing. */
window.setUpBackdrop = function (slide) {
  "use strict";
  var GAP = 24, R = 1.25, REACH = 150, PUSH = 15, INK = [23, 24, 28, .2], TINT = [45, 115, 86, .75];
  var back = document.createElement("div");
  back.className = "backdrop"; back.setAttribute("aria-hidden", "true");
  back.innerHTML = '<div class="glow"><i></i></div><svg class="dots" viewBox="0 0 1280 720"><path/></svg><canvas></canvas>';
  slide.insertBefore(back, slide.firstChild);
  var canvas = back.querySelector("canvas"), pen = canvas.getContext("2d"), dots = [];
  /* no dots behind the words: [left, top, right, bottom] of each line */
  var WORDS = [[90, 156, 636, 216], [90, 224, 722, 284], [90, 292, 400, 356], [90, 386, 334, 418], [90, 420, 460, 454], [90, 456, 368, 490], [850, 590, 1160, 616], [90, 662, 642, 700], [1130, 662, 1190, 700]];
  for (var y = GAP / 2; y < 720; y += GAP) for (var x = GAP / 2; x < 1280; x += GAP) {
    if (!WORDS.some(function (w) { return x > w[0] && x < w[2] && y > w[1] && y < w[3]; })) dots.push({ x: x, y: y, dx: 0, dy: 0, vx: 0, vy: 0, heat: 0 });
  }
  back.querySelector("path").setAttribute("d", dots.map(function (d) { return "M" + d.x + " " + d.y + "h0"; }).join(""));

  var at = null, frame = 0, before = 0, still = window.matchMedia("(prefers-reduced-motion:reduce)");
  var rest0 = document.createElement("canvas"), scale = 1, was = null;   /* the grid at rest, drawn once per size */
  function dot(p, x, y, r) { p.beginPath(); p.arc(x, y, r, 0, 7); p.fill(); }
  function size() {
    var w = Math.min(2560, Math.round(slide.getBoundingClientRect().width * (window.devicePixelRatio || 1)));
    if (canvas.width === w) return;
    canvas.width = rest0.width = w; canvas.height = rest0.height = Math.round(w * 9 / 16); scale = w / 1280;
    var p = rest0.getContext("2d"); p.scale(scale, scale); p.fillStyle = "rgba(" + INK.join() + ")";
    dots.forEach(function (d) { dot(p, d.x, d.y, R); });
    pen.drawImage(rest0, 0, 0); was = null;
  }
  /* moves every dot by one time step; true while anything is still moving */
  function move(dt) {
    var busy = false;
    dots.forEach(function (d) {
      var tx = 0, ty = 0, near = 0;
      if (at) {
        var ex = d.x - at.x, ey = d.y - at.y, l = Math.hypot(ex, ey);
        if (l < REACH) { near = 1 - l / REACH; near = near * near * (3 - 2 * near); if (l > .01) { var p = PUSH * near * Math.min(1, l / 12) / l; tx = ex * p; ty = ey * p; } }
      }
      if (!near && !d.dx && !d.dy && !d.heat) return;
      d.vx += ((tx - d.dx) * 70 - d.vx * 15) * dt; d.vy += ((ty - d.dy) * 70 - d.vy * 15) * dt;
      d.dx += d.vx * dt; d.dy += d.vy * dt; d.heat += (near - d.heat) * Math.min(1, 7 * dt);
      if (Math.abs(tx - d.dx) + Math.abs(ty - d.dy) + Math.abs(near - d.heat) * 4 + (Math.abs(d.vx) + Math.abs(d.vy)) * .1 < .06) { d.dx = tx; d.dy = ty; d.vx = d.vy = 0; d.heat = near; }
      else busy = true;
    });
    return busy;
  }
  /* only the patch around the cursor is redrawn: the grid at rest, minus the dots that moved, plus those dots where they are now */
  function draw() {
    size();
    var moved = dots.filter(function (d) { return d.heat || d.dx || d.dy; }), box = null;
    moved.forEach(function (d) {
      box = box ? [Math.min(box[0], d.x), Math.min(box[1], d.y), Math.max(box[2], d.x), Math.max(box[3], d.y)] : [d.x, d.y, d.x, d.y];
    });
    [was, box].forEach(function (b) {
      if (!b) return;
      var x = Math.max(0, Math.floor((b[0] - GAP) * scale)), y = Math.max(0, Math.floor((b[1] - GAP) * scale));
      var w = Math.min(canvas.width, Math.ceil((b[2] + GAP) * scale)) - x, h = Math.min(canvas.height, Math.ceil((b[3] + GAP) * scale)) - y;
      pen.clearRect(x, y, w, h); pen.drawImage(rest0, x, y, w, h, x, y, w, h);
    });
    was = box;
    pen.save(); pen.scale(scale, scale);
    moved.forEach(function (d) { pen.clearRect(d.x - 3, d.y - 3, 6, 6); });
    moved.forEach(function (d) {
      var c = INK.map(function (v, j) { return v + (TINT[j] - v) * d.heat; });
      pen.fillStyle = "rgba(" + c.map(function (v, j) { return j < 3 ? Math.round(v) : v.toFixed(3); }) + ")";
      dot(pen, d.x + d.dx, d.y + d.dy, R * (1 + .75 * d.heat));
    });
    pen.restore();
  }
  function tick(now) {
    var left = Math.min(.05, (now - before) / 1000), busy = true; before = now;
    while (left > 0) { busy = move(Math.min(left, .0167)); left -= .0167; }
    draw();
    if (busy) { frame = requestAnimationFrame(tick); return; }
    frame = 0; if (!at) back.classList.remove("live");
  }
  function wake() {
    if (frame || still.matches || !slide.classList.contains("on")) return;
    before = performance.now() - 16; draw(); back.classList.add("live"); frame = requestAnimationFrame(tick);
  }
  function rest() {
    cancelAnimationFrame(frame); frame = 0; at = null; back.classList.remove("live");
    dots.forEach(function (d) { d.dx = d.dy = d.vx = d.vy = d.heat = 0; }); canvas.width = 0;
  }
  slide.addEventListener("pointermove", function (e) {
    var b = slide.getBoundingClientRect(); at = { x: (e.clientX - b.left) * 1280 / b.width, y: (e.clientY - b.top) * 1280 / b.width }; wake();
  });
  slide.addEventListener("pointerleave", function () { at = null; wake(); });
  addEventListener("resize", function () { if (back.classList.contains("live")) wake(); });
  slide.addEventListener("enter", rest); slide.addEventListener("leave", rest);
};
