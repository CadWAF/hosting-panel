#!/usr/bin/env python3
"""Builds report.html, tariffs.csv, load-profiles.csv, images-to-add.md from data.py + Harbor tags + eggs-dedup.json.
Run:  python3 -I build.py   (from this folder)"""
import csv, json, math, html, os, collections
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location("data", "data.py"); D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)

HARBOR = set(open("harbor-tags.txt").read().split())
EGGS = json.load(open("eggs-dedup.json"))
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_tariffs as BT
TIER_NAMES, NAMESETS, TIER_DESC, ceil5, tariffs = BT.TIER_NAMES, BT.NAMESETS, BT.TIER_DESC, BT.ceil5, BT.tariffs

def norm(img):
    img = img.strip()
    if not img: return None
    p = img.split("/", 1)[1] if "/" in img else img
    ns, rest = p.split("/", 1) if "/" in p else ("", p)
    repo, tag = rest.split(":", 1) if ":" in rest else (rest, "latest")
    if repo == "steamcmd": return f"yolks:steamcmd_{tag}"
    if repo == "yolks": return f"yolks:{tag}"
    return f"{repo}:{tag}"

def match(prefix, d):
    return d == prefix or d.startswith(prefix + "/")

def eggs_for(prefixes):
    out = []
    for e in EGGS:
        if any(match(p, e["dir"]) for p in prefixes): out.append(e)
    return out

def images_for(prefixes):
    used = collections.OrderedDict()
    for e in eggs_for(prefixes):
        for i in e["imgs"] + e["inst"]:
            n = norm(i)
            if n: used[n] = i
    return used

games = []
missing = collections.defaultdict(set)  # harbor tag -> games
REPLACE = {  # image used by an egg but not worth adding: swap it inside the egg
    "yolks:box64": "ARM64-only variant of the egg (Factorio ARM64, Bedrock ARM64). No ARM nodes: import the amd64 egg variant instead.",
    "eclipse-temurin:16-jdk-focal": "StarMade egg: replace with harbor yolks:java_16 (exists).",
    "alpine:latest": "OpenTTD egg installer: replace with harbor installers:alpine (exists).",
}
mapping = collections.OrderedDict()
for gm in D.G:
    imgs = images_for(gm["egg"])
    eg = eggs_for(gm["egg"])
    gm["eggdirs"] = [e["dir"] for e in eg]
    gm["images"] = [(n, n in HARBOR, o) for n, o in imgs.items()]
    if not eg: gm["nomatch"] = True
    for n, ok, o in gm["images"]:
        if not ok: missing[n].add(gm["name"])
        if n in REPLACE: gm.setdefault("replace", []).append(n)
    gm["tariffs"] = tariffs(gm)
    games.append(gm)

mc = []
for name, pref, note in D.MC:
    imgs = images_for([pref])
    im = [(n, n in HARBOR) for n in imgs]
    for n, ok in im:
        if not ok: missing[n].add("Minecraft: " + name)
    mc.append(dict(name=name, egg=pref, note=note, images=im, found=bool(eggs_for([pref]))))

replace_used = {k: sorted(missing.pop(k)) for k in list(missing) if k in REPLACE}
unmatched = [g["name"] for g in games if g.get("nomatch")]
print("games:", len(games), "unmatched eggs:", unmatched)
print("missing images:", {k: sorted(v) for k, v in missing.items()})

# ---------- CSVs ----------
with open("tariffs.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["game", "tier", "players_up_to", "vcpu_threads", "ram_gb", "disk_gb", "description_en", "description_ru"])
    for gm in games:
        for t in gm["tariffs"]:
            w.writerow([gm["name"], t["name"], t["players"], t["cores"], t["ram"], t["disk"], t["en"], t["ru"]])
with open("load-profiles.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["game", "egg_dirs", "base_ram_mb", "ram_per_player_mb", "base_cpu_pct", "cpu_per_player_pct", "max_players_hint",
                "disk_gb", "confidence", "single_thread_critical", "runtime", "ports", "mods"])
    for gm in games:
        w.writerow([gm["name"], " + ".join(gm["eggdirs"]), gm["ram0"], gm["rampp"], gm["cpu0"], gm["cpupp"], gm["maxp"],
                    gm["disk"], gm["conf"], gm["st"], gm["rt"], gm["ports"], gm["mods"]])

# ---------- images-to-add.md ----------
def pelican_src(tag):
    repo, t = tag.split(":", 1)
    return {"yolks": "ghcr.io/pelican-eggs/yolks:" + t, "installers": "ghcr.io/pelican-eggs/installers:" + t}.get(repo, tag)
with open("images-to-add.md", "w") as f:
    f.write("# Docker images to add to Harbor (harbor.mygamehost.net/mygamehost/…)\n\n")
    f.write("Checked against Harbor on 2026-12-17: 172 tags in projects `games`, `yolks`, `installers`, `apps`.\n")
    f.write("Mapping rule used by our fork (`Eggs/yolks`): `ghcr.io/<owner>/steamcmd:X` → `yolks:steamcmd_X`, "
            "`…/yolks:X` → `yolks:X`, `…/games:X` → `games:X`, `…/installers:X` → `installers:X`.\n\n")
    f.write("## Missing (needed by the games in this catalog)\n\n| Harbor target | Source / how to build | Needed by |\n|---|---|---|\n")
    for k in sorted(missing):
        f.write(f"| `harbor.mygamehost.net/mygamehost/{k}` | `{pelican_src(k)}` | {', '.join(sorted(missing[k]))} |\n")
    f.write("\n## Do NOT add: swap the image inside the egg instead\n\n| Image in egg | Used by | What to do |\n|---|---|---|\n")
    for k, v in replace_used.items(): f.write(f"| `{k}` | {', '.join(v)} | {REPLACE[k]} |\n")
    f.write("\n## Everything else is already in Harbor\n\n")
    ok = collections.defaultdict(set)
    for gm in games:
        for n, o, _ in gm["images"]:
            if o: ok[n].add(gm["name"])
    f.write("| Harbor tag | Games |\n|---|---|\n")
    for k in sorted(ok): f.write(f"| `{k}` | {', '.join(sorted(ok[k]))} |\n")

# ---------- HTML ----------
E = html.escape
cats = collections.OrderedDict()
for gm in games: cats.setdefault(gm["cat"], []).append(gm)
conf_label = {"H": "High", "M": "Medium", "L": "Low (estimate)"}
conf_cls = {"H": "ok", "M": "mid", "L": "low"}

def game_card(gm):
    imgs = "".join(f'<code class="img {"ok" if ok else "miss"}">{E(n)}</code>' for n, ok, _ in gm["images"])
    rows = "".join(f"<tr><td><b>{t['name']}</b></td><td>{t['players']}</td><td>{t['cores']}</td><td>{t['ram']} GB</td><td>{t['disk']} GB</td>"
                   f"<td>{E(t['en'])}<br><span class='ru'>{E(t['ru'])}</span></td></tr>" for t in gm["tariffs"])
    top = gm["tariffs"][-1]
    return f'''<details class="g" data-cat="{E(gm["cat"])}" data-prio="{gm["prio"]}" data-text="{E((gm["name"]+" "+gm["key"]+" "+gm["en"]).lower())}">
<summary><span class="n">{E(gm["name"])}</span><span class="pill p{gm["prio"]}">{gm["prio"]}</span>
<span class="m">{top["players"]} pl. max tier</span><span class="m">from {gm["tariffs"][0]["ram"]} GB · {gm["tariffs"][0]["cores"]} vCPU</span>
<span class="cf {conf_cls[gm["conf"]]}">{conf_label[gm["conf"]]}</span></summary>
<div class="body">
<p>{E(gm["en"])}<br><span class="ru">{E(gm["ru"])}</span></p>
<table class="t"><tr><th>Tariff</th><th>Players</th><th>vCPU</th><th>RAM</th><th>Disk</th><th>Description (EN / RU)</th></tr>{rows}</table>
<div class="kv"><div><b>Load profile</b> (panel egg): base RAM {gm["ram0"]} MB, +{gm["rampp"]} MB/player; base CPU {gm["cpu0"]}%, +{gm["cpupp"]}%/player; max players {gm["maxp"]}; disk base {gm["disk"]} GB</div>
<div><b>Runtime:</b> {E(gm["rt"])} · single-thread critical: {"yes" if gm["st"] else "no"} · <b>Ports:</b> {E(gm["ports"])} · <b>Mods:</b> {E(gm["mods"])}</div>
<div><b>Eggs (pelican-eggs):</b> {E(", ".join(gm["eggdirs"]))}</div>
<div><b>Harbor images:</b> {imgs}</div>
{f'<div class="note"><b>Note:</b> {E(gm["note"])}</div>' if gm["note"] else ""}</div></div></details>'''

body_cards = ""
for c, lst in cats.items():
    body_cards += f'<h3 class="cat">{E(c)} <span>{len(lst)}</span></h3>' + "".join(game_card(g) for g in lst)

miss_rows = "".join(f"<tr><td><code>mygamehost/{E(k)}</code></td><td><code>{E(pelican_src(k))}</code></td><td>{E(', '.join(sorted(v)))}</td></tr>" for k, v in sorted(missing.items()))
mc_rows = "".join(f"<tr><td><b>{E(m['name'])}</b></td><td>{E(m['note'])}</td><td><code>{E(m['egg'])}</code></td><td>" +
                  " ".join(f'<code class="img {"ok" if ok else "miss"}">{E(n)}</code>' for n, ok in m["images"]) + "</td></tr>" for m in mc)
wiki_rows = ""
for gm in games:
    arts = [f"{gm['key']}-server-setup (ports, first start, config)", f"{gm['key']}-admin-commands-and-settings"]
    if gm["mods"] not in ("—", ""): arts.append(f"{gm['key']}-mods-and-plugins")
    if gm["prio"] == "A": arts.append(f"{gm['key']}-ram-cpu-sizing (which plan to choose)")
    wiki_rows += f"<tr><td>{E(gm['name'])}</td><td>{'<br>'.join(E(a) for a in arts)}</td></tr>"

tot_t = sum(len(g["tariffs"]) for g in games)
A = sum(1 for g in games if g["prio"] == "A")
page = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MyGameHost: new games catalog</title>
<style>
:root{{--bg:#fafafa;--fg:#1d1d1f;--mut:#6e6e73;--bd:#e5e5ea;--card:#fff;--ac:#0071e3;--ok:#1a7f37;--mid:#9a6700;--low:#cf222e}}
@media(prefers-color-scheme:dark){{:root{{--bg:#0d0d0f;--fg:#f5f5f7;--mut:#a1a1a6;--bd:#2c2c2e;--card:#1c1c1e;--ac:#2997ff;--ok:#3fb950;--mid:#d29922;--low:#f85149}}}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.5 -apple-system,Inter,system-ui,sans-serif;background:var(--bg);color:var(--fg)}}
main{{max-width:1180px;margin:0 auto;padding:32px 20px 80px}}h1{{font-size:28px;margin:0 0 4px}}h2{{margin:40px 0 12px;font-size:20px}}
.sub{{color:var(--mut)}}nav{{position:sticky;top:0;background:var(--bg);padding:10px 0;display:flex;gap:6px;flex-wrap:wrap;z-index:5;border-bottom:1px solid var(--bd)}}
nav a{{padding:5px 12px;border:1px solid var(--bd);border-radius:999px;color:var(--fg);text-decoration:none;font-size:13px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:20px 0}}.stat{{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:12px}}
.stat b{{font-size:24px;display:block}}.tools{{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}}
input,select{{padding:8px 10px;border:1px solid var(--bd);border-radius:8px;background:var(--card);color:var(--fg);font:inherit}}
details.g{{background:var(--card);border:1px solid var(--bd);border-radius:10px;margin:6px 0}}summary{{padding:10px 14px;cursor:pointer;display:flex;gap:10px;align-items:center;flex-wrap:wrap}}
.n{{font-weight:600;min-width:200px}}.m{{color:var(--mut);font-size:13px}}.pill{{font-size:11px;padding:1px 8px;border-radius:999px;border:1px solid var(--bd)}}.pA{{color:var(--ac);border-color:var(--ac)}}
.cf{{margin-left:auto;font-size:12px}}.ok{{color:var(--ok)}}.mid{{color:var(--mid)}}.low{{color:var(--low)}}
.body{{padding:0 14px 14px}}table{{border-collapse:collapse;width:100%;font-size:14px}}th,td{{text-align:left;padding:7px 8px;border-bottom:1px solid var(--bd);vertical-align:top}}th{{color:var(--mut);font-weight:500}}
.ru{{color:var(--mut);font-size:13px}}.kv div{{margin-top:6px;font-size:13px}}code{{font:12px ui-monospace,Menlo,monospace}}code.img{{display:inline-block;margin:0 6px 4px 0;padding:1px 7px;border-radius:6px;border:1px solid var(--bd)}}
code.img.ok{{color:var(--ok)}}code.img.miss{{color:var(--low);border-color:var(--low);font-weight:600}}.cat{{margin:26px 0 6px}}.cat span{{color:var(--mut);font-weight:400;font-size:13px}}
.card{{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:14px;overflow:auto}}.note{{color:var(--mid)}}
</style><main>
<h1>New games for MyGameHost</h1><div class="sub">Source: pelican-eggs (games-steamcmd, games-standalone, minecraft) · Harbor checked 2026-12-17 · nothing is published yet</div>
<div class="stats"><div class="stat"><b>{len(games)}</b>new games</div><div class="stat"><b>{A}</b>priority A</div><div class="stat"><b>{tot_t}</b>tariffs</div>
<div class="stat"><b>{len(missing)}</b>images to add</div><div class="stat"><b>{len(mc)}</b>Minecraft cores</div></div>
<nav><a href="#games">Games &amp; tariffs</a><a href="#images">Images to add</a><a href="#mc">Minecraft cores</a><a href="#how">How tariffs are calculated</a><a href="#wiki">Wiki plan</a></nav>

<h2 id="games">Games &amp; tariffs</h2>
<div class="tools"><input id="q" placeholder="Search game…" size="26"><select id="cat"><option value="">All categories</option>{"".join(f"<option>{E(c)}</option>" for c in cats)}</select>
<select id="prio"><option value="">All priorities</option><option>A</option><option>B</option><option>C</option></select><span class="sub" id="cnt"></span></div>
<div class="sub">Priority: A = strong demand (launch first), B = moderate, C = niche (publish later or on request). Confidence = how reliable the resource numbers are.</div>
{body_cards}

<h2 id="images">Docker images missing in Harbor</h2>
<div class="card"><table><tr><th>Add to Harbor</th><th>Source</th><th>Needed by</th></tr>{miss_rows}</table></div>
<h3>Swap inside the egg (do not add)</h3><div class="card"><table><tr><th>Image in egg</th><th>Used by</th><th>What to do</th></tr>{"".join(f"<tr><td><code>{E(k)}</code></td><td>{E(', '.join(v))}</td><td>{E(REPLACE[k])}</td></tr>" for k,v in replace_used.items())}</table></div>
<p class="sub">Everything else the selected eggs use is already in Harbor (see images-to-add.md). Existing game images such as games:hytale, games:valheim, games:minetest, games:zandronum, games:mohaa, games:thebattleforwesnoth are reused.</p>

<h2 id="mc">Minecraft cores (use existing Minecraft tariffs, no new plans)</h2>
<div class="card"><table><tr><th>Core</th><th>What it is</th><th>Egg</th><th>Images</th></tr>{mc_rows}</table></div>

<h2 id="how">How the tariffs were calculated</h2>
<div class="card"><p>For each tier with N players: RAM = (base RAM + per-player RAM × N) × 1.10, rounded up to whole GB; vCPU = (base CPU + per-player CPU × N) / 100 rounded up, minimum 2 for single-thread-critical games with ≥4 GB; disk = base × (1 + 0.2 × tier index) rounded up to 5 GB.
Price is not set by hand: billing computes (RAM × price/GB + vCPU × price/core + disk × price/GB) × period. The load profile fields go into the panel egg (base_ram_mb, ram_per_player_mb, base_cpu, cpu_per_player, max_players_hint) so the billing shows "≈ N players" per plan.</p></div>

<h2 id="wiki">Wiki articles to write per game</h2>
<div class="card"><table><tr><th>Game</th><th>Proposed articles (slugs)</th></tr>{wiki_rows}</table></div>
</main>
<script>
const q=document.getElementById('q'),c=document.getElementById('cat'),p=document.getElementById('prio'),cnt=document.getElementById('cnt');
function f(){{let n=0;document.querySelectorAll('details.g').forEach(d=>{{const ok=(!q.value||d.dataset.text.includes(q.value.toLowerCase()))&&(!c.value||d.dataset.cat===c.value)&&(!p.value||d.dataset.prio===p.value);d.style.display=ok?'':'none';if(ok)n++}});cnt.textContent=n+' shown'}}
[q,c,p].forEach(e=>e.addEventListener('input',f));f();
</script></html>'''
open("report.html", "w").write(page)
print("tariffs:", tot_t)
