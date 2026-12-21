/* fibernetoverblik.dk: filtre og "Vis alle".
   Alle tilbud står i HTML'en fra start. Her sættes og fjernes kun hidden. Intet hentes. */
(function () {
  document.documentElement.classList.remove("ingen-js");
  var mk = document.querySelector(".menu-knap");
  if (mk) mk.addEventListener("click", function () {
    var top = mk.closest(".top"), aaben = top.classList.toggle("aaben");
    mk.setAttribute("aria-expanded", aaben);
  });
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
    rk.forEach(function (r) { if (!r.hidden) { var c = r.querySelector(".r-n .nr"); if (c) c.textContent = ++nr; } });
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

  /* Sammenlign op til tre tilbud side om side. Alle tal kommer fra rækkernes data-attributter. */
  var valgte = [], bar = null, skuffe = null;
  function attr(r, n) { return r.getAttribute(n); }
  function tegnBar() {
    if (!bar) {
      bar = document.createElement("div"); bar.className = "sml-bar"; bar.hidden = true;
      bar.innerHTML = '<span class="sml-t"></span><span class="sml-k"><button type="button" class="sml-ryd">Ryd</button><button type="button" class="knap sml-go">Sammenlign</button></span>';
      document.body.appendChild(bar);
      bar.querySelector(".sml-ryd").onclick = function () { valgte.slice().forEach(function (r) { slaa(r, false); }); };
      bar.querySelector(".sml-go").onclick = aabn;
    }
    bar.hidden = !valgte.length;
    document.body.classList.toggle("har-sml", valgte.length > 0);
    bar.querySelector(".sml-t").innerHTML = "<b>" + valgte.length + " valgt</b> · " + (valgte.length < 2 ? "vælg mindst 2" : "op til 3");
    bar.querySelector(".sml-go").disabled = valgte.length < 2;
    document.querySelectorAll(".sml-v input").forEach(function (i) {
      var r = i.closest("tr"); i.disabled = valgte.length >= 3 && valgte.indexOf(r) < 0;
    });
  }
  function slaa(r, til) {
    var i = valgte.indexOf(r);
    if (til && i < 0) valgte.push(r); if (!til && i >= 0) valgte.splice(i, 1);
    var cb = r.querySelector(".sml-v input"); if (cb) cb.checked = til;
    r.classList.toggle("sml-on", til);
    tegnBar();
  }
  document.querySelectorAll(".sml-v input").forEach(function (i) {
    i.addEventListener("change", function () { slaa(i.closest("tr"), i.checked); });
  });
  function aabn() {
    if (!skuffe) {
      skuffe = document.createElement("dialog"); skuffe.className = "sml-skuffe";
      document.body.appendChild(skuffe);
      skuffe.addEventListener("click", function (e) { if (e.target === skuffe || e.target.closest(".sml-luk")) skuffe.close(); });
    }
    var d = valgte.map(function (r) {
      var intro = +attr(r, "data-intro"), mdr = +attr(r, "data-mdr");
      return { r: r, ned: +attr(r, "data-ned"), op: +attr(r, "data-op"), intro: intro, mdr: mdr, pris: +attr(r, "data-pris"),
        opr: +attr(r, "data-opr"), bind: +attr(r, "data-binding"), a12: total(r, 12), a24: total(r, 24), slut: attr(r, "data-slut") };
    });
    function bedst(f, maks) {
      var v = d.map(f), m = maks ? Math.max.apply(null, v) : Math.min.apply(null, v);
      return function (i) { return v[i] === m && v.filter(function (x) { return x === m; }).length < d.length ? " class=\"bedst\"" : ""; };
    }
    var rk = [
      ["Hastighed", function (x) { return kr(x.ned) + "/" + kr(x.op) + " Mbit/s"; }, bedst(function (x) { return x.ned; }, true)],
      ["Pris i kampagnen", function (x) { return x.intro ? kr(x.intro) + " kr./md. i " + x.mdr + " mdr." : "Ingen kampagne"; }, bedst(function (x) { return x.intro || x.pris; })],
      ["Pris efter kampagnen", function (x) { return kr(x.pris) + " kr./md."; }, bedst(function (x) { return x.pris; })],
      ["Oprettelse", function (x) { return kr(x.opr) + " kr."; }, bedst(function (x) { return x.opr; })],
      ["Binding", function (x) { return x.bind ? x.bind + " mdr." : "Ingen"; }, bedst(function (x) { return x.bind; })],
      ["Første år i alt", function (x) { return "<b>" + kr(x.a12) + " kr.</b>"; }, bedst(function (x) { return x.a12; })],
      ["Over 24 mdr. i alt", function (x) { return kr(x.a24) + " kr."; }, bedst(function (x) { return x.a24; })],
      ["Kampagnen slutter", function (x) { return x.slut; }, function () { return ""; }]
    ];
    var hoved = d.map(function (x) {
      var lg = x.r.querySelector(".r-logo img");
      return "<th scope=\"col\">" + (lg ? '<img src="' + lg.getAttribute("src") + '" alt="' + attr(x.r, "data-udbyder") + '" style="height:' + Math.round((+lg.getAttribute("height") || 22) * 1.1) + 'px;width:auto">' : "<b>" + attr(x.r, "data-udbyder") + "</b>") +
        "<span>" + attr(x.r, "data-navn") + "</span></th>";
    }).join("");
    var krop = rk.map(function (l) {
      return "<tr><th scope=\"row\">" + l[0] + "</th>" + d.map(function (x, i) { return "<td" + l[2](i) + ">" + l[1](x) + "</td>"; }).join("") + "</tr>";
    }).join("");
    var knapper = "<tr><th></th>" + d.map(function (x) {
      var a = x.r.querySelector(".r-knap a"), s = x.r.querySelector(".r-knap small");
      return "<td>" + (a ? a.outerHTML : "") + (s ? "<small>" + s.textContent + "</small>" : "") + "</td>";
    }).join("") + "</tr>";
    skuffe.innerHTML = '<div class="sml-in"><div class="sml-h"><h2>Sammenligning</h2><button type="button" class="sml-luk" aria-label="Luk">Luk ✕</button></div>' +
      '<p class="sml-u">Grøn er bedst i rækken. Tallene er de samme som i tabellen, og rækkefølgen er din.</p>' +
      '<div class="sml-rul"><table class="sml-tab"><thead><tr><th></th>' + hoved + "</tr></thead><tbody>" + krop + knapper + "</tbody></table></div></div>";
    if (skuffe.showModal) skuffe.showModal(); else skuffe.setAttribute("open", "");
  }

  /* Fiberdækning pr. postnummer. Filen hentes først, når man skriver. */
  var dk = document.getElementById("dk-s");
  if (dk) {
    var dkData = null, dkRes = document.querySelector(".dk-res");
    function pct(a, b) { return b ? (Math.round(1000 * a / b) / 10).toFixed(1).replace(".", ",") : "0"; }
    function visDk() {
      var p = dk.value.replace(/\D/g, "");
      if (p.length < 4) return;
      (dkData ? Promise.resolve(dkData) : fetch("/assets/daekning.json").then(function (r) { return r.json(); })).then(function (d) {
        dkData = d; var x = d[p];
        if (!x) { dkRes.innerHTML = '<p class="dk-tom">Postnummer ' + p + " står ikke i kortlægningen.</p>"; return; }
        dkRes.innerHTML = "<h3>" + p + " " + x[0] + "</h3><div class=\"dk-r\"><div>Adresser<b>" + kr(x[1]) + "</b></div><div>Med fiber<b>" + pct(x[2], x[1]) +
          " %</b></div><div>1000 Mbit/s eller mere<b>" + pct(x[3], x[1]) + " %</b></div><div>Højeste fiberhastighed<b>" + (x[4] ? kr(x[4]) + " Mbit/s" : "Ingen") + "</b></div></div>";
      }).catch(function () { dkRes.innerHTML = '<p class="dk-tom">Tallene kunne ikke hentes lige nu.</p>'; });
    }
    dk.addEventListener("input", function () { if (dk.value.replace(/\D/g, "").length === 4) visDk(); });
    dk.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); visDk(); } });
    dk.parentNode.querySelector("button").addEventListener("click", visDk);
  }
})();
