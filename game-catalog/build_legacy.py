"""Tariffs for the games the website had before the catalog (CS:S, FiveM, ...): billing-catalog-legacy.json + alloc-plan-legacy.json.

Run: python3 -I build_legacy.py
The eggs are those that already exist on the panel (several per game): the spec names the egg ID, chosen as the newest plain one.
NONE of them was run by the e2e test: the products are created hidden and must not be opened before that.
Ports: pools like build_alloc_plan.py, after the ones of the catalog games (from 11970).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_tariffs as BT

HERE = os.path.dirname(os.path.abspath(__file__))
SHOOT, SURV, MP, RACE = "Shooters", "Survival & Sandbox", "GTA / RP", "Other"
# key (= site slug = billing category slug), name, nest, egg name, egg id, maxp, tiers, ram0, rampp, cpu0, cpupp, disk, st, ports[(variable, role, stride)], en, ru, de, ua
GAMES = [
 ("css", "Counter-Strike Source", "Counter-Strike", "Counter-Strike: Source", 277, 32, [16, 24, 32], 600, 15, 100, 4, 8, True, [("SERVER_PORT", "game", 1)],
  "Classic tactical shooter with custom maps and SourceMod plugins."),
 ("fivem", "FiveM", "GTA V (FiveM / RAGE:MP / alt:V)", "FiveM2025", 354, 2000, [32, 64, 128, 256], 2500, 40, 150, 6, 15, True,
  [("SERVER_PORT", "game", 1), ("TXHOST_TXA_PORT", "web", 1)], "GTA V roleplay servers with your own resources, scripts and txAdmin."),
 ("altv", "Alt:V", "GTA V (FiveM / RAGE:MP / alt:V)", "alt:V NEW", 331, 2000, [32, 64, 128], 1500, 20, 100, 4, 8, True,
  [("SERVER_PORT", "game", 1)], "GTA V multiplayer with JavaScript and C# resources."),
 ("arkse", "ARK: Survival Evolved", "ARK", "Ark: Survival Evolved", 394, 100, [10, 20, 40, 70], 6500, 60, 200, 15, 40, True,
  [("SERVER_PORT", "game", 2), ("QUERY_PORT", "query", 1), ("RCON_PORT", "rcon", 1)], "Dinosaur survival with DLC maps and Steam Workshop mods."),
 ("garrysmod", "Garrys Mod", "Source Engine (other)", "Garrys Mod", 388, 128, [16, 32, 64], 800, 20, 100, 6, 15, True,
  [("SERVER_PORT", "game", 1)], "Sandbox with game modes and addons from the Workshop."),
 ("7dtd", "7 Days to Die", "7 Days To Die", "7 Days To Die", 431, 8, [2, 4, 8], 4500, 400, 200, 20, 20, True,
  [("SERVER_PORT", "game", 4), ("TELNET_PORT", "admin", 1)], "Zombie survival with crafting, base building and mods."),
 ("space-engineers", "Space Engineers", "Space Engineers", "Space Engineers NEW", 428, 16, [4, 8, 16], 4000, 200, 200, 15, 15, True,
  [("SERVER_PORT", "game", 1), ("STEAM_PORT", "query", 1), ("REMOTEAPI_PORT", "admin", 1)], "Space sandbox: build ships and stations, community mods."),
 ("arma3", "Arma 3", "Arma 3", "Arma 3", 408, 40, [16, 32, 40], 2000, 50, 150, 8, 20, True,
  [("SERVER_PORT", "game", 5)], "Military simulation with tactical maps and mods."),
 ("unturned", "Unturned", "Unturned", "Unturned", 251, 24, [8, 16, 24], 1000, 60, 100, 6, 5, True,
  [("SERVER_PORT", "game", 3)], "Blocky zombie survival with Workshop mods."),
 ("mta", "Multi Theft Auto", "GTA San Andreas (SA-MP / open.mp / MTA)", "Multi Theft Auto", 437, 255, [32, 64, 128], 400, 8, 100, 2, 5, True,
  [("SERVER_PORT", "game", 1), ("SERVER_WEBPORT", "web", 1)], "GTA San Andreas multiplayer with Lua scripts."),
 ("rdr2", "Red Dead Redemption 2", "RedM", "RedM", 402, 32, [8, 16, 32], 3000, 80, 150, 8, 15, True,
  [("SERVER_PORT", "game", 1), ("TXADMIN_PORT", "web", 1)], "Red Dead roleplay servers on RedM."),
 ("killingfloor2", "Killing Floor 2", "Survival / Other games", "Killing Floor 2", 247, 12, [6, 10, 12], 2500, 150, 150, 12, 20, True,
  [("SERVER_PORT", "game", 1), ("QUERY_PORT", "query", 1), ("WEB_ADMIN_PORT", "web", 1)], "Co-op zombie shooter with Workshop content."),
 ("squad", "Squad", "Squad", "Squad NEW", 443, 50, [20, 40, 50], 5000, 60, 200, 15, 60, True,
  [("SERVER_PORT", "game", 1), ("QUERY_PORT", "query", 1), ("BEACON_PORT", "beacon", 1)], "Large-scale tactical team shooter."),
 ("l4d2", "Left 4 Dead 2", "Source Engine (other)", "Left 4 Dead 2", 313, 4, [2, 3, 4], 800, 60, 100, 15, 15, True,
  [("SERVER_PORT", "game", 1)], "Co-op zombie shooter with custom campaigns."),
 ("dayz", "DayZ", "DayZ", "DayZ", 326, 110, [20, 40, 60], 4000, 60, 150, 10, 20, True,
  [("SERVER_PORT", "game", 1), ("QUERY_PORT", "query", 1), ("RCON_PORT", "rcon", 1)], "Hardcore zombie survival with Workshop mods."),
 ("samp", "SA:MP", "GTA San Andreas (SA-MP / open.mp / MTA)", "SA-MP", 309, 1000, [50, 200, 500], 150, 1, 100, 0.1, 5, False,
  [("SERVER_PORT", "game", 1)], "GTA San Andreas multiplayer: roleplay and freeroam."),
]
EXISTING_CATEGORY = {"dayz", "samp"}  # have a category with a free tariff already
USED = [(2001, 2021), (2300, 2362), (3000, 3100), (3300, 3349), (7777, 7801), (8888, 8912), (17777, 17797), (19800, 19820), (22001, 22050),
        (25565, 25650), (27001, 27098), (27100, 27120), (28015, 28150), (9100, 11962)]
LISTEN = {22, 53, 80, 2022, 8080, 8443, 8766, 8767, 9090, 27001, 27002, 27051, 27052, 61209}
POOL = 20
cur = 11970
games, pools = [], []
for i, (key, name, nest, egg, egg_id, maxp, tiers, ram0, rampp, cpu0, cpupp, disk, st, ports, desc) in enumerate(GAMES):
    gm = dict(key=key, tiers=tiers, ram0=ram0, rampp=rampp, cpu0=cpu0, cpupp=cpupp, disk=disk, st=st)
    t = BT.tariffs(gm)
    cores = [x["cores"] for x in t]; rams = [x["ram"] for x in t]; disks = [x["disk"] for x in t]
    ranges = {}
    for var, role, stride in ports:
        span = POOL * stride
        while any(not (cur + span - 1 < a or cur > b) for a, b in USED) or any(cur <= x <= cur + span - 1 for x in LISTEN):
            cur += 1
        pools.append({"game": key, "variable": var, "role": role, "first": cur, "last": cur + span - 1, "stride": stride,
                      "ports": [cur + k * stride for k in range(POOL)], "proto": "both",
                      "public": role not in ("rcon", "admin")})
        ranges[var] = "%d-%d" % (cur, cur + span - 1)
        cur += span + 1
    assert cur < 32000
    game = {
        "key": key, "name": name, "sort": 90 + i, "nest": nest, "egg": egg, "egg_id": egg_id, "server_name": name[:40],
        "description": {"en": desc}, "ports_ranges": ranges,
        "variants": [{"name": x["name"], "cpu": x["cores"] * 100, "memory": x["ram"], "disk": x["disk"], "players": x["players"],
                      "description": {l: x[l] for l in ("en", "ru", "de", "ua")}} for x in t],
        "bounds": {"ram_min": min(rams), "ram_max": BT.ceil_to(max(max(rams) * 2, 8), BT.RAM_LIMITS), "ram_step": 1,
                   "cpu_min": min(cores), "cpu_max": min(16, BT.ceil_to(max(max(cores) * 2, 4), BT.CPU_LIMITS)), "cpu_step": 1,
                   "disk_min": min(disks), "disk_max": BT.ceil_to(max(disks) * 3, BT.DISK_LIMITS), "disk_step": 5},
        "load_profile": {"base_ram_gb": round(ram0 / 1024, 2), "ram_per_player_mb": rampp, "base_cpu": round(cpu0 / 100, 2), "cpu_per_player": round(cpupp / 100, 4)},
    }
    if key in EXISTING_CATEGORY:
        game["existing_category"] = True
    games.append(game)
json.dump({"version": 1, "games": games}, open(os.path.join(HERE, "billing-catalog-legacy.json"), "w"), ensure_ascii=False, indent=1)
json.dump({"version": 1, "node": 8, "pools": pools}, open(os.path.join(HERE, "alloc-plan-legacy.json"), "w"), indent=1)
print("games", len(games), "variants", sum(len(g["variants"]) for g in games), "pools", len(pools), "allocations", sum(len(p["ports"]) for p in pools), "ports", pools[0]["first"], "-", pools[-1]["last"])
for g in games:
    print(g["key"], " / ".join("%s %dc %dG %dG %dp" % (v["name"], v["cpu"] // 100, v["memory"], v["disk"], v["players"]) for v in g["variants"]), "| max %dG %dc %dG" % (g["bounds"]["ram_max"], g["bounds"]["cpu_max"], g["bounds"]["disk_max"]))
