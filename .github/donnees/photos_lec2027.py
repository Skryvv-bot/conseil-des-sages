# Photos officielles LoL Esports des joueurs LEC 2027 (et logos des équipes), pour le design Fantasy.
import json, os, re, urllib.request
KEY = "0TvQnueqKa5mxJntVWt0w4LpLfEkrV1Ta8rQBb9Z"
ROSTERS = {
 "g2-esports": ["Rooster","Lyncas","Caps","Hans Sama","Mikyx"],
 "fnatic": ["Soboro","Yike","Vladi","Doggo","Labrov"],
 "karmine-corp": ["Canna","SkewMond","kyeahoo","Caliste","Busio"],
 "mad-lions": ["BrokenBlade","Elyoya","Jojopyun","Carzzy","Alvaro"],
 "team-vitality": ["Gakgos","Sheo","Guti","Jopa","Targamas"],
 "team-heretics-lec": ["Tracyn","Razork","Jackies","Hype","Jun"],
 "giantx-lec": ["Myrwn","Thayger","Feisty","HARPOON","Piero"],
 "sk-gaming": ["Kryze","Zicssi","SlowQ","3XA","Lospa"],
 "natus-vincere": ["Zest","Rhilech","Karis","Supa","Parus"],
 "team-bds": ["Adam","Daglas","Kamiloo","SamD","Fleshy"],
}
req = urllib.request.Request("https://esports-api.lolesports.com/persisted/gw/getTeams?hl=fr-FR", headers={"x-api-key": KEY})
teams = json.load(urllib.request.urlopen(req))["data"]["teams"]
out = "img/joueurs/lec2027"; os.makedirs(out, exist_ok=True)
bad = lambda u: (not u) or "silhouette" in u.lower() or "default" in u.lower()
def get(url, path):
    url = re.sub(r"^http://", "https://", url)
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        open(path, "wb").write(data); return len(data)
    except Exception as e:
        print("échec", url, e); return 0
key = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
by_slug = {t["slug"]: t for t in teams}
manifest = {}
for slug, names in ROSTERS.items():
    t = by_slug.get(slug)
    if t and t.get("image"): get(t["image"], f"{out}/logo-{slug}.png")
    for n in names:
        cands = []
        for tt in teams:
            for p in tt.get("players") or []:
                if key(p.get("summonerName","")) == key(n):
                    cands.append((tt, p))
        # priorité : son équipe 2027, puis une équipe active, et toujours une vraie photo
        cands.sort(key=lambda c: (c[0]["slug"] != slug, c[0].get("status") != "active", bad(c[1].get("image"))))
        pick = next((c for c in cands if not bad(c[1].get("image"))), None)
        info = {"team": slug, "found": bool(pick)}
        if pick:
            tt, p = pick
            f = f"{out}/{key(n)}.png"; size = get(p["image"], f)
            info.update(file=os.path.basename(f) if size else None, src_team=tt["slug"], role=p.get("role"), first=p.get("firstName"), last=p.get("lastName"), size=size)
        manifest[n] = info
        print(n, "->", info.get("src_team"), info.get("size"))
json.dump(manifest, open(f"{out}/manifest.json", "w"), ensure_ascii=False, indent=1)
print("manquants :", [n for n, i in manifest.items() if not i.get("file")])
