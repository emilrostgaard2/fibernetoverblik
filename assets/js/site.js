/* fibernetoverblik.dk: filtre og "Vis alle".
   Alle tilbud står i HTML'en fra start. Her sættes og fjernes kun hidden. Intet hentes. */
(function () {
  var tilstand = { maks: 0 };   // adressens fiberhastighed, sat af adressetjek.js

  function saet(r, synlig) {
    r.hidden = !synlig;
    var k = r.nextElementSibling;
    if (k && k.classList.contains("r-kilde")) k.hidden = !synlig;
  }
  function passer(r, f) {
    var ned = +r.getAttribute("data-ned"), b = +r.getAttribute("data-binding");
    if (tilstand.maks && ned > tilstand.maks) return false;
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

  /* Kaldes af adressetjekket. Returnerer antal tilbud, der passer, og den billigste række. */
  window.fnoSaetMaks = function (maks) {
    tilstand.maks = maks || 0;
    var res = { n: 0, alle: 0, billigst: null, ub: 0 };
    document.querySelectorAll(".sammenligning").forEach(function (sek, i) {
      var n = anvend(sek);
      if (i === 0) {
        sek.querySelectorAll("tr[data-tilbud]").forEach(function (r) {
          res.alle++;
          if (!passer(r, "alle")) return;
          res.n++;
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
