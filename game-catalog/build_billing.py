"""Builds billing-catalog.json: the spec the billing command `games:import-catalog` reads.

Run: python3 -I build_billing.py <panel repo>
Only games that passed the e2e run or need the customer's own keys go in (see SKIP). Nothing here talks to the prod.
The billing resolves nest/egg by NAME on the panel, so no prod ids are stored. Ports are only a starting point:
the node must have matching allocations and CadWAF ports before an admin unhides a product.
"""
import json, os, re, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D
import build_tariffs as BT
import translations as TR

PANEL = sys.argv[1] if len(sys.argv) > 1 else "/Users/nikita/NewProjects/MyGameHost/Panel/New_Panel-v2"
# games with problems that were decided to be skipped for now (see e2e-status.md)
SKIP = {"longvinter", "etlegacy", "wesnoth", "cs2d", "minetest", "rimworld", "openra", "hytale", "tf2", "zandronum",
        "iosoccer", "humanitz", "svencoop", "nwn", "enshrouded", "midnightghost"}
RANGE = 100  # (old proposal, not used any more: the ports come from alloc-plan.json, the pools created on the node)
ALLOC = {}
for _p in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alloc-plan.json")))["pools"]:
    ALLOC.setdefault(_p["game"], {})[_p["variable"]] = "%d-%d" % (_p["first"], _p["last"])

cat = json.load(open(os.path.join(PANEL, "database/eggs-catalog/catalog.json")))
by_key = {}
for e in cat["eggs"]:
    by_key.setdefault(e["key"], []).append(e)


def primary(gm):
    """The egg the e2e run tested (tests/e2e/games/<key>.json egg_name); the others are alternative cores."""
    eggs = by_key.get(gm["key"], [])
    tested = json.load(open(os.path.join(PANEL, "tests/e2e/games", gm["key"] + ".json")))["egg_name"]
    for e in eggs:
        if e["name"] == tested:
            return e, eggs
    return (eggs[0] if eggs else None), eggs


def first_port(text):
    m = re.search(r"\d{3,5}", text or "")
    return int(m.group(0)) if m else 0


def port_ranges(gm, egg):
    egg_json = json.load(open(os.path.join(PANEL, "database/eggs-catalog", egg["file"])))
    ranges, used = {}, set()
    base = first_port(gm["ports"]) or 27015

    def add(var, start):
        start = max(1025, min(start, 65000 - RANGE))
        while any(abs(start - u) < RANGE for u in used):
            start += RANGE
        used.add(start)
        ranges[var] = "%d-%d" % (start, start + RANGE - 1)

    add("SERVER_PORT", base)
    for v in egg_json["variables"]:
        n = v["env_variable"]
        if n.endswith("_PORT") and n != "SERVER_PORT":
            d = str(v.get("default_value") or "")
            add(n, int(d) if d.isdigit() and int(d) > 1024 else base + 1)
    return ranges


# the doubling rule overshoots where a 4th tier was added by hand: (ram, cpu) maximum of the configurator
MAX_OVERRIDE = {"valheim": (16, 8), "vrising": (32, 16)}

games = []
for i, gm in enumerate(D.G):
    if gm["key"] in SKIP or gm["key"] not in TR.T:
        continue
    egg, eggs = primary(gm)
    if not egg:
        raise SystemExit("no egg for " + gm["key"])
    t = BT.tariffs(gm)
    cores = [x["cores"] for x in t]; rams = [x["ram"] for x in t]; disks = [x["disk"] for x in t]
    games.append({
        "key": gm["key"], "name": gm["name"], "sort": 20 + len(games),  # after the games that are sold already; the column is small (max ~250)
        "category": {"name": gm["cat"], "names": {l: TR.CATS[gm["cat"]][i2] for i2, l in enumerate(TR.LANGS)}},
        "description": dict(zip(TR.LANGS, TR.T[gm["key"]])),
        "nest": egg["nest"], "egg": egg["name"], "other_eggs": [e["name"] for e in eggs if e is not egg],
        "ports_ranges": ALLOC[gm["key"]],
        "server_name": gm["name"][:40],
        "variants": [{"name": x["name"], "cpu": x["cores"] * 100, "memory": x["ram"], "disk": x["disk"], "players": x["players"],
                      "description": {l: x[l] for l in TR.LANGS}} for x in t],
        "bounds": {"ram_min": min(rams), "ram_max": BT.ceil_to(max(max(rams) * 2, 8), BT.RAM_LIMITS), "ram_step": 1,
                   "cpu_min": min(cores), "cpu_max": min(16, BT.ceil_to(max(max(cores) * 2, 4), BT.CPU_LIMITS)), "cpu_step": 1,
                   "disk_min": min(disks), "disk_max": BT.ceil_to(max(disks) * 3, BT.DISK_LIMITS), "disk_step": 5},
        "load_profile": {"base_ram_gb": round(gm["ram0"] / 1024, 2), "ram_per_player_mb": gm["rampp"],
                         "base_cpu": round(gm["cpu0"] / 100, 2), "cpu_per_player": round(gm["cpupp"] / 100, 4)},
        "note": gm.get("note", ""),
    })
    if gm["key"] in MAX_OVERRIDE:
        games[-1]["bounds"]["ram_max"], games[-1]["bounds"]["cpu_max"] = MAX_OVERRIDE[gm["key"]]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "billing-catalog.json")
json.dump({"version": 1, "games": games}, open(out, "w"), ensure_ascii=False, indent=1)
open(out, "a").write("\n")
print("games:", len(games), "variants:", sum(len(g["variants"]) for g in games), "->", out)
multi = [g["key"] for g in games if g["other_eggs"]]
print("games with alternative eggs (not sold yet):", multi)
