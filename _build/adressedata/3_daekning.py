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
tot = {"adresser": 0, "fiber": 0, "kabel": 0, "xdsl": 0, "mobil": 0, "fwa": 0, "ingen_fast": 0,
       "fiber_hast": {"under_100": 0, "100_499": 0, "500_999": 0, "1000": 0, "over_1000": 0}}
for f in sorted(glob.glob(os.path.join(adr, "p", "*.json"))):
    p = os.path.basename(f)[:4]
    d = json.load(open(f, encoding="utf-8"))
    t = fi = g = mx = 0
    for v in d["v"]:
        for h in v[1].split(" "):
            pr = d["f"][int(h[h.rfind(":") + 1:])]
            t += 1
            tot["adresser"] += 1
            if pr[0] > 0:
                tot["fiber"] += 1
                fh = tot["fiber_hast"]
                fh["under_100" if pr[0] < 100 else "100_499" if pr[0] < 500 else "500_999" if pr[0] < 1000 else "1000" if pr[0] == 1000 else "over_1000"] += 1
            if pr[2] > 0: tot["kabel"] += 1
            if pr[4] > 0: tot["xdsl"] += 1
            if pr[5] > 0: tot["mobil"] += 1
            if len(pr) > 7 and pr[7] > 0: tot["fwa"] += 1
            if pr[0] <= 0 and pr[2] <= 0 and pr[4] <= 0: tot["ingen_fast"] += 1
            if pr[0] > 0:
                fi += 1
                mx = max(mx, pr[0])
            if pr[0] >= 1000:
                g += 1
    pn.append([p, navn.get(p, ""), t, fi, g, mx])
json.dump({"kilde": "Digitaliseringsstyrelsen, Bredbåndskortlægningen", "tot": tot, "pn": pn},
          open(ud, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(pn), "postnumre,", sum(x[2] for x in pn), "adresser")
