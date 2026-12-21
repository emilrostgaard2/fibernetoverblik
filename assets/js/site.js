/* fibernetoverblik.dk: filtre og "Vis alle".
   Alle tilbud står i HTML'en fra start. Her sættes og fjernes kun hidden. Intet hentes. */
(function () {
  var tilstand = { maks: 0, min: 0 };   // adressens fiberhastighed og behov, sat af adressetjek.js

  function saet(r, synlig) {
    r.hidden = !synlig;
    var k = r.nextElementSibling;
    if (k && k.classList.contains("r-kilde")) k.hidden = !synlig;
  }
  function passer(r, f) {
    var ned = +r.getAttribute("data-ned"), b = +r.getAttribute("data-binding");
    if (tilstand.maks && ned > tilstand.maks) return false;
    if (tilstand.min && ned < tilstand.min) return false;
    if (f === "ub") return b === 0;
    if (f && f.indexOf("ned:") === 0) return ned === +f.slice(4);
    return true;
  }
  function anvend(sek) {
    var on = sek.querySelector(".chips button.on");
    var f = on ? on.getAttribute("data-f") : "alle";
    var alle = sek.hasAttribute("data-alle") || f !== "alle" || tilstand.maks;
    var vis = sek.querySelector(".vis-alle");
    var rk = sek.querySelectorAll("tr[data-tilbud]"), n = 0, synlige = 0;
    rk.forEach(function (r, i) {
      var ok = passer(r, f);
      if (ok) n++;
      var s = ok && (alle || i < +(sek.getAttribute("data-start") || 1e9));
      saet(r, s);
      if (s) synlige++;
    });
    if (vis) vis.parentNode.hidden = !!alle || synlige >= n;
    var nr = 0;
    rk.forEach(function (r) { if (!r.hidden) { var c = r.querySelector(".r-n"); if (c) c.textContent = ++nr; } });
    return n;
  }
  document.querySelectorAll(".sammenligning").forEach(function (sek) {
    var rk = sek.querySelectorAll("tr[data-tilbud]");
    var start = 0;
    rk.forEach(function (r) { if (!r.hidden) start++; });
    sek.setAttribute("data-start", start);
    sek.querySelectorAll(".chips button").forEach(function (b) {
      b.addEventListener("click", function () {
        sek.querySelectorAll(".chips button").forEach(function (x) { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b); });
        anvend(sek);
      });
    });
    var vis = sek.querySelector(".vis-alle");
    if (vis) vis.addEventListener("click", function () { sek.setAttribute("data-alle", ""); anvend(sek); });
  });

  /* Pris over 6, 12 eller 24 måneder: intropris i kampagnemånederne, normalpris resten og oprettelse.
     Tallene ligger i rækkernes data-attributter; intet hentes. */
  function total(r, n) {
    var intro = +r.getAttribute("data-intro"), mdr = Math.min(+r.getAttribute("data-mdr"), n),
      pris = +r.getAttribute("data-pris"), opr = +r.getAttribute("data-opr");
    return (intro ? intro * mdr : 0) + pris * (n - (intro ? mdr : 0)) + opr;
  }
  function kr(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, "."); }
  function periode(sek, n) {
    var tb = sek.querySelector("tbody");
    var rk = Array.prototype.slice.call(sek.querySelectorAll("tr[data-tilbud]"));
    var maks = 0;
    rk.forEach(function (r) { r._t = total(r, n); if (r._t > maks) maks = r._t; });
    rk.sort(function (a, b) { return a._t - b._t || (+b.getAttribute("data-prov")) - (+a.getAttribute("data-prov")); });
    rk.forEach(function (r, i) {
      var k = r.nextElementSibling;
      var mb = r.querySelector(".mb i"), aar = r.querySelector(".aar");
      if (mb) mb.style.width = Math.max(8, Math.round(100 * r._t / maks)) + "%";
      if (aar) aar.textContent = kr(r._t) + " kr.";
      r.classList.toggle("foerst", i === 0);
      tb.appendChild(r); if (k && k.classList.contains("r-kilde")) tb.appendChild(k);
    });
    var h = sek.querySelector(".aar-h"); if (h) h.textContent = n === 12 ? "Første år" : "Første " + n + " mdr.";
    anvend(sek);
  }
  document.querySelectorAll(".periode button").forEach(function (b) {
    b.addEventListener("click", function () {
      var sek = b.closest(".sammenligning");
      sek.querySelectorAll(".periode button").forEach(function (x) { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b); });
      periode(sek, +b.getAttribute("data-p"));
    });
  });

  /* Kaldes af adressetjekket. Returnerer antal tilbud, der passer, og den billigste række. */
  window.fnoSaetMaks = function (maks, min) {
    tilstand.maks = maks || 0;
    tilstand.min = min || 0;
    var res = { n: 0, alle: 0, billigst: null, ub: 0, rader: [], alleRader: [] };
    document.querySelectorAll(".sammenligning").forEach(function (sek, i) {
      var n = anvend(sek);
      if (i === 0) {
        sek.querySelectorAll("tr[data-tilbud]").forEach(function (r) {
          res.alle++; res.alleRader.push(r);
          if (!passer(r, "alle")) return;
          res.n++; res.rader.push(r);
          if (+r.getAttribute("data-binding") === 0) res.ub++;
          if (!res.billigst || +r.getAttribute("data-aar") < +res.billigst.getAttribute("data-aar")) res.billigst = r;
        });
      }
      var bj = sek.querySelector(".adr-bjaelke");
      if (!bj) return;
      if (!maks) { bj.hidden = true; return; }
      var tot = sek.querySelectorAll("tr[data-tilbud]").length;
      if (n === tot) { bj.hidden = true; return; }
      bj.innerHTML = "<span><b>" + n + " af " + tot + "</b> tilbud har en hastighed, der udbydes på adressen</span>" +
        '<button type="button">Vis alle ' + tot + "</button>";
      bj.hidden = false;
      bj.querySelector("button").onclick = function () { tilstand.maks = 0; sek.setAttribute("data-alle", ""); anvend(sek); bj.hidden = true; };
    });
    return res;
  };
})();
