#!/usr/bin/env python3
"""Generates, from data.py + testspec.py + the pelican-eggs checkout:
  <panel>/database/eggs-catalog/<nest>/<egg>.json   PTDL_v2 eggs with every image pointed at harbor.mygamehost.net
  <panel>/database/eggs-catalog/catalog.json        nest, game, egg name and the load profile of each egg
  <panel>/tests/e2e/games/<game>.json               e2e test definition per game
Usage: python3 -I gen_panel.py <path to pelican-eggs checkouts dir> <panel repo>"""
import copy, json, math, os, re, sys, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, PANEL = sys.argv[1], sys.argv[2]
HARBOR = "harbor.mygamehost.net/mygamehost/"
os.chdir(HERE)

def load(name):
    spec = importlib.util.spec_from_file_location(name, name + ".py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
D, T = load("data"), load("testspec")
EGGS = json.load(open("eggs-dedup.json"))
DROP = {"yolks:box64"}                                  # ARM-only image variants: no ARM nodes
SWAP = {"eclipse-temurin:16-jdk-focal": "yolks:java_16", "alpine:latest": "installers:alpine",
        "yolks:steamcmd_proton": "yolks:steamcmd_proton_py312"}

def norm(img):
    img = img.strip()
    p = img.split("/", 1)[1] if "/" in img else img
    _, rest = p.split("/", 1) if "/" in p else ("", p)
    repo, tag = rest.split(":", 1) if ":" in rest else (rest, "latest")
    if repo == "steamcmd": return "yolks:steamcmd_" + tag
    if repo == "yolks": return "yolks:" + tag
    return repo + ":" + tag

def harbor(img):
    n = norm(img)
    if n in DROP: return None
    return HARBOR + SWAP.get(n, n)

def match(prefix, d): return d == prefix or d.startswith(prefix + "/")
def kebab(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def pick_file(entry):
    best = None
    for f in entry["files"]:
        d = json.load(open(os.path.join(SRC, f)))
        if d.get("meta", {}).get("version") != "PTDL_v2": continue
        score = 0 if "pterodactyl" in os.path.basename(f) else 1
        if "arm64" in d["name"].lower() or "arm" in os.path.basename(f).lower().split("-"): score += 5   # ARM variants
        if best is None or score < best[0]: best = (score, f, d)
    return best

def rewrite(egg):
    egg = copy.deepcopy(egg)
    imgs = {}
    for label, image in egg["docker_images"].items():
        h = harbor(image)
        if h: imgs[label] = h
    egg["docker_images"] = imgs
    for v in egg.get("variables", []):  # the panel refuses a variable without validation rules
        if not str(v.get("rules", "")).strip(): v["rules"] = "nullable|string"
    inst = egg.get("scripts", {}).get("installation", {})
    if inst.get("container"): inst["container"] = harbor(inst["container"]) or inst["container"]
    patch_install(egg, inst)
    first = FIRST_IMAGE.get(egg.get("name"))
    if first: egg["docker_images"] = {first[0]: HARBOR + first[1], **{k: v for k, v in egg["docker_images"].items() if v != HARBOR + first[1]}}
    return egg

# Fixes found by the e2e run: egg name -> (new installer image or None, [(old text, new text)]). Every replacement must match.
INSTALL_PATCHES = {
    "OpenArena": (None, [("http://www.openarena.ws/request.php?4", "http://download.tuxfamily.org/openarena/rel/088/openarena-0.8.8.zip")]),
    "Rimworld Together": (None, [("  | grep -i \"$MATCH\")", "  | grep -i \"Server-$MATCH\" | head -1)")]),
    "Team Fortress 2 Classic": (None, [("wiki.tf2classic.com", "wiki.tf2classified.com"),
                                       ("curl -s https://wiki.tf2classified.com/kachemak/versions.json", "curl -sL https://wiki.tf2classified.com/kachemak/versions.json")]),
    "Zandronum": (None, [('z="zandronum"$version"-${ARCH}.tar.bz2"', 'z="$(wget -q -O - https://zandronum.com/download | grep -o "zandronum[0-9.]*-${ARCH}.tar.bz2" | head -1)"')]),
    "starmade": ("installers:debian", [("apt -y install curl", "apt -y install curl wget default-jre-headless")]),
}

# The newest Impostor release needs .NET 10, the egg only lists 8, 7 and 6 (e2e: "framework 10.0.0 not found").
FIRST_IMAGE = {"Among Us - Impostor Server": (".NET 10", "yolks:dotnet_10"),
               "starmade": ("Java 21", "yolks:java_21"),
               "Mindustry": ("Java 17", "yolks:java_17")}  # Mindustry server-release is compiled for Java 17 (class file 61)  # StarMade classes are Java 21 (class file 65), the egg listed java_16

# Startup fixes found by the e2e run: egg name -> (old text, new text).
STARTUP_PATCHES = {"starmade": ("-jar {{SERVER_JARFILE}}", "-javaagent:StarMade.jar --add-opens=java.base/jdk.internal.ref=ALL-UNNAMED "
                                "--add-opens=java.base/java.nio=ALL-UNNAMED -jar {{SERVER_JARFILE}}")}  # new StarMade refuses to start without the agent

def patch_install(egg, inst):
    sp = STARTUP_PATCHES.get(egg.get("name"))
    if sp:
        if sp[0] not in egg["startup"]: raise SystemExit("startup patch for %s does not match" % egg["name"])
        egg["startup"] = egg["startup"].replace(*sp)
    patch = INSTALL_PATCHES.get(egg.get("name"))
    if not patch: return
    image, edits = patch
    if image: inst["container"] = HARBOR + image
    script = inst.get("script", "")
    for old, new in edits:
        if old not in script: raise SystemExit("install patch for %s does not match: %r" % (egg["name"], old))
        script = script.replace(old, new)
    inst["script"] = script

def ready_line(egg):
    try: done = json.loads(egg["config"]["startup"]).get("done", "")
    except Exception: done = ""
    if isinstance(done, list): done = next((x for x in done if isinstance(x, str) and x), "")
    return done.strip()

catalog, warnings, nest_dirs = [], [], {}
os.makedirs(os.path.join(PANEL, "tests/e2e/games"), exist_ok=True)
for gm in D.G:
    cands = []
    for e in EGGS:
        if any(match(p, e["dir"]) for p in gm["egg"]):
            pk = pick_file(e)
            if pk: cands.append((e, pk))
            else: warnings.append("%s: no PTDL_v2 file in %s" % (gm["name"], e["dir"]))
    if not cands: warnings.append("%s: no importable egg" % gm["name"]); continue
    nest = gm["cat"]; ndir = kebab(nest); nest_dirs[nest] = ndir
    os.makedirs(os.path.join(PANEL, "database/eggs-catalog", ndir), exist_ok=True)
    primary = None
    spec = T.SPEC.get(gm["key"], dict(kind="listen"))
    for e, (_, f, egg) in cands:
        out = rewrite(egg)
        fname = kebab(e["dir"].replace("/", "-")) + ".json"
        with open(os.path.join(PANEL, "database/eggs-catalog", ndir, fname), "w") as fh:
            json.dump(out, fh, indent=2, ensure_ascii=False); fh.write("\n")
        catalog.append(dict(file=ndir + "/" + fname, nest=nest, game=gm["name"], key=gm["key"], name=out["name"], author=out["author"],
                            load_profile=dict(base_ram_mb=gm["ram0"], ram_per_player_mb=gm["rampp"], base_cpu=gm["cpu0"],
                                              cpu_per_player=gm["cpupp"], max_players_hint=gm["maxp"])))
        if primary is None or spec.get("egg") == e["dir"]: primary = out
    # ------------------------------------------------ e2e definition
    egg = primary
    vars_ = {v["env_variable"] for v in egg["variables"]}
    kind, proto = spec["kind"], spec.get("proto", "udp")
    portvar = spec.get("port", "SERVER_PORT")
    if portvar.split("+")[0] != "SERVER_PORT" and portvar.split("+")[0] not in vars_:
        warnings.append("%s: egg has no variable %s, probing SERVER_PORT instead" % (gm["name"], portvar)); portvar = "SERVER_PORT"
        if kind == "a2s": kind = "listen"
    ports = {"game": "SERVER_PORT"}
    probe_key = "game"
    if portvar != "SERVER_PORT":
        ports["query"] = portvar; probe_key = "query"
    ready = ready_line(egg)
    if not ready:
        warnings.append("%s: egg has no ready line, using the log kind with a generic line" % gm["name"]); kind = "log"
    game = {"name": gm["key"], "egg_name": egg["name"], "nest_name": gm["cat"], "ready_log": ready or "Started", "ports": ports,
            "probe": {"kind": kind, "port": probe_key}}
    if kind in ("listen",): game["probe"]["proto"] = proto
    if kind in ("a2s", "minecraft", "q3"): game["probe"]["expect_field"] = "name"
    name_var = spec.get("name")
    if name_var and kind in ("a2s", "q3"):
        if name_var in vars_:
            game["setting"] = {"variable": name_var, "value": "e2e-renamed-{v}", "probe_field": "name"}
        else:
            warnings.append("%s: no name variable %s in the egg, the settings step will only restart" % (gm["name"], name_var))
    if spec.get("steam") and kind == "a2s": game["launcher"] = {"kind": "steam_master", "port": probe_key}
    heavy = gm["ram0"] >= 8000
    game.update({"stop_timeout": 180 if heavy else 90, "install_timeout": int(1800 + 150 * gm["disk"]),
                 "ready_timeout": int(300 + gm["ram0"] / 1000 * 45), "timezone_log_pattern": ""})
    for extra in ("console_input", "ready_timeout", "log_files", "ready_log"):  # per-game overrides from testspec.py
        if extra in spec: game[extra] = spec[extra]
    tiers = gm["tariffs"] if "tariffs" in gm else None
    game["catalog_players"] = gm["tiers"]
    # tariffs of the catalog become the test tariffs: smallest, middle and largest plan of the game
    import build_tariffs as BT
    t = BT.tariffs(gm)
    pick = {"small": t[0], "medium": t[len(t) // 2], "large": t[-1]}
    game["tariff_limits"] = {k: {"memory": v["ram"] * 1024, "disk": v["disk"] * 1000, "cpu": v["cores"] * 100} for k, v in pick.items()}
    with open(os.path.join(PANEL, "tests/e2e/games", gm["key"] + ".json"), "w") as fh:
        json.dump(game, fh, indent=2, ensure_ascii=False); fh.write("\n")

with open(os.path.join(PANEL, "database/eggs-catalog/catalog.json"), "w") as fh:
    json.dump({"nests": {n: {"description": "MyGameHost catalog: " + n} for n in nest_dirs}, "eggs": catalog}, fh, indent=2, ensure_ascii=False); fh.write("\n")
print("games with eggs:", len({c["key"] for c in catalog}), "eggs:", len(catalog))
for w in warnings: print("WARN", w)
