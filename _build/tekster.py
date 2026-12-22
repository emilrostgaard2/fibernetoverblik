# -*- coding: utf-8 -*-
"""Sidernes tekst. Hver side har sin egen tekst. Tal kommer fra data, aldrig fra hukommelsen.

Sprogregler: du-form, jeg (aldrig vi uden for privatlivssiden), ingen lange
tankestreger, og ingen af ordene på listen i validate.py.
"""


def byg(c):
    for f in (forside, billigste, uden_binding, selskaber, selskabssider, netejere,
              indlagt, kan_ikke, skift, mbit, om_siden, privatliv, side404):
        f(c)


def _p(*afsnit):
    return "".join(f"<p>{a}</p>" for a in afsnit)


# ------------------------------------------------------------------ forside

def forside(c):
    kr, e, T, S = c["kr"], c["e"], c["TILBUD"], c["SELSKABER"]
    b = c["BILLIGST"]
    n_s = len({a["udbyder"] for a in T})
    hentet = c["dato"](c["FEED"]["hentet"])
    navn_b = b.get("udbyder_navn") or S[b["udbyder"]]["navn"]
    ks = (f"Skriv din adresse og se, hvor hurtigt fibernet du kan få dér, hvor mange af naboerne der har det, og hvad "
          f"{len(T)} tilbud fra {n_s} udbydere koster over 6, 12 eller 24 måneder, med oprettelse og kampagner regnet med.")
    # pris pr. hastighed
    rk = []
    for ned in sorted({a["ned"] for a in T}):
        g = [a for a in T if a["ned"] == ned]
        m = min(g, key=lambda a: a["aar1"])
        rk.append(f"<tr><td>{kr(ned)} Mbit/s</td><td>{e(m.get('udbyder_navn'))}</td><td class=\"tal\"><b>{kr(m['aar1'])} kr.</b></td><td>{len(g)}</td></tr>")
    # udsnit af matrixen
    M = c["MATRIX"]
    net = [n for n in ("TDC NET", "Sinal", "Fibia", "BornFiber") if n in M]
    sel = ["EWII", "Hiper", "Waoo", "BornFiber"]
    mx = "<tr><th scope=\"col\">Net</th>" + "".join(f"<th scope=\"col\">{x}</th>" for x in sel) + "</tr>" + "".join(
        f"<tr><th scope=\"row\">{n}</th>" + "".join(
            '<td class="mx-ja"><span aria-hidden="true">●</span><span class="sr">Ja</span></td>' if x in M[n] else '<td><span class="sr">Ikke oplyst</span></td>'
            for x in sel) + "</tr>" for n in net)
    uden = "".join(f"<li>{e(u['navn'])}: {e(u['note'])} ({c['kilde'](u['url'], 'aflæst ' + c['dato'](u['aflaest']))})</li>"
                   for u in c["UDEN_PRIS"])
    ub = sum(1 for a in T if not a.get("binding"))
    nv = lambda a: a.get("udbyder_navn") or S[a["udbyder"]]["navn"]
    # Hvad er fibernet?
    D = c["DAEKNING"]
    hs = sorted({a["ned"] for a in T})
    hvad_html = ""
    if D:
        t_ = D["tot"]; A_ = t_["adresser"]
        tek = [("Fibernet", "Glasfiber og fiberboks", t_["fiber"]), ("Kabel-tv-net (coax)", "Antennestik", t_["kabel"]),
               ("Kobber (xDSL)", "Telefonstik", t_["xdsl"]), ("Fast trådløst bredbånd", "Antenne på huset", t_["fwa"]),
               ("Mobilt bredbånd (4G/5G)", "SIM-kort og router", t_["mobil"])]
        tek_rk = "".join(f'<tr{" class=\"hl\"" if i == 0 else ""}><th scope="row">{n}</th><td>{v_}</td><td class="tal">{kr(x)}</td>'
                         f'<td><span class="andel"><i style="width:{100 * x / A_:.1f}%"></i></span><span class="tal">{c["pct"](x, A_)} %</span></td></tr>'
                         for i, (n, v_, x) in enumerate(tek))
        hvad_html = ('<section class="boks-hvid" id="hvad-er-fibernet"><h2>Hvad er fibernet?</h2>'
                     f'<p class="def">Fibernet, også kaldet fiberbredbånd, er internet, der sendes som lys gennem tynde glasfibre helt ind i din bolig. '
                     f'Alle {len(T)} fibertilbud her har samme hastighed op og ned, fra {kr(hs[0])} til {kr(hs[-1])} Mbit/s. '
                     'I boligen sidder en fiberboks, som du sætter routeren til.</p>' +
                     _p(f"Ifølge Bredbåndskortlægningen kan {c['pct'](t_['fiber'], A_)} % af de {kr(A_)} adresser i Danmark få fiber. "
                        "Når nogen siger fiber internet eller fiberforbindelse, mener de det samme. Kan du ikke få det, så se "
                        '<a href="/kan-ikke-faa-fibernet/">alternativerne til fibernet</a>.') +
                     '<h3>Fiber og de andre måder at få internet på</h3><div class="mini-rul"><table class="enkel tek-t"><caption class="sr">Bredbåndsteknologier og hvor mange adresser der kan få dem</caption>'
                     '<thead><tr><th scope="col">Teknologi</th><th scope="col">Kommer ind via</th><th scope="col">Adresser</th><th scope="col">Andel</th></tr></thead>'
                     f'<tbody>{tek_rk}</tbody></table></div>'
                     '<p class="lille">Kilde: Digitaliseringsstyrelsens Bredbåndskortlægning. Mobilt bredbånd er indberettet på alle adresser, '
                     'så tallet siger intet om hastigheden hos dig.</p></section>')
    # Fibernet priser pr. hastighed
    import statistics as _st
    alle_p = [a["pris"] for a in T]; lo_p, hi_p = min(alle_p), max(alle_p)
    lav_nu = min(a.get("intro_pris") or a["pris"] for a in T)
    s_lo, s_hi = (lo_p // 50) * 50, -(-hi_p // 50) * 50
    pos = lambda v: 100 * (v - s_lo) / ((s_hi - s_lo) or 1)
    pr_rk, sp_rk = "", ""
    for h in hs:
        g = [a for a in T if a["ned"] == h]
        pp = sorted(a["pris"] for a in g); nu = min(a.get("intro_pris") or a["pris"] for a in g)
        b_ = min(g, key=lambda a: a["aar1"]); med = _st.median(pp)
        pr_rk += (f'<tr><th scope="row">{kr(h)}/{kr(h)} Mbit/s</th><td class="tal">{len(g)}</td>'
                  f'<td class="tal{" nu" if nu < pp[0] else ""}"><b>{kr(nu)} kr.</b></td><td class="tal">{kr(pp[0])} kr.</td>'
                  f'<td class="tal">{kr(round(med))} kr.</td><td class="tal">{kr(pp[-1])} kr.</td>'
                  f'<td><b>{e(nv(b_))}</b><small>{kr(b_["aar1"])} kr. i alt</small></td></tr>')
        sp_rk += (f'<li><span class="sp-n">{kr(h)} Mbit/s</span><span class="sp-a"><i class="sp-b" style="left:{pos(pp[0]):.1f}%;width:{max(pos(pp[-1]) - pos(pp[0]), 0.8):.1f}%"></i>' +
                  "".join(f'<i class="sp-d" style="left:{pos(v):.1f}%" title="{kr(v)} kr."></i>' for v in pp) + "</span></li>")
    akse = "".join(f'<span style="left:{pos(v):.1f}%">{kr(v)} kr.</span>' for v in range(s_lo, s_hi + 1, 50))
    priser_html = ('<section class="boks-hvid" id="fibernet-priser"><h2>Fibernet priser pr. hastighed</h2>' +
                   _p(f"Hvad koster fibernet? Efter kampagnen koster de {len(T)} tilbud fra {kr(lo_p)} til {kr(hi_p)} kr. om måneden. "
                      f"Kampagnepriserne starter ved {kr(lav_nu)} kr. de første måneder. Tabellen viser spændet for hver hastighed, "
                      'og den <a href="/billigste-fibernet/">billigste fibernet lige nu</a> har sin egen side.') +
                   '<div class="mini-rul"><table class="enkel pr-t"><caption class="sr">Fibernet priser pr. hastighed</caption><thead><tr>'
                   '<th scope="col">Hastighed</th><th scope="col">Tilbud</th><th scope="col">Laveste nu</th><th scope="col">Efter kampagnen, laveste</th>'
                   '<th scope="col">Median</th><th scope="col">Højeste</th><th scope="col">Billigst første år</th></tr></thead>'
                   f'<tbody>{pr_rk}</tbody></table></div>'
                   '<h3>Spændet i månedsprisen efter kampagnen</h3>'
                   f'<ul class="spaend" aria-hidden="true">{sp_rk}</ul><div class="sp-akse" aria-hidden="true">{akse}</div>'
                   '<p class="lille">Regnet ud fra tilbuddene i tabellen ovenfor, med kilde og dato ved hvert tilbud. Median er midterværdien; '
                   'med to tilbud er det midt imellem dem.</p></section>')
    faq = [
        ("Hvad koster fibernet om måneden?",
         f"Efter kampagnen koster fibernet fra {kr(lo_p)} til {kr(hi_p)} kr. om måneden i min oversigt. Med kampagne starter det ved "
         f"{kr(lav_nu)} kr. de første måneder. Se tabellen over priser pr. hastighed."),
        ("Hvor hurtigt er fibernet?",
         f"Tilbuddene her går fra {kr(hs[0])} til {kr(hs[-1])} Mbit/s, og alle har samme hastighed op og ned. "
         f"{c['pct'](D['tot']['fiber_hast']['1000'] + D['tot']['fiber_hast']['over_1000'], D['tot']['fiber'])} % af adresserne med fiber kan få 1000 Mbit/s eller mere."
         if D else f"Tilbuddene her går fra {kr(hs[0])} til {kr(hs[-1])} Mbit/s, og alle har samme hastighed op og ned."),
        ("Hvad betyder »første år i alt«?",
         "Det er det, du betaler de første 12 måneder: introprisen i kampagnemånederne, normalprisen resten af året og "
         "oprettelsen. Tallet gør det muligt at sammenligne et billigt kampagnetilbud med et tilbud uden kampagne."),
        ("Hvorfor er prisen hos samme selskab forskellig fra sted til sted?",
         "Mange selskaber lejer sig ind på andres fibernet, og prisen kan afhænge af nettet. Hiper viser det åbent: "
         "1000/1000 Mbit/s koster fra 329 til 499 kr./md. efter kampagnen, alt efter hvilket net adressen ligger på. "
         'Se tabellen på <a href="/hiper-fibernet/">siden om Hiper</a>.'),
        ("Hvor kommer priserne fra?",
         f"Fra selskabernes datafeed hos Adtraction, senest hentet {hentet}, og fra selskabernes egne prissider, aflæst i "
         "hånden. Hver række viser kilden og datoen. En robot tjekker hver nat de håndaflæste priser mod selskabernes sider."),
        ("Kan alle selskaberne levere på min adresse?",
         "Nej. Adressetjekket viser, om der udbydes fiber på adressen, og hvor hurtigt. Det viser ikke altid, hvilke selskaber "
         "der leverer. Tjek derfor adressen hos selskabet, før du bestiller."),
        ("Kan jeg beholde fiberboksen, hvis jeg skifter selskab?",
         "Ja, hvis adressen ligger på et åbent net. Netejeren Sinal skriver fx, at installationen ikke skal laves om, når du skifter selskab."),
    ]
    n_k = sum(1 for a in T if a.get("intro_pris"))
    opr = sorted({a.get("oprettelse") or 0 for a in T})
    maks_b = max((a.get("binding") or 0) for a in T)
    spring = max(a["pris"] - a["intro_pris"] for a in T if a.get("intro_pris"))
    dk_html, dk_ld = c["daekning_afsnit"]()
    sym = sum(1 for a in T if a["ned"] == a["op"])
    sym_t = "Alle fibertilbud her har" if sym == len(T) else f"{sym} af de {len(T)} fibertilbud har"
    guide = ('<section class="boks-hvid"><h2>Sådan sammenligner du fibernet</h2><ol class="trin">'
             f'<li><strong>Se på hele første år, ikke kun månedsprisen.</strong> {n_k} af de {len(T)} tilbud har en intropris. '
             f'Når kampagnen slutter, stiger prisen med op til {kr(spring)} kr./md. Kolonnen »Første år« lægger kampagnemåneder, '
             'normalpris og oprettelse sammen, så tallene kan sammenlignes direkte.</li>'
             f'<li><strong>Tjek oprettelse og binding.</strong> Oprettelsen ligger mellem {kr(opr[0])} og {kr(opr[-1])} kr. i tabellen, '
             f'og den længste binding er {maks_b} mdr. Har du brug for at kunne opsige hurtigt, så se '
             '<a href="/fibernet-uden-binding/">fibernet uden binding</a>.</li>'
             '<li><strong>Vælg hastighed efter jeres brug.</strong> ' + sym_t + ' samme hastighed op og ned, fx 1000/1000 Mbit/s. '
             'Det betyder noget, hvis du sender store filer eller holder videomøder. '
             '<a href="/fibernet-hastighed/">Hvor mange Mbit har du brug for?</a></li>'
             '<li><strong>Tjek nettet på adressen.</strong> Prisen kan afhænge af, hvem der ejer kablet, og ikke alle selskaber leverer på alle net. '
             'Adressetjekket viser fiberhastigheden, og <a href="/fibernet-netejere/">siden om netejere</a> viser, hvem der leverer hvor.</li>'
             '<li><strong>Skriv datoen ned, når kampagnen slutter.</strong> Ved hvert tilbud står, hvornår introprisen omtrent udløber. '
             'Sammenlign igen dér, for det billigste tilbud i dag er sjældent det billigste om et år.</li>'
             '</ol></section>')
    # ---------- videns-dropdowns på forsiden: overordnede emner med egne data
    vd, pct = c["vd"], c["pct"]
    D_ = c["DAEKNING"] or {}
    tot = D_.get("tot")
    nvn = lambda a: a.get("udbyder_navn") or S[a["udbyder"]]["navn"]
    bbk = "Digitaliseringsstyrelsen, Bredbåndskortlægningen 2026, mine beregninger"
    g1 = []
    if tot:
        A = tot["adresser"]
        rk1 = [("Fiber", tot["fiber"], '<a href="#t1">Se fibertilbuddene</a>'), ("Kabel-tv-net (coax)", tot["kabel"], ""),
               ("Kobber (xDSL)", tot["xdsl"], ""), ("Fast trådløst bredbånd", tot["fwa"], ""),
               ("Hverken fiber, kabel-tv eller kobber", tot["ingen_fast"], '<a href="/kan-ikke-faa-fibernet/">Det kan du gøre</a>')]
        t1 = "".join(f'<tr><th scope="row">{n}</th><td><span class="vd-bj"><i style="width:{100 * v / A:.0f}%"></i></span><b class="tal">{pct(v, A)} %</b></td>'
                     f'<td class="tal">{kr(v)}</td><td>{l}</td></tr>' for n, v, l in rk1)
        g1.append(vd("viden-teknologi", "kort", "Fiber, kabel-tv eller kobber: hvad kan danske adresser få?",
                     "Alle faste forbindelser i Bredbåndskortlægningen, adresse for adresse", f"{pct(tot['fiber'], A)} % fiber",
                     f'<p class="vd-lead">Fiber er den faste forbindelse, flest adresser kan få. {pct(tot["fiber"], A)} % af {kr(A)} adresser kan få fibernet, mens '
                     f'{pct(tot["kabel"], A)} % kan få internet over kabel-tv-nettet. {kr(tot["ingen_fast"])} adresser har hverken fiber, kabel-tv eller kobber og er henvist til mobilt eller trådløst bredbånd.</p>'
                     f'<table class="vd-tab"><thead><tr><th scope="col">Forbindelse</th><th scope="col">Andel af adresser</th><th scope="col">Adresser</th><th scope="col"></th></tr></thead><tbody>{t1}</tbody></table>'
                     f'<p>En adresse kan have flere forbindelser, så tallene giver ikke 100 % tilsammen. Se dækningen i dit eget postnummer <a href="#daekning">længere nede</a>, '
                     f'eller skriv din adresse øverst for at se netop din.</p>', bbk + "."))
        fh = tot["fiber_hast"]; F = tot["fiber"]
        rk2 = [("Under 100 Mbit/s", fh["under_100"]), ("100–499 Mbit/s", fh["100_499"]), ("500–999 Mbit/s", fh["500_999"]), ("1.000 Mbit/s", fh["1000"]), ("Over 1.000 Mbit/s", fh["over_1000"])]
        t2 = "".join(f'<tr><th scope="row">{n}</th><td><span class="vd-bj"><i style="width:{100 * v / F:.0f}%"></i></span><b class="tal">{pct(v, F)} %</b></td><td class="tal">{kr(v)}</td></tr>' for n, v in rk2)
        mx_t = max(a["ned"] for a in T)
        g1.append(vd("viden-fiberhastighed", "hast", "Hvor hurtigt fibernet kan du få på din adresse?",
                     "Den højeste fiberhastighed, der udbydes til private, fordelt på adresser", f"{pct(fh['over_1000'], F)} % over 1.000",
                     f'<p class="vd-lead">På de fleste fiberadresser kan du få mindst 1.000 Mbit/s. {pct(fh["1000"] + fh["over_1000"], F)} % af adresserne med fiber kan få 1.000 Mbit/s eller mere, '
                     f'og {kr(fh["over_1000"])} adresser kan få mere end 1.000 Mbit/s.</p>'
                     f'<table class="vd-tab vd-smal"><thead><tr><th scope="col">Højeste fiberhastighed</th><th scope="col">Andel af fiberadresser</th><th scope="col">Adresser</th></tr></thead><tbody>{t2}</tbody></table>'
                     f'<p>Tilbuddene i tabellen går op til {kr(mx_t)} Mbit/s. For de fleste husstande er det rigeligt, og et hurtigere abonnement koster mere hver måned. '
                     f'<a href="/fibernet-hastighed/">Hvor mange Mbit har du brug for?</a></p>', bbk + "."))
    M = c["MATRIX"]
    pr_sel = {}
    for net_, sel_ in M.items():
        for s_ in sel_: pr_sel[s_] = pr_sel.get(s_, 0) + 1
    top_sel = sorted(pr_sel.items(), key=lambda x: -x[1])
    t3 = "".join(f'<tr><th scope="row">{e(s_)}</th><td><span class="vd-bj"><i style="width:{100 * n_ / top_sel[0][1]:.0f}%"></i></span><b class="tal">{n_} net</b></td></tr>' for s_, n_ in top_sel[:6])
    sinal = next((n for n in c["NETEJERE"] if n["navn"] == "Sinal"), None)
    sinal_f = next((f_ for f_ in (sinal or {}).get("fakta", []) if "11 internetudbydere" in f_["tekst"]), None)
    g1.append(vd("viden-netejere", "net", "Hvem ejer fiberkablet, og hvorfor betyder det noget for dig?",
                 f"{len(M)} net og de selskaber, der selv skriver, at de leverer på dem", f"{len(M)} net",
                 f'<p class="vd-lead">Kablet i jorden ejes af en netejer, men du køber internettet hos et selskab, der lejer sig ind. På et åbent net kan du skifte selskab uden nyt kabel. '
                 + (f'Sinal skriver fx, at der er 11 internetudbydere at vælge mellem på deres net. ' if sinal_f else "") + '</p>'
                 f'<table class="vd-tab vd-smal"><thead><tr><th scope="col">Selskab</th><th scope="col">Leverer selv oplyst på</th></tr></thead><tbody>{t3}</tbody></table>'
                 f'<p>Hvilket net du ligger på, kan ændre prisen. Hiper viser fx forskellige priser for hvert net, se <a href="/billigste-fibernet/#hiper-net">priserne pr. net</a>. '
                 f'<a href="/fibernet-netejere/">Se hele oversigten over net og selskaber</a>.</p>',
                 "selskabernes og netejernes egne lister, samlet på siden om netejere" + (f", og {c['kilde'](sinal_f['kilde'], 'sinal.dk')}" if sinal_f else "") + "."))
    # gruppe 2
    g2 = []
    rk4 = []
    for slug in sorted({a["udbyder"] for a in T}, key=lambda s_: S[s_]["navn"].lower()):
        g_ = [a for a in T if a["udbyder"] == slug]; a0 = min(g_, key=lambda a: a["aar1"]); eg = c["egenskaber"](a0); f_ = eg["f"]
        rk4.append(f'<tr><th scope="row">{(f"<a href=\"/{slug}-fibernet/\">{e(S[slug]["navn"])}</a>") if S[slug].get("side") else e(S[slug]["navn"])}</th>'
                   f'<td>{"Ja" if eg["router"] else "<span class=vd-u>Ikke oplyst</span>"}</td><td>{e(eg["wifi"]) if eg["wifi"] else "<span class=vd-u>Ikke oplyst</span>"}</td>'
                   f'<td class="tal">{kr(min((a.get("oprettelse") or 0) for a in g_))} kr.</td><td>{"Ingen" if not min((a.get("binding") or 0) for a in g_) else str(min(a.get("binding") or 0 for a in g_)) + " mdr."}</td>'
                   f'<td>{e(f_.get("opsigelse", "")) or "<span class=vd-u>Ikke oplyst</span>"}</td></tr>')
    n_router = sum(1 for a in T if c["egenskaber"](a)["router"]); n_opr0 = sum(1 for a in T if not a.get("oprettelse"))
    g2.append(vd("viden-med-i-prisen", "boks", "Hvad er med i prisen hos de forskellige selskaber?",
                 "Router, wifi, oprettelse, binding og opsigelse, selskab for selskab", f"{n_router} af {len(T)} med router",
                 f'<p class="vd-lead">{n_router} af {len(T)} tilbud har en router med i prisen, og {n_opr0} har gratis oprettelse. Wifi-standarden står kun hos få selskaber, så spørg, hvis du har mange enheder.</p>'
                 f'<table class="vd-tab"><thead><tr><th scope="col">Selskab</th><th scope="col">Router</th><th scope="col">Wifi</th><th scope="col">Oprettelse fra</th><th scope="col">Binding fra</th><th scope="col">Opsigelse</th></tr></thead><tbody>{"".join(rk4)}</tbody></table>'
                 '<p>Klik »Detaljer« ved et tilbud i tabellen for alle oplysninger om netop det tilbud, med kilde.</p>',
                 "selskabernes datafeed og prissider, aflæst " + c["dato"](c["I_DAG_ISO"]) + "."))
    geb = lambda sl, ord_: next((v for n, v in (S.get(sl, {}).get("gebyrer") or {}).get("linjer", []) if ord_ in n.lower()), None)
    ew30 = geb("ewii", "30 meter"); hm = geb("hiper", "gravemeter"); bm = geb("bornfiber", "gravning"); bi = geb("bornfiber", "installation"); hi = geb("hiper", "indvendig installation")
    lin5 = [x for x in [("EWII", "Gravning til husmuren, højst 30 meter, og fiberboks", ew30), ("Hiper", "Hver ekstra meter gravning", hm),
                        ("Hiper", "Indvendig installation af fiberboks", hi), ("BornFiber", "Installation", bi), ("BornFiber", "Ekstra gravning", bm)] if x[2]]
    if lin5:
        t5 = "".join(f'<tr><th scope="row">{s_}</th><td>{n_}</td><td><b>{e(v_)}</b></td></tr>' for s_, n_, v_ in lin5)
        g2.append(vd("viden-indlaeg", "skovl", "Hvad koster det at få fiber gravet ind til huset?",
                     "Gravning, installation og fiberboks, med selskabernes egne priser", "30 m med",
                     '<p class="vd-lead">Ligger der allerede fiber i huset, koster det typisk intet at blive tilsluttet. Skal der graves, er de første meter ofte med i prisen, '
                     'og derefter betaler du pr. meter.</p>'
                     f'<table class="vd-tab"><thead><tr><th scope="col">Selskab</th><th scope="col">Hvad</th><th scope="col">Pris</th></tr></thead><tbody>{t5}</tbody></table>'
                     '<p>Ventetid og regler for gravning afhænger af netejeren. <a href="/faa-fibernet-indlagt/">Sådan får du fibernet indlagt</a>.</p>',
                     ", ".join(c["kilde"](S[s]["gebyrer"]["kilde"], S[s]["gebyrer"]["kilde"].split("/")[2].replace("www.", "")) for s in ("ewii", "hiper", "bornfiber") if S.get(s, {}).get("gebyrer")) + f", aflæst {c['dato'](c['I_DAG_ISO'])}."))
    ops = [(S[s]["navn"], S[s]["fakta"]["opsigelse"]) for s in S if S[s].get("fakta", {}).get("opsigelse")]
    fsp = S.get("fastspeed", {}).get("fakta", {}).get("levering")
    g2.append(vd("viden-skift", "pil", "Sådan skifter du fiberselskab uden at stå uden internet",
                 "Opsigelse, levering og hvornår du skal bestille", "1 md. opsigelse",
                 '<p class="vd-lead">Bestil det nye abonnement, før du opsiger det gamle, og sæt opstarten til den dag, hvor opsigelsen slutter. '
                 'Ligger du på et åbent net, overtager det nye selskab bare forbindelsen.</p>'
                 '<ul class="vd-liste">' + "".join(f"<li><b>{e(n)}:</b> {e(o)}</li>" for n, o in ops) +
                 (f'<li><b>Fastspeed:</b> {e(fsp)}</li>' if fsp else "") + '</ul>'
                 '<p>Har du binding, så vent til den er udløbet, ellers betaler du resten af perioden. '
                 '<a href="/skift-fibernet-udbyder/">Hele guiden til at skifte</a> · <a href="/fibernet-uden-binding/">Tilbud uden binding</a>.</p>',
                 "selskabernes egne prissider, aflæst " + c["dato"](c["I_DAG_ISO"]) + "."))
    viden_f1 = ('<section class="boks-hvid viden" aria-labelledby="vf1-h"><h2 id="vf1-h">Fibernet i Danmark i tal</h2>'
                f'<p class="tab-under">Fra Bredbåndskortlægningen og selskabernes egne oplysninger, opdateret {c["dato"](c["I_DAG_ISO"])}. Klik for at folde ud.</p>'
                f'<div class="vd-g">{"".join(g1)}</div></section>')
    viden_f2 = ('<section class="boks-hvid viden" aria-labelledby="vf2-h"><h2 id="vf2-h">Før du skifter eller bestiller</h2>'
                '<p class="tab-under">Det praktiske, der sjældent står i reklamerne.</p>'
                f'<div class="vd-g">{"".join(g2)}</div></section>')
    ind = (c["vinderkort"]() +
           c["tilbudstabel"](T, f"Alle fibernet-tilbud i {c['maaned']()}", "/", synlige=7, adresse=True,
                             undertekst='Sorteret efter samlet pris. Leder du kun efter den laveste pris, så se <a href="/billigste-fibernet/">månedens billigste fibernet</a>.') +
           hvad_html + priser_html +
           c["figur"]("fibernet-boligkvarter", "Illustration af et dansk boligkvarter med parcelhuse, rækkehuse og etageboliger, hvor fiberkabler løber langs vejene til husene") +
           guide +
           viden_f1 +

           dk_html + viden_f2 +
           (f'<section class="boks-hvid"><h2>Udbydere uden offentlige fibernet-priser</h2><p>Nogle selskaber viser først en pris, '
            f'når du har skrevet din adresse på deres side. De står derfor ikke i tabellen:</p><ul>{uden}</ul></section>' if uden else "") +
           '<section class="boks-hvid metode"><h2>Sådan finder jeg priserne på fibernet</h2>' +
           _p(f"{sum(1 for a in T if not a.get('kilde_url'))} af tilbuddene kommer fra udbydernes datafeed, senest hentet {hentet}. "
              f"Resten er aflæst på udbydernes egne prissider og kontrolleres af en robot hver nat. Under hver pris står, hvor den "
              'kommer fra. Læs hele <a href="/om-siden/#metode">metoden</a> og de <a href="/om-siden/#regler">redaktionelle regler</a>.') +
           "</section>" +
           c["faqblok"](faq, "/") +
           '<nav class="genveje" aria-label="Populære sider">'
           '<a href="/billigste-fibernet/">Billigste fibernet <span>Første år og efter kampagnen</span></a>'
           f'<a href="/fibernet-uden-binding/">Fibernet uden binding <span>{ub} tilbud du kan opsige løbende</span></a>'
           '<a href="/hiper-fibernet/">Hiper fibernet <span>Priser for hvert net</span></a>'
           '<a href="/kan-ikke-faa-fibernet/">Kan du ikke få fibernet? <span>Det kan du gøre</span></a></nav>')
    hero = c["adressetjek"]("Sammenlign <em>fibernet</em> på din adresse", ks)
    tit_ = f"Fibernet: sammenlign {len(T)} tilbud fra {kr(lav_nu)} kr./md. på din adresse"
    if len(tit_) > 62:
        tit_ = f"Fibernet: sammenlign {len(T)} tilbud på din adresse"
    c["shell"](sti="/", titel=tit_,
               beskrivelse=(f"Tjek din adresse og sammenlign fibernet fra {n_s} udbydere på pris, hastighed, binding og net. "
                            "Se prisen over 6, 12 eller 24 måneder med kilde ved hver pris."),
               h1="Sammenlign fibernet på din adresse", krumme="Forside", indhold=ind, faq=faq, js_adr=True, hero=hero,
               ekstra_ld=[dk_ld] if dk_ld else None)


# ------------------------------------------------------------------ billigste

def billigste(c):
    kr, e, T, S = c["kr"], c["e"], c["TILBUD"], c["SELSKABER"]
    nv = lambda a: a.get("udbyder_navn") or S[a["udbyder"]]["navn"]
    efter = sorted(T, key=lambda a: (a["pris"], -a["ned"]))
    b1, b2 = c["billigst"](T), efter[0]
    lav = min((a.get("intro_pris") or a["pris"]) for a in T)
    lige = [a for a in T if a["aar1"] == b1["aar1"]]
    foerst = (" og ".join(e(nv(a)) for a in lige) + " deler førstepladsen" if len(lige) > 1 else f"Billigst det første år er {e(nv(b1))}")
    ks = (f"{foerst}: {kr(b1['ned'])}/{kr(b1['op'])} Mbit/s med {kr(b1['aar1'])} kr. for hele første år. "
          f"Når kampagnerne er slut, er {e(nv(b2))} {kr(b2['ned'])}/{kr(b2['op'])} Mbit/s billigst med {kr(b2['pris'])} kr./md. "
          f"Skriv din adresse, så ser du kun de {len(T)} tilbud, der passer til fiberhastigheden dér. Opdateret {c['dato'](c['I_DAG_ISO'])}.")
    # top 5
    top = "".join(
        f'<li><span class="nr serif">{i}</span><span class="t5-logo">{c["logo"](a["udbyder"], 24)}</span>'
        f'<span class="t5-t"><b>{kr(a["aar1"])} kr. første år</b>{e(a["navn"])} · {kr(a["ned"])}/{kr(a["op"])} Mbit/s · '
        f'{"ingen binding" if not a.get("binding") else str(a["binding"]) + " mdr. binding"}</span></li>'
        for i, a in enumerate(T[:5], 1))
    # pr. hastighed
    rk = []
    for ned in sorted({a["ned"] for a in T}):
        g = [a for a in T if a["ned"] == ned]
        m = min(g, key=lambda a: a["aar1"]); m2 = min(g, key=lambda a: a["pris"])
        rk.append(f"<tr><th scope=\"row\">{kr(ned)} Mbit/s</th><td>{e(nv(m))}, <b>{kr(m['aar1'])} kr.</b></td>"
                  f"<td>{e(nv(m2))}, <b>{kr(m2['pris'])} kr./md.</b></td><td>{len(g)}</td></tr>")
    # prisudvikling fra historikken
    H = c["HIST"]["maalinger"]
    def aar1(v):
        m = min(v.get("mdr") or 0, 12) if v.get("intro") else 0
        return (v.get("intro") or 0) * m + v["pris"] * (12 - m)
    serie = [(m["dato"], min(aar1(v) for v in m["priser"].values()), min(v["pris"] for v in m["priser"].values()))
             for m in H if m["priser"]]
    graf = ""
    # Grafen vises kun, når den laveste pris faktisk har flyttet sig. To flade streger fortæller ingenting.
    bevaeget = len({x[1] for x in serie}) > 1 or len({x[2] for x in serie}) > 1
    if len(serie) > 5 and bevaeget:
        W, Hh, P = 720, 220, 40
        ys = [x[1] for x in serie] + [x[2] * 12 for x in serie]
        lo, hi = min(ys) * 0.9, max(ys) * 1.05
        X = lambda i: P + i * (W - 2 * P) / (len(serie) - 1)
        Y = lambda v: Hh - P - (v - lo) * (Hh - 2 * P) / (hi - lo)
        l1 = " ".join(f"{X(i):.1f},{Y(v[1]):.1f}" for i, v in enumerate(serie))
        l2 = " ".join(f"{X(i):.1f},{Y(v[2] * 12):.1f}" for i, v in enumerate(serie))
        akse = "".join(f'<text x="{X(i):.0f}" y="{Hh - 12}" text-anchor="middle">{c["kort_dato"](serie[i][0])}</text>'
                       for i in range(0, len(serie), max(1, len(serie) // 6)))
        graf = (f'<figure class="graf"><svg viewBox="0 0 {W} {Hh}" role="img" aria-label="Prisudvikling for fibernet">'
                f'<polyline points="{l2}" fill="none" stroke="#9fc9bd" stroke-width="2.5" stroke-dasharray="6 5"/>'
                f'<polyline points="{l1}" fill="none" stroke="#0f766e" stroke-width="3"/>{akse}'
                f'<text x="{P}" y="{Y(serie[-1][1]) - 10:.0f}" class="gl">Laveste pris første år: {kr(serie[-1][1])} kr.</text>'
                f'<text x="{P}" y="{Y(serie[-1][2] * 12) - 10:.0f}" class="gl2">Laveste normalpris × 12: {kr(serie[-1][2] * 12)} kr.</text></svg>'
                f'<figcaption>Daglige målinger af fibertilbuddene i Adtraction-feedet fra {c["dato"](serie[0][0])} til {c["dato"](serie[-1][0])}. '
                f'Oprettelse er ikke med i grafen.</figcaption></figure>')
    # ændringer
    navne = {a.get("id"): f"{nv(a)} {a['navn']}" for a in T if a.get("id")}
    ae_l = []
    for tid, n in navne.items():
        ae = c["aendringer"](tid)
        for i in range(1, len(ae)):
            d, (p, it, md) = ae[i]; (pp, pit, pmd) = ae[i - 1][1]
            hvad = []
            if p != pp: hvad.append(f"normalpris {kr(pp)} → {kr(p)} kr./md.")
            if (it or 0) != (pit or 0) or md != pmd:
                hvad.append(f"kampagne {('ingen' if not pit else str(pit) + ' kr. i ' + str(pmd) + ' mdr.')} → "
                            f"{('ingen' if not it else str(it) + ' kr. i ' + str(md) + ' mdr.')}")
            ae_l.append((d, f"<li><b>{c['dato'](d)}:</b> {e(n)}, {'; '.join(hvad)}</li>"))
    ae_html = "".join(x[1] for x in sorted(ae_l, reverse=True)) or "<li>Ingen prisændringer i perioden.</li>"
    # Hiper pr. net
    hp = S.get("hiper", {}).get("net_priser", [])
    net1000 = sorted([(x["net"], p[2], p[3]) for x in hp for p in x["priser"] if p[0] == 1000], key=lambda t: t[1])
    netrk = "".join(f"<tr><th scope=\"row\">{e(n)}</th><td class=\"tal\">{'fra ' if f else ''}{kr(p)} kr./md.</td></tr>" for n, p, f in net1000)
    ub = c["billigst"]([a for a in T if not a.get("binding")]) if any(not a.get("binding") for a in T) else None
    faq = [
        ("Hvad er det billigste fibernet lige nu?",
         f"Målt på hele første år er det {' og '.join(e(nv(a)) for a in lige)} {kr(b1['ned'])}/{kr(b1['op'])} Mbit/s med {kr(b1['aar1'])} kr. Målt på "
         f"prisen efter kampagnen er det {e(nv(b2))} med {kr(b2['pris'])} kr./md."),
        ("Hvad koster fibernet om måneden?",
         f"Efter kampagnerne ligger tilbuddene her mellem {kr(min(a['pris'] for a in T))} og {kr(max(a['pris'] for a in T))} kr./md. "
         f"Med kampagne starter prisen fra {kr(lav)} kr./md. i de første måneder."),
        ("Er det billigste fibernet også billigst efter et år?",
         "Ikke nødvendigvis. Et tilbud med lav intropris kan have en højere normalpris. Skift mellem 6, 12 og 24 måneder over "
         "tabellen, så ser du, hvornår rækkefølgen ændrer sig."),
        ("Hvad er det billigste 1000 Mbit fibernet?",
         (lambda g: f"Billigst første år er {e(nv(g))} {kr(g['ned'])}/{kr(g['op'])} Mbit/s med {kr(g['aar1'])} kr. i alt. "
                    f"Efter kampagnen koster det {kr(g['pris'])} kr./md.")(min([a for a in T if a['ned'] >= 1000], key=lambda a: a['aar1']))),
        ("Hvad er det billigste fibernet uden binding?",
         (f"{e(nv(ub))} {kr(ub['ned'])}/{kr(ub['op'])} Mbit/s med {kr(ub['aar1'])} kr. det første år. "
          'Se alle på <a href="/fibernet-uden-binding/">fibernet uden binding</a>.') if ub else "Der er ingen lige nu."),
        ("Hvorfor er prisen højere på min adresse?",
         "Prisen kan afhænge af nettet. Hiper viser fx forskellige priser for hvert net, og tabellen længere nede på siden viser "
         "spændet for 1000/1000 Mbit/s."),
        ("Hvor ofte opdateres listen?",
         "Feedet hentes to gange i døgnet, og en robot tjekker hver nat de priser, jeg har aflæst i hånden. Alle ændringer, "
         'den finder, står under <a href="#pa-h">seneste prisændringer</a>.'),
    ]
    n_ae = len(ae_l)
    kn = lambda a, kort=True: c["knap_html"](a, kort=kort)
    bind_t = lambda a: "ingen binding" if not a.get("binding") else str(a["binding"]) + " mdr. binding"
    # 1. top 5 med skyder (HTML viser 12 mdr.; site.js regner om ud fra tabellens rækker)
    top_h = "".join(
        f'<li><span class="hb-nr tal">{i}</span><span class="hb-logo">{c["logo"](a["udbyder"], 22)}</span>'
        f'<span class="hb-t">{e(a["navn"])}<small>{kr(a["ned"])}/{kr(a["op"])} Mbit/s · {bind_t(a)}</small></span>'
        f'<span class="hb-p"><b class="tal">{kr(a["aar1"])} kr.</b><small>første år</small></span>'
        f'<span class="hb-k">{kn(a)}</span></li>'
        for i, a in enumerate(T[:5], 1))
    # 3. prisændringer i denne måned
    I_DAG = c["I_DAG"]
    mnd = f"{I_DAG.year}-{I_DAG.month:02d}"
    op_l, ned_l = [], []
    for tid, n in navne.items():
        ae = c["aendringer"](tid)
        for i in range(1, len(ae)):
            d, (p, it, md) = ae[i]
            (pp, pit, pmd) = ae[i - 1][1]
            f1 = c["aar1_hist"]({"pris": pp, "intro": pit, "mdr": pmd}); f2 = c["aar1_hist"]({"pris": p, "intro": it, "mdr": md})
            hvad = []
            if p != pp: hvad.append(f"normalpris {kr(pp)} → {kr(p)} kr./md.")
            if (it or 0) != (pit or 0) or md != pmd:
                hvad.append("kampagnen er stoppet" if not it else (f"ny kampagne {kr(it)} kr. i {md} mdr." if not pit else f"kampagne {kr(pit)} → {kr(it)} kr. i {md} mdr."))
            a_ = next((x for x in T if x.get("id") == tid), None)
            li = (f'<li>{c["logo"](a_["udbyder"], 16) if a_ else ""}<span><b>{e(n)}:</b> {"; ".join(hvad).rstrip(".")}. Første år {"+" if f2 > f1 else "−"}{kr(abs(f2 - f1))} kr.</span>'
                  f'<span class="pa-d">{c["kort_dato"](d)}</span></li>')
            (op_l if f2 > f1 else ned_l).append((d, li))
    tom = lambda t_: f'<li class="pa-tom">{t_}</li>'
    alle_ae = sorted(op_l + ned_l, reverse=True)
    seneste = alle_ae[:6]
    sen_op = [x for x in seneste if x in op_l]; sen_ned = [x for x in seneste if x in ned_l]
    pa_html = (f'<section class="boks-hvid pa" aria-labelledby="pa-h"><h2 id="pa-h">Seneste prisændringer</h2>'
               f'<p class="tab-under">Priserne er målt hver dag siden {c["kort_dato"](H[0]["dato"])}, og i den tid har selskaberne ændret pris eller kampagne '
               f'{len(alle_ae)} {"gang" if len(alle_ae) == 1 else "gange"}. Listen opdateres af sig selv.</p>'
               f'<div class="pa-g">' + (f'<div class="pa-ned"><h3>Billigere ({len(sen_ned)})</h3><ul>{"".join(x[1] for x in sen_ned)}</ul></div>' if sen_ned else "") +
               f'<div class="pa-op"><h3>Dyrere ({len(sen_op)})</h3><ul>{"".join(x[1] for x in sen_op) or tom("Intet fibertilbud er blevet dyrere i perioden.")}</ul></div></div></section>')
    # 4 og 5. kort pr. hastighed og på andre måder
    kort = []
    for ned in sorted({a["ned"] for a in T}):
        g = [a for a in T if a["ned"] == ned]
        m1 = c["billigst"](g); m2 = min(g, key=lambda a: a["pris"])
        kort.append(f'<div class="bk"><p class="bk-l">{kr(ned)} Mbit/s</p><div class="bk-logo">{c["logo"](m1["udbyder"], 22)}</div>'
                    f'<p class="bk-p"><b class="tal">{kr(m1["aar1"])} kr.</b> første år</p>'
                    f'<p class="bk-u">{e(m1["navn"])} · {bind_t(m1)}<br>Billigst efter kampagnen: {e(nv(m2))}, {kr(m2["pris"])} kr./md. · {len(g)} tilbud</p>{kn(m1)}</div>')
    andre = []
    if ub:
        andre.append(("Billigst uden binding", ub, "kan opsiges løbende"))
    u0 = [a for a in T if not a.get("oprettelse")]
    if u0:
        m0 = c["billigst"](u0); andre.append(("Billigst uden oprettelse", m0, "0 kr. i oprettelse"))
    andre.append(("Billigst efter kampagnen", b2, f"{kr(b2['pris'])} kr./md. når introprisen er slut"))
    kort2 = "".join(f'<div class="bk bk2"><p class="bk-l">{l}</p><div class="bk-logo">{c["logo"](a["udbyder"], 22)}</div>'
                    f'<p class="bk-p"><b class="tal">{kr(a["aar1"])} kr.</b> første år</p><p class="bk-u">{e(a["navn"])} · {kr(a["ned"])}/{kr(a["op"])} Mbit/s · {u}</p>{kn(a)}</div>'
                    for l, a, u in andre)
    bk_html = (f'<section class="boks-hvid" aria-labelledby="bk-h"><h2 id="bk-h">Billigste fibernet pr. hastighed</h2>'
               f'<p class="tab-under">Billigst målt på hele første år med oprettelse. Under hvert kort står, hvem der er billigst, når kampagnen er slut.</p>'
               f'<div class="bk-g">{"".join(kort)}</div><h3 class="bk-h3">Billigst på andre måder</h3><div class="bk-g">{kort2}</div></section>')
    # 6. skifteberegner
    opt = "".join(f'<option value="{e(nv(a))}|{a["ned"]}|{e(a["navn"])}">{e(nv(a))} {e(a["navn"])} · {kr(a["pris"])} kr./md.</option>' for a in sorted(T, key=lambda a: (nv(a), a["ned"])))
    sk_html = (f'<section class="boks-hvid skift" id="skift" aria-labelledby="sk-h"><h2 id="sk-h">Hvad sparer du ved at skifte, når kampagnen slutter?</h2>'
               f'<p class="tab-under">Vælg det, du har nu. Beregneren sammenligner med det billigste tilbud det næste år, med oprettelse regnet med.</p>'
               f'<div class="sk-g"><div class="sk-f">'
               f'<label for="sk-nu">Hvad har du nu?</label><select id="sk-nu"><option value="">Vælg dit abonnement</option>{opt}<option value="anden">Andet selskab, jeg skriver prisen</option></select>'
               f'<div class="sk-anden" hidden><label for="sk-pris">Din pris pr. måned</label><input id="sk-pris" type="number" inputmode="numeric" min="0" placeholder="Fx 349"></div>'
               f'<label for="sk-ned">Hvor hurtigt skal det mindst være?</label><select id="sk-ned"><option value="100">100 Mbit/s</option><option value="500">500 Mbit/s</option><option value="1000" selected>1.000 Mbit/s</option></select>'
               f'</div><div class="sk-res" aria-live="polite"><p class="sk-tom">Vælg dit abonnement for at se, hvad du kan spare de næste 12 måneder.</p></div></div>'
               f'<p class="lille">Beregneren regner med din normalpris i 12 måneder. Tjek din binding, og om selskabet leverer på din adresse, før du skifter. <a href="/skift-fibernet-udbyder/">Sådan skifter du trin for trin</a>.</p></section>')
    # 8. tekstkort
    mp_l = [(c["mindstepris"](a), a) for a in T if c["mindstepris"](a) is not None]
    mp_min = min(mp_l, key=lambda x: (x[0], not x[1].get("provision", True))) if mp_l else None
    n_op = len([1 for tid in navne for i in range(1, len(c["aendringer"](tid)))])
    dage = (c["I_DAG"] - __import__("datetime").date.fromisoformat(H[0]["dato"])).days + 1
    ik = lambda d_, f: f'<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{f}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d_}</svg>'
    tk = [
        (ik('<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/>', "#0f766e"),
         "»Fra«-prisen gælder ikke alle",
         "En »fra«-pris gælder typisk nye kunder på bestemte net. Hiper viser selv, at samme hastighed koster forskelligt efter kampagnen, alt efter hvilket net adressen ligger på.",
         (f"{kr(net1000[0][1])}–{kr(net1000[-1][1])} kr./md." if net1000 else ""), "Hiper 1000/1000 efter kampagnen, pr. net", "#hiper-net", "Se priser pr. net"),
        (ik('<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>', "#8a6a2a"),
         "Det mindste, du binder dig til",
         "Med binding betaler du hele bindingsperioden, også hvis du skifter før. Læg oprettelsen til, så har du det mindste, tilbuddet kan koste dig.",
         (f"{kr(mp_min[0])} kr." if mp_min else ""), (f"{e(nv(mp_min[1]))} i {mp_min[1]['binding']} mdr. med oprettelse" if mp_min else ""), "#t1", "Se pris i bindingsperioden"),
        (ik('<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 5-6"/>', "#3b5bb5"),
         "Priserne ændrer sig",
         f"Jeg måler fiberpriserne hver dag. Siden {c['kort_dato'](H[0]['dato'])} har selskaberne ændret pris eller kampagne {n_op} gange.",
         f"{len(H)} dage", "med prismålinger indtil nu", "#pa-h", "Se prisændringerne"),
    ]
    tk_html = ('<section class="boks-hvid" aria-labelledby="tk-h"><h2 id="tk-h">Godt at vide, før du vælger det billigste</h2>'
               '<p class="tab-under">Tre ting, der kan gøre det billigste tilbud dyrere, end det ser ud.</p><div class="tk-g">' +
               "".join(f'<div class="tk"><div class="tk-ik">{i_}</div><h3>{h}</h3><p>{p_}</p>'
                       + (f'<div class="tk-tal"><b class="tal">{n_}</b><span>{u_}</span></div>' if n_ else "") +
                       f'<a class="lnk" href="{l_}">{lt}</a></div>' for i_, h, p_, n_, u_, l_, lt in tk) + "</div></section>")
    # ---------- videns-dropdowns: data, tal og kilder, ikke FAQ
    ikon = {
        "hast": '<path d="M12 14l4-4"/><path d="M3.3 19a10 10 0 1 1 17.4 0"/>',
        "net": '<circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/><path d="M12 7v5M12 12l-6 5M12 12l6 5"/>',
        "kal": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
        "laas": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
        "kvit": '<path d="M6 2h12v20l-3-2-3 2-3-2-3 2z"/><path d="M9 7h6M9 11h6M9 15h4"/>',
        "hus": '<path d="M3 11 12 3l9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-5h4v5"/>',
    }
    def vd(id_, ik, titel, teaser, tal, indhold, kilder):
        return (f'<details class="vd" id="{id_}"><summary class="vd-s"><span class="vd-ik" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" '
                f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ikon[ik]}</svg></span>'
                f'<span class="vd-t"><b>{titel}</b><span>{teaser}</span></span><span class="vd-tal tal">{tal}</span><span class="vd-pil" aria-hidden="true"></span></summary>'
                f'<div class="vd-in">{indhold}<p class="vd-k">Kilder: {kilder}</p></div></details>')
    feedk = f"selskabernes datafeed hos Adtraction, hentet {c['dato'](c['FEED']['hentet'])}"
    # A. hastighed og pris
    pr_h = []
    for ned in sorted({a["ned"] for a in T}):
        g = [a for a in T if a["ned"] == ned]; m1 = c["billigst"](g); m2 = min(g, key=lambda a: a["pris"])
        pr_h.append((ned, m1, m2, len(g)))
    mx_h = max(x[1]["aar1"] for x in pr_h)
    rA = "".join(f'<tr><th scope="row">{kr(n)} Mbit/s</th><td><span class="vd-bj"><i style="width:{100 * m1["aar1"] / mx_h:.0f}%"></i></span>'
                 f'<b class="tal">{kr(m1["aar1"])} kr.</b> <span class="vd-u">{e(nv(m1))}</span></td><td class="tal">{kr(m2["pris"])} kr./md. <span class="vd-u">{e(nv(m2))}</span></td>'
                 f'<td class="tal">{f"{m2["pris"] / n:.2f}".replace(".", ",")} kr.</td><td class="tal">{k}</td></tr>' for n, m1, m2, k in pr_h)
    lav_h, hoej_h = pr_h[0], pr_h[-1]
    if hoej_h[1]["aar1"] < lav_h[1]["aar1"]:
        leadA = (f"Nej, ikke lige nu. Det billigste tilbud med {kr(hoej_h[0])} Mbit/s koster {kr(hoej_h[1]['aar1'])} kr. det første år. Det er "
                 f"{kr(lav_h[1]['aar1'] - hoej_h[1]['aar1'])} kr. mindre end det billigste med {kr(lav_h[0])} Mbit/s, fordi de hurtige tilbud har kampagner, og de langsomme ikke har.")
        tA = f"−{kr(lav_h[1]['aar1'] - hoej_h[1]['aar1'])} kr."
    else:
        leadA = (f"Ja. Det billigste tilbud med {kr(hoej_h[0])} Mbit/s koster {kr(hoej_h[1]['aar1'] - lav_h[1]['aar1'])} kr. mere det første år end det billigste med {kr(lav_h[0])} Mbit/s.")
        tA = f"+{kr(hoej_h[1]['aar1'] - lav_h[1]['aar1'])} kr."
    vA = vd("viden-hastighed", "hast", f"Er {kr(hoej_h[0])} Mbit/s dyrere end {kr(lav_h[0])} Mbit/s?", "Billigste tilbud pr. hastighed, første år og efter kampagnen", tA,
            f'<p class="vd-lead">{leadA}</p><table class="vd-tab"><thead><tr><th scope="col">Hastighed</th><th scope="col">Billigst første år</th><th scope="col">Billigst efter kampagnen</th><th scope="col">Pr. Mbit</th><th scope="col">Tilbud</th></tr></thead><tbody>{rA}</tbody></table>'
            f'<p>Efter kampagnen koster hurtigere fiber typisk mere pr. måned, men langt mindre pr. Mbit. Kan du nøjes med {kr(lav_h[0])} Mbit/s, så sammenlign prisen efter kampagnen, ikke kun det første år. <a href="/fibernet-hastighed/">Hvor hurtigt skal dit fibernet være?</a></p>',
            feedk + " og selskabernes egne prissider (se kilden ved hvert tilbud i tabellen).")
    # B. pris pr. net (flyttet fra eget afsnit)
    vB = ""
    if net1000:
        rB = "".join(f'<tr><th scope="row">{e(n)}</th><td><span class="vd-bj"><i style="width:{100 * p_ / net1000[-1][1]:.0f}%"></i></span><b class="tal">{"fra " if f_ else ""}{kr(p_)} kr./md.</b></td></tr>' for n, p_, f_ in net1000)
        vB = vd("hiper-net", "net", "Hvorfor koster samme fibernet forskelligt fra adresse til adresse?", "Prisen afhænger af, hvem der ejer kablet",
                f"{kr(net1000[-1][1] - net1000[0][1])} kr./md.",
                f'<p class="vd-lead">Fordi selskabet lejer sig ind på et net, som en netejer har gravet ned, og selskabets pris kan være forskellig fra net til net. Hiper viser det åbent: '
                f'1000/1000 Mbit/s koster {kr(net1000[0][1])} kr./md. efter kampagnen på det billigste net og {kr(net1000[-1][1])} kr./md. på det dyreste.</p>'
                f'<table class="vd-tab vd-smal"><thead><tr><th scope="col">Net</th><th scope="col">Hiper 1000/1000 efter kampagnen</th></tr></thead><tbody>{rB}</tbody></table>'
                f'<p>Derfor er »fra«-prisen i tabellen ikke altid din pris. Skriv din adresse hos selskabet, før du bestiller. <a href="/fibernet-netejere/">Se hvilke selskaber der leverer på hvilke net</a>.</p>',
                f'{c["kilde"](S["hiper"]["net_kilde"]["url"], "hiper.dk/bredbaand")}, aflæst {c["dato"](S["hiper"]["net_kilde"]["aflaest"])}.')
    # C. når kampagnen slutter
    kam = sorted([a for a in T if a.get("intro_pris")], key=lambda a: -(a["pris"] - a["intro_pris"]))
    rC = "".join(f'<tr><th scope="row">{e(nv(a))} <span class="vd-u">{kr(a["ned"])} Mbit/s</span></th><td class="tal">{kr(a["intro_pris"])} → <b>{kr(a["pris"])} kr./md.</b></td>'
                 f'<td class="tal vd-op">+{kr(a["pris"] - a["intro_pris"])} kr.</td><td>{e(c["kampagne_slut_kort"](a))}</td></tr>' for a in kam)
    gns = round(sum(a["pris"] - a["intro_pris"] for a in kam) / len(kam)) if kam else 0
    from collections import Counter
    fs = Counter(c["kampagne_slut_kort"](a) for a in kam).most_common(1)[0][0] if kam else ""
    vC = vd("viden-kampagne", "kal", "Hvad sker der med prisen, når kampagnen slutter?", f"{len(kam)} af {len(T)} tilbud har en intropris", f"+{kr(gns)} kr./md.",
            f'<p class="vd-lead">Prisen stiger i gennemsnit med {kr(gns)} kr. om måneden, når introprisen udløber. Den største stigning er {kr(kam[0]["pris"] - kam[0]["intro_pris"])} kr./md. hos {e(nv(kam[0]))}. '
            f'Bestiller du i dag, slutter {sum(1 for a in kam if c["kampagne_slut_kort"](a) == fs)} af de {len(kam)} kampagner omkring {e(fs.replace("Ca. ", ""))}.</p>'
            f'<table class="vd-tab"><thead><tr><th scope="col">Tilbud</th><th scope="col">Intro → normalpris</th><th scope="col">Stigning</th><th scope="col">Slutter</th></tr></thead><tbody>{rC}</tbody></table>'
            f'<p>Sæt en påmindelse en måned før kampagnen slutter, og brug <a href="#skift">skifteberegneren</a> til at se, om det kan betale sig at skifte.</p>',
            feedk + ".") if kam else ""
    # D. binding eller ej
    mb = c["billigst"]([a for a in T if a.get("binding")]); ub_ = c["billigst"]([a for a in T if not a.get("binding")])
    vD = ""
    if mb and ub_:
        def tot(a, n):
            m_ = min(a.get("intro_mdr") or 0, n) if a.get("intro_pris") else 0
            return (a.get("intro_pris") or 0) * m_ + a["pris"] * (n - m_) + (a.get("oprettelse") or 0)
        mp_b = c["mindstepris"](mb)
        totb = lambda n: max(tot(mb, n), mp_b)   # med binding betaler du mindst hele perioden
        bryd = next((n for n in range(1, 25) if tot(ub_, n) > totb(n)), None)
        def bedst_t(n):
            x, y = totb(n), tot(ub_, n)
            if x == y: return '<td>Samme pris</td>'
            vin = mb if x < y else ub_
            return f'<td class="vd-ned">{e(nv(vin))}, {kr(abs(x - y))} kr. billigere</td>'
        rD = "".join(f'<tr><th scope="row">{n} {"md." if n == 1 else "mdr."}</th><td class="tal">{kr(totb(n))} kr.</td><td class="tal">{kr(tot(ub_, n))} kr.</td>{bedst_t(n)}</tr>' for n in (1, 3, 6, 12, 24))
        d12 = tot(ub_, 12) - tot(mb, 12)
        vD = vd("viden-binding", "laas", "Kan det betale sig at vælge fibernet uden binding?", f"{e(nv(mb))} med binding mod {e(nv(ub_))} uden", f"{'+' if d12 > 0 else '−'}{kr(abs(d12))} kr.",
                f'<p class="vd-lead">{(f"Kun hvis du skal bruge det i mindre end {bryd} {'måned' if bryd == 1 else 'måneder'}" if bryd and bryd > 1 else "Nej, ikke med de tilbud, der er lige nu") if d12 > 0 else "Ja, lige nu er det også billigst"}. Det billigste tilbud uden binding ({e(nv(ub_))} {kr(ub_["ned"])}/{kr(ub_["op"])} Mbit/s) koster '
                f'{kr(abs(d12))} kr. {"mere" if d12 > 0 else "mindre"} det første år end det billigste med binding ({e(nv(mb))} {kr(mb["ned"])}/{kr(mb["op"])} Mbit/s, {mb["binding"]} mdr.).</p>'
                f'<table class="vd-tab vd-smal"><thead><tr><th scope="col">Hvis du har det i</th><th scope="col">{e(nv(mb))}, {mb["binding"]} mdr. binding</th><th scope="col">{e(nv(ub_))}, ingen binding</th><th scope="col">Billigst</th></tr></thead><tbody>{rD}</tbody></table>'
                f'<p>Med binding betaler du hele bindingsperioden, også hvis du skifter før, så tabellen regner mindst {kr(mp_b)} kr. for {e(nv(mb))}. Uden binding kan du typisk opsige med en måneds varsel. Det skriver fx Waoo og EWII på deres prissider. <a href="/fibernet-uden-binding/">Alle tilbud uden binding</a>.</p>',
                feedk + f', {c["kilde"](S["waoo"]["fakta_url"], "waoo.dk")} og {c["kilde"](S["ewii"]["fakta_url"], "ewii.dk")}, aflæst {c["dato"](S["ewii"]["fakta_aflaest"])}.')
    # E. gebyrer
    rE = []; kE = []
    for sl in ("hiper", "bornfiber", "ewii", "waoo"):
        s_ = S.get(sl, {}); g_ = s_.get("gebyrer") or {}
        for n_, v_ in (g_.get("linjer") or []):
            if any(ch.isdigit() for ch in v_) and not v_.startswith("0 ") and n_.lower() not in ("opsigelse", "binding"):
                rE.append(f'<tr><th scope="row">{e(s_["navn"])}</th><td>{e(n_)}</td><td class="tal"><b>{e(v_)}</b></td></tr>')
        if g_.get("kilde"):
            kE.append(f'{c["kilde"](g_["kilde"], g_["kilde"].split("/")[2].replace("www.", ""))} (aflæst {c["dato"](g_["aflaest"])})')
    vE = vd("viden-gebyrer", "kvit", "Hvilke gebyrer kan gøre fibernet dyrere?", "Installation, gravning og teknikerbesøg fra selskabernes egne lister", f"{len(rE)} gebyrer",
            '<p class="vd-lead">Månedsprisen er ikke hele regningen. Skal der graves længere end de første meter, eller skal en tekniker ind i huset, kommer der gebyrer oveni. '
            'Gebyrerne kan være fraveget i en kampagne, så tjek altid ordrebekræftelsen. Skal der graves helt fra vejen, så læs <a href="/faa-fibernet-indlagt/">hvad det koster at få fibernet indlagt</a>.</p>'
            f'<table class="vd-tab"><thead><tr><th scope="col">Selskab</th><th scope="col">Gebyr</th><th scope="col">Pris</th></tr></thead><tbody>{"".join(rE)}</tbody></table>',
            ", ".join(kE) + ".") if rE else ""
    # F. adresse og dækning
    vF = ""
    D_ = c["DAEKNING"]
    if D_:
        pn_ = D_["pn"]; T_ = sum(x[2] for x in pn_); F_ = sum(x[3] for x in pn_); G_ = sum(x[4] for x in pn_)
        ingen = T_ - F_
        vF = vd("viden-adresse", "hus", "Kan jeg få billigt fibernet på min adresse?", "Hvor mange adresser der kan få fiber, og hvad du gør, hvis du ikke kan",
                f"{f'{100 * F_ / T_:.1f}'.replace('.', ',')} %",
                f'<p class="vd-lead">Sandsynligvis. Ifølge Bredbåndskortlægningen kan {f"{100 * F_ / T_:.1f}".replace(".", ",")} % af {kr(T_)} adresser få fibernet, '
                f'og {f"{100 * G_ / T_:.1f}".replace(".", ",")} % kan få 1000 Mbit/s eller mere. Det efterlader {kr(ingen)} adresser uden fiber.</p>'
                f'<div class="vd-kpi"><div><b class="tal">{kr(F_)}</b>adresser med fiber</div><div><b class="tal">{kr(G_)}</b>med 1000 Mbit/s eller mere</div><div><b class="tal">{kr(ingen)}</b>uden fiber</div></div>'
                f'<p>Skriv din adresse øverst på siden, så viser tabellen kun de tilbud, der passer til hastigheden dér. Kan du ikke få fiber, så se '
                f'<a href="/kan-ikke-faa-fibernet/">hvad du kan gøre i stedet</a>, eller se <a href="/#daekning">fiberdækningen i dit postnummer</a>.</p>',
                "Digitaliseringsstyrelsen, Bredbåndskortlægningen 2026, mine beregninger.")
    viden1 = ('<section class="boks-hvid viden" aria-labelledby="vd1-h"><h2 id="vd1-h">Forstå priserne på billigt fibernet</h2>'
              f'<p class="tab-under">Tal fra tabellen og selskabernes egne sider, opdateret {c["dato"](c["I_DAG_ISO"])}. Klik for at folde ud.</p>'
              f'<div class="vd-g">{vA}{vB}{vC}</div></section>')
    viden2 = ('<section class="boks-hvid viden" aria-labelledby="vd2-h"><h2 id="vd2-h">Før du bestiller det billigste</h2>'
              '<p class="tab-under">Det, der kan gøre et billigt tilbud dyrere, end det ser ud.</p>'
              f'<div class="vd-g">{vD}{vE}{vF}</div></section>')
    hero = f"""<section class="hero hero-b" aria-label="Månedens billigste fibernet">
 <div class="hero-v">
  <p class="eyebrow">Priser tjekket {c['dato'](c['I_DAG_ISO'])}</p>
  <h1 class="serif">Billigste <em>fibernet</em> på din adresse</h1>
  {c["kort_svar"](ks)}
  {c["tabel_adr"]("hb-adr", "", "Tjek adressen")}
  <div class="hb-kpi"><div>Laveste månedspris<b class="tal">{kr(lav)} kr.</b><span>i kampagnen</span></div>
   <div>Billigst efter kampagnen<b class="tal">{kr(b2['pris'])} kr.</b><span>pr. md., {e(nv(b2))}</span></div>
   <div>Prisændringer<b class="tal">{n_ae}</b><span>siden {c['kort_dato'](H[0]['dato'])}</span></div></div>
  <div class="hb-cta"><a class="knap" href="#t1">Se alle {len(T)} tilbud</a><a class="knap knap-alm" href="#skift">Hvad sparer jeg ved at skifte?</a></div>
  <!--byline-->
 </div>
 <div class="hero-h hb-kort" id="top5">
  <h2>Top 5 billigste fibernet i {c['maaned']()}</h2>
  <div class="hb-sl"><div class="hb-sl-v"><label for="hb-mdr">Hvor længe beholder du det?</label><b><span class="hb-n tal">12</span> mdr.</b></div>
   <input id="hb-mdr" type="range" min="1" max="36" value="12" step="1" aria-describedby="hb-besked">
   <div class="hb-sl-p" role="group" aria-label="Vælg periode"><button type="button" data-m="6">6 mdr.</button><button type="button" data-m="12" class="on">1 år</button><button type="button" data-m="24">2 år</button><button type="button" data-m="36">3 år</button></div></div>
  <p class="hb-besked" id="hb-besked">Samlet pris for de første 12 måneder med oprettelse. Træk i skyderen for at se, hvem der er billigst, hvis du beholder det længere.</p>
  <ol class="hb-liste">{top_h}</ol>
  <p class="hb-ann">Annoncelinks: Jeg får provision fra nogle af selskaberne. Rækkefølgen er efter pris. Ved samme pris står annoncøren først. Prisen efter kampagnen regnes som uændret.</p>
 </div>
</section>"""
    def _kamp(a):
        return (f"{kr(a['intro_pris'])} kr./md. i {a['intro_mdr']} mdr." if a.get("intro_pris") else "Ingen kampagne")
    n_kamp = sum(1 for a in T if a.get("intro_pris"))
    lav_efter = efter[0]
    km_rk = "".join(
        f'<tr><th scope="row"><span class="r-logo">{c["logo"](a["udbyder"])}</span> <span class="sr">{e(nv(a))}</span></th>'
        f'<td>{kr(a["ned"])}/{kr(a["op"])} Mbit/s</td><td>{_kamp(a)}</td><td>{e(c["kampagne_slut_kort"](a)) if a.get("intro_pris") else "–"}</td>'
        f'<td class="tal"><b>{kr(a["pris"])} kr.</b></td><td>{c["binding_tekst"](a.get("binding"))}</td><td>{c["knap_html"](a, kort=True)}</td></tr>'
        for a in efter[:8])
    kamp_html = (
        '<section class="boks-hvid" id="efter-kampagnen"><h2>Fibernet tilbud lige nu, og prisen bagefter</h2>'
        f'<p class="tab-under">{n_kamp} af {len(T)} tilbud har en intropris. Tabellen er sorteret efter månedsprisen, når introprisen er slut. '
        f'Lavest er {e(nv(lav_efter))} {kr(lav_efter["ned"])}/{kr(lav_efter["op"])} Mbit/s med {kr(lav_efter["pris"])} kr./md. '
        'Slutmåneden gælder, hvis du bestiller i dag.</p>' + c["annonce"]("månedsprisen efter kampagnen") +
        '<div class="mini-rul"><table class="enkel mini-t"><caption class="sr">Kampagner på fibernet og pris efter kampagnen</caption>'
        '<thead><tr><th scope="col">Udbyder</th><th scope="col">Hastighed</th><th scope="col">Kampagne</th><th scope="col">Slutter</th>'
        '<th scope="col">Pris bagefter</th><th scope="col">Binding</th><th scope="col"><span class="sr">Bestil</span></th></tr></thead>'
        f'<tbody>{km_rk}</tbody></table></div>'
        + (f'<p class="lille">Viser de {min(8, len(efter))} laveste. Vælg »Pris efter kampagnen« i <a href="#t1">tabellen øverst</a> for at sortere alle {len(T)}.</p>' if len(efter) > 8 else "")
        + "</section>")
    r24 = sorted(T, key=lambda a: (c["tot_mdr"](a, 24), -a["ned"]))
    mx24 = max(c["tot_mdr"](a, 24) for a in r24)
    def _fb_raekke(a):
        eg = c["egenskaber"](a)
        return (f'<li><span class="fb-n"><b>{e(nv(a))}</b> {kr(a["ned"])}/{kr(a["op"])} Mbit/s'
                f'<small>{"Router med" if eg["router"] else "Router: ikke oplyst"} · {c["binding_tekst"](a.get("binding"))} binding</small></span>'
                f'{c["fordeling_bar"](a, 24, mx24)}<b class="fb-t tal">{kr(c["tot_mdr"](a, 24))} kr.</b></li>')
    f0, f1 = r24[0], r24[1]
    fb_html = ('<section class="boks-hvid" id="pris-24-maaneder"><h2>Hvad koster fibernet over 24 måneder?</h2>'
               f'<p class="tab-under">Oprettelse, kampagnemåneder og normalpris lagt sammen for alle {len(T)} tilbud. Billigst over to år er '
               f'{e(nv(f0))} {kr(f0["ned"])}/{kr(f0["op"])} Mbit/s med {kr(c["tot_mdr"](f0, 24))} kr., {kr(c["tot_mdr"](f1, 24) - c["tot_mdr"](f0, 24))} kr. '
               f'mindre end nummer to. Det dyreste koster {kr(mx24 - c["tot_mdr"](f0, 24))} kr. mere end det billigste over samme periode.</p>'
               '<p class="fb-leg"><span><i class="fb-opr"></i>Oprettelse</span><span><i class="fb-kamp"></i>Kampagnemåneder</span>'
               '<span><i class="fb-norm"></i>Normalpris</span></p>'
               f'<ol class="fb-liste">{"".join(_fb_raekke(a) for a in r24)}</ol>'
               '<p class="lille">Router og andre gebyrer er kun med, hvor selskabet oplyser dem ved tilbuddet. Klik »Detaljer« i tabellen for '
               'at se regnestykket for hvert tilbud.</p></section>')
    ind = (c["tilbudstabel"](T, "Billigste fibernet, alle tilbud", "/billigste-fibernet/", synlige=6, adresse=True,
                             undertekst="Skift periode for at se, hvem der er billigst over 6, 12 eller 24 måneder.") +
           pa_html +
           c["figur"]("billigste-fibernet-adresse", "Illustration af et boligkvarter med fiberkabler, hvor en adresse er markeret, og et søgefelt med et prismærke viser det billigste tilbud") +
           viden1 +
           bk_html + fb_html + sk_html + viden2 +
           kamp_html +
           tk_html +
           (f'<section class="boks-hvid" id="prisudvikling"><h2>Prisudvikling på fibernet</h2><p>Laveste pris for første år og laveste normalpris '
            f'blandt fibertilbuddene i feedet, målt hver dag.</p>{graf}<h3>Prisændringer</h3><ul class="aendr">{ae_html}</ul></section>'
            if graf else "") +

           '<section class="boks-hvid"><h2>Sådan bliver du ved med at betale mindst</h2><ol class="trin">'
           "<li><strong>Skriv kampagnens slutdato ned.</strong> Ved hvert tilbud står, hvornår introprisen ca. slutter, hvis du bestiller i dag.</li>"
           "<li><strong>Tjek bindingen.</strong> Skift først, når bindingen er udløbet, så du ikke betaler resten af perioden.</li>"
           '<li><strong>Sammenlign igen.</strong> Brug <a href="/">adressetjekket</a>, når kampagnen slutter, og se om et andet tilbud er billigere.</li>'
           "</ol></section>" +
           c["faqblok"](faq, "/billigste-fibernet/"))
    def pnavn(a):
        n_, b_ = a["navn"], nv(a)
        return n_ if n_.lower().startswith(b_.lower()) else f"{b_} {n_}"
    def pbesk(a):
        intro = f"{kr(a['intro_pris'])} kr./md. i {a['intro_mdr']} mdr., derefter " if a.get("intro_pris") else ""
        return (f"Fibernet {kr(a['ned'])}/{kr(a['op'])} Mbit/s fra {nv(a)}: {intro}{kr(a['pris'])} kr./md. "
                f"{'Ingen binding' if not a.get('binding') else str(a['binding']) + ' mdr. binding'}, oprettelse {kr(a.get('oprettelse') or 0)} kr. "
                f"Pris for første år i alt {kr(a['aar1'])} kr.")
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Billigste fibernet i {c['maaned']()}",
          "itemListElement": [{"@type": "ListItem", "position": i, "item": {
              "@type": "Product", "name": pnavn(a), "description": pbesk(a),
              "image": f"{c['BASE']}/assets/logo/png/{a['udbyder']}.png",
              "brand": {"@type": "Brand", "name": nv(a)},
              "offers": {"@type": "Offer", "price": a["pris"], "priceCurrency": "DKK",
                         "url": f"{c['BASE']}/billigste-fibernet/#t1", "seller": {"@type": "Organization", "name": nv(a)},
                         "priceSpecification": {"@type": "UnitPriceSpecification", "price": a["pris"], "priceCurrency": "DKK",
                                                "referenceQuantity": {"@type": "QuantitativeValue", "value": 1, "unitCode": "MON"}}}}}
              for i, a in enumerate(T[:10], 1)]}
    c["shell"](sti="/billigste-fibernet/", titel=f"Billigste fibernet {c['maaned']()}: fra {kr(lav)} kr./md.",
               beskrivelse=(f"Månedens billigste fibernet: fra {kr(lav)} kr./md. og {kr(b1['aar1'])} kr. for hele første år. "
                            "Top 5, pris pr. hastighed, efter kampagnen og over 24 måneder."),
               h1="Billigste fibernet på din adresse", krumme="Billigste fibernet", indhold=ind, faq=faq, ekstra_ld=[il], hero=hero, js_adr=True, og=c["OG"].get("billigste"))


# ------------------------------------------------------------------ uden binding

def _tot(a, n):
    """Samlet pris over n måneder: oprettelse + intropris i introperioden + normalpris resten."""
    im = min(a.get("intro_mdr") or 0, n) if a.get("intro_pris") else 0
    return (a.get("oprettelse") or 0) + (a.get("intro_pris") or 0) * im + a["pris"] * (n - im)


SLUTBRUGER = "https://www.lovguiden.dk/loven/slutbrugerbekendtgørelsen/7"
ERHVERV_AFG = "https://digst.dk/media/timlfvcx/afgoerelse-telia-bindingsperioder-og-aftaleresume-for-smaa-erhvervskunder-april-2024.pdf"


def uden_binding(c):
    kr, e, T = c["kr"], c["e"], c["TILBUD"]
    ub = [a for a in T if not a.get("binding")]
    mb = [a for a in T if a.get("binding")]
    b = c["billigst"](ub)
    nb = b.get("udbyder_navn") or c["SELSKABER"][b["udbyder"]]["navn"]
    ks = (f"{len(ub)} af {len(T)} fibertilbud har ingen binding. Billigst det første år er {e(nb)} "
          f"{kr(b['ned'])}/{kr(b['op'])} Mbit/s til {kr(b['aar1'])} kr. De {len(mb)} andre tilbud binder dig i "
          f"{', '.join(sorted({str(a['binding']) for a in mb}))} måneder, typisk som betingelse for introprisen.")
    faq = [
        ("Hvad er forskellen på binding og opsigelse?",
         "Binding er den periode, hvor du ikke kan opsige uden at betale resten. Opsigelse er varslet, når du må opsige. "
         "EWII og Waoo skriver begge, at deres fiber kan opsiges med en måneds varsel."),
        ("Hvor lang binding må der være på fibernet?",
         "For forbrugere er loftet 6 måneder efter slutbrugerbekendtgørelsens § 7. Ingen af tilbuddene på siden binder dig længere."
         if max((a.get("binding") or 0) for a in T) <= 6 else "For forbrugere er loftet 6 måneder efter slutbrugerbekendtgørelsens § 7."),
        ("Er fiber uden binding dyrere?",
         f"Ikke altid. Det billigste tilbud uden binding koster {kr(b['aar1'])} kr. det første år. Sammenlign med "
         'tabellen på <a href="/billigste-fibernet/">billigste fiber</a>.'),
    ]
    ind = (c["kort_svar"](ks) +
           c["tilbudstabel"](ub, "Fibertilbud uden binding", "/fibernet-uden-binding/", adresse=True) +
           c["figur"]("fibernet-uden-binding", "Illustration af et boligkvarter med fiberkabler, hvor en åben hængelås og en kalender viser fibernet uden binding") +
           '<section><h2>Hvor lang binding må et fiberselskab kræve?</h2>' +
           _p("Som privatkunde kan du højst blive bundet i 6 måneder. Grænsen står i § 7 i slutbrugerbekendtgørelsen, bekendtgørelse nr. 566 "
              "af 24. maj 2023 (" + c["kilde"](SLUTBRUGER, "lovguiden.dk") + ").",
              "Køber du bredbånd til en lille virksomhed, er grænsen 24 måneder, medmindre du udtrykkeligt har sagt nej til den ret. "
              "Det har Digitaliseringsstyrelsen slået fast i flere afgørelser mod teleselskaber i 2023 og 2024 (" +
              c["kilde"](ERHVERV_AFG, "afgørelse om Telia, digst.dk") + ").") +
           f'<table class="enkel"><caption class="sr">Binding i fibertilbuddene</caption><thead><tr><th scope="col">Binding</th><th scope="col">Tilbud</th>'
           '<th scope="col">Billigst første år</th><th scope="col">Billigst over 24 mdr.</th></tr></thead><tbody>' +
           "".join(f'<tr><th scope="row">{c["binding_tekst"](bm)}</th><td class="tal">{sum(1 for a in T if (a.get("binding") or 0) == bm)}</td>'
                   f'<td class="tal">{kr(min(a["aar1"] for a in T if (a.get("binding") or 0) == bm))} kr.</td>'
                   f'<td class="tal">{kr(min(_tot(a, 24) for a in T if (a.get("binding") or 0) == bm))} kr.</td></tr>'
                   for bm in sorted({a.get("binding") or 0 for a in T})) +
           '</tbody></table><p class="lille">Over 24 måneder er oprettelse, intropris og normalpris regnet med. Kilde ved hvert tilbud i tabellen ovenfor.</p></section>' +
           '<section><h2>Hvornår binding kan betale sig</h2>' +
           _p("Binding følger ofte med en lav intropris. Regn den samlede pris for bindingsperioden ud, og sammenlign med et "
              "tilbud uden binding over samme antal måneder. På siden om <a href=\"/billigste-fibernet/\">billigste fibernet</a> "
              "kan du trække i en skyder og se prisen over op til 36 måneder.",
              "Flytter du snart, er det tryggere uden binding. Og når du vil videre, viser guiden til at "
              "<a href=\"/skift-fibernet-udbyder/\">skifte fiberselskab</a>, hvordan du undgår at stå uden net.") + "</section>" +
           c["faqblok"](faq, "/fibernet-uden-binding/"))
    lav = min((a.get("intro_pris") or a["pris"]) for a in ub)
    c["shell"](sti="/fibernet-uden-binding/", titel=f"Fibernet uden binding: {len(ub)} tilbud fra {kr(lav)} kr./md.",
               beskrivelse=(f"{len(ub)} fibernet-tilbud uden binding, som du kan opsige løbende. Sammenlignet på pris første år, "
                            "oprettelse og hastighed, med kilde ved hver pris."),
               h1="Fibernet uden binding", krumme="Fibernet uden binding", indhold=ind, faq=faq, js_adr=True)


# ------------------------------------------------------------------ selskaber

def selskaber(c):
    kr, e, T, S = c["kr"], c["e"], c["TILBUD"], c["SELSKABER"]
    kort = []
    for slug, s in sorted(S.items(), key=lambda x: x[1]["navn"].lower()):
        g = [a for a in T if a["udbyder"] == slug]
        if not g:
            continue
        net = s.get("net") or [x["net"] for x in s.get("net_priser", [])]
        nettekst = (f"Skriver selv, at det leverer på {len(net)} net." if len(net) > 1 else
                    f"Leverer på {e(net[0])}." if net else "Har ikke en liste over net på sin side.")
        prov = "Jeg får provision" if s["provision"] else f"Jeg får ikke provision fra {e(s['navn'])}"
        navn = f'<a href="/{slug}-fibernet/">{e(s["navn"])}</a>' if s.get("side") else e(s["navn"])
        kort.append(f"<tr><th scope=\"row\"><span class=\"r-logo\">{c['logo'](slug)}</span> {navn}</th>"
                    f"<td>{len(g)}</td><td class=\"tal\">{kr(min(a['aar1'] for a in g))} kr.</td>"
                    f"<td>{nettekst}</td><td>{prov}</td></tr>")
    uden = "".join(f"<li>{e(u['navn'])}: {e(u['note'])}</li>" for u in c["UDEN_PRIS"])
    ur = []
    for slug, s_ in sorted(S.items(), key=lambda x: x[1]["navn"].lower()):
        g = [a for a in T if a["udbyder"] == slug]
        if not g:
            continue
        eg = c["egenskaber"](min(g, key=lambda a: a["aar1"]))
        ur.append(f'<tr><th scope="row">{e(s_["navn"])}</th><td>{"Ja" if eg["router"] else "Ikke oplyst"}</td>'
                  f'<td>{e(eg["wifi"]) if eg["wifi"] else "Ikke oplyst"}</td><td>{"Ja" if eg["garanti"] else "Ikke oplyst"}</td>'
                  f'<td>{", ".join(c["binding_tekst"](x) for x in sorted({a.get("binding") or 0 for a in g}))}</td></tr>')
    udst_html = ('<section><h2>Router, wifi og binding hos fiberudbyderne</h2>' +
                 _p("Prisen er ikke det eneste, der skiller selskaberne. Tabellen samler, hvad hvert selskab selv skriver om router, "
                    "wifi og garanteret hastighed ved sit billigste tilbud. Står der »Ikke oplyst«, har jeg ikke fundet det på "
                    "selskabets side eller i feedet, og så må du spørge selskabet.") +
                 '<table class="enkel"><caption class="sr">Router, wifi og binding pr. fiberudbyder</caption><thead><tr><th scope="col">Selskab</th>'
                 '<th scope="col">Router med</th><th scope="col">Wifi</th><th scope="col">Garanteret hastighed</th><th scope="col">Binding</th></tr></thead><tbody>' +
                 "".join(ur) + "</tbody></table></section>")
    b_ = c["billigst"](T)
    fq = [("Hvor mange fiberudbydere er der i Danmark?",
           f"I min oversigt er der {len(kort)} selskaber med offentlige fiberpriser og {len(c['UDEN_PRIS'])}, der først viser pris efter et "
           "adresseopslag. Hvor mange du kan vælge imellem, afhænger af nettet på din adresse."),
          ("Hvilken fiberudbyder er billigst?",
           f"Lige nu er {e(b_.get('udbyder_navn') or S[b_['udbyder']]['navn'])} billigst det første år med {kr(b_['aar1'])} kr. i alt. "
           'Se hele listen over <a href="/billigste-fibernet/">billigste fibernet</a>.'),
          ("Kan alle fiberudbydere levere på min adresse?",
           'Nej. Selskaberne lejer sig ind på bestemte net, så det afhænger af, hvem der ejer fiberen hos dig. Brug <a href="/">adressetjekket</a> '
           'og siden om <a href="/fibernet-netejere/">netejere</a>.')]
    ks = (f"{len(kort)} selskaber har fibertilbud med offentlig pris i min oversigt. Tabellen viser antal tilbud, laveste pris "
          "det første år, og hvilke net selskabet selv skriver, at det leverer på.")
    ind = (c["kort_svar"](ks) +
           '<section><h2>Selskaber med fiberpriser</h2><table class="enkel selsk"><thead><tr><th scope="col">Selskab</th>'
           '<th scope="col">Tilbud</th><th scope="col">Fra, første år</th><th scope="col">Net</th><th scope="col">Provision</th>'
           "</tr></thead><tbody>" + "".join(kort) + "</tbody></table></section>" +
           '<section><h2>Sådan er listen lavet</h2>' +
           _p("Et selskab kommer med, når det viser en fiberpris uden adresse på sin egen side, eller når prisen står i "
              "selskabets datafeed. Selskaber, jeg ikke får provision fra, står på lige fod med de andre. "
              "Hvilke selskaber der kan levere på din adresse, afhænger af nettet, og det kan du se på siden om "
              "<a href=\"/fibernet-netejere/\">fibernettenes ejere</a>.",
              f"Disse selskaber viser først fiberpriser efter et adresseopslag og er derfor ikke med i tabellerne:</p><ul>{uden}</ul><p>"
              'Læs om metoden på <a href="/om-siden/">om siden</a>.') + "</section>" + udst_html +
           c["faqblok"](fq, "/fibernet-udbydere/"))
    c["shell"](sti="/fibernet-udbydere/", titel=f"Fibernet udbydere: {len(kort)} selskaber, priser og net",
               beskrivelse=("Alle fibernet udbydere med offentlige priser: antal tilbud, laveste pris første år og de net, "
                            "hver udbyder selv skriver, at den leverer på."),
               h1="Fibernet udbydere", krumme="Fibernet udbydere", indhold=ind, faq=fq)


def selskabssider(c):
    kr, e, T = c["kr"], c["e"], c["TILBUD"]
    tekst = {
        "hiper": ("Hiper viser priser for hvert net på sin bredbåndsside. Det gør det muligt at se, hvad nettet betyder for "
                  "prisen, når kampagnen er slut.",
                  "Hipers fiber har en intropris i de første måneder. Bagefter afhænger prisen af, hvilket net adressen ligger på. Hvem der ejer nettet hos dig, kan du finde via <a href=\"/fibernet-netejere/\">oversigten over netejere</a>."),
        "ewii": ("EWII lejer sig ind på andre netejeres fibernet og skriver på sin prisside, hvilke net det er.",
                 "EWII's fiber har ingen binding og gratis oprettelse ifølge selskabets egen prisside."),
        "waoo": ("Waoo sælger fiber på Fibias net. Priserne på waoo.dk gælder ifølge Waoo produkter udbudt af Fibia.",
                 "Waoo har ingen binding og 0 kr. i oprettelse ifølge selskabets fiberside."),
        "bornfiber": ("BornFiber ejer selv sit fibernet og har åbnet det for andre selskaber. Det er derfor både netejer og "
                      "selskab.",
                      "BornFibers egen liste over gebyrer viser, hvad installation og ekstra gravning koster."),
    }
    titler = {
        "hiper": ("Hiper fibernet: pris pr. net, gebyrer og tilbud", "Hipers fiberpriser for hvert net, fra TDC NET til RAH, plus oprettelse, gravemeter og installation. Aflæst på hiper.dk."),
        "ewii": ("EWII fibernet: priser, net og vilkår", "EWII's fiberpriser uden binding, og de ti net EWII selv skriver, at det leverer på. Aflæst på EWII's prisside."),
        "waoo": ("Waoo fibernet: priser på Fibias net", "Waoo Fiber 100, 500 og 1000 med pris, oprettelse og binding, aflæst på waoo.dk. Priserne gælder Fibias fibernet."),
        "bornfiber": ("BornFiber fibernet: priser, gebyrer og udbydere", "BornFibers fibertilbud, priser for installation og gravning, og de selskaber BornFiber selv nævner på sit net."),
    }
    for slug, s in c["SELSKABER"].items():
        if not s.get("side"):
            continue
        g = [a for a in T if a["udbyder"] == slug]
        b = c["billigst"](g)
        n = s["navn"]
        ks = (f"{e(n)} har {len(g)} fibertilbud i min oversigt. Billigst det første år er {kr(b['ned'])}/{kr(b['op'])} Mbit/s "
              f"til {kr(b['aar1'])} kr. i alt. " + tekst[slug][0])
        dele = [c["kort_svar"](ks), f'<p class="selsk-logo">{c["logo"](slug, 40)}</p>',
                c["tilbudstabel"](g, f"{e(c['gen'](n))} fibertilbud", f"/{slug}-fibernet/", synlige=10)]
        if s.get("net_priser"):
            dele.append(f'<section><h2>{e(c["gen"](n))} pris efter kampagnen, pr. net</h2>'
                        f'<p>Månedspris uden kampagne for hvert net, som {e(n)} selv viser den. Kilde: '
                        f'{c["kilde"](s["net_kilde"]["url"], s["net_kilde"]["url"].split("//")[1])}, aflæst {c["dato"](s["net_kilde"]["aflaest"])}.</p>'
                        '<table class="enkel"><thead><tr><th scope="col">Net</th><th scope="col">100/100 Mbit/s</th>'
                        f'<th scope="col">1000/1000 Mbit/s</th></tr></thead><tbody>{_hiper_raekker(c, s)}</tbody></table></section>')
        elif s.get("net") and not s.get("er_netejer"):
            note = f"<p>{e(s['net_note'])}</p>" if s.get("net_note") else ""
            dele.append(f'<section><h2>Net, {e(n)} leverer på</h2>{note}<ul class="kolonner">' +
                        "".join(f"<li>{e(x)}</li>" for x in s["net"]) +
                        f'</ul><p class="lille">Kilde: {c["kilde"](s["net_kilde"]["url"], s["net_kilde"]["url"].split("//")[1].rstrip("/"))}, '
                        f'aflæst {c["dato"](s["net_kilde"]["aflaest"])}.</p></section>')
        if s.get("er_netejer"):
            nm = next((x for x in c["NETEJERE"] if x["navn"] == "BornFiber"), None)
            if nm and nm.get("egen_liste"):
                l = nm["egen_liste"]
                dele.append('<section><h2>Selskaber på BornFibers net</h2><p>BornFiber nævner disse selskaber på sin side om '
                            'internetudbydere:</p><ul class="kolonner">' +
                            "".join(f"<li>{e(x)}</li>" for x in l["selskaber"]) +
                            f'</ul><p class="lille">Kilde: {c["kilde"](l["url"], "bornfiber.dk/internetudbydere")}, aflæst {c["dato"](l["aflaest"])}.</p></section>')
        if s.get("gebyrer"):
            gb = s["gebyrer"]
            dele.append(f'<section><h2>Gebyrer og tilslutning hos {e(n)}</h2><p>{tekst[slug][1]}</p><table class="enkel"><tbody>' +
                        "".join(f"<tr><th scope=\"row\">{e(a)}</th><td>{e(b_)}</td></tr>" for a, b_ in gb["linjer"]) +
                        f'</tbody></table><p class="lille">Kilde: {c["kilde"](gb["kilde"], gb["kilde"].split("//")[1].rstrip("/"))}, '
                        f'aflæst {c["dato"](gb["aflaest"])}.</p></section>')
        prov = ("Jeg får provision, hvis du bestiller gennem knapperne på siden." if s["provision"] else
                f"Jeg får ikke provision fra {e(n)}. Knapperne er almindelige links.")
        dele.append(f'<p>Vil du se {e(n)} ved siden af de andre, så brug <a href="/billigste-fibernet/">listen over billigste fibernet</a>, '
                    f'hvor du kan sortere efter pris, binding og hastighed. Hvilke net {e(n)} leverer på, står på siden om '
                    f'<a href="/fibernet-netejere/">netejere</a>.</p>')
        dele.append(f'<p class="lille">{prov} <a href="/fibernet-udbydere/">Se alle fiberselskaber</a>.</p>')
        f_ = s.get("fakta") or {}
        bind = sorted({a.get("binding") or 0 for a in g})
        opr = sorted({a.get("oprettelse") or 0 for a in g})
        fq = [(f"Hvad koster {n} fibernet?",
               f"I min oversigt koster {e(n)} fra {kr(min(a.get('intro_pris') or a['pris'] for a in g))} kr./md. Billigst første år er "
               f"{kr(b['ned'])}/{kr(b['op'])} Mbit/s med {kr(b['aar1'])} kr. i alt, og efter kampagnen koster det {kr(b['pris'])} kr./md."),
              (f"Er der binding hos {n}?",
               ("Nej, ingen af " + e(c["gen"](n)) + " tilbud i oversigten har binding." if bind == [0] else
                f"{e(c['gen'](n))} tilbud har {', '.join(c['binding_tekst'](x) for x in bind)} binding. Loftet for privatkunder er 6 måneder, "
                'se <a href="/fibernet-uden-binding/">fibernet uden binding</a>.')),
              (f"Hvad koster oprettelse hos {n}?",
               (f"Oprettelsen koster {kr(opr[0])} kr." if len(opr) == 1 else f"Oprettelsen koster mellem {kr(opr[0])} og {kr(opr[-1])} kr. alt efter tilbud.") +
               (" Gravning og installation kan koste ekstra, se gebyrerne ovenfor." if s.get("gebyrer") else ""))]
        if f_.get("router"):
            fq.append((f"Får jeg en router med fra {n}?", f"{e(n)} skriver: »{e(f_['router'])}«. Aflæst {c['dato'](s['fakta_aflaest'])}."))
        if f_.get("wifi") and not f_.get("router"):
            fq.append((f"Hvilken wifi får jeg hos {n}?", f"{e(n)} skriver: »{e(f_['wifi'])}«. Aflæst {c['dato'](s['fakta_aflaest'])}."))
        if f_.get("opsigelse"):
            fq.append((f"Hvordan opsiger jeg {n} fibernet?", f"Om opsigelse skriver {e(n)}: »{e(f_['opsigelse'])}«."))
        if f_.get("kundeservice"):
            fq.append((f"Hvornår har {n} åben i kundeservice?", f"{e(n)} oplyser: {e(f_['kundeservice'])}."))
        dele.append(c["faqblok"](fq, f"/{slug}-fibernet/", titel=f"Spørgsmål om {e(n)} fibernet"))
        c["shell"](sti=f"/{slug}-fibernet/", titel=titler[slug][0], beskrivelse=titler[slug][1], h1=f"{n} fibernet: priser, net og vilkår",
                   krumme=n, indhold="".join(dele), faq=fq)


def _hiper_raekker(c, s):
    kr, e = c["kr"], c["e"]
    ud = []
    for x in s["net_priser"]:
        p = {(a[0], a[1]): a for a in x["priser"]}

        def celle(k):
            a = p.get(k)
            if not a:
                return "<td>Ikke vist</td>"
            return f"<td class=\"tal\">{'fra ' if a[3] else ''}{kr(a[2])} kr.</td>"
        ud.append(f"<tr><th scope=\"row\">{e(x['net'])}</th>{celle((100, 100))}{celle((1000, 1000))}</tr>")
    return "".join(ud)


# ------------------------------------------------------------------ netejere

def netejere(c):
    e, M = c["e"], c["MATRIX"]
    alle_sel = sorted({s for r in M.values() for s in r}, key=str.lower)
    net = sorted(M, key=lambda n: (-len(M[n]), n.lower()))
    hoved = "".join(f'<th scope="col">{e(s)}</th>' for s in alle_sel)
    rk = []
    for n in net:
        celler = "".join(
            f'<td class="mx-ja" title="Kilde: {e(M[n][s][0])}"><span aria-hidden="true">●</span><span class="sr">Ja</span></td>'
            if s in M[n] else '<td class="mx-nej"><span class="sr">Ikke oplyst</span></td>' for s in alle_sel)
        rk.append(f'<tr><th scope="row">{e(n)}</th>{celler}</tr>')
    kilder = sorted({(v[0], v[1]) for r in M.values() for v in r.values()})
    kildeliste = "".join(f"<li>{c['kilde'](u, u.split('//')[1].rstrip('/'))}, aflæst {c['dato'](d)}</li>" for u, d in kilder)
    fakta = "".join(
        f"<section><h3>{e(n['navn'])}</h3>" + "".join(
            f"<p>{e(f['tekst'])} <span class=\"lille\">Kilde: {c['kilde'](f['kilde'], f['kildenavn'])}</span></p>" for f in n["fakta"])
        + "</section>" for n in c["NETEJERE"] if n["fakta"])
    ks = (f"Netejeren ejer kablet, og selskabet sælger dig internettet. Tabellen viser {len(net)} net og de selskaber, "
          "som selv skriver på deres hjemmeside, at de leverer på nettet. En tom celle betyder, at jeg ikke har fundet det "
          "oplyst, ikke at det er umuligt. Ligger du på et åbent net, kan du <a href=\"/skift-fibernet-udbyder/\">skifte selskab uden nyt kabel</a>.")
    faq = [
        ("Hvordan finder jeg ud af, hvem der ejer nettet på min adresse?",
         "Spørg det selskab, du har i dag, eller slå adressen op i »Find udbyder« på Digitaliseringsstyrelsens tjekditnet.dk, "
         "som viser selskaberne på adressen. Mit adressetjek viser fiberhastigheden, men ikke netejeren."),
        ("Hvad er et åbent fibernet?",
         "Et net, hvor netejeren lejer kablet ud til flere selskaber. Du kan så skifte selskab uden at få gravet nyt kabel. "
         "Sinal skriver fx, at du på deres net frit kan vælge mellem alle udbydere."),
        ("Er prisen den samme på alle net?",
         'Nej. Hiper viser forskellige priser for hvert net. Se <a href="/hiper-fibernet/">Hipers priser pr. net</a>.'),
    ]
    ind = (c["kort_svar"](ks) +
           '<section><h2>Hvem leverer på hvilket net</h2><div class="rul"><table class="matrix"><thead><tr><th scope="col">Net</th>' +
           hoved + "</tr></thead><tbody>" + "".join(rk) + "</tbody></table></div>"
           f"<p class=\"lille\">Bygget ud fra disse sider:</p><ul class=\"lille\">{kildeliste}</ul></section>" +
           "<section><h2>Det ved jeg om de største net</h2>" + fakta + "</section>" +
           c["faqblok"](faq, "/fibernet-netejere/"))
    c["shell"](sti="/fibernet-netejere/", titel="Fibernet netejere: hvem leverer på hvilket net?",
               beskrivelse=("Se hvilke fiberselskaber der selv skriver, at de leverer på TDC NET, Sinal, Fibia, BornFiber og de "
                            "andre net, med kilde for hver oplysning."),
               h1="Netejere: hvem leverer fibernet hvor?", krumme="Fibernet netejere", indhold=ind, faq=faq)


# ------------------------------------------------------------------ få fiber indlagt

def indlagt(c):
    S, e = c["SELSKABER"], c["e"]
    rk = []
    for slug in ("hiper", "bornfiber", "ewii"):
        s = S[slug]
        for a, b in s["gebyrer"]["linjer"]:
            if any(o in a.lower() for o in ("grav", "install", "etabl", "kabeltræk", "aktivering")):
                rk.append(f"<tr><th scope=\"row\">{e(s['navn'])}</th><td>{e(a)}</td><td>{e(b)}</td>"
                          f"<td>{c['kilde'](s['gebyrer']['kilde'], 'aflæst ' + c['dato'](s['gebyrer']['aflaest']))}</td></tr>")
    ks = ("Det afhænger af, hvor langt kablet skal graves, og af selskabet. EWII skriver, at tilslutning op til 30 meter fra vejen "
          "til husmuren er med i prisen. BornFiber tager 1.995 kr. for installation og 625 kr. pr. meter ekstra gravning. "
          "Hiper tager 450 kr. pr. ekstra gravemeter.")
    faq = [
        ("Hvor lang tid tager det at få fiber?",
         "Sinal skriver, at installationen typisk tager mellem 2 og 8 uger, og at en tekniker bruger cirka 2 til 4 timer på "
         "selve dagen. Fastspeed skriver cirka 3 uger og op til 6 uger, hvis tilladelser trækker ud."),
        ("Skal jeg betale, hvis der allerede er fiber i huset?",
         "Ofte mindre. BornFiber tager 495 kr. for at aktivere en eksisterende installation."),
        ("Hvad hvis der er mere end 30 meter til vejen?",
         "EWII skriver, at de første 30 meter fra vejen til husmuren er med i prisen. Ud over det tager Hiper 450 kr. og "
         "BornFiber 625 kr. pr. ekstra meter ifølge deres egne gebyrlister."),
    ]
    ind = (c["kort_svar"](ks) +
           '<section><h2>Priser på tilslutning, fra selskabernes egne sider</h2><table class="enkel"><thead><tr>'
           '<th scope="col">Selskab</th><th scope="col">Ydelse</th><th scope="col">Pris</th><th scope="col">Kilde</th></tr></thead><tbody>' +
           "".join(rk) + "</tbody></table></section>" +
           '<section><h2>Sådan foregår det</h2><ol class="trin">'
           "<li><strong>Tjek adressen.</strong> Brug <a href=\"/\">adressetjekket på forsiden</a>, så du ved, om der udbydes fiber.</li>"
           "<li><strong>Bestil hos et selskab.</strong> Selskabet bestiller tilslutningen hos <a href=\"/fibernet-netejere/\">netejeren</a>.</li>"
           "<li><strong>Gravning og fiberboks.</strong> Kablet føres ind, og en fiberboks sættes op indendørs.</li>"
           "<li><strong>Router og opstart.</strong> Selskabet sender eller sætter router op.</li></ol>"
           "<p>Spørg selskabet om pris for gravning, hvis der er langt fra vejen til huset. Både Hiper og BornFiber tager betaling "
           "pr. meter ud over det, der er med i prisen. Kan du ikke få fiber på adressen endnu, så se "
           "<a href=\"/kan-ikke-faa-fibernet/\">hvad du kan gøre i stedet</a>.</p></section>" +
           c["faqblok"](faq, "/faa-fibernet-indlagt/"))
    c["shell"](sti="/faa-fibernet-indlagt/", titel="Få fibernet indlagt: pris pr. meter og ventetid",
               beskrivelse=("Hvad koster det at få fibernet indlagt? Priser fra EWII, BornFiber og Hiper på installation, gravning pr. meter og "
                            "fiberboks. Plus hvor lang tid det typisk tager."),
               h1="Få fibernet indlagt: pris og ventetid", krumme="Få fibernet indlagt", indhold=ind, faq=faq)


# ------------------------------------------------------------------ kan ikke få fiber

PULJE_PM = "https://via.ritzau.dk/pressemeddelelse/15336917/bredbandspulje-giver-tilskud-til-hurtigere-internet-pa-364-adresser-i-hele-landet?publisherId=2869389"
PULJE_AABEN = "https://via.ritzau.dk/pressemeddelelse/15105489/sog-tilskud-til-hurtigere-internet-nu?publisherId=13560587"
PULJE_SIDE = "https://digst.dk/tele/bredbaandsudrulning/bredbaandspuljen/"


def kan_ikke(c):
    kr, e = c["kr"], c["e"]
    D = c["DAEKNING"]
    alt_html = ""
    if D:
        t = D["tot"]; A = t["adresser"]
        rk = [("Fibernet", t["fiber"]), ("Kabel-tv-net (coax)", t["kabel"]), ("Kobber (xDSL)", t["xdsl"]),
              ("Fast trådløst bredbånd", t["fwa"]), ("Mobilt bredbånd (4G/5G)", t["mobil"])]
        alt_html = ('<section><h2>Alternativer til fibernet, og hvor mange adresser der kan få dem</h2>' +
                    _p(f"Tallene er fra Bredbåndskortlægningen og dækker {kr(A)} adresser. En adresse tæller med, hvis mindst ét selskab "
                       "har indberettet, at det kan levere den teknologi dér. Mobilt bredbånd står som dækket overalt i kortlægningen, "
                       "men hastigheden indendørs afhænger af afstanden til masten.") +
                    '<table class="enkel"><caption class="sr">Andel af danske adresser pr. bredbåndsteknologi</caption><thead><tr><th scope="col">Teknologi</th>'
                    '<th scope="col">Adresser</th><th scope="col">Andel</th></tr></thead><tbody>' +
                    "".join(f'<tr><th scope="row">{n}</th><td class="tal">{kr(v)}</td><td class="tal">{c["pct"](v, A)} %</td></tr>' for n, v in rk) +
                    f'<tr><th scope="row">Ingen fast forbindelse</th><td class="tal">{kr(t["ingen_fast"])}</td><td class="tal">{c["pct"](t["ingen_fast"], A)} %</td></tr>'
                    '</tbody></table><p class="lille">»Ingen fast forbindelse« er adresser uden fiber, kabel-tv-net og kobber. '
                    'Se også <a href="/#daekning">dækningen pr. postnummer og kommune</a>.</p></section>')
    pulje_html = ('<section><h2>Tilskud fra Bredbåndspuljen</h2>' +
                  _p("Staten giver hvert år tilskud til at få hurtigt internet til adresser med dårlig dækning, som ligger langt fra "
                     "eksisterende net. Pengene søges gennem et bredbåndsselskab, og ansøgningen skal underskrives af den, der ejer adressen.",
                     "I 2026 var der 25 mio. kr. i puljen, og omkring 5.700 adresser kunne søge. Fristen var 30. oktober 2026. "
                     "Digitaliseringsstyrelsen modtog 368 ansøgninger og gav tilsagn til 364 adresser for i alt 25.586.164 kr. (" +
                     c["kilde"](PULJE_PM, "pressemeddelelse via Ritzau") + ", " + c["kilde"](PULJE_AABEN, "åbning af puljen") + ").",
                     "Regler og nye runder står på " + c["kilde"](PULJE_SIDE, "digst.dk/bredbaandspuljen") +
                     ". Spørg et lokalt bredbåndsselskab, om din adresse kan komme med.") + "</section>")
    ks = ("Viser <a href=\"/\">adressetjekket</a> ingen fiber, så spørg <a href=\"/fibernet-netejere/\">netejeren i området</a>, om der er planer om at grave. Kan du ikke vente, "
          "findes der kabel-tv-net og 5G-internet nogle steder, men de har andre hastigheder end fiber.")
    faq = [
        ("Kan jeg selv betale for at få fiber?",
         "Det kan du ofte spørge netejeren om. Prisen afhænger af afstanden, og selskaberne tager betaling pr. meter gravning. "
         'Se eksempler på <a href="/faa-fibernet-indlagt/">få fiber indlagt</a>.'),
        ("Kan jeg få tilskud til at få fiber?",
         "Ligger adressen langt fra andet net og har dårlig dækning, kan den måske få tilskud fra Bredbåndspuljen. I 2026 fik 364 adresser tilsagn. "
         "Ansøgningen sendes sammen med et bredbåndsselskab."),
        ("Er adressetjekket altid rigtigt?",
         "Det bygger på de hastigheder, selskaberne har indberettet til Digitaliseringsstyrelsen. Mangler din adresse, eller "
         "ser tallet forkert ud, så slå den op på tjekditnet.dk og spørg selskabet."),
    ]
    ind = (c["kort_svar"](ks) +
           '<section><h2>Tre ting du kan gøre</h2><ol class="trin">'
           '<li><strong>Slå adressen op hos Digitaliseringsstyrelsen.</strong> '
           + c["kilde"]("https://tjekditnet.dk/", "Tjekditnet.dk") +
           ' viser, hvilke selskaber der udbyder bredbånd på adressen.</li>'
           "<li><strong>Spørg netejeren.</strong> Spørg, om området står på en plan for udrulning, og hvad en tilslutning koster. Se <a href=\"/faa-fibernet-indlagt/\">priser på at få fibernet indlagt</a>.</li>"
           "<li><strong>Find en løsning i mellemtiden.</strong> Fastspeed skriver fx, at 5G-internet er en mulighed, hvis du ikke har "
           "adgang til fiber eller kabel-tv-net. Vil du se kabel og 5G ved siden af hinanden for din adresse, så brug "
           f'<a href="{e(c["SITE"]["soestersider"]["bredbaand"])}" rel="noopener">bredbaandoverblik.dk</a>, som jeg også står bag.</li></ol></section>' +
           alt_html + pulje_html +
           '<section><h2>Adresser uden fiber</h2>' +
           _p('Digitaliseringsstyrelsen udgiver hvert år lister over de adresser, der mangler højhastighedsbredbånd. Listerne ligger '
              'under dataudtræk på ' + c["kilde"]("https://tjekditnet.dk/", "tjekditnet.dk") + ".") + "</section>" +
           c["faqblok"](faq, "/kan-ikke-faa-fibernet/"))
    c["shell"](sti="/kan-ikke-faa-fibernet/", titel="Kan du ikke få fibernet? 3 ting du kan gøre",
               beskrivelse=("Intet fibernet på adressen? Se hvordan du tjekker data, spørger netejeren og finder en løsning, "
                            "mens du venter på et fibernet."),
               h1="Kan du ikke få fibernet på adressen?", krumme="Kan ikke få fibernet", indhold=ind, faq=faq)


# ------------------------------------------------------------------ skift

def skift(c):
    kr, e, T = c["kr"], c["e"], c["TILBUD"]
    rk = []
    for s_ in sorted(c["SELSKABER"].values(), key=lambda x: x["navn"].lower()):
        g = [a for a in T if a["udbyder"] == s_["slug"]]
        if not g:
            continue
        f_ = s_.get("fakta") or {}
        bind = sorted({a.get("binding") or 0 for a in g})
        opr = sorted({a.get("oprettelse") or 0 for a in g})
        opr_t = f"{kr(opr[0])} kr." if len(opr) == 1 else f"{kr(opr[0])}–{kr(opr[-1])} kr."
        kl = (f' <span class="lille">({c["kilde"](s_["fakta_url"], "kilde")}, {c["kort_dato"](s_["fakta_aflaest"])})</span>'
              if f_.get("opsigelse") and s_.get("fakta_url") else "")
        navn = f'<a href="/{s_["slug"]}-fibernet/">{e(s_["navn"])}</a>' if s_.get("side") else e(s_["navn"])
        rk.append(f'<tr><th scope="row">{navn}</th><td>{", ".join(c["binding_tekst"](b) for b in bind)}</td>'
                  f'<td>{e(f_["opsigelse"]) if f_.get("opsigelse") else "Ikke oplyst"}{kl}</td><td class="tal">{opr_t}</td></tr>')
    opsig_html = ('<section><h2>Binding, opsigelse og oprettelse pr. selskab</h2>' +
                  _p("Når du skifter, betaler du oprettelse hos det nye selskab og eventuelt resten af bindingen hos det gamle. Tabellen viser "
                     "begge dele for de selskaber, jeg har priser fra. Opsigelsesvarslet står kun, hvor selskabet selv skriver det på sin side.") +
                  '<table class="enkel"><caption class="sr">Binding, opsigelse og oprettelse hos fiberselskaberne</caption><thead><tr>'
                  '<th scope="col">Selskab</th><th scope="col">Binding</th><th scope="col">Opsigelse</th><th scope="col">Oprettelse</th></tr></thead><tbody>' +
                  "".join(rk) + '</tbody></table></section>')
    ks = ("Ligger din adresse på et <a href=\"/fibernet-netejere/\">åbent fibernet</a>, kan du skifte selskab uden nyt kabel. Bestil hos det nye selskab, og tjek "
          "om du har binding hos det gamle. Fastspeed skriver fx, at de kan opsige dit gamle abonnement for dig.")
    faq = [
        ("Skal fiberboksen skiftes, når jeg skifter selskab?",
         "Sinal skriver, at du ikke behøver at skifte fiberteknologien igen, når den først er installeret. Routeren kan "
         "derimod komme fra det nye selskab."),
        ("Kan jeg selv vælge fiberudbyder?",
         'Ja, hvis adressen ligger på et åbent fibernet. Så kan du vælge mellem de selskaber, der sælger på nettet. Hvem der sælger hvor, '
         'står på siden om <a href="/fibernet-netejere/">netejere</a>.'),
        ("Hvad koster det at skifte?",
         "Det afhænger af oprettelsen hos det nye selskab og en eventuel binding hos det gamle. Oprettelse står ved hvert "
         'tilbud på <a href="/">forsiden</a>.'),
    ]
    ind = (c["kort_svar"](ks) +
           '<section><h2>Sådan skifter du</h2><ol class="trin">'
           "<li><strong>Find din bindingsdato.</strong> Den står i din ordrebekræftelse eller på din konto hos selskabet.</li>"
           '<li><strong>Sammenlign tilbud.</strong> Se <a href="/billigste-fibernet/">billigste fiber</a>, og læg mærke til nettet.</li>'
           "<li><strong>Bestil hos det nye selskab.</strong> Nogle selskaber, fx Fastspeed, tilbyder at opsige det gamle abonnement i bestillingen.</li>"
           "<li><strong>Send gammelt udstyr retur.</strong> Både Hiper og BornFiber har gebyrer for udstyr, der ikke kommer retur.</li>"
           "</ol></section>" +
           opsig_html +
           '<section><h2>Opsigelse hos selskaberne</h2>' +
           _p("EWII skriver, at fiber kan opsiges med en måneds varsel og ikke har binding. Waoo skriver det samme om varslet.",
              'Selskaber med intropris har ofte binding i kampagneperioden. Se <a href="/fibernet-uden-binding/">fiber uden binding</a>.') +
           "</section>" + c["faqblok"](faq, "/skift-fibernet-udbyder/"))
    c["shell"](sti="/skift-fibernet-udbyder/", titel="Skift fibernet udbyder uden nyt kabel",
               beskrivelse=("Sådan skifter du fibernet udbyder på et åbent net: binding, opsigelse, udstyr og hvad det koster at "
                            "skifte, med eksempler fra selskaberne."),
               h1="Skift fibernet udbyder", krumme="Skift fibernet udbyder", indhold=ind, faq=faq)


# ------------------------------------------------------------------ mbit

def mbit(c):
    kr, e, T = c["kr"], c["e"], c["TILBUD"]
    rk, forskelle = [], []
    for slug in sorted({a["udbyder"] for a in T}):
        g = sorted([a for a in T if a["udbyder"] == slug], key=lambda a: a["ned"])
        if len(g) < 2:
            continue
        forskelle.append(g[-1]["pris"] - g[0]["pris"])
        n = c["SELSKABER"][slug]["navn"]
        rk.append(f"<tr><th scope=\"row\">{e(n)}</th><td>" +
                  "<br>".join(f"{kr(a['ned'])}/{kr(a['op'])} Mbit/s: {kr(a['pris'])} kr./md." for a in g) +
                  f"</td><td class=\"tal\">{kr(g[-1]['pris'] - g[0]['pris'])} kr./md.</td></tr>")
    def _tid(gb, mbit):
        sek = gb * 8000 / mbit
        if sek < 90:
            return f"{sek:.0f} sek."
        if sek < 5400:
            return f"{sek / 60:.0f} min."
        return f"{int(sek // 3600)} t. {int(sek % 3600 // 60)} min."
    hast = sorted({a["ned"] for a in T})
    dl_html = ('<section><h2>Så lang tid tager en download ved hver hastighed</h2>' +
               _p("Tabellen viser den teoretiske tid ved fuld hastighed over kabel. En gigabyte er 8.000 megabit, så tiden er filens "
                  "størrelse i megabit delt med hastigheden. Over wifi og på travle servere går det langsommere, men forholdet mellem "
                  "hastighederne holder. Fordi fiber som regel er lige hurtig begge veje, gælder tallene også, når du sender filer.") +
               '<table class="enkel"><caption class="sr">Downloadtid for filer ved forskellige fiberhastigheder</caption><thead><tr><th scope="col">Filstørrelse</th>' +
               "".join(f'<th scope="col">{kr(h)} Mbit/s</th>' for h in hast) + "</tr></thead><tbody>" +
               "".join(f'<tr><th scope="row">{gb} GB</th>' + "".join(f'<td class="tal">{_tid(gb, h)}</td>' for h in hast) + "</tr>"
                       for gb in (1, 10, 50, 100)) +
               f'</tbody></table><p class="lille">Hastighederne er dem, der findes i de {len(T)} tilbud på siden.</p></section>')
    ks = ("EWII skriver, at 100 Mbit/s typisk er nok til mail, browsing og streaming på et par enheder ad gangen, og at "
          "1000 Mbit/s giver mere luft, når flere streamer, spiller eller arbejder hjemmefra samtidig. Hos selskaberne med "
          f"flere hastigheder koster den højeste mellem {kr(min(forskelle))} og {kr(max(forskelle))} kr. mere om måneden "
          "end den laveste, når kampagnen er slut.")
    faq = [
        ("Får jeg altid den hastighed, jeg betaler for?",
         "Ikke altid. BornFiber skriver fx »garanteret 900/900« ved sit 1000 Mbit-produkt."),
        ("Hvor lang tid tager det at hente 10 GB på fibernet?",
         f"Ved 1.000 Mbit/s tager det i teorien omkring {_tid(10, 1000)}, og ved 100 Mbit/s omkring {_tid(10, 100)}. Tallene gælder fuld hastighed over kabel."),
        ("Hvorfor er upload lige så hurtig som download på fiber?",
         "Fiber sælges oftest med samme hastighed begge veje, fx 1000/1000 Mbit/s. Det hjælper, når du sender store filer "
         "eller holder videomøder."),
    ]
    ind = (c["kort_svar"](ks) +
           '<section><h2>Prisforskel mellem hastigheder hos samme selskab</h2><table class="enkel"><thead><tr>'
           '<th scope="col">Selskab</th><th scope="col">Hastigheder og normalpris</th><th scope="col">Forskel</th></tr></thead><tbody>' +
           "".join(rk) + "</tbody></table><p class=\"lille\">Normalpris uden kampagne. Kilde ved hvert tilbud på "
           '<a href="/">forsiden</a>.</p></section>' +
           dl_html +
           '<section><h2>Sådan vælger du</h2>' +
           _p("Tæl, hvor mange der bruger nettet samtidig i de travleste timer. Én person med streaming og mail har sjældent brug "
              "for det samme som en familie med fire skærme og hjemmearbejde.",
              "Er prisforskellen lille, kan den højeste hastighed give ro i flere år. Er den stor, kan du starte lavt og opgradere "
              "senere. EWII skriver fx, at op- og nedgradering ikke koster gebyr. Lige nu er det billigste tilbud på 1.000 Mbit/s "
              "faktisk billigere end det billigste på 100 Mbit/s det første år, se <a href=\"/billigste-fibernet/#viden-hastighed\">sammenligningen pr. hastighed</a>.") + "</section>" +
           c["faqblok"](faq, "/fibernet-hastighed/"))
    c["shell"](sti="/fibernet-hastighed/", titel="Fibernet hastighed: 100, 500 eller 1000 Mbit/s?",
               beskrivelse=("100, 500 eller 1000 Mbit/s? Se hvad selskaberne selv anbefaler, og hvad den højere hastighed "
                            "koster ekstra om måneden hos hvert selskab."),
               h1="Hvor hurtigt fibernet har du brug for?", krumme="Fibernet hastighed", indhold=ind, faq=faq)


# ------------------------------------------------------------------ om siden

def om_siden(c):
    S, e, T = c["SITE"], c["e"], c["TILBUD"]
    prov = ", ".join(sorted(s["navn"] for s in c["SELSKABER"].values() if s["provision"]))
    uprov = ", ".join(sorted(s["navn"] for s in c["SELSKABER"].values() if not s["provision"]))
    n_feed = sum(1 for a in T if not a.get("kilde_url"))
    n_hand = len(T) - n_feed
    ks = (f"Fibernetoverblik sammenligner kun fibernet. Siden drives af {e(S['ejer'])} gennem {e(S['firma'])}, CVR {S['cvr']}. "
          "Priserne kommer fra udbydernes datafeed og egne prissider, og hver pris står med kilde og dato.")
    # Ændringslog: prisændringer fra de daglige målinger og aktive rettelser af feedet. Kun de 8 nyeste fra de sidste 90 dage.
    import datetime as _dt
    kr, SL = c["kr"], c["SELSKABER"]
    graense = (c["I_DAG"] - _dt.timedelta(days=90)).isoformat()
    log = []
    for a in T:
        ae = c["aendringer"](a["id"])
        n_ = f'{a.get("udbyder_navn") or SL[a["udbyder"]]["navn"]} ({a["navn"]})'
        for i in range(1, len(ae)):
            d, (p_, it, md) = ae[i]; (pp, pit, pmd) = ae[i - 1][1]
            if d < graense:
                continue
            dele = []
            if p_ != pp:
                dele.append(f"{kr(p_)} kr./md. efter kampagnen, før {kr(pp)} kr.")
            if (it or 0) != (pit or 0) or md != pmd:
                dele.append(f"ny kampagne med {kr(it)} kr. i {md} mdr." if it else "kampagnen er slut")
            log.append((d, f"<li><time datetime=\"{d}\">{c['kort_dato'](d)}</time> Ny pris hos {e(n_)}: {', '.join(dele).rstrip('.')}.</li>"))
    for r in c["MANUEL"].get("rettelser", []):
        n_ = SL.get(r["udbyder"], {}).get("navn", r["udbyder"])
        log.append((r["aflaest"], f"<li><time datetime=\"{r['aflaest']}\">{c['kort_dato'](r['aflaest'])}</time> Rettet efter {e(r['kilde'])}: "
                                  f"{e(n_)}: {e(r.get('note', ''))} {c['kilde'](r['url'], 'Se kilden')}.</li>"))
    log.sort(key=lambda x: x[0], reverse=True)
    log_html = ""
    if log:
        log_html = ('<section id="aendringslog"><h2>Seneste rettelser og prisændringer</h2>'
                    '<details class="log"><summary class="log-s">Vis de ' + str(min(8, len(log))) + ' seneste</summary><ul>' +
                    "".join(x[1] for x in log[:8]) + '</ul><p class="lille">Listen viser højst de 8 nyeste fra de sidste 90 dage. '
                    "En rettelse står med datoen for seneste tjek af selskabets egen side.</p></details></section>")
    ind = (c["kort_svar"](ks) +
           '<section id="emil"><h2>Hvem står bag</h2>' +
           f'<p class="om-foto"><img src="/assets/billeder/emil-rostgaard-320.webp" width="160" height="160" alt="{e(S["ejer"])}" decoding="async"></p>' +
           _p(f"{e(S['ejer'])} ejer {e(S['firma'])} (CVR {S['cvr']}) og driver også telemobil.dk, der sammenligner "
              "mobilabonnementer. Fibernetoverblik bygger på samme system og de samme regler for kilder og annoncer.",
              f"Har du spørgsmål til en pris, eller har du fundet en fejl, så skriv til {e(S['kontakt'])} med et link til "
              "udbyderens egen side.") +
           f'<p><a href="{c["LINKEDIN"]}" rel="me noopener">{e(S["ejer"])} på LinkedIn</a></p></section>' +
           log_html +
           '<section id="metode"><h2>Sådan arbejder jeg</h2><ol class="trin">'
           f"<li><strong>Datafeed.</strong> {n_feed} af de {len(T)} tilbud kommer fra udbydernes eget datafeed hos Adtraction. "
           f"Feedet hentes to gange i døgnet, senest {c['dato'](c['FEED']['hentet'])}.</li>"
           f"<li><strong>Aflæst i hånden.</strong> {n_hand} tilbud er aflæst på udbydernes egne prissider, fordi de ikke er i feedet, "
           "eller fordi feedet ikke passer med siden. Hver aflæsning har en dato og en udløbsdato.</li>"
           "<li><strong>Natlig kontrol.</strong> En robot åbner hver nat de sider, priserne er aflæst på, og tjekker, at hastighed og "
           "pris stadig står sammen. Står de der, forlænges prisen med 14 dage. Står de der ikke, retter robotten intet, men "
           "skriver en afvigelse, som jeg læser. En pris, der ikke bliver bekræftet, forsvinder af sig selv.</li>"
           "<li><strong>Første år i alt.</strong> Intropris i kampagnemånederne, normalpris resten af året og oprettelse lægges "
           "sammen. Listerne sorteres efter det tal.</li>"
           f"<li><strong>Adressetjek.</strong> Hastigheden pr. adresse kommer fra {e(S['bbk']['kilde'])}, som dækker "
           f"{str(S['bbk']['adresser_mio']).replace('.', ',')} mio. adresser. Opslaget sker i din browser.</li>"
           "<li><strong>Netejere.</strong> Hvem der leverer på hvilket net, bygger kun på det, udbyderne og netejerne selv "
           "skriver på deres sider. Hver oplysning har et link.</li></ol></section>" +
           '<section id="regler"><h2>Redaktionelle regler</h2><ul>'
           "<li>Kun dokumenterede fakta. Kan en pris, en hastighed eller en dækning ikke dokumenteres, står den ikke på siden.</li>"
           "<li>Primære kilder: udbydernes og netejernes egne sider, Digitaliseringsstyrelsen og pressemeddelelser.</li>"
           "<li>Ingen links til andre sammenligningssider, ingen opfundne anmeldelser og ingen stjerner.</li>"
           "<li>Rækkefølgen er altid efter pris. Kun når to tilbud koster præcis det samme, står tilbuddet med provision først. Udbydere uden provision er med i alle lister.</li>"
           "<li>Fejl rettes, så snart de er dokumenteret, og datoen ved prisen ændres.</li></ul></section>" +
           '<section id="annoncer"><h2>Sådan tjener siden penge</h2>' +
           _p(f"Jeg får provision, når du bestiller gennem et annoncelink fra {e(prov)}. Knapperne er markeret som annoncelinks.",
              f"Jeg får ikke provision fra {e(uprov)}. De står alligevel i tabellerne, med et almindeligt link.",
              "Provisionen betyder ikke noget for rækkefølgen eller for, hvad der står om en udbyder.") + "</section>" +
           '<section><h2>Det tager siden ikke med</h2>' +
           _p("Udbydere, der kun viser priser efter et adresseopslag, er ikke i tabellerne, fordi prisen ikke kan aflæses uden en "
              "bestemt adresse. Erhvervsprodukter, tv-pakker og 5G-internet er heller ikke med.") + "</section>")
    c["shell"](sti="/om-siden/", titel="Om Fibernetoverblik: metode, kilder og annoncer",
               beskrivelse=("Hvem der står bag Fibernetoverblik, hvor priserne kommer fra, hvordan de kontrolleres hver nat, "
                            "og hvilke udbydere siden får provision fra."),
               h1="Om Fibernetoverblik", krumme="Om siden", indhold=ind,
               ekstra_ld=[{"@context": "https://schema.org", "@type": "AboutPage", "url": c["BASE"] + "/om-siden/",
                           "mainEntity": {"@type": "Person", "name": S["ejer"], "worksFor": {"@type": "Organization", "name": S["firma"]}}}])


def privatliv(c):
    S, e = c["SITE"], c["e"]
    api = ("Når du vælger en adresse, sender din browser adressens id til min server, som spørger Digitaliseringsstyrelsen, "
           "hvilke selskaber der udbyder fiber dér. Svaret gemmes på serveren i højst 7 dage, så samme adresse ikke slås op "
           "igen. Vi gemmer ikke din IP-adresse sammen med opslaget." if S.get("tjekditnet_api") else
           "Adresseopslaget sker i din browser. Vi sender ikke adressen videre.")
    ind = (c["kort_svar"]("Siden sætter ingen cookies og bruger ingen statistik- eller reklameværktøjer. Klikker du på et "
                          "annoncelink, kan selskabet og Adtraction sætte cookies på deres egne sider.") +
           "<section><h2>Hvem er vi</h2>" +
           _p(f"{e(S['firma'])} ved {e(S['ejer'])}, CVR {S['cvr']}. Kontakt: {e(S['kontakt'])}.") + "</section>" +
           "<section><h2>Adressetjekket</h2>" + _p(api) + "</section>" +
           "<section><h2>Annoncelinks</h2>" +
           _p("Annoncelinks går gennem Adtraction, som registrerer klikket, så vi kan få provision. Adtractions egen "
              "privatlivspolitik gælder for det.") + "</section>" +
           "<section><h2>Serverlog</h2>" +
           _p("Webhotellet logger teknisk som alle webservere, fx tidspunkt og den side, der blev hentet. Vi bruger ikke loggen "
              "til at genkende besøgende.") + "</section>")
    c["shell"](sti="/privatliv/", titel="Privatlivspolitik og cookies | Fibernetoverblik",
               beskrivelse=("Fibernetoverblik sætter ingen cookies. Her står, hvad der sker med adressen i adressetjekket, "
                            "og hvad annoncelinks gør."),
               h1="Privatliv og cookies", krumme="Privatliv", indhold=ind)


def side404(c):
    c["shell"](sti="/404.html", titel="Siden findes ikke | Fibernetoverblik",
               beskrivelse="Siden findes ikke. Gå til forsiden og sammenlign fibernet på din adresse, eller brug menuen øverst.",
               h1="Siden findes ikke", krumme="Siden findes ikke", noindex=True,
               indhold='<p>Adressen findes ikke på sitet. <a href="/">Gå til forsiden</a>.</p>')
