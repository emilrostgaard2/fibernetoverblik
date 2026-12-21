/* fibernetoverblik.dk, adressetjek. Bygget på adressetjekket fra telemobil.dk.
   1) Fiberhastigheden pr. adresse: Bredbåndskortlægningen, delt op pr. postnummer
      (/assets/adr/p/) med et vejindeks pr. to bogstaver (/assets/adr/v/).
   2) Selskaber på adressen (når data-api="1"): adressens id fra /assets/adr/i/
      sendes til /api/udbydere.php, som spørger Digitaliseringsstyrelsens
      officielle API ét opslag ad gangen. Ingen scraping.
   Alt hentes først, når brugeren skriver. */
(function () {
  var rod = document.querySelector(".adr");
  var felt = document.getElementById("adr-felt");
  if (!rod || !felt) return;
  var liste = document.getElementById("adr-forslag");
  var res = rod.querySelector(".adr-resultat");
  var knap = rod.querySelector(".adr-knap");
  var api = rod.getAttribute("data-api") === "1";
  var cache = {}, valgt = null, aktiv = -1, forslag = [], forslagId = 0, opslagId = 0;

  function hent(url) {
    if (!cache[url]) {
      cache[url] = fetch(url).then(function (r) {
        if (r.status === 404) return null;
        if (!r.ok) { delete cache[url]; throw new Error(r.status); }
        return r.json();
      });
    }
    return cache[url];
  }
  function noegle(s) {
    s = s.toLowerCase().replace(/æ/g, "ae").replace(/ø/g, "oe").replace(/å/g, "aa")
      .replace(/é/g, "e").replace(/ü/g, "u").replace(/ö/g, "oe").replace(/ä/g, "ae").replace(/[^a-z0-9]/g, "");
    return (s.slice(0, 2) + "__").slice(0, 2);
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function kr(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, "."); }
  function naturlig(a, b) { return a.localeCompare(b, "da", { numeric: true }); }
  function navnNoegle(s) { return String(s).toLowerCase().replace(/[^a-z0-9æøå]/g, ""); }

  function vis(items) {
    forslag = items; aktiv = -1;
    if (!items.length) { liste.hidden = true; felt.setAttribute("aria-expanded", "false"); return; }
    liste.innerHTML = items.map(function (x, i) { return '<li role="option" id="adr-o' + i + '" data-i="' + i + '">' + x.html + "</li>"; }).join("");
    liste.hidden = false; felt.setAttribute("aria-expanded", "true");
  }
  function marker(i) {
    aktiv = i;
    liste.querySelectorAll("li").forEach(function (li, j) { li.classList.toggle("on", j === i); });
    if (i >= 0) felt.setAttribute("aria-activedescendant", "adr-o" + i); else felt.removeAttribute("aria-activedescendant");
  }
  function besked(html) { res.innerHTML = '<p class="svar-k" style="font-size:15px">' + html + "</p>"; res.hidden = false; }
  function fejl() {
    vis([]);
    besked('Adressedata kunne ikke hentes lige nu. Prøv igen om lidt, eller slå adressen op på ' +
      '<a href="https://tjekditnet.dk/" target="_blank" rel="noopener">tjekditnet.dk</a>.');
  }

  function vejForslag(tekst) {
    var del = tekst.replace(/\s+\d.*$/, "").trim();
    if (del.length < 2) return vis([]);
    var pnr = (tekst.match(/\b(\d{4})\b/) || [])[1];
    var mit = ++forslagId;
    hent("/assets/adr/v/" + noegle(del) + ".json").then(function (veje) {
      if (mit !== forslagId) return;
      var l = del.toLowerCase(), ud = [];
      (veje || []).forEach(function (v) {
        if (v[0].toLowerCase().indexOf(l) !== 0) return;
        v[1].forEach(function (pk) {
          if (pnr && pk[0] !== pnr) return;
          ud.push({ type: "vej", vej: v[0], p: pk[0], k: pk[1], html: "<b>" + esc(v[0]) + "</b><span>" + pk[0] + " " + esc(pk[1]) + "</span>" });
        });
      });
      ud.sort(function (a, b) { return a.vej.length - b.vej.length || naturlig(a.vej, b.vej); });
      if (!ud.length) { vis([]); return besked("Jeg fandt ingen vej, der starter med »" + esc(del) + "«. Tjek stavningen, eller skriv vejnavnet uden husnummer."); }
      vis(ud.slice(0, 8));
    }).catch(fejl);
  }
  function husListe(d) {
    var v = d.v.filter(function (x) { return x[0] === valgt.vej; })[0];
    if (!v) return [];
    return v[1].split(" ").map(function (h, i) { var j = h.lastIndexOf(":"); return { hus: h.slice(0, j), prof: +h.slice(j + 1), i: i }; });
  }
  function husForslag(tekst) {
    var rest = tekst.slice(valgt.vej.length).replace(/,.*$/, "").trim().toLowerCase();
    hent("/assets/adr/p/" + valgt.p + ".json").then(function (d) {
      var hus = husListe(d).sort(function (a, b) { return naturlig(a.hus, b.hus); });
      var ud = hus.filter(function (h) { return !rest || h.hus.toLowerCase().indexOf(rest) === 0; }).slice(0, 8).map(function (h) {
        return { type: "hus", h: h, html: "<b>" + esc(valgt.vej) + " " + esc(h.hus) + "</b><span>" + valgt.p + " " + esc(valgt.k) + "</span>" };
      });
      vis(ud);
      if (!ud.length && rest) {
        besked("<b>" + esc(valgt.vej) + " " + esc(rest.toUpperCase()) + ", " + valgt.p + "</b> står ikke i Bredbåndskortlægningen. " +
          "Det betyder ikke, at der ingen fiber er. Slå adressen op på " +
          '<a href="https://tjekditnet.dk/" target="_blank" rel="noopener">tjekditnet.dk</a>, eller spørg selskabet.');
      }
    }).catch(fejl);
  }
  function opdater() {
    var t = felt.value;
    if (valgt && t.indexOf(valgt.vej) === 0) return husForslag(t);
    valgt = null; vejForslag(t);
  }
  function vaelg(x) {
    if (!x) return;
    if (x.type === "vej") {
      var skrevet = felt.value.replace(/,.*$/, "").replace(/\b\d{4}\b.*$/, "");
      var hm = skrevet.match(/\s(\d+\s?[A-Za-zÆØÅæøå]?)\s*$/);
      var husnr = hm ? hm[1].replace(/\s+/g, "") : "";
      valgt = { vej: x.vej, p: x.p, k: x.k };
      felt.value = x.vej + " " + husnr; felt.focus();
      if (!husnr) return husForslag(felt.value);
      hent("/assets/adr/p/" + valgt.p + ".json").then(function (d) {
        var h = husListe(d).filter(function (y) { return y.hus.toLowerCase() === husnr.toLowerCase(); })[0];
        if (h) { felt.value = valgt.vej + " " + h.hus + ", " + valgt.p + " " + valgt.k; vis([]); resultat(d.f[h.prof], h); }
        else husForslag(felt.value);
      }).catch(fejl);
    } else {
      felt.value = valgt.vej + " " + x.h.hus + ", " + valgt.p + " " + valgt.k;
      vis([]);
      hent("/assets/adr/p/" + valgt.p + ".json").then(function (d) { resultat(d.f[x.h.prof], x.h); }).catch(fejl);
    }
  }

  function kortAdr(tekst) { return '<p class="svar-a">' + esc(felt.value) + "<i>" + tekst + "</i></p>"; }

  function resultat(f, h) {
    var id = ++opslagId;
    var ned = f[0], op = f[1];
    var r = window.fnoSaetMaks ? window.fnoSaetMaks(ned > 0 ? ned : 0) : null;
    var html;
    if (ned > 0) {
      var b = r && r.billigst;
      html = kortAdr("Fiber udbydes") +
        '<p class="svar-t serif">Op til ' + kr(ned) + "/" + kr(op) + " Mbit/s</p>" +
        '<p class="svar-k">Kilde: Digitaliseringsstyrelsen, Bredbåndskortlægningen. Bekræft altid adressen hos selskabet.</p>' +
        (r ? '<div class="kpi"><div>Tilbud der passer<b>' + r.n + "</b></div><div>Billigst første år<b>" +
          (b ? kr(+b.getAttribute("data-aar")) + " kr." : "–") + "</b></div><div>Uden binding<b>" + r.ub + "</b></div></div>" : "") +
        '<a class="knap" href="#t1">Se ' + (r ? r.n : "") + " tilbud på adressen</a>" +
        '<div class="adr-selsk"></div>';
      visStik(r ? r.n : 0, ned);
    } else {
      html = kortAdr("Ingen fiber registreret") +
        '<p class="svar-t serif nej">Ingen fiber på adressen</p>' +
        '<p class="svar-k">Bredbåndskortlægningen viser ingen fiber udbudt til private her. Se <a href="/kan-ikke-faa-fiber/">hvad du kan gøre</a>.</p>';
    }
    res.innerHTML = html; res.hidden = false;
    if (api && ned > 0) selskaber(id, h);
  }

  var stik = null;
  function visStik(n, ned) {
    if (!stik) {
      stik = document.createElement("div"); stik.className = "stik";
      document.body.appendChild(stik); document.body.classList.add("har-stik");
      // Bjælken vises kun, når resultatkortet og tabellen er ude af syne
      if ("IntersectionObserver" in window) {
        var synlige = new Set();
        var io = new IntersectionObserver(function (es) {
          es.forEach(function (x) { if (x.isIntersecting) synlige.add(x.target); else synlige.delete(x.target); });
          stik.classList.toggle("skjul", synlige.size > 0);
        });
        io.observe(res);
        var t = document.getElementById("t1"); if (t) io.observe(t);
      }
    }
    stik.innerHTML = "<span>Fiber op til " + kr(ned) + " Mbit/s</span><a href=\"#t1\">Se " + n + " tilbud</a>";
    stik.classList.add("on");
  }

  function selskaber(id, h) {
    var boks = res.querySelector(".adr-selsk");
    boks.innerHTML = "<p>Henter selskaber på adressen fra Digitaliseringsstyrelsen …</p>";
    hent("/assets/adr/i/" + valgt.p + ".json").then(function (ids) {
      var linje = ids && ids[valgt.vej];
      var aid = linje ? linje.split(" ")[h.i] : null;
      if (!aid) throw new Error("id");
      if (aid.length === 32) aid = aid.slice(0, 8) + "-" + aid.slice(8, 12) + "-" + aid.slice(12, 16) + "-" + aid.slice(16, 20) + "-" + aid.slice(20);
      return fetch("/api/udbydere.php?id=" + encodeURIComponent(aid)).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); });
    }).then(function (d) {
      if (id !== opslagId) return;
      var navne = (d && d.fiber) || [];
      if (!navne.length) { boks.innerHTML = "<p>Digitaliseringsstyrelsen viser ingen fiberselskaber for private på adressen.</p>"; return; }
      var noegler = navne.map(navnNoegle);
      document.querySelectorAll("tr[data-tilbud]").forEach(function (r) {
        var u = navnNoegle(r.getAttribute("data-udbyder"));
        var ja = noegler.some(function (n) { return n.indexOf(u) === 0 || u.indexOf(n) === 0; });
        r.classList.toggle("leverer", ja);
        var m = r.querySelector(".lev-maerke");
        if (ja && !m) { r.querySelector(".r-navn").insertAdjacentHTML("beforeend", '<span class="lev-maerke">Udbyder fiber på adressen</span>'); }
        if (!ja && m) m.remove();
      });
      boks.innerHTML = "<p><b>" + navne.length + " selskaber udbyder fiber til private på adressen:</b></p><ul class=\"adr-sel\">" +
        navne.map(function (n) { return "<li>" + esc(n) + "</li>"; }).join("") + "</ul><p>Kilde: Digitaliseringsstyrelsen, tjekditnet.dk, opslag " + esc(d.dato || "") + ". Grønne rækker i tabellen er selskaber på listen.</p>";
      boks.querySelectorAll(".adr-sel li").forEach(function (li) {
        var n = navnNoegle(li.textContent);
        var fundet = Array.prototype.some.call(document.querySelectorAll("tr[data-tilbud]"), function (r) {
          var u = navnNoegle(r.getAttribute("data-udbyder")); return n.indexOf(u) === 0 || u.indexOf(n) === 0;
        });
        if (fundet) li.className = "med";
      });
    }).catch(function () {
      if (id === opslagId) boks.innerHTML = '<p>Selskaberne på adressen kunne ikke hentes lige nu. Se dem under »Find udbyder« på <a href="https://tjekditnet.dk/" target="_blank" rel="noopener">tjekditnet.dk</a>.</p>';
    });
  }

  /* Skrivemaskine i feltet, så det er tydeligt, hvad man skal gøre */
  var eks = [];
  try { eks = JSON.parse(felt.getAttribute("data-eksempler")); } catch (e) {}
  var stop = false;
  function skriv(i, pos, slet) {
    if (stop || felt.value) return;
    var t = eks[i % eks.length];
    if (!slet) {
      felt.setAttribute("placeholder", t.slice(0, pos + 1));
      if (pos + 1 < t.length) return setTimeout(function () { skriv(i, pos + 1, false); }, 60);
      return setTimeout(function () { skriv(i, t.length, true); }, 1600);
    }
    felt.setAttribute("placeholder", t.slice(0, pos - 1));
    if (pos - 1 > 0) return setTimeout(function () { skriv(i, pos - 1, true); }, 25);
    setTimeout(function () { skriv(i + 1, 0, false); }, 300);
  }
  var reduceret = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (eks.length && !reduceret) setTimeout(function () { skriv(0, 0, false); }, 700);
  felt.addEventListener("focus", function () { stop = true; felt.setAttribute("placeholder", "Fx Mejsevej 6, 8370 Hadsten"); });

  felt.addEventListener("input", opdater);
  felt.addEventListener("keydown", function (e) {
    if (liste.hidden) { if (e.key === "Enter") { e.preventDefault(); opdater(); } return; }
    if (e.key === "ArrowDown") { e.preventDefault(); marker(Math.min(aktiv + 1, forslag.length - 1)); }
    else if (e.key === "ArrowUp") { e.preventDefault(); marker(Math.max(aktiv - 1, 0)); }
    else if (e.key === "Enter") { e.preventDefault(); vaelg(forslag[aktiv >= 0 ? aktiv : 0]); }
    else if (e.key === "Escape") vis([]);
  });
  liste.addEventListener("mousedown", function (e) { var li = e.target.closest("li"); if (!li) return; e.preventDefault(); vaelg(forslag[+li.getAttribute("data-i")]); });
  knap.addEventListener("click", function () { if (forslag.length) return vaelg(forslag[0]); felt.focus(); opdater(); });
  document.addEventListener("click", function (e) { if (!e.target.closest(".adr-felt")) vis([]); });
})();
