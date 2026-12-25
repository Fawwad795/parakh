/* The frame: slide pane, bottom bar, present view, steps. The slides themselves are the <section>s in index.html. */
(function () {
  "use strict";
  var $ = function (s, e) { return (e || document).querySelector(s); };
  var all = function (s, e) { return Array.prototype.slice.call((e || document).querySelectorAll(s)); };
  var body = document.body, stage = $("#stage"), holder = $("#holder"), desk = $("#desk"), pane = $("#pane");
  var slides = all("#stage > .slide"), N = slides.length;
  var shown = null;   /* which slide is on screen, and in which view */
  var i = 0, step = 1, zoom = 1, present = false, over = false, typed = "";

  /* bookmarks, bottom rule and numbers are drawn for every slide from data-section and data-foot */
  var sections = [];
  slides.forEach(function (s) { if (sections.indexOf(s.dataset.section) < 0) sections.push(s.dataset.section); });
  slides.forEach(function (s, k) {
    var here = sections.indexOf(s.dataset.section), m = document.createElement("div"), f = document.createElement("div");
    m.className = "marks"; m.setAttribute("aria-hidden", "true");
    sections.forEach(function (name, j) {
      var t = document.createElement("span"), n = ("0" + (j + 1)).slice(-2);
      t.className = j < here ? "done" : j === here ? "now" : "";
      t.textContent = j === here ? n + "\u2002" + name : n;
      m.appendChild(t);
    });
    f.className = "foot";
    [s.dataset.foot !== undefined ? s.dataset.foot : body.dataset.foot || "", (k + 1) + " / " + N].forEach(function (x) {
      var p = document.createElement("span"); f.appendChild(p);
      String(x).split(/\{([\w-]+)\}/).forEach(function (part, j) {   /* {name} in the footer words shows img/logo-name.svg */
        if (j % 2 === 0) { p.appendChild(document.createTextNode(part)); return; }
        var pic = document.createElement("img"); pic.src = "img/logo-" + part + ".svg"; pic.alt = ""; p.appendChild(pic);
      });
    });
    if (s.dataset.link) {   /* a link after the footer words, opened in a new tab */
      var a = document.createElement("a"); a.href = s.dataset.link; a.target = "_blank"; a.rel = "noopener";
      a.textContent = s.dataset.link.replace(/^https?:\/\//, "");
      f.firstChild.appendChild(document.createTextNode("\u2002\u00b7\u2002")); f.firstChild.appendChild(a);
    }
    s.appendChild(m); s.appendChild(f);
  });
  if (window.fillDeck) window.fillDeck(slides);   /* the real deck puts its numbers in here */

  function steps(s) {
    return all("[data-step]", s).reduce(function (a, e) { return Math.max(a, +e.dataset.step); }, 1);
  }
  function reveal(s, at) {
    all("[data-step]", s).forEach(function (e) {
      var until = +e.dataset.until || Infinity;
      e.classList.toggle("hid", present ? (+e.dataset.step > at || at >= until) : until < Infinity);
    });
    s.dataset.at = present ? at : "all";
  }
  if (/[?&]print/.test(location.search)) { body.classList.add("print"); window.deckReady = true; return; }

  /* pane */
  slides.forEach(function (s, k) {
    var b = document.createElement("button"), n = document.createElement("i"), box = document.createElement("b"), c = s.cloneNode(true);
    b.className = "thumb"; b.type = "button"; b.setAttribute("aria-label", "Slide " + (k + 1) + ": " + $("h1", s).textContent);
    c.classList.remove("on"); c.setAttribute("aria-hidden", "true"); c.inert = true;
    n.textContent = k + 1; box.appendChild(c); b.appendChild(n); b.appendChild(box);
    b.addEventListener("click", function () { go(k, 1); });
    pane.appendChild(b);
  });
  var thumbs = all(".thumb", pane);

  function fit() {
    var w = present ? innerWidth : desk.clientWidth - 48, h = present ? innerHeight : desk.clientHeight - 48;
    var f = Math.max(.1, Math.min(w / 1280, h / 720)), k = present ? f : f * zoom;
    holder.style.width = 1280 * k + "px"; holder.style.height = 720 * k + "px";
    stage.style.transform = "scale(" + k + ")";
    $("#pct").textContent = Math.round(k * 100) + "%";
    $("#zoom").value = zoom * 100;
    thumbs.forEach(function (t) { var b = $("b", t); if (b.clientWidth) $(".slide", b).style.transform = "scale(" + b.clientWidth / 1280 + ")"; });
  }
  function setZoom(z) { zoom = Math.max(.5, Math.min(3, z)); fit(); }

  function show() {
    slides.forEach(function (s, k) { s.classList.toggle("on", k === i); });
    reveal(slides[i], step);
    body.classList.toggle("over", over);
    thumbs.forEach(function (t, k) { t.setAttribute("aria-current", k === i); });
    if (!present) thumbs[i].scrollIntoView({ block: "nearest" });
    $("#count").textContent = "Slide " + (i + 1) + " of " + N;
    $("#prev").disabled = i === 0; $("#next").disabled = i === N - 1;
    var now = i + (present ? "p" : "e");
    if (now !== shown) {   /* a slide with a film of its own listens for these */
      if (shown !== null) slides[parseInt(shown, 10)].dispatchEvent(new Event("leave"));
      shown = now; slides[i].dispatchEvent(new Event("enter"));
    }
    try { history.replaceState(null, "", "#" + (i + 1)); } catch (e) { /* some viewers forbid it */ }
  }
  function go(k, st) { i = Math.max(0, Math.min(N - 1, k)); step = st || 1; over = false; show(); }
  function next() {
    if (over) return stop();
    if (step < steps(slides[i])) { step++; show(); }
    else if (i < N - 1) go(i + 1, 1);
    else { over = true; show(); }
  }
  function back() {
    if (over) { over = false; show(); }
    else if (step > 1) { step--; show(); }
    else if (i > 0) go(i - 1, steps(slides[i - 1]));
  }
  function start() {
    present = true; over = false; step = 1; body.classList.add("present"); document.activeElement.blur(); show(); fit();
    var r = document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen;   /* the second is for older Safari */
    if (r) { var p = r.call(document.documentElement); if (p && p.catch) p.catch(function () { /* still fills the window */ }); }
  }
  function stop() {
    if (!present) return;
    present = false; over = false; body.classList.remove("present", "over", "mouse");
    if (document.fullscreenElement) document.exitFullscreen();
    else if (document.webkitFullscreenElement) document.webkitExitFullscreen();
    show(); fit();
  }

  var FORWARD = [" ", "ArrowRight", "ArrowDown", "PageDown", "Enter", "n"], BACK = ["ArrowLeft", "ArrowUp", "PageUp", "Backspace", "p"];
  addEventListener("keydown", function (e) {
    var k = e.key;
    if (k === "F5" && !e.ctrlKey) { e.preventDefault(); if (!present) start(); return; }
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (present && k === "Escape") { e.preventDefault(); return stop(); }
    if (/^\d$/.test(k)) { typed += k; return; }
    if (k === "Enter" && typed) { e.preventDefault(); go(+typed - 1, 1); typed = ""; return; }
    typed = "";
    if (e.target.id === "zoom" || (k === "Enter" && e.target.tagName === "A")) return;
    if (!present && (k === " " || k === "Enter") && e.target.tagName === "BUTTON") return;
    var f = FORWARD.indexOf(k) >= 0, b = BACK.indexOf(k) >= 0;
    if (f || b) { e.preventDefault(); if (present) (f ? next : back)(); else go(i + (f ? 1 : -1), 1); }
    else if (k === "Home") { e.preventDefault(); go(0, 1); }
    else if (k === "End") { e.preventDefault(); go(N - 1, 1); }
  });
  var left = 0;   /* when a link was last followed: a new tab ends full screen, but the show should wait here */
  $("#desk").addEventListener("click", function (e) {
    var a = e.target.closest("a");
    if (a) { left = Date.now(); a.blur(); } else if (present) next();
  });
  $("#end").addEventListener("click", stop);
  ["fullscreenchange", "webkitfullscreenchange"].forEach(function (n) {
    document.addEventListener(n, function () { if (!document.fullscreenElement && !document.webkitFullscreenElement && Date.now() - left > 2000) stop(); fit(); });
  });
  var idle; addEventListener("mousemove", function () {
    if (!present) return; body.classList.add("mouse"); clearTimeout(idle); idle = setTimeout(function () { body.classList.remove("mouse"); }, 1500);
  });
  desk.addEventListener("wheel", function (e) { if (!present && e.ctrlKey) { e.preventDefault(); setZoom(zoom * (e.deltaY < 0 ? 1.1 : 1 / 1.1)); } }, { passive: false });
  $("#prev").onclick = function () { go(i - 1, 1); }; $("#next").onclick = function () { go(i + 1, 1); };
  $("#play").onclick = start;
  $("#out").onclick = function () { setZoom(zoom - .1); }; $("#in").onclick = function () { setZoom(zoom + .1); };
  $("#fit").onclick = function () { setZoom(1); }; $("#zoom").oninput = function () { setZoom(this.value / 100); };
  addEventListener("hashchange", function () { var h = +location.hash.slice(1); if (h && h !== i + 1) go(h - 1, 1); });
  addEventListener("resize", fit);
  var h = +location.hash.slice(1); go(h ? h - 1 : 0, 1); fit();
  document.fonts.ready.then(function () { fit(); window.deckReady = true; });
})();
