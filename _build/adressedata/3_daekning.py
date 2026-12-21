"""Fiberdækning pr. postnummer, regnet ud fra adressedata i assets/adr (Bredbåndskortlægningen).
Skriver data/daekning.json, som build.py bruger til afsnittet på forsiden og til CSV-filen.

    python3 _build/adressedata/3_daekning.py assets/adr data/daekning.json
"""
import glob, json, os, sys

adr, ud = sys.argv[1], sys.argv[2]
navn = {}
for f in glob.glob(os.path.join(adr, "v", "*.json")):
    for v in json.load(open(f, encoding="utf-8")):
        for p, k in v[1]:
            navn[p] = k
pn = []
for f in sorted(glob.glob(os.path.join(adr, "p", "*.json"))):
    p = os.path.basename(f)[:4]
    d = json.load(open(f, encoding="utf-8"))
    t = fi = g = mx = 0
    for v in d["v"]:
        for h in v[1].split(" "):
            pr = d["f"][int(h[h.rfind(":") + 1:])]
            t += 1
            if pr[0] > 0:
                fi += 1
                mx = max(mx, pr[0])
            if pr[0] >= 1000:
                g += 1
    pn.append([p, navn.get(p, ""), t, fi, g, mx])
json.dump({"kilde": "Digitaliseringsstyrelsen, Bredbåndskortlægningen", "pn": pn},
          open(ud, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(pn), "postnumre,", sum(x[2] for x in pn), "adresser")
