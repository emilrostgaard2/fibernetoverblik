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
    ks = (f"Skriv din adresse, så ser du fiberhastigheden dér og de tilbud, der passer. Lige nu er {e(navn_b)} "
          f"{kr(b['ned'])}/{kr(b['op'])} Mbit/s billigst med {kr(b['aar1'])} kr. for hele første år.")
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
    faq = [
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
    ind = (c["vinderkort"]() +
           c["tilbudstabel"](T, "Alle fibernet-tilbud, efter pris første år", "/", synlige=7) +
           '<div class="to">'
           '<section class="boks-hvid"><h2>Fiberpriser pr. hastighed</h2><p>Det billigste tilbud for hver hastighed, regnet som '
           'samlet pris for de første 12 måneder.</p><table class="enkel"><thead><tr><th scope="col">Hastighed</th>'
           '<th scope="col">Billigst</th><th scope="col">Første år</th><th scope="col">Tilbud</th></tr></thead><tbody>' + "".join(rk) +
           '</tbody></table><p><a class="lnk" href="/fibernet-hastighed/">Hvor mange Mbit har du brug for?</a></p></section>'
           '<section class="boks-hvid"><h2>Hvem leverer på dit fibernet?</h2><p>Kablet ejes af en netejer, og selskabet lejer sig ind. '
           'Et udsnit af, hvad selskaberne selv oplyser:</p><table class="matrix lille-mx">' + mx +
           f'</table><p><a class="lnk" href="/fibernet-netejere/">Se alle {len(M)} net og selskaber</a></p></section>'
           '<section class="boks-hvid"><h2>Hvad koster det at få fiber indlagt?</h2><p>Hos EWII er gravning op til 30 meter med i '
           'prisen. Skal der graves længere, koster hver ekstra meter 450 kr. hos Hiper og 625 kr. hos BornFiber.</p>'
           '<p><a class="lnk" href="/faa-fibernet-indlagt/">Priser og ventetid for tilslutning</a></p></section>'
           '<section class="boks-hvid"><h2>Skift fiberselskab uden nyt kabel</h2><p>Ligger du på et åbent net, behøver du ikke '
           'ny installation. Det nye selskab overtager forbindelsen, og du sender det gamle udstyr retur.</p>'
           '<p><a class="lnk" href="/skift-fibernet-udbyder/">Sådan skifter du</a></p></section></div>' +
           (f'<section class="boks-hvid"><h2>Udbydere uden offentlige fibernet-priser</h2><p>Nogle selskaber viser først en pris, '
            f'når du har skrevet din adresse på deres side. De står derfor ikke i tabellen:</p><ul>{uden}</ul></section>' if uden else "") +
           '<section class="boks-hvid metode"><h2>Sådan finder jeg priserne</h2>' +
           _p(f"{sum(1 for a in T if not a.get('kilde_url'))} af tilbuddene kommer fra udbydernes datafeed, senest hentet {hentet}. "
              f"Resten er aflæst på udbydernes egne prissider og kontrolleres af en robot hver nat. Under hver pris står, hvor den "
              'kommer fra. Læs hele <a href="/om-siden/#metode">metoden</a> og de <a href="/om-siden/#regler">redaktionelle regler</a>.') +
           "</section>" +
           c["faqblok"](faq, "/") +
           '<nav class="genveje" aria-label="Populære sider">'
           '<a href="/billigste-fibernet/">Billigste fibernet<span>Første år og efter kampagnen</span></a>'
           f'<a href="/fibernet-uden-binding/">Fibernet uden binding<span>{ub} tilbud du kan opsige løbende</span></a>'
           '<a href="/hiper-fibernet/">Hiper fibernet<span>Priser for hvert net</span></a>'
           '<a href="/kan-ikke-faa-fibernet/">Kan du ikke få fibernet?<span>Det kan du gøre</span></a></nav>')
    hero = c["adressetjek"]("Find det billigste <em>fibernet</em> på din adresse", ks)
    c["shell"](sti="/", titel=f"Fibernet: sammenlign priser på din adresse ({c['maaned']()})",
               beskrivelse=(f"Se hvor hurtigt fibernet du kan få på din adresse, og sammenlign {len(T)} tilbud fra {n_s} "
                            f"udbydere. Billigst lige nu: {kr(b['aar1'])} kr. for hele første år."),
               h1="Find det billigste fibernet på din adresse", krumme="Forside", indhold=ind, faq=faq, js_adr=True, hero=hero)


# ------------------------------------------------------------------ billigste

def billigste(c):
    kr, e, T = c["kr"], c["e"], c["TILBUD"]
    efter = sorted(T, key=lambda a: (a["pris"], -a["ned"]))
    rk = []
    for ned in sorted({a["ned"] for a in T}):
        g = [a for a in T if a["ned"] == ned]
        b = min(g, key=lambda a: a["aar1"])
        n = b.get("udbyder_navn") or c["SELSKABER"][b["udbyder"]]["navn"]
        rk.append(f"<tr><th scope=\"row\">{kr(ned)} Mbit/s</th><td>{e(n)}</td><td class=\"tal\">{kr(b['aar1'])} kr.</td>"
                  f"<td>{len(g)}</td></tr>")
    b1 = c["billigst"](T)
    b2 = efter[0]
    n1 = b1.get("udbyder_navn") or c["SELSKABER"][b1["udbyder"]]["navn"]
    n2 = b2.get("udbyder_navn") or c["SELSKABER"][b2["udbyder"]]["navn"]
    ks = (f"Det billigste første år er {e(n1)} {kr(b1['ned'])}/{kr(b1['op'])} Mbit/s til {kr(b1['aar1'])} kr. i alt. "
          f"Ser du kun på prisen efter kampagnen, er {e(n2)} {kr(b2['ned'])}/{kr(b2['op'])} Mbit/s billigst med "
          f"{kr(b2['pris'])} kr./md. Det er ikke nødvendigvis samme tilbud, og derfor står begge lister her.")
    faq = [
        ("Skal jeg vælge den laveste intropris?",
         "Kun hvis du regner med at skifte, når kampagnen slutter. Bliver du hos selskabet i flere år, betyder normalprisen "
         "mest. Tabellen nederst er sorteret efter netop den."),
        ("Hvad koster fiber om måneden efter kampagnen?",
         f"I tabellen ligger normalpriserne mellem {kr(min(a['pris'] for a in T))} og {kr(max(a['pris'] for a in T))} kr./md. "
         "Hos Hiper afhænger prisen af nettet på adressen."),
    ]
    ind = (c["kort_svar"](ks) +
           '<section><h2>Billigst første år pr. hastighed</h2><table class="enkel"><thead><tr><th scope="col">Hastighed</th>'
           '<th scope="col">Billigste selskab</th><th scope="col">Første år</th><th scope="col">Tilbud i alt</th></tr></thead><tbody>' +
           "".join(rk) + "</tbody></table></section>" +
           c["tilbudstabel"](T, "Billigst det første år", "/billigste-fibernet/", synlige=5,
                             undertekst="Intropris, normalpris og oprettelse lagt sammen for 12 måneder.") +
           c["tilbudstabel"](efter, "Billigst, når kampagnen er slut", "/billigste-fibernet/", synlige=5,
                             undertekst="Sorteret efter månedsprisen efter introperioden.") +
           '<section><h2>Når kampagnen udløber</h2>' +
           _p("Et selskab må gerne tage en lav pris i nogle måneder og en højere bagefter. Det står i bestillingen, men det er "
              "let at overse. Skriv datoen ned, når du bestiller, så du kan vurdere at skifte, før normalprisen begynder.",
              'Har du binding, skal den være slut, før du kan skifte uden at betale. Se <a href="/fibernet-uden-binding/">fiber '
              'uden binding</a>, hvis du vil kunne skifte med en måneds varsel.') + "</section>" +
           c["faqblok"](faq, "/billigste-fibernet/"))
    lav = min((a.get("intro_pris") or a["pris"]) for a in T)
    c["shell"](sti="/billigste-fibernet/", titel=f"Billigste fibernet {c['maaned']()}: fra {kr(lav)} kr./md.",
               beskrivelse=(f"De billigste fibernet-tilbud lige nu, fra {kr(lav)} kr./md. og {kr(b1['aar1'])} kr. for hele første "
                            "år. Sorteret efter pris i alt og efter pris, når kampagnen er slut."),
               h1=f"Billigste fibernet i {c['maaned']()}", krumme="Billigste fibernet", indhold=ind, faq=faq)


# ------------------------------------------------------------------ uden binding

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
        ("Er fiber uden binding dyrere?",
         f"Ikke altid. Det billigste tilbud uden binding koster {kr(b['aar1'])} kr. det første år. Sammenlign med "
         'tabellen på <a href="/billigste-fibernet/">billigste fiber</a>.'),
    ]
    ind = (c["kort_svar"](ks) +
           c["tilbudstabel"](ub, "Fibertilbud uden binding", "/fibernet-uden-binding/") +
           '<section><h2>Hvornår binding kan betale sig</h2>' +
           _p("Binding følger ofte med en lav intropris. Regn den samlede pris for bindingsperioden ud, og sammenlign med et "
              "tilbud uden binding over samme antal måneder.",
              "Flytter du snart, er det tryggere uden binding.") + "</section>" +
           c["faqblok"](faq, "/fibernet-uden-binding/"))
    lav = min((a.get("intro_pris") or a["pris"]) for a in ub)
    c["shell"](sti="/fibernet-uden-binding/", titel=f"Fibernet uden binding: {len(ub)} tilbud fra {kr(lav)} kr./md.",
               beskrivelse=(f"{len(ub)} fibernet-tilbud uden binding, som du kan opsige løbende. Sammenlignet på pris første år, "
                            "oprettelse og hastighed, med kilde ved hver pris."),
               h1="Fibernet uden binding", krumme="Fibernet uden binding", indhold=ind, faq=faq)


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
    ks = (f"{len(kort)} selskaber har fibertilbud med offentlig pris i min oversigt. Tabellen viser antal tilbud, laveste pris "
          "det første år, og hvilke net selskabet selv skriver, at det leverer på.")
    ind = (c["kort_svar"](ks) +
           '<section><h2>Selskaber med fiberpriser</h2><table class="enkel selsk"><thead><tr><th scope="col">Selskab</th>'
           '<th scope="col">Tilbud</th><th scope="col">Fra, første år</th><th scope="col">Net</th><th scope="col">Provision</th>'
           "</tr></thead><tbody>" + "".join(kort) + "</tbody></table></section>" +
           '<section><h2>Sådan er listen lavet</h2>' +
           _p("Et selskab kommer med, når det viser en fiberpris uden adresse på sin egen side, eller når prisen står i "
              "selskabets datafeed. Selskaber, jeg ikke får provision fra, står på lige fod med de andre.",
              f"Disse selskaber viser først fiberpriser efter et adresseopslag og er derfor ikke med i tabellerne:</p><ul>{uden}</ul><p>"
              'Læs om metoden på <a href="/om-siden/">om siden</a>.') + "</section>")
    c["shell"](sti="/fibernet-udbydere/", titel=f"Fibernet udbydere: {len(kort)} selskaber, priser og net",
               beskrivelse=("Alle fibernet udbydere med offentlige priser: antal tilbud, laveste pris første år og de net, "
                            "hver udbyder selv skriver, at den leverer på."),
               h1="Fibernet udbydere", krumme="Fibernet udbydere", indhold=ind)


def selskabssider(c):
    kr, e, T = c["kr"], c["e"], c["TILBUD"]
    tekst = {
        "hiper": ("Hiper viser priser for hvert net på sin bredbåndsside. Det gør det muligt at se, hvad nettet betyder for "
                  "prisen, når kampagnen er slut.",
                  "Hipers fiber har en intropris i de første måneder. Bagefter afhænger prisen af, hvilket net adressen ligger på."),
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
        dele.append(f'<p class="lille">{prov} <a href="/fibernet-udbydere/">Se alle fiberselskaber</a>.</p>')
        c["shell"](sti=f"/{slug}-fibernet/", titel=titler[slug][0], beskrivelse=titler[slug][1], h1=f"{n} fibernet",
                   krumme=n, indhold="".join(dele))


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
          "oplyst, ikke at det er umuligt.")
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
           "<li><strong>Tjek adressen.</strong> Brug adressetjekket på forsiden, så du ved, om der udbydes fiber.</li>"
           "<li><strong>Bestil hos et selskab.</strong> Selskabet bestiller tilslutningen hos netejeren.</li>"
           "<li><strong>Gravning og fiberboks.</strong> Kablet føres ind, og en fiberboks sættes op indendørs.</li>"
           "<li><strong>Router og opstart.</strong> Selskabet sender eller sætter router op.</li></ol>"
           "<p>Spørg selskabet om pris for gravning, hvis der er langt fra vejen til huset. Både Hiper og BornFiber tager betaling "
           "pr. meter ud over det, der er med i prisen.</p></section>" +
           c["faqblok"](faq, "/faa-fibernet-indlagt/"))
    c["shell"](sti="/faa-fibernet-indlagt/", titel="Få fibernet indlagt: pris pr. meter og ventetid",
               beskrivelse=("Hvad koster det at få fibernet indlagt? Priser fra EWII, BornFiber og Hiper på installation, gravning pr. meter og "
                            "fiberboks. Plus hvor lang tid det typisk tager."),
               h1="Få fibernet indlagt: pris og ventetid", krumme="Få fibernet indlagt", indhold=ind, faq=faq)


# ------------------------------------------------------------------ kan ikke få fiber

def kan_ikke(c):
    ks = ("Viser adressetjekket ingen fiber, så spørg netejeren i området, om der er planer om at grave. Kan du ikke vente, "
          "findes der kabel-tv-net og 5G-internet nogle steder, men de har andre hastigheder end fiber.")
    faq = [
        ("Kan jeg selv betale for at få fiber?",
         "Det kan du ofte spørge netejeren om. Prisen afhænger af afstanden, og selskaberne tager betaling pr. meter gravning. "
         'Se eksempler på <a href="/faa-fibernet-indlagt/">få fiber indlagt</a>.'),
        ("Er adressetjekket altid rigtigt?",
         "Det bygger på de hastigheder, selskaberne har indberettet til Digitaliseringsstyrelsen. Mangler din adresse, eller "
         "ser tallet forkert ud, så slå den op på tjekditnet.dk og spørg selskabet."),
    ]
    ind = (c["kort_svar"](ks) +
           '<section><h2>Tre ting du kan gøre</h2><ol class="trin">'
           '<li><strong>Slå adressen op hos Digitaliseringsstyrelsen.</strong> '
           + c["kilde"]("https://tjekditnet.dk/", "Tjekditnet.dk") +
           ' viser, hvilke selskaber der udbyder bredbånd på adressen.</li>'
           "<li><strong>Spørg netejeren.</strong> Spørg, om området står på en plan for udrulning, og hvad en tilslutning koster.</li>"
           "<li><strong>Find en løsning i mellemtiden.</strong> Fastspeed skriver fx, at 5G-internet er en mulighed, hvis du ikke har "
           "adgang til fiber eller kabel-tv-net.</li></ol></section>" +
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
    ks = ("Ligger din adresse på et åbent fibernet, kan du skifte selskab uden nyt kabel. Bestil hos det nye selskab, og tjek "
          "om du har binding hos det gamle. Fastspeed skriver fx, at de kan opsige dit gamle abonnement for dig.")
    faq = [
        ("Skal fiberboksen skiftes, når jeg skifter selskab?",
         "Sinal skriver, at du ikke behøver at skifte fiberteknologien igen, når den først er installeret. Routeren kan "
         "derimod komme fra det nye selskab."),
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
    ks = ("EWII skriver, at 100 Mbit/s typisk er nok til mail, browsing og streaming på et par enheder ad gangen, og at "
          "1000 Mbit/s giver mere luft, når flere streamer, spiller eller arbejder hjemmefra samtidig. Hos selskaberne med "
          f"flere hastigheder koster den højeste mellem {kr(min(forskelle))} og {kr(max(forskelle))} kr. mere om måneden "
          "end den laveste, når kampagnen er slut.")
    faq = [
        ("Får jeg altid den hastighed, jeg betaler for?",
         "Ikke altid. BornFiber skriver fx »garanteret 900/900« ved sit 1000 Mbit-produkt."),
        ("Hvorfor er upload lige så hurtig som download på fiber?",
         "Fiber sælges oftest med samme hastighed begge veje, fx 1000/1000 Mbit/s. Det hjælper, når du sender store filer "
         "eller holder videomøder."),
    ]
    ind = (c["kort_svar"](ks) +
           '<section><h2>Prisforskel mellem hastigheder hos samme selskab</h2><table class="enkel"><thead><tr>'
           '<th scope="col">Selskab</th><th scope="col">Hastigheder og normalpris</th><th scope="col">Forskel</th></tr></thead><tbody>' +
           "".join(rk) + "</tbody></table><p class=\"lille\">Normalpris uden kampagne. Kilde ved hvert tilbud på "
           '<a href="/">forsiden</a>.</p></section>' +
           '<section><h2>Sådan vælger du</h2>' +
           _p("Tæl, hvor mange der bruger nettet samtidig i de travleste timer. Én person med streaming og mail har sjældent brug "
              "for det samme som en familie med fire skærme og hjemmearbejde.",
              "Er prisforskellen lille, kan den højeste hastighed give ro i flere år. Er den stor, kan du starte lavt og opgradere "
              "senere. EWII skriver fx, at op- og nedgradering ikke koster gebyr.") + "</section>" +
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
    ind = (c["kort_svar"](ks) +
           '<section id="emil"><h2>Hvem står bag</h2>' +
           _p(f"{e(S['ejer'])} ejer {e(S['firma'])} (CVR {S['cvr']}) og driver også telemobil.dk, der sammenligner "
              "mobilabonnementer. Fibernetoverblik bygger på samme system og de samme regler for kilder og annoncer.",
              f"Har du spørgsmål til en pris, eller har du fundet en fejl, så skriv til {e(S['kontakt'])} med et link til "
              "udbyderens egen side.") + "</section>" +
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
           "<li>Rækkefølgen er altid efter pris. Den kan ikke købes, og udbydere uden provision står på lige fod.</li>"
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
