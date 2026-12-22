#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bygger fibernetoverblik.dk som statiske HTML-sider.

    python3 _build/bredbaand.py   # henter fibertilbud fra Adtraction (kræver kanal-id)
    python3 _build/build.py       # bygger alle sider, sitemap, robots, .htaccess
    python3 _build/validate.py    # skal sige "Validering OK" før upload

Samme motor som telemobil.dk: data i data/, tekst og skabelon i _build/,
færdig HTML i roden. Alle tilbud står i HTML'en fra start.
"""
import datetime as dt
import hashlib
import html
import json
import os
import re
import struct
import sys

ROD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tekster as T  # noqa: E402


def laes(navn):
    with open(os.path.join(ROD, "data", navn), encoding="utf-8") as f:
        return json.load(f)


SITE = laes("site.json")
DOM = SITE["domaene"]
BASE = f"https://{DOM}"
I_DAG = dt.date.today()
I_DAG_ISO = I_DAG.isoformat()

MDR = ["januar", "februar", "marts", "april", "maj", "juni", "juli", "august",
       "september", "oktober", "november", "december"]


def maaned():
    return f"{MDR[I_DAG.month - 1]} {I_DAG.year}"


def dato(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day}. {MDR[d.month - 1]} {d.year}"


def e(t):
    return html.escape(str(t), quote=True)


def gen(navn):
    return navn + "'" if navn[-1].lower() in "sxz" else navn + "s"


def kr(n):
    return f"{int(round(n)):,}".replace(",", ".")


# ---------------------------------------------------------------- data

SELSKABER = {s["slug"]: s for s in laes("selskaber.json")["selskaber"]}
UDEN_PRIS = laes("selskaber.json").get("uden_offentlig_pris", [])
NETEJERE = laes("netejere.json")["netejere"]
FEED = laes("bredbaand.json")
MANUEL = laes("manuelle_priser.json")


def indlaes_tilbud():
    """Feedets fibertilbud + håndaflæste tilbud + rettelser. Udløbne poster tæller ikke."""
    ud = []
    for a in FEED.get("abonnementer", []):
        if a.get("teknologi") != "fiber":
            continue
        a = dict(a)
        sel = SELSKABER.get(a["udbyder"], {})
        a["udbyder_navn"] = sel.get("navn", a["udbyder_navn"])
        a["provision"] = sel.get("provision", True)
        if sel.get("feed_note"):
            a["betingelse"] = sel["feed_note"]
        a["kilde_tekst"] = f"Pris fra {gen(a['udbyder_navn'])} datafeed hos Adtraction, hentet {dato(FEED['hentet'])}"
        a["kilde_url"] = None
        ud.append(a)
    for r in MANUEL.get("rettelser", []):
        if I_DAG_ISO > r["udloeber"]:
            continue
        for a in ud:
            if a["udbyder"] == r["udbyder"] and all(a.get(k) == v for k, v in r["match"].items()):
                if all(a.get(k) == v for k, v in r["saet"].items()):
                    continue
                a.update(r["saet"])
                a["kilde_tekst"] = f"Pris aflæst på {r['kilde']} {dato(r['aflaest'])}"
                a["kilde_url"] = r["url"]
    for t in MANUEL.get("tilbud", []):
        if I_DAG_ISO > t["udloeber"]:
            continue
        a = {k: v for k, v in t.items() if k not in ("robot_tekst",)}
        a["kilde_tekst"] = f"Pris aflæst på {t['kilde']} {dato(t['aflaest'])}"
        a["kilde_url"] = t["url"]
        ud.append(a)
    for a in ud:
        m = min(a.get("intro_mdr") or 0, 12) if a.get("intro_pris") else 0
        a["aar1"] = (a["intro_pris"] or 0) * m + a["pris"] * (12 - m) + (a.get("oprettelse") or 0)
        m6 = min(a.get("intro_mdr") or 0, 6) if a.get("intro_pris") else 0
        a["mdr6"] = (a["intro_pris"] or 0) * m6 + a["pris"] * (6 - m6) + (a.get("oprettelse") or 0)
    ud.sort(key=lambda a: (a["aar1"], 0 if a.get("provision", True) else 1, a["udbyder"], -a["ned"]))
    return ud


TILBUD = indlaes_tilbud()


def opdater_historik():
    """Skriver dagens fiberpriser fra feedet ind i data/prishistorik.json (én måling pr. dag)."""
    sti = os.path.join(ROD, "data", "prishistorik.json")
    try:
        h = json.load(open(sti, encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        h = {"maalinger": []}
    dato_feed = FEED.get("hentet")
    if dato_feed and not any(m["dato"] == dato_feed for m in h["maalinger"]):
        h["maalinger"].append({"dato": dato_feed, "priser": {
            a["id"]: {"pris": a["pris"], "intro": a.get("intro_pris"), "mdr": a.get("intro_mdr") or 0, "udbyder": a["udbyder"]}
            for a in FEED.get("abonnementer", []) if a.get("teknologi") == "fiber"}})
        h["maalinger"].sort(key=lambda m: m["dato"])
        json.dump(h, open(sti, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return h


HIST = opdater_historik()


def aendringer(tid):
    """[(dato, (pris, intro, mdr))] hver gang tilbuddets pris ændrede sig."""
    ud = []
    for m in HIST["maalinger"]:
        v = m["priser"].get(tid)
        if not v:
            continue
        t = (v["pris"], v.get("intro"), v.get("mdr") or 0)
        if not ud or ud[-1][1] != t:
            ud.append((m["dato"], t))
    return ud


def kort_dato(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day}. {MDR[d.month - 1][:3]}."


def historik_tekst(a):
    ae = aendringer(a.get("id", ""))
    if not ae:
        return ""
    if len(ae) == 1:
        return f"Prisen har ikke ændret sig siden {kort_dato(ae[0][0])}"
    d, (p, i, m) = ae[-1]
    pp = ae[-2][1][0]
    if p != pp:
        return f"Normalprisen ændret {kort_dato(d)} fra {kr(pp)} til {kr(p)} kr./md."
    return f"Kampagnen ændret {kort_dato(d)}"


def aar1_hist(v):
    m = min(v.get("mdr") or 0, 12) if v.get("intro") else 0
    return (v.get("intro") or 0) * m + v["pris"] * (12 - m)


def historik_maerke(a):
    """Mærke og lille graf ud fra de daglige målinger. Kun når feedets seneste pris er den, der vises."""
    tid = a.get("id", "")
    serie = [(m["dato"], m["priser"][tid]) for m in HIST["maalinger"] if tid in m["priser"]]
    if len(serie) < 5 or serie[-1][1]["pris"] != a["pris"] or (serie[-1][1].get("intro") or 0) != (a.get("intro_pris") or 0):
        return ""
    ys = [aar1_hist(v) for _, v in serie]
    nu, lo, hi = ys[-1], min(ys), max(ys)
    if lo == hi:
        kl, t = "n", f"Uændret siden {kort_dato(serie[0][0])}"
    elif nu == lo:
        kl, t = "g", f"Laveste pris siden {kort_dato(serie[0][0])}"
    else:
        d = max(serie[i][0] for i in range(len(ys)) if ys[i] == lo)
        kl, t = "r", f"{kr(nu - lo)} kr. dyrere end {kort_dato(d)}"
    W, H = 70, 18
    sp = hi - lo or 1
    pts = " ".join(f"{i * W / (len(ys) - 1):.1f},{H - 3 - (y - lo) * (H - 6) / sp:.1f}" for i, y in enumerate(ys))
    farve = {"g": "#0f766e", "n": "#7b928e", "r": "#c2410c"}[kl]
    return (f'<span class="hm hm-{kl}"><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true">'
            f'<polyline points="{pts}" fill="none" stroke="{farve}" stroke-width="2"/></svg>{t}</span>')


def mindstepris(a):
    b = a.get("binding") or 0
    if not b:
        return None
    m = min(a.get("intro_mdr") or 0, b) if a.get("intro_pris") else 0
    return (a.get("intro_pris") or 0) * m + a["pris"] * (b - m) + (a.get("oprettelse") or 0)


def egenskaber(a):
    s = SELSKABER.get(a["udbyder"], {})
    f = s.get("fakta", {})
    ford = " ".join(a.get("fordele") or []).lower()
    router = f.get("router") or next((x for x in a.get("fordele") or [] if "router" in x.lower()), "")
    wifi = f.get("wifi") or ("Wifi 6" if "wifi 6" in ford else "")
    garanti = next((x for x in a.get("fordele") or [] if x.lower().startswith("garanteret")), "")
    return {"router": router, "wifi": wifi, "garanti": garanti, "f": f, "s": s}


def detaljer(a):
    g = egenskaber(a)
    f, s = g["f"], g["s"]
    io = lambda x: e(x) if x else '<span class="io">Ikke oplyst</span>'
    mp = mindstepris(a)
    def t24():
        m = min(a.get("intro_mdr") or 0, 24) if a.get("intro_pris") else 0
        return (a.get("intro_pris") or 0) * m + a["pris"] * (24 - m) + (a.get("oprettelse") or 0)
    ppm = f"{a['pris'] / a['ned']:.2f}".replace(".", ",")
    kol = [
        ("Pris", [("Pris i bindingsperioden med oprettelse" if mp is not None else "Binding",
                   f"{kr(mp)} kr." if mp is not None else "Ingen, du betaler kun for de måneder, du har det"),
                  ("Pris pr. Mbit efter kampagnen", f"{ppm} kr."), ("Over 24 mdr. i alt", f"{kr(t24())} kr."),
                  ("Efter kampagnen", f"{kr(a['pris'])} kr./md.")]),
        ("Udstyr", [("Router", io(g["router"])), ("Wifi", io(g["wifi"])), ("Ekstra wifi", io(f.get("ekstra_wifi")))]),
        ("Kontrakt", [("Binding", f"{a['binding']} mdr." if a.get("binding") else "Ingen"), ("Opsigelse", io(f.get("opsigelse"))),
                      ("Oprettelse", f"{kr(a.get('oprettelse') or 0)} kr."), ("Fast IP", io(f.get("fast_ip")))]),
        ("Levering og hjælp", [("Hastighed op og ned", f"{kr(a['ned'])}/{kr(a['op'])} Mbit/s"), ("Garanti", io(g["garanti"])),
                               ("Levering", io(f.get("levering"))), ("Kundeservice", io(f.get("kundeservice") or (("Telefon " + f["telefon"]) if f.get("telefon") else "")))]),
    ]
    m_ = min(a.get("intro_mdr") or 0, 24) if a.get("intro_pris") else 0
    fb = (f'<div class="det-fb"><p class="det-h">Sådan fordeler 24 måneder sig</p>{fordeling_bar(a)}'
          f'<p class="det-fb-l"><span><i class="fb-opr"></i>Oprettelse {kr(a.get("oprettelse") or 0)} kr.</span>'
          + (f'<span><i class="fb-kamp"></i>{m_} mdr. à {kr(a["intro_pris"])} kr. = {kr(a["intro_pris"] * m_)} kr.</span>' if m_ else "")
          + f'<span><i class="fb-norm"></i>{24 - m_} mdr. à {kr(a["pris"])} kr. = {kr(a["pris"] * (24 - m_))} kr.</span>'
          f'<span><b>I alt {kr(t24())} kr.</b></span></p></div>')
    html = fb + "".join(f'<div><p class="det-h">{h}</p><dl>' + "".join(f"<dt>{k}</dt><dd>{v if k in ('Router','Wifi','Ekstra wifi','Opsigelse','Fast IP','Garanti','Levering','Kundeservice') else e(v)}</dd>" for k, v in l) + "</dl></div>" for h, l in kol)
    geb = s.get("gebyrer") or {}
    if geb.get("linjer"):
        html += ('<div class="det-geb"><p class="det-h">Gebyrer hos ' + e(s.get("navn", "")) + "</p><ul>" +
                 "".join(f"<li>{e(n)}: <b>{e(v)}</b></li>" for n, v in geb["linjer"][:5]) +
                 f'</ul><small>{kilde(geb["kilde"], "Kilde")}, aflæst {dato(geb["aflaest"])}. Gebyrer kan være fraveget i en kampagne.</small></div>')
    kl = [e(a["kilde_tekst"])]
    if s.get("fakta_url"):
        kl.append(f'{kilde(s["fakta_url"], s["fakta_url"].split("/")[2].replace("www.", ""))} aflæst {dato(s["fakta_aflaest"])}')
    html += f'<p class="det-k">Kilder: {" og ".join(kl)}. Står et felt som »Ikke oplyst«, har selskabet ikke skrevet det på sin side.</p>'
    return html


def kampagne_slut(a):
    if not a.get("intro_pris"):
        return ""
    m = I_DAG.month - 1 + a["intro_mdr"]
    return f"Bestiller du i dag, gælder introprisen til omkring {MDR[m % 12]} {I_DAG.year + m // 12}"


def kampagne_slut_kort(a):
    if not a.get("intro_pris"):
        return "Ingen kampagne"
    m = I_DAG.month - 1 + a["intro_mdr"]
    return f"Ca. {MDR[m % 12]} {I_DAG.year + m // 12}"


SELSKABER_MED_TILBUD = sorted({a["udbyder"] for a in TILBUD})


def logo_str(fil):
    """Bredde ved 22 px højde, læst fra filen selv, så <img> får faste mål."""
    sti = os.path.join(ROD, "assets", "logo", fil)
    if fil.endswith(".svg"):
        s = open(sti, encoding="utf-8").read(600)
        m = re.search(r'viewBox="[\d.\-]+ [\d.\-]+ ([\d.]+) ([\d.]+)"', s)
        w, h = float(m.group(1)), float(m.group(2))
    else:
        b = open(sti, "rb").read(64)
        if b[12:16] == b"VP8X":
            w = int.from_bytes(b[24:27], "little") + 1
            h = int.from_bytes(b[27:30], "little") + 1
        elif b[12:16] == b"VP8 ":
            w, h = struct.unpack("<HH", b[26:30])
            w, h = w & 0x3FFF, h & 0x3FFF
        else:
            w, h = 100, 22
    return round(22 * w / h)


def logo(slug, hoejde=22):
    s = SELSKABER.get(slug)
    if not s:
        return ""
    hoejde = round(hoejde * s.get("logo_skala", 1))
    b = round(logo_str(s["logo"]) * hoejde / 22)
    return (f'<img class="logo" src="/assets/logo/{s["logo"]}" alt="{e(s["navn"])}" '
            f'width="{b}" height="{hoejde}" loading="lazy" decoding="async">')


# ---------------------------------------------------------------- byggesten

def filversion(rel):
    with open(os.path.join(ROD, rel), "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


NAV = [
    ("/", "Sammenlign"),
    ("/billigste-fibernet/", "Billigste fibernet"),
    ("/fibernet-uden-binding/", "Uden binding"),
    ("/fibernet-udbydere/", "Udbydere"),
    ("/fibernet-netejere/", "Netejere"),
    ("/faa-fibernet-indlagt/", "Få fibernet"),
    ("/fibernet-hastighed/", "Hastighed"),
]

FOD = [
    ("Sammenlign", [("/", "Alle fibernet-tilbud"), ("/billigste-fibernet/", "Billigste fibernet"),
                    ("/fibernet-uden-binding/", "Fibernet uden binding"), ("/fibernet-hastighed/", "Fibernet hastighed")]),
    ("Udbydere og net", [("/fibernet-udbydere/", "Fibernet udbydere"), ("/fibernet-netejere/", "Netejere"),
                          ("/hiper-fibernet/", "Hiper fibernet"), ("/ewii-fibernet/", "EWII fibernet"), ("/waoo-fibernet/", "Waoo fibernet"),
                          ("/bornfiber-fibernet/", "BornFiber fibernet")]),
    ("Guides", [("/faa-fibernet-indlagt/", "Få fibernet indlagt"), ("/skift-fibernet-udbyder/", "Skift fibernet udbyder"),
                ("/kan-ikke-faa-fibernet/", "Kan du ikke få fibernet?")]),
    ("Om", [("/om-siden/", "Om siden og metode"), ("/om-siden/#annoncer", "Annonceoplysning"),
            ("/privatliv/", "Privatliv og cookies")]),
]

SIDER = []        # (sti, titel) til sitemap
SIDE_HASH = {}    # sti -> hash af indhold, til lastmod
FAQ_SET = {}


def header(sti):
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if h == sti else ""}>{e(t)}</a>' for h, t in NAV)
    return f"""<header class="top">
 <div class="w top-in">
  <a class="mærke" href="/" aria-label="Fibernetoverblik, forsiden"><svg class="mærke-ikon" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" fill="#0f766e"/><circle cx="28" cy="28" r="14" fill="none" stroke="#fff" stroke-width="5.5"/><path d="M38.5 38.5L50 50" stroke="#fff" stroke-width="6" stroke-linecap="round"/><path d="M20 30c4 0 6-6 10-6 3 0 4 4 7 4" stroke="#ff8a5c" stroke-width="4" fill="none" stroke-linecap="round"/></svg><span class="mærke-t">fibernet<span>overblik</span></span></a>
  <button type="button" class="menu-knap" aria-expanded="false" aria-controls="hovedmenu"><span class="menu-ik" aria-hidden="true"></span>Menu</button>
  <nav class="nav" id="hovedmenu" aria-label="Hovedmenu">{links}</nav>
 </div>
</header>"""


def soester(noegle):
    """Link til en af ejerens egne søstersider. Bruges kun i forfatterboksen på forsiden."""
    u = SITE["soestersider"][noegle]
    return f'<a href="{e(u)}" rel="noopener">{e(u.split("//")[1].strip("/"))}</a>'


def footer():
    kol = "".join(
        f'<div><p class="fod-h">{e(o)}</p><ul>' +
        "".join(f'<li><a href="{h}">{e(t)}</a></li>' for h, t in l) + "</ul></div>"
        for o, l in FOD)
    return f"""<footer class="fod" data-fast>
 <div class="w fod-in"><div class="fod-om"><p class="mærke mærke-lys"><svg class="mærke-ikon" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" fill="#0f766e"/><circle cx="28" cy="28" r="14" fill="none" stroke="#fff" stroke-width="5.5"/><path d="M38.5 38.5L50 50" stroke="#fff" stroke-width="6" stroke-linecap="round"/><path d="M20 30c4 0 6-6 10-6 3 0 4 4 7 4" stroke="#ff8a5c" stroke-width="4" fill="none" stroke-linecap="round"/></svg><span class="mærke-t">fibernet<span>overblik</span></span></p><p>Sammenligner kun fibernet. {e(SITE['navn'])} drives af {e(SITE['firma'])}, {cvr_link()}. Jeg får provision fra nogle af selskaberne, og det står ved hvert tilbud.</p></div>{kol}</div>
</footer>"""


def figur(navn, alt):
    """Illustration i fuld bredde. Ligger under folden, så den lazy-loades og ikke påvirker LCP."""
    return (f'<figure class="illu"><img src="/assets/billeder/{navn}-1344.webp" '
            f'srcset="/assets/billeder/{navn}-720.webp 720w, /assets/billeder/{navn}-1344.webp 1344w" '
            f'sizes="(max-width: 1180px) 100vw, 1140px" width="1344" height="756" alt="{e(alt)}" loading="lazy" decoding="async"></figure>')


def kort_svar(tekst):
    return f'<div class="kort-svar"><p><strong>Kort svar:</strong> {tekst}</p></div>'


FAQ_TITEL = {"/": "Spørgsmål om fibernet", "/billigste-fibernet/": "Spørgsmål om billigt fibernet",
             "/fibernet-uden-binding/": "Spørgsmål om fibernet uden binding", "/fibernet-udbydere/": "Spørgsmål om fiberudbydere",
             "/fibernet-hastighed/": "Spørgsmål om hastighed på fibernet", "/fibernet-netejere/": "Spørgsmål om fibernet og netejere",
             "/faa-fibernet-indlagt/": "Spørgsmål om at få fibernet indlagt", "/kan-ikke-faa-fibernet/": "Spørgsmål, når du ikke kan få fibernet",
             "/skift-fibernet-udbyder/": "Spørgsmål om at skifte fiberudbyder"}


def faqblok(spm, sti, titel=None):
    FAQ_SET[sti] = [q for q, _ in spm]
    pkt = "".join(f'<details class="faq-p"><summary>{e(q)}</summary><div>{a}</div></details>' for q, a in spm)
    return f'<section class="faq" id="faq"><h2>{titel or FAQ_TITEL.get(sti, "Spørgsmål og svar")}</h2>{pkt}</section>'


def faq_jsonld(spm):
    return {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
                       for q, a in spm]}


def kilde(url, navn):
    return f'<a href="{e(url)}" rel="noopener" target="_blank">{e(navn)}</a>'


def annonce(orden="pris det første år"):
    return ('<p class="annonce" data-fast>Annonceoplysning: Nogle knapper er annoncelinks, og jeg får provision, '
            f'hvis du bestiller gennem dem. Rækkefølgen er efter {orden}. Koster to tilbud det samme, står det, jeg får provision fra, først. '
            '<a href="/om-siden/#annoncer">Sådan tjener siden penge</a></p>')


def binding_tekst(m):
    return "Ingen" if not m else f"{m} mdr."


MAKS_AAR = max([a["aar1"] for a in TILBUD] or [1])


def _billigst(f):
    l = [a for a in TILBUD if f(a)]
    return min(l, key=lambda a: (a["aar1"], 0 if a.get("provision", True) else 1)) if l else None


BILLIGST = _billigst(lambda a: True)
BILLIGST_UB = _billigst(lambda a: not a.get("binding"))


def tot_mdr(a, n):
    """Samlet pris over n måneder: oprettelse + intropris i introperioden + normalpris resten."""
    m = min(a.get("intro_mdr") or 0, n) if a.get("intro_pris") else 0
    return (a.get("oprettelse") or 0) + (a.get("intro_pris") or 0) * m + a["pris"] * (n - m)


B24 = min((tot_mdr(a, 24) for a in TILBUD), default=0)


def pris_maerker(a):
    """Mærker regnet ud af tallene: stigning efter kampagnen, fast pris og billigst over 24 mdr."""
    ud = []
    if a.get("intro_pris"):
        st = round((a["pris"] - a["intro_pris"]) / a["intro_pris"] * 100)
        ud.append(f'<span class="r-tag {"r-tag-op" if st >= 100 else "r-tag-mid"}" title="Fra {kr(a["intro_pris"])} til {kr(a["pris"])} kr./md.">'
                  f'+{st} % efter {a["intro_mdr"]} mdr.</span>')
    else:
        ud.append('<span class="r-tag r-tag-fast">Samme pris hele vejen</span>')
    if tot_mdr(a, 24) == B24:
        ud.append('<span class="r-tag r-tag-24">Billigst over 24 mdr.</span>')
    return '<span class="r-tags">' + "".join(ud) + "</span>"


def fordeling_bar(a, n=24, maks=None):
    """Søjle: oprettelse, kampagnemåneder og normalpris over n måneder."""
    m = min(a.get("intro_mdr") or 0, n) if a.get("intro_pris") else 0
    dele = [("opr", "Oprettelse", a.get("oprettelse") or 0), ("kamp", f"{m} kampagnemåneder", (a.get("intro_pris") or 0) * m),
            ("norm", f"{n - m} måneder til normalpris", a["pris"] * (n - m))]
    t = sum(v for _, _, v in dele); maks = maks or t
    seg = "".join(f'<i class="fb-{k}" style="width:{100 * v / maks:.2f}%" title="{e(nn)}: {kr(v)} kr."></i>' for k, nn, v in dele if v)
    return f'<span class="fb" role="img" aria-label="{e(", ".join(f"{nn} {kr(v)} kr." for _, nn, v in dele if v))}">{seg}</span>'



def knap_html(a, kort=False):
    s = SELSKABER.get(a["udbyder"], {})
    navn = a.get("udbyder_navn") or s.get("navn", a["udbyder"])
    if a.get("provision", True):
        return (f'<a class="knap" href="{e(a["link"])}" rel="sponsored nofollow noopener" target="_blank" '
                f'data-ud="{e(a["udbyder"])}">Se tilbud</a>' + ("" if kort else "<small>Annoncelink</small>"))
    return (f'<a class="knap knap-alm" href="{e(a["link"])}" rel="noopener" target="_blank">Gå til {e(navn)}</a>'
            + ("" if kort else f"<small>Jeg får ikke provision fra {e(navn)}</small>"))


def tilbudsraekke(a, skjult=False):
    s = SELSKABER.get(a["udbyder"], {})
    navn = a.get("udbyder_navn") or s.get("navn", a["udbyder"])
    if a.get("intro_pris"):
        pris = f'{kr(a["intro_pris"])} kr./md. i {a["intro_mdr"]} mdr., derefter {kr(a["pris"])} kr./md'
    else:
        pris = f'{kr(a["pris"])} kr./md., fast pris'
    lg = logo(a["udbyder"]) or f"<b>{e(navn)}</b>"
    side = (f'<a href="/{a["udbyder"]}-fibernet/" aria-label="{e(navn)}, om selskabet">{lg}</a>' if s.get("side")
            else f'<span aria-label="{e(navn)}">{lg}</span>')
    maerke = ""
    if a is BILLIGST or a["aar1"] == BILLIGST["aar1"]:
        maerke = '<span class="maerke">Billigst første år</span>'
    elif a is BILLIGST_UB:
        maerke = '<span class="maerke">Billigst uden binding</span>'
    maerke += pris_maerker(a)
    kil = (kilde(a["kilde_url"], a["kilde_tekst"]) if a.get("kilde_url") else e(a["kilde_tekst"]))
    note = f'. <span class="r-note">{e(a["betingelse"])}</span>' if a.get("betingelse") else ""
    bredde = max(8, round(100 * a["aar1"] / MAKS_AAR))
    skj = " hidden" if skjult else ""
    ks = kampagne_slut(a)
    ekstra = (historik_maerke(a) + (f'<span class="r-ekstra">{e(ks)}.</span> ' if ks else ""))
    g = egenskaber(a)
    mp = mindstepris(a)
    bnd = "Ingen" if not a.get("binding") else f'{a["binding"]} mdr.'
    if a.get("intro_pris"):
        md = f'<b class="tal">{kr(a["intro_pris"])} kr.</b><span class="r-u">i {a["intro_mdr"]} mdr., så {kr(a["pris"])} kr.</span>'
    else:
        md = f'<b class="tal">{kr(a["pris"])} kr.</b><span class="r-u">fast pris</span>'
    beskriv = f"{a['navn']} · {kr(a['ned'])}/{kr(a['op'])} Mbit/s · {'Ingen binding' if not a.get('binding') else str(a['binding']) + ' mdr. binding'}"
    return f"""<tr data-tilbud data-udbyder="{e(navn)}" data-beskriv="{e(beskriv)}" data-ned="{a['ned']}" data-binding="{a.get('binding') or 0}" data-aar="{a['aar1']}" data-pris="{a['pris']}" data-intro="{a.get('intro_pris') or 0}" data-mdr="{a.get('intro_mdr') or 0}" data-opr="{a.get('oprettelse') or 0}" data-prov="{1 if a.get('provision', True) else 0}" data-navn="{e(a['navn'])}" data-op="{a['op']}" data-slut="{e(kampagne_slut_kort(a))}" data-router="{1 if g['router'] else 0}" data-wifi6="{1 if '6' in g['wifi'] else 0}" data-garanti="{1 if g['garanti'] else 0}" data-min="{mp if mp is not None else a['pris']}"{' class="foerst"' if a is BILLIGST else ''}{skj}>
 <td class="r-n"><label class="sml-v"><input type="checkbox" aria-label="Sammenlign {e(navn)} {e(a['navn'])}"><span class="nr tal">{{nr}}</span><span class="sml-txt">Sammenlign</span></label></td>
 <th scope="row" class="r-navn-c"><span class="r-navn"><span class="r-logo">{side}</span><small>{e(a['navn'])}</small>{maerke}</span></th>
 <td class="r-c" data-l="Hastighed"><b class="tal">{kr(a['ned'])}/{kr(a['op'])}</b><span class="r-u">Mbit/s</span></td>
 <td class="r-c" data-l="Pris pr. md.">{md}</td>
 <td class="r-c" data-l="Oprettelse"><b class="tal">{kr(a.get('oprettelse') or 0)} kr.</b></td>
 <td class="r-c" data-l="Binding"><b>{bnd}</b></td>
 <td class="r-c r-aar"><span class="aar tal">{kr(a['aar1'])} kr.</span><span class="mb" aria-hidden="true"><i style="width:{bredde}%"></i></span></td>
 <td class="r-knap">{knap_html(a)}<button type="button" class="det-knap" aria-expanded="false">Detaljer</button></td>
</tr>
<tr class="r-kilde" data-kilde-for{skj}><td colspan="8">{ekstra}{kil}{note}</td></tr>
<tr class="r-det" hidden><td colspan="8"><div class="det">{detaljer(a)}</div></td></tr>"""


TABELLER_PAA_SIDE = {}


def tilbudstabel(liste, overskrift, sti, synlige=8, undertekst="", filtre=True, periodevaelger=True, adresse=False):
    """Højst to sammenligningsbokse pr. side. Alle rækker står i HTML'en;
    knapper og filtre fjerner/sætter kun hidden."""
    TABELLER_PAA_SIDE[sti] = TABELLER_PAA_SIDE.get(sti, 0) + 1
    if TABELLER_PAA_SIDE[sti] > 2:
        raise SystemExit(f"{sti}: mere end to sammenligningsbokse")
    tid = f"t{TABELLER_PAA_SIDE[sti]}"
    rk = "".join(tilbudsraekke(a, i >= synlige).replace("{nr}", str(i + 1), 1) for i, a in enumerate(liste))
    mere = (f'<div class="mere"><button type="button" class="vis-alle" data-vis="{tid}">Vis alle {len(liste)} tilbud</button></div>'
            if len(liste) > synlige else "")
    under = f'<p class="tab-under">{undertekst}</p>' if undertekst else ""
    hast = sorted({a["ned"] for a in liste})
    chips = ""
    if filtre and len(liste) > 3:
        chips = ('<div class="chips" role="group" aria-label="Filtrér tilbud"><button type="button" class="on" data-f="alle">Alle</button>' +
                 "".join(f'<button type="button" data-f="ned:{n}">{kr(n)} Mbit/s</button>' for n in hast if len(hast) > 1) +
                 ('<button type="button" data-f="ub">Uden binding</button>' if any(not a.get("binding") for a in liste) and any(a.get("binding") for a in liste) else "") +
                 "</div>")
    vk = []
    for v, t, test in (("opr0", "Gratis oprettelse", lambda a: not a.get("oprettelse")), ("router", "Router med", lambda a: egenskaber(a)["router"]),
                       ("wifi6", "Wifi 6", lambda a: "6" in egenskaber(a)["wifi"]), ("garanti", "Garanteret hastighed", lambda a: egenskaber(a)["garanti"])):
        n = sum(1 for a in liste if test(a))
        if filtre and 0 < n < len(liste):
            vk.append(f'<label><input type="checkbox" data-v="{v}"> {t}</label>')
    vis_kun = (f'<div class="vis-kun" role="group" aria-label="Vis kun"><span>Vis kun</span>{"".join(vk)}</div>' if vk else "")
    sorter = ('<label class="sorter-l">Sortér efter <select class="sorter"><option value="aar">Pris i perioden</option>'
              '<option value="min">Pris i bindingsperioden</option><option value="pris">Pris efter kampagnen</option>'
              '<option value="t24">Pris over 24 mdr.</option><option value="ppm">Pris pr. Mbit</option>'
              '<option value="ned">Hastighed</option><option value="bind">Kortest binding</option></select></label>') if filtre else ""
    periode = ('<div class="periode" role="group" aria-label="Vis pris over"><span>Pris over</span>'
               '<button type="button" data-p="6">6 mdr.</button><button type="button" data-p="12" class="on">12 mdr.</button>'
               '<button type="button" data-p="24">24 mdr.</button></div>') if periodevaelger else ""
    return f"""<section class="sammenligning boks-hvid" data-sammenligning id="{tid}">
 <div class="lh"><div><h2>{overskrift}</h2>{under}</div>{chips}</div>
 {tabel_adr(tid + "-adr") if adresse else ""}
 <div class="vaerktoej">{periode}{sorter}</div>
 {vis_kun}
 {annonce()}
 <div class="adr-bjaelke" hidden></div>
 <table class="tilbud">
  <caption class="sr">{re.sub("<[^>]+>", "", overskrift)}: pris, hastighed, oprettelse og binding, {maaned()}</caption>
  <thead><tr><th scope="col"><span class="sr">Placering</span>#</th><th scope="col">Udbyder</th><th scope="col">Hastighed</th><th scope="col">Pris pr. md.</th><th scope="col">Oprettelse</th><th scope="col">Binding</th><th scope="col" class="aar-h">Første år</th><th scope="col"><span class="sr">Bestil</span></th></tr></thead>
  <tbody>{rk}</tbody>
 </table>
 {mere}
</section>"""


def vinderkort():
    """Tre kort over listen. Kun beregnet ud fra data."""
    valg = [("Billigst første år", BILLIGST, None), ("Billigst uden binding", BILLIGST_UB, "Kan opsiges løbende")]
    h500 = _billigst(lambda a: a["ned"] == 500)
    h1000 = _billigst(lambda a: a["ned"] >= 1000 and a is not BILLIGST)
    tredje = h500 if h500 and h500 not in (BILLIGST, BILLIGST_UB) else h1000
    if tredje:
        valg.append((f"Billigst med {kr(tredje['ned'])} Mbit/s" if tredje is h500 else "Næstbilligst med 1000 Mbit/s", tredje, None))
    ud = []
    for lbl, a, ekstra in valg:
        if not a:
            continue
        spar = (a["pris"] - a["intro_pris"]) * min(a["intro_mdr"], 12) if a.get("intro_pris") else 0
        linje2 = ekstra or (f"Introprisen sparer {kr(spar)} kr. det første år" if spar else f"Oprettelse {kr(a.get('oprettelse') or 0)} kr.")
        md = f"{kr(a['intro_pris'])} kr./md. i {a['intro_mdr']} mdr." if a.get("intro_pris") else f"{kr(a['pris'])} kr./md."
        ud.append(f"""<div class="vk"><p class="vk-lbl">{e(lbl)}</p><div class="vk-logo">{logo(a['udbyder'], 26)}</div>
<p class="vk-pris"><span class="serif">{kr(a['aar1'])} kr.</span> første år</p>
<p class="vk-u">{kr(a['ned'])}/{kr(a['op'])} Mbit/s · {md}<br>{binding_tekst(a.get('binding')) if a.get('binding') else 'Ingen'} binding · {e(linje2)}</p>
<div class="vk-cta">{knap_html(a, kort=True)}<a class="lnk" href="#t1">Se alle</a></div></div>""")
    return f'<div class="vinder">{"".join(ud)}</div>'


ORG = {"@type": "Organization", "@id": BASE + "/#org", "name": SITE["firma"], "url": BASE + "/",
       "identifier": {"@type": "PropertyValue", "propertyID": "CVR", "value": SITE["cvr"]},
       "founder": {"@type": "Person", "name": SITE["ejer"]},
       "logo": {"@type": "ImageObject", "url": BASE + "/assets/ikon-180.png", "width": 180, "height": 180},
       "sameAs": [f"https://datacvr.virk.dk/enhed/virksomhed/{SITE['cvr']}"]}
WEBSITE = {"@context": "https://schema.org", "@type": "WebSite", "@id": BASE + "/#website", "name": "Fibernetoverblik",
           "alternateName": "fibernetoverblik.dk", "url": BASE + "/", "inLanguage": "da-DK", "publisher": ORG}
LINKEDIN = "https://www.linkedin.com/in/emil-rostgaard-702809195/"
PERSON = {"@type": "Person", "@id": BASE + "/om-siden/#emil", "name": SITE["ejer"], "url": BASE + "/om-siden/#emil",
          "image": BASE + "/assets/billeder/emil-rostgaard-320.jpg", "sameAs": [LINKEDIN],
          "worksFor": {"@type": "Organization", "name": SITE["firma"]}}


VD_IKON = {
    "hast": '<path d="M12 14l4-4"/><path d="M3.3 19a10 10 0 1 1 17.4 0"/>',
    "net": '<circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/><path d="M12 7v5M12 12l-6 5M12 12l6 5"/>',
    "kal": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "laas": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "kvit": '<path d="M6 2h12v20l-3-2-3 2-3-2-3 2z"/><path d="M9 7h6M9 11h6M9 15h4"/>',
    "hus": '<path d="M3 11 12 3l9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-5h4v5"/>',
    "kort": '<path d="M9 3 3 6v15l6-3 6 3 6-3V3l-6 3z"/><path d="M9 3v15M15 6v15"/>',
    "skovl": '<path d="M14 4l6 6"/><path d="M17 7 8 16"/><path d="M5 13l6 6-3 3-6-6z"/>',
    "pil": '<path d="M4 7h13l-3-3M20 17H7l3 3"/>',
    "boks": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>',
}


def vd(id_, ik, titel, teaser, tal, indhold, kilder):
    """Videns-dropdown: svar i første linje, data og kilder. Ikke FAQ."""
    return (f'<details class="vd" id="{id_}"><summary class="vd-s"><span class="vd-ik" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" '
            f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{VD_IKON[ik]}</svg></span>'
            f'<span class="vd-t"><b>{titel}</b><span>{teaser}</span></span><span class="vd-tal tal">{tal}</span><span class="vd-pil" aria-hidden="true"></span></summary>'
            f'<div class="vd-in">{indhold}<p class="vd-k">Kilder: {kilder}</p></div></details>')


def minificer_css():
    """Fjerner kommentarer og unødvendige mellemrum. Kilden er stadig site.css."""
    s = open(os.path.join(ROD, "assets", "css", "site.css"), encoding="utf-8").read()
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*([{};,>])\s*", r"\1", s)
    s = s.replace(";}", "}")
    open(os.path.join(ROD, "assets", "css", "site.min.css"), "w", encoding="utf-8").write(s.strip())


def delebillede(navn, toplinje, titel, stor, bundlinje):
    """Billede til deling (1200 x 630), bygget med dagens tal. Uden Pillow bygges det ikke."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None
    F = lambda w, s: ImageFont.truetype(os.path.join(ROD, "_build", "fonte", f"InterTight-{w}.ttf"), s)
    im = Image.new("RGB", (1200, 630), "#0f766e")
    d = ImageDraw.Draw(im)
    # logo: lup i hvid boks
    d.rounded_rectangle((72, 60, 132, 120), 16, fill="#ffffff")
    d.ellipse((84, 72, 114, 102), outline="#0f766e", width=6)
    d.line((110, 98, 124, 112), fill="#0f766e", width=7)
    d.text((148, 70), "fibernet", font=F(700, 36), fill="#ffffff")
    w = d.textlength("fibernet", font=F(700, 36))
    d.text((148 + w, 70), "overblik", font=F(700, 36), fill="#bff0dd")
    d.text((72, 168), toplinje, font=F(600, 28), fill="#bff0dd")
    d.text((72, 222), titel, font=F(700, 72), fill="#ffffff")
    d.text((66, 308), stor, font=F(700, 132), fill="#bff0dd")
    d.text((72, 540), bundlinje, font=F(500, 28), fill="#d8eee6")
    os.makedirs(os.path.join(ROD, "assets", "og"), exist_ok=True)
    im.save(os.path.join(ROD, "assets", "og", navn))
    return f"/assets/og/{navn}"


def byline():
    return (f'<p class="byline">Af <a href="/om-siden/#emil">{e(SITE["ejer"])}</a> · Opdateret '
            f'<time datetime="{I_DAG_ISO}">{dato(I_DAG_ISO)}</time> · Priserne tjekkes hver nat · '
            f'<a href="/om-siden/#metode">Sådan arbejder jeg</a></p>')


def kildeliste(html_):
    """Alle primærkilder, siden linker til, samlet nederst. Partnerlinks tæller ikke."""
    set_ = []
    for m in re.finditer(r'<a href="(https?://[^"]+)" rel="noopener"[^>]*>', html_):
        u = html.unescape(m.group(1))
        # Egne søstersider er ikke kilder
        if u not in set_ and u not in SITE["soestersider"].values():
            set_.append(u)
    if not set_:
        return ""
    li = "".join(f'<li><a href="{e(u)}" rel="noopener" target="_blank">{e(u.split("//")[1].split("?")[0].rstrip("/"))}</a></li>'
                 for u in set_)
    return (f'<aside class="kilder" data-fast aria-labelledby="kilder-h"><h2 id="kilder-h">Kilder på siden</h2>'
            f'<p>Alle tal på siden kommer fra disse sider eller fra selskabernes datafeed. Jeg linker til selskabernes egne '
            f'sider, ikke til andre sammenligningssider.</p><ul>{li}</ul></aside>')


CVR_URL = f"https://datacvr.virk.dk/enhed/virksomhed/{SITE['cvr']}"


def cvr_link():
    return f'<a href="{CVR_URL}" rel="noopener" target="_blank">CVR {SITE["cvr"]}</a>'


def forfatterboks(sti):
    soestre = f' Jeg står også bag {soester("bredbaand")} og {soester("5g")}.' if sti == "/" else ""
    return (f'<aside class="forfatter" data-fast aria-label="Om forfatteren"><img class="forf-foto" src="/assets/billeder/emil-rostgaard-96.webp" '
            f'width="54" height="54" alt="{e(SITE["ejer"])}" loading="lazy" decoding="async">'
            f'<div><p class="forf-navn"><a href="/om-siden/#emil">{e(SITE["ejer"])}</a> · <a href="{LINKEDIN}" rel="me noopener">LinkedIn</a></p>'
            f'<p>Jeg driver Fibernetoverblik gennem {e(SITE["firma"])}, {cvr_link()}.{soestre} '
            f'Siden er bygget, så hver pris kan spores til sin kilde og sin dato. Ser du en fejl, så skriv til '
            f'{e(SITE["kontakt"])}.</p><p><a href="/om-siden/#metode">Metode</a> · <a href="/om-siden/#regler">Redaktionelle regler</a> · '
            f'<a href="/om-siden/#annoncer">Sådan tjener siden penge</a></p></div></aside>')


def brodkrumme(sti, navn):
    if sti == "/":
        return "", None
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Forside", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": navn, "item": BASE + sti}]}
    return f'<nav class="krumme" aria-label="Brødkrumme"><a href="/">Forside</a> <span aria-hidden="true">/</span> {e(navn)}</nav>', ld


OG = {}


def shell(*, sti, titel, beskrivelse, h1, krumme, indhold, faq=None, noindex=False, js_adr=False, ekstra_ld=None, hero=None, og=None):
    css = f"/assets/css/site.min.css?v={filversion('assets/css/site.min.css')}"
    js = f"/assets/js/site.js?v={filversion('assets/js/site.js')}"
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": titel, "url": BASE + sti,
           "inLanguage": "da-DK", "dateModified": I_DAG_ISO, "description": beskrivelse,
           "author": PERSON, "publisher": ORG}]
    kr_html, kr_ld = brodkrumme(sti, krumme)
    redaktionel = sti not in ("/404.html", "/privatliv/")
    if redaktionel:
        by = byline()
        if hero:
            hero = hero.replace('<!--byline-->', by)
        else:
            i = indhold.find('class="kort-svar"')
            j = indhold.find("</div>", i) + 6 if i >= 0 else 0
            indhold = indhold[:j] + by + indhold[j:]
        brugt = set(re.findall(r'\bid="([^"]+)"', indhold))
        afs = []
        def _h2(m):
            attr, txt = m.group(1), m.group(2)
            ren = re.sub("<[^>]+>", "", txt).strip()
            mid = re.search(r'\bid="([^"]+)"', attr)
            if mid:
                hid = mid.group(1)
            else:
                hid = re.sub(r"[^a-z0-9]+", "-", ren.lower().replace("æ", "ae").replace("ø", "oe").replace("å", "aa")).strip("-")[:48] or "afsnit"
                while hid in brugt:
                    hid += "-2"
                brugt.add(hid)
                attr = attr + f' id="{hid}"'
            afs.append((hid, ren))
            return f"<h2{attr}>{txt}</h2>"
        indhold = re.sub(r"<h2([^>]*)>(.*?)</h2>", _h2, indhold, flags=re.S)
        indhold = indhold + kildeliste(indhold) + forfatterboks(sti)
        if len(afs) >= 6:
            toc = ('<nav class="toc" aria-label="Indhold på siden"><details><summary class="toc-s"><span class="toc-t">På siden</span>'
                   f'<span class="toc-n">{len(afs)} afsnit</span></summary><ol>' +
                   "".join(f'<li><a href="#{i_}">{e(t_)}</a></li>' for i_, t_ in afs) + "</ol></details></nav>")
            if hero:
                indhold = toc + indhold
            else:
                k_ = indhold.find('<p class="byline">')
                k_ = indhold.find("</p>", k_) + 4 if k_ >= 0 else 0
                indhold = indhold[:k_] + toc + indhold[k_:]
    m_img = re.search(r'<figure class="illu"><img src="([^"]+)"[^>]*alt="([^"]+)"', indhold)
    if m_img:
        ld[0]["primaryImageOfPage"] = {"@type": "ImageObject", "url": BASE + m_img.group(1), "width": 1344, "height": 756,
                                       "caption": html.unescape(m_img.group(2))}
    if sti == "/":
        ld.append(WEBSITE)
    else:
        ld[0]["isPartOf"] = {"@id": BASE + "/#website"}
    if kr_ld:
        ld.append(kr_ld)
    if faq:
        ld.append(faq_jsonld(faq))
    if ekstra_ld:
        ld.extend(ekstra_ld)
    ldtxt = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    adr_js = (f'<script src="/assets/js/adressetjek.js?v={filversion("assets/js/adressetjek.js")}" defer></script>'
              if js_adr else "")
    robots = '<meta name="robots" content="noindex,follow">' if noindex else ""
    side = f"""<!DOCTYPE html>
<html lang="da" class="ingen-js">
<head>
<meta charset="utf-8">
<script>document.documentElement.classList.remove("ingen-js")</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#12302c">
<title>{e(titel)}</title>
<meta name="description" content="{e(beskrivelse)}">
{"" if noindex else f'<link rel="canonical" href="{BASE}{sti}">'}
{robots}
<meta property="og:type" content="website">
<meta property="og:title" content="{e(titel)}">
<meta property="og:description" content="{e(beskrivelse)}">
<meta property="og:url" content="{BASE}{sti}">
<meta property="og:locale" content="da_DK">
{(f'<meta property="og:image" content="{BASE}{og or OG.get("std")}?v={I_DAG_ISO}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">') if (og or OG.get("std")) else ""}
<meta property="article:modified_time" content="{I_DAG_ISO}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/ikon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/assets/ikon-96.png" sizes="96x96" type="image/png">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/assets/ikon-180.png">
<link rel="preload" href="/assets/fonts/inter-tight-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-tight-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{css}">
{ldtxt}
</head>
<body>
<a class="spring" href="#indhold">Spring til indhold</a>
{header(sti)}
<main id="indhold">
<div class="w">
{kr_html}
{hero if hero else f'<h1 class="serif">{e(h1)}</h1>'}
{indhold}
</div>
</main>
{footer()}
<script src="{js}" defer></script>
{adr_js}
</body>
</html>
"""
    side = re.sub(r"\n\s*\n", "\n", side)
    if sti == "/404.html":
        maal = os.path.join(ROD, "404.html")
    else:
        mappe = os.path.join(ROD, sti.strip("/"))
        os.makedirs(mappe, exist_ok=True)
        maal = os.path.join(mappe, "index.html")
    with open(maal, "w", encoding="utf-8") as f:
        f.write(side)
    if not noindex and sti != "/404.html":
        SIDER.append(sti)
        m_ = re.search(r"(?s)<main.*?</main>", side)
        kerne = re.sub(r'<p class="byline">.*?</p>', "", m_.group(0) if m_ else side)
        kerne = kerne.replace(I_DAG_ISO, "").replace(dato(I_DAG_ISO), "")
        SIDE_HASH[sti] = hashlib.sha1(kerne.encode()).hexdigest()[:16]


# ---------------------------------------------------------------- adressetjek

DAEKNING = laes("daekning.json") if os.path.exists(os.path.join(ROD, "data", "daekning.json")) else None
KORT = laes("kommunekort.json") if os.path.exists(os.path.join(ROD, "data", "kommunekort.json")) else None
KORT_STOP = [(0.50, (232, 87, 44)), (0.70, (246, 190, 120)), (0.85, (196, 226, 214)), (0.95, (74, 163, 146)), (1.0, (11, 92, 85))]


def kort_farve(a):
    a = max(0.5, min(1.0, a))
    for (a0, c0), (a1, c1) in zip(KORT_STOP, KORT_STOP[1:]):
        if a <= a1:
            t = (a - a0) / (a1 - a0)
            return "#%02x%02x%02x" % tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
    return "#0b5c55"


def kort_png(km):
    """Statisk udgave af kortet til Google Billeder, deling og indlejring. Kræver Pillow."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None
    F = lambda w, s_: ImageFont.truetype(os.path.join(ROD, "_build", "fonte", f"InterTight-{w}.ttf"), s_)
    S_, W_, H_ = 2, 1200, 1100
    im = Image.new("RGB", (W_ * S_, H_ * S_), "#ffffff")
    d = ImageDraw.Draw(im)
    andel = {r[0]: r[2] / r[1] for r in km if r[1]}
    ox, oy, sk = 120, 190, 1.05
    for n, path in KORT["kommuner"].items():
        a = andel.get(n)
        for del_ in path.split("Z"):
            pts = [(float(x), float(y)) for x, y in re.findall(r"(-?\d+) (-?\d+)", del_)]
            if len(pts) > 2:
                d.polygon([((ox + x * sk) * S_, (oy + y * sk) * S_) for x, y in pts],
                          fill=kort_farve(a) if a is not None else "#dce1de", outline="#ffffff")
    bx = ox + 800 * sk
    d.rounded_rectangle((bx * S_, (oy + 40 * sk) * S_, (ox + 905 * sk) * S_, (oy + 175 * sk) * S_), 12 * S_, outline="#cfe0da", width=2 * S_)
    d.text(((bx + 10) * S_, (oy + 46 * sk) * S_), "Bornholm", font=F(600, 14 * S_), fill="#5d7873")
    T_ = sum(r[1] for r in km); Fb = sum(r[2] for r in km)
    d.text((60 * S_, 50 * S_), "Fiberdækning pr. kommune", font=F(700, 52 * S_), fill="#12302c")
    d.text((60 * S_, 118 * S_), f"{pct(Fb, T_)} % af {kr(T_)} adresser kan få fibernet · {dato(I_DAG_ISO)}", font=F(500, 24 * S_), fill="#3d5a55")
    lx, ly = 60, 990
    for i in range(400):
        d.line(((lx + i) * S_, ly * S_, (lx + i) * S_, (ly + 16) * S_), fill=kort_farve(0.5 + 0.5 * i / 399), width=S_)
    for t_, x_ in (("50 % eller under", lx), ("75 %", lx + 200), ("100 %", lx + 400)):
        d.text((x_ * S_, (ly + 24) * S_), t_, font=F(500, 16 * S_), fill="#5d7873", anchor="ma" if x_ == lx + 200 else ("ra" if x_ == lx + 400 else "la"))
    d.text((60 * S_, 1050 * S_), "Kilde: fibernetoverblik.dk på baggrund af Digitaliseringsstyrelsens Bredbåndskortlægning. Kommunegrænser: DAGI.",
           font=F(500, 17 * S_), fill="#5d7873")
    im = im.resize((W_, H_), Image.LANCZOS).quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    os.makedirs(os.path.join(ROD, "assets", "og"), exist_ok=True)
    im.save(os.path.join(ROD, "assets", "og", "fiberdaekning-kort.png"))
    return "/assets/og/fiberdaekning-kort.png"


def kort_html(km):
    if not KORT:
        return "", None
    data = {r[0]: r for r in km}
    stier = []
    for n, path in KORT["kommuner"].items():
        r = data.get(n)
        if r:
            cf, cg = kort_farve(r[2] / r[1]), kort_farve(r[3] / r[1])
            stier.append(f'<path d="{path}" fill="{cf}" data-k="{e(n)}" data-cf="{cf}" data-cg="{cg}" data-t="{r[1]}" data-f="{r[2]}" data-g="{r[3]}">'
                         f'<title>{e(n)}: {pct(r[2], r[1])} % kan få fiber</title></path>')
        else:
            stier.append(f'<path d="{path}" fill="#dce1de"><title>{e(n)}: ingen data</title></path>')
    png = kort_png(km)
    lav, hoej = km[:5], sorted(km, key=lambda r: (-r[2] / r[1], -r[1]))[:5]
    fuld = sum(1 for r in km if r[2] / r[1] >= 0.995)
    under80 = [r for r in km if r[2] / r[1] < 0.8]
    lst = lambda l: "".join(f'<li><span>{e(r[0])}</span><b class="tal">{pct(r[2], r[1])} %</b></li>' for r in l)
    embed = (f'<a href="{BASE}/#daekning-kort"><img src="{BASE}/assets/og/fiberdaekning-kort.png" width="600" height="550" '
             f'alt="Kort over fiberdækning pr. kommune i Danmark"></a><br><small>Kilde: <a href="{BASE}/">Fibernetoverblik.dk</a> '
             "på baggrund af Digitaliseringsstyrelsens Bredbåndskortlægning</small>")
    html_ = f"""<div class="dkort" id="daekning-kort">
 <div class="dkort-top"><h3>Danmarkskort over fiberdækningen</h3>
  <div class="dkort-fane" role="group" aria-label="Vis på kortet"><button type="button" class="on" data-m="f">Fiber</button><button type="button" data-m="g">1000 Mbit/s eller mere</button></div></div>
 <p class="tab-under">Farven viser, hvor stor en andel af kommunens adresser der kan få fibernet. Hold musen over eller tryk på en kommune for at se tallene og postnumrene.</p>
 <figure class="dkort-fig">
  <svg viewBox="15 20 900 675" role="img" aria-labelledby="dkort-tt"><title id="dkort-tt">Kort over fiberdækning pr. kommune i Danmark</title>
   <rect x="800" y="40" width="105" height="135" rx="10" fill="none" stroke="#cfe0da" stroke-width="1.5"/><text x="810" y="58" class="dkort-bh">Bornholm</text>
   <g class="dkort-g">{"".join(stier)}</g></svg>
  <div class="dkort-tip" hidden></div>
  <div class="dkort-leg" aria-hidden="true"><span>Andel af adresserne</span><i></i><span class="dkort-sk"><b>50 % eller under</b><b>75 %</b><b>100 %</b></span></div>
  <figcaption class="lille">Kilde: {e(SITE['bbk']['kilde'])}. Kommunegrænser: DAGI fra Geodatastyrelsen, nu Klimadatastyrelsen.</figcaption>
 </figure>
 <div class="dkort-knap"><button type="button" class="knap dkort-del">Del kortet</button><button type="button" class="knap knap-alm dkort-ind" aria-expanded="false">Indlejr kortet på din side</button>{f'<a class="knap knap-alm" href="{png}" download>Download PNG</a>' if png else ""}<a class="knap knap-alm" href="/assets/fiberdaekning-kommuner.csv" download>Download CSV</a></div>
 <div class="dkort-embed" hidden><label for="dkort-kode">Kopiér koden og sæt den ind på din side. Billedet opdateres, når tallene gør.</label><textarea id="dkort-kode" readonly rows="4">{e(embed)}</textarea></div>
 <div class="dkort-pn" aria-live="polite"></div>
 <div class="dkort-lister"><div><h4 class="dk-lav">Lavest dækning</h4><ol>{lst(lav)}</ol></div><div><h4 class="dk-hoej">Højest dækning</h4><ol>{lst(hoej)}</ol></div></div>
 <p>{fuld} kommuner har fiber på stort set alle adresser, og {len(under80)} ligger under 80 %. Lavest er {e(lav[0][0])} med {pct(lav[0][2], lav[0][1])} %, fulgt af {e(lav[1][0])} og {e(lav[2][0])}. De tal er postnumrene lagt sammen pr. kommune, se forbeholdet i tabellen herunder.</p>
</div>"""
    img_ld = ({"@type": "ImageObject", "contentUrl": BASE + png, "url": BASE + png, "name": "Kort over fiberdækning pr. kommune i Danmark",
               "width": 1200, "height": 1100, "creator": ORG, "license": BASE + "/#daekning-brug",
               "acquireLicensePage": BASE + "/#daekning-brug", "creditText": "Fibernetoverblik.dk"} if png else None)
    return html_, img_ld


def pct(a, b):
    return f"{100 * a / b:.1f}".replace(".", ",") if b else "0"


def kommuner():
    """Postnumre lagt sammen pr. kommune. Hvert postnummer tæller i den kommune, flest af dets adresser ligger i."""
    k = {}
    for x in DAEKNING["pn"]:
        if not x[1]:
            continue
        r = k.setdefault(x[1], [0, 0, 0, 0])
        r[0] += x[2]; r[1] += x[3]; r[2] += x[4]; r[3] += 1
    return sorted(([n] + v for n, v in k.items() if v[0]), key=lambda r: (r[2] / r[1], r[0]))


def daekning_afsnit():
    """Fiberdækning pr. postnummer på forsiden. Ét afsnit, ingen undersider pr. by."""
    if not DAEKNING:
        return "", None
    pn = DAEKNING["pn"]
    km = kommuner()
    km_rk = "".join(f'<tr><th scope="row">{e(r[0])}</th><td class="tal">{kr(r[1])}</td>'
                    f'<td><span class="dk-bj" aria-hidden="true"><i style="width:{100 * r[2] / r[1]:.0f}%"></i></span><span class="tal">{pct(r[2], r[1])} %</span></td>'
                    f'<td class="tal">{pct(r[3], r[1])} %</td></tr>' for r in km)
    km_hoej = km[-1]; km_lav = km[0]
    kort_h, kort_ld = kort_html(km)
    km_html = (f'<details class="dk-kom"><summary class="dk-s">Fiberdækning i alle {len(km)} kommuner, fra lavest til højest</summary>'
               f'<p class="tab-under">Lavest er {e(km_lav[0])} med {pct(km_lav[2], km_lav[1])} % af adresserne, højest {e(km_hoej[0])} med '
               f'{pct(km_hoej[2], km_hoej[1])} %. Kommunetallet er postnumrene lagt sammen, så et postnummer, der krydser en kommunegrænse, '
               'tæller i den kommune, hvor flest af dets adresser ligger.</p>'
               '<div class="tabel-rul"><table class="enkel dk-t"><caption class="sr">Fiberdækning pr. kommune i Danmark</caption>'
               '<thead><tr><th scope="col">Kommune</th><th scope="col">Adresser</th><th scope="col">Med fiber</th><th scope="col">1000 Mbit/s+</th></tr></thead>'
               f'<tbody>{km_rk}</tbody></table></div>'
               '<p class="lille"><a href="/assets/fiberdaekning-kommuner.csv" download>Download kommunerne som CSV</a></p></details>')
    T = sum(x[2] for x in pn); F = sum(x[3] for x in pn); G = sum(x[4] for x in pn)
    alle = sum(1 for x in pn if x[2] and x[3] == x[2])
    store = [x for x in pn if x[2] >= 2000]
    lav = sorted(store, key=lambda x: x[3] / x[2])[:10]
    rk = "".join(f'<tr><th scope="row">{x[0]} {e(x[1])}</th><td class="tal">{kr(x[2])}</td>'
                 f'<td><span class="dk-bj" aria-hidden="true"><i style="width:{100 * x[3] / x[2]:.0f}%"></i></span><span class="tal">{pct(x[3], x[2])} %</span></td>'
                 f'<td class="tal">{pct(x[4], x[2])} %</td></tr>' for x in lav)
    html = f"""<section class="boks-hvid daekning" id="daekning" aria-labelledby="dk-h">
 <h2 id="dk-h">Fiberdækning i Danmark pr. postnummer</h2>
 <p class="tab-under">Regnet ud fra {e(SITE['bbk']['kilde'])}, {kr(T)} adresser og {len(pn)} postnumre.</p>
 <div class="dk-kpi"><div><b class="tal">{pct(F, T)} %</b>af adresserne kan få fibernet</div><div><b class="tal">{pct(G, T)} %</b>kan få 1000 Mbit/s eller mere</div><div><b class="tal">{alle}</b>postnumre har fiber på alle adresser</div></div>
 <div class="dk-g">
  <div>
   <div class="dk-felt"><label for="dk-s" class="sr">Postnummer</label><input id="dk-s" type="text" inputmode="numeric" maxlength="4" autocomplete="off" placeholder="Skriv et postnummer, fx 8000"><button type="button" class="adr-knap">Se dækning</button></div>
   <div class="dk-res" aria-live="polite"><p class="dk-tom">Skriv et postnummer for at se, hvor mange adresser der kan få fiber, og hvor hurtigt.</p></div>
   <p class="dk-n">Vil du se din egen adresse, så brug <a href="#adr-felt">adressetjekket øverst</a>. Tallene her gælder hele postnummeret.</p>
  </div>
  <div>
   <h3>Lavest fiberdækning blandt postnumre med over 2.000 adresser</h3>
   <table class="enkel dk-t"><thead><tr><th scope="col">Postnummer</th><th scope="col">Adresser</th><th scope="col">Med fiber</th><th scope="col">1000 Mbit/s+</th></tr></thead><tbody>{rk}</tbody></table>
  </div>
 </div>
 {kort_h}
 {km_html}
 <h3>Sådan er tallene regnet</h3>
 <p>Hver adresse i kortlægningen har en højeste fiberhastighed, som et selskab udbyder til private. Står der en hastighed, tæller adressen som en adresse med fiber. Navnet ved postnummeret er den kommune, hvor flest af postnummerets adresser ligger. Tallene opdateres, når Digitaliseringsstyrelsen udgiver en ny kortlægning.</p>
 <div class="dk-dl"><a class="knap knap-alm" href="/assets/fiberdaekning-postnumre.csv" download>Download alle {len(pn)} postnumre som CSV</a>
 <p class="dk-cit" id="daekning-brug"><b>Brug tallene:</b> Du må gerne citere dem, også i artikler. Skriv »Kilde: Fibernetoverblik.dk på baggrund af Digitaliseringsstyrelsens Bredbåndskortlægning« og link til denne side.</p></div>
</section>"""
    ld = {"@context": "https://schema.org", "@type": "Dataset", "name": "Fiberdækning pr. postnummer i Danmark",
          "description": f"Andel af adresser med fibernet og med 1000 Mbit/s eller mere i {len(pn)} postnumre, regnet ud fra Bredbåndskortlægningen.",
          "url": BASE + "/#daekning", "creator": ORG, "isBasedOn": "https://tjekditnet.dk/",
          "spatialCoverage": "Danmark", "dateModified": I_DAG_ISO,
          "license": {"@type": "CreativeWork", "name": "Fri brug med kildehenvisning til Fibernetoverblik.dk og Digitaliseringsstyrelsens Bredbåndskortlægning",
                      "url": BASE + "/#daekning-brug"},
          **({"image": kort_ld} if kort_ld else {}),
          "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": BASE + "/assets/fiberdaekning-postnumre.csv"},
                           {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": BASE + "/assets/fiberdaekning-kommuner.csv"}]}
    return html, ld


def skriv_daekning():
    if not DAEKNING:
        return
    pn = DAEKNING["pn"]
    with open(os.path.join(ROD, "assets", "daekning.json"), "w", encoding="utf-8") as f:
        json.dump({x[0]: x[1:] for x in pn}, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(ROD, "assets", "fiberdaekning-postnumre.csv"), "w", encoding="utf-8-sig") as f:
        f.write("postnummer;kommune;adresser;adresser_med_fiber;andel_fiber_pct;adresser_1000_mbit;andel_1000_mbit_pct;hoejeste_fiber_mbit\n")
        for x in pn:
            f.write(f"{x[0]};{x[1]};{x[2]};{x[3]};{pct(x[3], x[2])};{x[4]};{pct(x[4], x[2])};{x[5]}\n")
    with open(os.path.join(ROD, "assets", "fiberdaekning-kommuner.csv"), "w", encoding="utf-8-sig") as f:
        f.write("kommune;postnumre;adresser;adresser_med_fiber;andel_fiber_pct;adresser_1000_mbit;andel_1000_mbit_pct\n")
        for r in kommuner():
            f.write(f"{r[0]};{r[4]};{r[1]};{r[2]};{pct(r[2], r[1])};{r[3]};{pct(r[3], r[1])}\n")


def adr_felt(fid, eks=None, knap="Tjek adressen"):
    ek = f" data-eksempler='{e(eks)}'" if eks else ""
    return f"""<div class="adr-felt">
   <label for="{fid}" class="sr">Skriv din adresse</label>
   <input id="{fid}" type="text" autocomplete="off" spellcheck="false" inputmode="search"
    role="combobox" aria-expanded="false" aria-controls="{fid}-l" aria-autocomplete="list"
    placeholder="Fx Mejsevej 6, 8370 Hadsten"{ek}>
   <button type="button" class="adr-knap">{knap}</button>
   <ul id="{fid}-l" role="listbox" hidden></ul>
  </div>"""


def tabel_adr(fid, tekst="Se kun tilbud, der passer til din adresse", knap="Tjek"):
    lbl = f'<span class="tab-adr-l">{tekst}</span>' if tekst else ""
    return (f'<div class="adr tab-adr" data-mode="tabel">{lbl}{adr_felt(fid, knap=knap)}'
            f'<p class="tab-adr-res" aria-live="polite" hidden></p></div>')


def adressetjek(h1, kort_svar_tekst):
    eks = json.dumps(["Mejsevej 6, 8370 Hadsten", "Jægergårdsgade 90A, 8000 Aarhus C"], ensure_ascii=False)
    api = "1" if SITE.get("tjekditnet_api") else "0"
    ub = sum(1 for a in TILBUD if not a.get("binding"))
    n_sel = len({a["udbyder"] for a in TILBUD})
    uden = json.dumps([{"n": x["navn"], "u": x["url"]} for x in UDEN_PRIS], ensure_ascii=False)
    return f"""<section class="adr hero" aria-label="Adressetjek" data-api="{api}" data-uden='{e(uden)}'>
 <div class="hero-v">
  <p class="eyebrow">Priser tjekket {dato(I_DAG_ISO)}</p>
  <h1 class="serif">{h1}</h1>
  {kort_svar(kort_svar_tekst)}
  {adr_felt("adr-felt", eks)}
  <ul class="tillid"><li>{len(TILBUD)} tilbud fra {n_sel} udbydere</li><li>Kilde ved hver pris</li><li>Rækkefølge efter pris</li></ul>
  <!--byline-->
 </div>
 <div class="hero-h adr-resultat" aria-live="polite">
  <p class="svar-a">Før du skriver en adresse</p>
  <p class="svar-t serif">{len(TILBUD)} fibernet-tilbud sammenlignet</p>
  <p class="svar-k">Fiberhastigheden pr. adresse kommer fra {e(SITE['bbk']['kilde'])}, {str(SITE['bbk']['adresser_mio']).replace('.', ',')} mio. adresser. Opslaget sker i din browser.</p>
  <div class="kpi"><div>Tilbud<b>{len(TILBUD)}</b></div><div>Billigst første år<b>{kr(BILLIGST['aar1'])} kr.</b></div><div>Uden binding<b>{ub}</b></div></div>
 </div>
</section>"""


# ---------------------------------------------------------------- hjælpere til tal i tekst

def billigst(liste, felt="aar1"):
    return min(liste, key=lambda a: (a[felt], 0 if a.get("provision", True) else 1)) if liste else None


def selskabsnavne(liste):
    n = sorted({a.get("udbyder_navn") or SELSKABER[a["udbyder"]]["navn"] for a in liste}, key=str.lower)
    return ", ".join(n[:-1]) + " og " + n[-1] if len(n) > 1 else (n[0] if n else "")


def net_matrix():
    """Hvilke selskaber der selv skriver, at de leverer på hvilket net."""
    rk = {}
    for slug, s in SELSKABER.items():
        for net in s.get("net", []) + [x["net"] for x in s.get("net_priser", [])]:
            rk.setdefault(normal_net(net), {})[s["navn"]] = (s["net_kilde"]["url"], s["net_kilde"]["aflaest"])
    for n in NETEJERE:
        if n.get("egen_liste"):
            for sel in n["egen_liste"]["selskaber"]:
                rk.setdefault(n["navn"], {})[sel] = (n["egen_liste"]["url"], n["egen_liste"]["aflaest"])
    return rk


def normal_net(navn):
    for n in NETEJERE:
        if navn.lower() in [a.lower() for a in n["alias"]]:
            return n["navn"]
    return navn


# ---------------------------------------------------------------- sider

def main():
    for f in ("assets/css/site.css", "assets/js/site.js", "assets/js/adressetjek.js"):
        if not os.path.exists(os.path.join(ROD, f)):
            raise SystemExit(f"Mangler {f}")
    ctx = {
        "TILBUD": TILBUD, "SELSKABER": SELSKABER, "UDEN_PRIS": UDEN_PRIS, "NETEJERE": NETEJERE,
        "SITE": SITE, "FEED": FEED, "MATRIX": net_matrix(), "kr": kr, "dato": dato, "e": e, "kilde": kilde,
        "logo": logo, "billigst": billigst, "selskabsnavne": selskabsnavne, "tilbudstabel": tilbudstabel,
        "kort_svar": kort_svar, "figur": figur, "LINKEDIN": LINKEDIN, "MANUEL": MANUEL, "faqblok": faqblok, "adressetjek": adressetjek, "shell": shell,
        "binding_tekst": binding_tekst, "gen": gen, "maaned": maaned, "BASE": BASE, "HIST": HIST, "aendringer": aendringer, "kort_dato": kort_dato, "kampagne_slut": kampagne_slut, "vinderkort": vinderkort, "BILLIGST": BILLIGST, "I_DAG_ISO": I_DAG_ISO, "knap_html": knap_html, "annonce": annonce, "tabel_adr": tabel_adr, "aar1_hist": aar1_hist, "mindstepris": mindstepris, "I_DAG": I_DAG, "daekning_afsnit": daekning_afsnit, "DAEKNING": DAEKNING, "vd": vd, "egenskaber": egenskaber, "pct": pct, "kampagne_slut_kort": kampagne_slut_kort, "tot_mdr": tot_mdr, "fordeling_bar": fordeling_bar,
    }
    minificer_css()
    lav = min((a.get("intro_pris") or a["pris"]) for a in TILBUD)
    n_sel = len({a["udbyder"] for a in TILBUD})
    OG["std"] = delebillede("fibernetoverblik.png", f"Opdateret {dato(I_DAG_ISO)}", "Sammenlign fibernet",
                            f"{len(TILBUD)} tilbud", f"{n_sel} udbydere · kilde ved hver pris · fibernetoverblik.dk")
    navne_b = " og ".join(sorted({(a.get('udbyder_navn') or SELSKABER[a['udbyder']]['navn']) for a in TILBUD if a['aar1'] == BILLIGST['aar1']}))
    OG["billigste"] = delebillede("billigste-fibernet.png", f"Opdateret {dato(I_DAG_ISO)}", "Billigste fibernet i dag",
                                  f"fra {kr(lav)} kr./md.", f"{navne_b} · {kr(BILLIGST['aar1'])} kr. første år · {len(TILBUD)} tilbud sammenlignet")
    ctx["OG"] = OG
    T.byg(ctx)
    skriv_filer()
    skriv_daekning()
    print(f"Bygget {len(SIDER)} indekserbare sider, {len(TILBUD)} fibertilbud fra "
          f"{len(SELSKABER_MED_TILBUD)} selskaber.")


IKON_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#0f766e"/>'
            '<circle cx="28" cy="28" r="14" fill="none" stroke="#fff" stroke-width="5.5"/><path d="M38.5 38.5L50 50" stroke="#fff" '
            'stroke-width="6" stroke-linecap="round"/><path d="M20 30c4 0 6-6 10-6 3 0 4 4 7 4" stroke="#ff8a5c" stroke-width="4" '
            'fill="none" stroke-linecap="round"/></svg>')


def skriv_filer():
    sti_d = os.path.join(ROD, "data", "sidedatoer.json")
    gl = json.load(open(sti_d, encoding="utf-8")) if os.path.exists(sti_d) else {}
    ny = {}
    for s_ in SIDER:
        h_ = SIDE_HASH.get(s_)
        ny[s_] = gl[s_] if s_ in gl and gl[s_][0] == h_ else [h_, I_DAG_ISO]
    with open(sti_d, "w", encoding="utf-8") as f:
        json.dump(ny, f, ensure_ascii=False, indent=0, sort_keys=True)
    sm = "".join(f"<url><loc>{BASE}{s}</loc><lastmod>{ny[s][1]}</lastmod></url>" for s in sorted(SIDER))
    with open(os.path.join(ROD, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    with open(os.path.join(ROD, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nDisallow: /api/\nSitemap: {BASE}/sitemap.xml\n")
    with open(os.path.join(ROD, ".htaccess"), "w", encoding="utf-8") as f:
        f.write(f"""# Bygget af _build/build.py
RewriteEngine On
RewriteCond %{{HTTPS}} off [OR]
RewriteCond %{{HTTP_HOST}} ^www\\. [NC]
RewriteRule ^ https://{DOM}%{{REQUEST_URI}} [L,R=301]
ErrorDocument 404 /404.html
# Gamle adresser (fiber -> fibernet, 21. december 2026)
Redirect 301 /billigste-fiber/ https://{DOM}/billigste-fibernet/\nRedirect 301 /fiber-uden-binding/ https://{DOM}/fibernet-uden-binding/\nRedirect 301 /fiberselskaber/ https://{DOM}/fibernet-udbydere/\nRedirect 301 /netejere/ https://{DOM}/fibernet-netejere/\nRedirect 301 /faa-fiber-indlagt/ https://{DOM}/faa-fibernet-indlagt/\nRedirect 301 /kan-ikke-faa-fiber/ https://{DOM}/kan-ikke-faa-fibernet/\nRedirect 301 /skift-fiberselskab/ https://{DOM}/skift-fibernet-udbyder/\nRedirect 301 /mbit/ https://{DOM}/fibernet-hastighed/\nRedirect 301 /hiper/ https://{DOM}/hiper-fibernet/\nRedirect 301 /ewii/ https://{DOM}/ewii-fibernet/\nRedirect 301 /waoo/ https://{DOM}/waoo-fibernet/\nRedirect 301 /bornfiber/ https://{DOM}/bornfiber-fibernet/\n<IfModule mod_headers.c>
 <FilesMatch "\\.(css|js|woff2|svg|webp)$">
  Header set Cache-Control "public, max-age=31536000, immutable"
 </FilesMatch>
 <FilesMatch "\\.json$">
  Header set Cache-Control "public, max-age=86400"
 </FilesMatch>
 Header always set X-Content-Type-Options "nosniff"
 Header always set Referrer-Policy "strict-origin-when-cross-origin"
</IfModule>
<IfModule mod_deflate.c>
 AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml
</IfModule>
""")
    with open(os.path.join(ROD, "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(IKON_SVG)
    with open(os.path.join(ROD, "data", "_faq.json"), "w", encoding="utf-8") as f:
        json.dump(FAQ_SET, f, ensure_ascii=False)
    with open(os.path.join(ROD, "data", "_tilbud.json"), "w", encoding="utf-8") as f:
        json.dump(TILBUD, f, ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main()
