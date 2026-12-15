#!/usr/bin/env python3
"""Generate ad HTML (en/de) and render PNGs with headless Chrome."""
import subprocess, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
MARK = '''<svg viewBox="0 0 32 32" class="mark"><rect width="32" height="32" rx="7.5" fill="#1d4ed8"/><g fill="#fff"><rect x="7" y="7.25" width="18" height="4.5" rx="1.5"/><rect x="7" y="13.75" width="10.5" height="4.5" rx="1.5"/><path d="M20.25 13.1 25.6 16l-5.35 2.9z" stroke="#fff" stroke-width="1" stroke-linejoin="round"/><rect x="7" y="20.25" width="18" height="4.5" rx="1.5"/></g><g fill="#1d4ed8"><circle cx="9.75" cy="9.5" r="1"/><circle cx="9.75" cy="16" r="1"/><circle cx="9.75" cy="22.5" r="1"/></g></svg>'''
T = {
 "en": dict(
  h_main="Your game server.<br>Online in minutes.", s_main="Game server hosting with a control panel built for players and admins.", cta="Get started at mygamehost.net",
  h_ddos="Keep your server<br>online. Always.", s_ddos="DDoS protection for game servers, so attacks don't end your session.", 
  h_free="Start for free.", s_free="Deploy a free game server and manage it from one simple panel.",
  h_bak="Never lose<br>your world.", s_bak="Automatic backups and one-click restore for your game server.",
  h_games="Your game.<br>Your server.", s_games="Minecraft, CS2, Rust, DayZ, Satisfactory, Arma Reforger and more.",
  h_ctl="One panel.<br>Many servers.", s_ctl="Run several game servers from one plan, with mods, plugins and files in one place.",
  badge="Special offer", h_deal="Great games.<br>Affordable plans.", s_deal="Start with a free server, upgrade when you're ready. Ask for the current deals.", cta_deal="See current offers at mygamehost.net",
  f=["DDoS protection","Backups","Quick setup","Mods & plugins"], games="Games", lead="Hosting for", more="and more"),
 "de": dict(
  h_main="Dein Gameserver.<br>In Minuten online.", s_main="Gameserver-Hosting mit einem Control Panel für Spieler und Admins.", cta="Jetzt starten auf mygamehost.net",
  h_ddos="Dein Server<br>bleibt online.", s_ddos="DDoS-Schutz für Gameserver, damit Angriffe deine Session nicht beenden.",
  h_free="Starte kostenlos.", s_free="Richte einen kostenlosen Gameserver ein und verwalte ihn in einem einfachen Panel.",
  h_bak="Verliere nie<br>deine Welt.", s_bak="Automatische Backups und Wiederherstellung mit einem Klick für deinen Gameserver.",
  h_games="Dein Spiel.<br>Dein Server.", s_games="Minecraft, CS2, Rust, DayZ, Satisfactory, Arma Reforger und mehr.",
  h_ctl="Ein Panel.<br>Viele Server.", s_ctl="Betreibe mehrere Gameserver mit einem Tarif – Mods, Plugins und Dateien an einem Ort.",
  badge="Sonderangebot", h_deal="Starke Spiele.<br>Faire Tarife.", s_deal="Starte mit einem kostenlosen Server und wechsle, wenn du bereit bist. Frag nach den aktuellen Angeboten.", cta_deal="Aktuelle Angebote auf mygamehost.net",
  f=["DDoS-Schutz","Backups","Schneller Start","Mods & Plugins"], games="Spiele", lead="Hosting für", more="und mehr"),
}
CSS = '''*{box-sizing:border-box;margin:0}body{font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;color:#fff;overflow:hidden}
.bg{position:absolute;inset:0;background:radial-gradient(120% 90% at 85% 0%,#2563eb 0%,#1d4ed8 35%,#0b1b4d 100%)}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.06) 1px,transparent 1px);background-size:60px 60px;mask-image:linear-gradient(135deg,transparent 30%,#000 100%)}
.wrap{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:space-between}
.brand{display:flex;align-items:center;gap:18px;font-weight:700;letter-spacing:-.01em}.mark{border-radius:22%}
h1{font-weight:800;letter-spacing:-.035em;line-height:1.02}p.s{opacity:.85;line-height:1.35;font-weight:400}
.cta{display:inline-block;background:#fff;color:#1d4ed8;font-weight:700;border-radius:999px}
.chips{display:flex;flex-wrap:wrap}.chip{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.25);border-radius:999px;font-weight:600}
.badge{align-self:flex-start;background:#fbbf24;color:#0b1b4d;font-weight:800;border-radius:999px;text-transform:uppercase;letter-spacing:.06em;margin-bottom:var(--bm,24px)}.big{position:absolute;opacity:.12}.big svg{width:100%!important;height:100%!important}.big,.big *{max-width:none}.cta{align-self:flex-start}.chips{justify-content:var(--j,flex-start)}'''
def page(w,h,k,t,sc,hk,sk,chips=False,center=False,deal=False):
    # sc = scale factor based on min dimension
    p=sc
    chip_html=''.join(f'<span class="chip">{html.escape(c)}</span>' for c in t["f"]) if chips else ''
    al='align-items:center;text-align:center;--j:center;' if center else ''
    return f'''<!DOCTYPE html><html lang="{k}"><head><meta charset="utf-8"><style>{CSS}
body{{width:{w}px;height:{h}px}}.wrap{{padding:{70*p}px}}.mark{{width:{64*p}px;height:{64*p}px}}.brand{{font-size:{34*p}px}}
h1{{font-size:{92*p}px}}p.s{{font-size:{36*p}px;margin-top:{26*p}px;max-width:{820*p if not center else 760*p}px}}.cta{{font-size:{34*p}px;padding:{24*p}px {44*p}px}}
.chips{{gap:{14*p}px;margin-bottom:{40*p}px}}.chip{{font-size:{28*p}px;padding:{12*p}px {26*p}px}}
.badge{{font-size:{26*p}px;padding:{10*p}px {26*p}px;--bm:{28*p}px}}.mid{{display:flex;flex-direction:column;{al}}}.brand{{{'justify-content:center;' if center else ''}}}.bot{{display:flex;flex-direction:column;{al}}}
.big{{width:{min(w,h)*0.9}px;height:{min(w,h)*0.9}px;right:-{min(w,h)*0.15}px;top:{(h-min(w,h)*0.9)/2 if h>w else h*0.08}px;opacity:.07}}{'.cta{align-self:center}' if center else ''}
</style></head><body><div class="bg"></div><div class="grid"></div><div class="big">{MARK}</div>
<div class="wrap"><div class="brand">{MARK}<span>MyGameHost</span></div>
<div class="mid">{('<span class="badge">'+t["badge"]+'</span>') if deal else ''}<h1>{t[hk]}</h1><p class="s">{t[sk]}</p></div>
<div class="bot"><div class="chips">{chip_html}</div><span class="cta">{t["cta_deal"] if deal else t["cta"]}</span></div></div></body></html>'''
def games_page(w,h,k,t):
    names=["Minecraft","CS2","Rust","DayZ","Satisfactory","Arma Reforger","CS 1.6","open.mp"]
    ch=''.join(f'<span class="chip">{n}</span>' for n in names)+f'<span class="chip">+ {t["more"]}</span>'
    s=h/1350
    return f'''<!DOCTYPE html><html lang="{k}"><head><meta charset="utf-8"><style>{CSS}
body{{width:{w}px;height:{h}px}}.wrap{{padding:{80*s}px}}.mark{{width:{64*s}px;height:{64*s}px}}.brand{{font-size:{34*s}px}}
h1{{font-size:{104*s}px}}p.s{{font-size:{38*s}px;margin-top:{26*s}px}}.cta{{font-size:{36*s}px;padding:{26*s}px {48*s}px}}
.chips{{gap:{16*s}px;margin-top:{50*s}px}}.chip{{font-size:{36*s}px;padding:{16*s}px {32*s}px}}.big{{width:{h*0.8}px;height:{h*0.8}px;right:-{h*0.25}px;top:{h*0.1}px}}
</style></head><body><div class="bg"></div><div class="grid"></div><div class="big">{MARK}</div>
<div class="wrap"><div class="brand">{MARK}<span>MyGameHost</span></div>
<div><h1>{t["h_games"]}</h1><p class="s">{t["lead"]}:</p><div class="chips">{ch}</div></div>
<div><span class="cta">{t["cta"]}</span></div></div></body></html>'''
def layouts(k,t):
    return {
     "01-square-main-1080x1080":(1080,1080,page(1080,1080,k,t,1,"h_main","s_main",chips=True)),
     "02-banner-ddos-1200x628":(1200,628,page(1200,628,k,t,.58,"h_ddos","s_ddos")),
     "03-story-free-1080x1920":(1080,1920,page(1080,1920,k,t,1.3,"h_free","s_free",chips=True,center=True)),
     "04-square-backups-1080x1080":(1080,1080,page(1080,1080,k,t,1,"h_bak","s_bak")),
     "05-portrait-games-1080x1350":(1080,1350,games_page(1080,1350,k,t)),
     "07-square-deal-1080x1080":(1080,1080,page(1080,1080,k,t,1,"h_deal","s_deal",chips=True,deal=True)),
     "08-banner-deal-1200x628":(1200,628,page(1200,628,k,t,.58,"h_deal","s_deal",deal=True)),
     "06-banner-panel-1500x500":(1500,500,page(1500,500,k,t,.5,"h_ctl","s_ctl")),
    }
for k,t in T.items():
    for name,(w,h,doc) in layouts(k,t).items():
        src=ROOT/"src"/k; src.mkdir(exist_ok=True)
        f=src/f"{name}.html"; f.write_text(doc,encoding="utf-8")
        subprocess.run([CHROME,"--headless=new","--disable-gpu","--hide-scrollbars",f"--window-size={w},{h}","--force-device-scale-factor=1",f"--screenshot={ROOT/k/(name+'.png')}",f"file://{f}"],check=True,capture_output=True)
        print(k,name)
