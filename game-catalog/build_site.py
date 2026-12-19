"""Builds site-catalog.json: the games for mygamehost.net (php artisan games:import-catalog) and copies their card images.

Run: python3 -I build_site.py   (reads billing-catalog.json for the list, data.py for players/mods, images/site for art)
The games are created INACTIVE on the site; the site shows a game only when it is active and its billing category is not hidden.
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "/Users/nikita/NewProjects/MyGameHost/New Site/src"
bill = json.load(open(os.path.join(HERE, "billing-catalog.json")))["games"]
meta = {g["key"]: g for g in D.G}
out = []
for i, b in enumerate(bill):
    k = b["key"]; m = meta[k]
    src = os.path.join(HERE, "images/site", k + "@2x.png")
    if not os.path.exists(src): sys.exit("no image for " + k)
    dst = os.path.join(SITE, "public/assets/images/games/catalog", k + ".png")
    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
    out.append({"slug": k, "name": m["name"], "description_key": "game_%s_desc" % k,
                "card_image": "/assets/images/games/catalog/%s.png" % k,
                "players": "1-%d" % m["maxp"], "mods": (m.get("mods") or None), "sort_order": 1000 + i * 10})
json.dump({"games": out}, open(os.path.join(SITE, "database/data/site-catalog.json"), "w") if os.makedirs(os.path.join(SITE, "database/data"), exist_ok=True) is None else None, ensure_ascii=False, indent=1)
for lang in ("en", "ru", "de", "ua"):
    tr = json.load(open(os.path.join(HERE, "translations/%s.json" % lang)))
    # one short description per tariff: the site takes it by the key plan_desc_<game>_<tariff name>
    for b in bill:
        for v in b["variants"]:
            tr["plan_desc_%s_%s" % (b["key"], v["name"].lower())] = v["description"]["ua" if lang == "ua" else lang]
    f = os.path.join(SITE, "resources/lang/%s.json" % lang)
    cur = json.load(open(f)); clash = [x for x in tr if x in cur and cur[x] != tr[x]]
    if clash: sys.exit("clash %s %s" % (lang, clash[:3]))
    cur.update({x: v for x, v in tr.items() if x not in cur})
    json.dump(cur, open(f, "w"), ensure_ascii=False, indent=4); open(f, "a").write("\n")
print("games", len(out))
