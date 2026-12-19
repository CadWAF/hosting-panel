"""Card art (1200x600, 2:1) for the games whose card image is only a logo: Steam hero as background + Steam logo on top.

Run: python3 -I build_cards.py   (needs Google Chrome; downloads from the Steam CDN into cards/src/)
Output: cards/<slug>.jpg  -> copy to New Site src/public/assets/images/cards/ and set games.card_image.
"""
import os, subprocess, urllib.request, pathlib
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "cards" / "src"; OUT = HERE / "cards"; SRC.mkdir(parents=True, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CDN = "https://cdn.cloudflare.steamstatic.com/steam/apps/%d/%s"
# slug: (steam appid, accent colour for the fallback glow)
STEAM = {"7dtd": 251570, "space-engineers": 244850, "arma3": 107410, "unturned": 304930, "squad": 393380, "l4d2": 550,
         "garrysmod": 4000, "killingfloor2": 232090, "dayz": 221100, "arkse": 346110, "rdr2": 1174180,
         "satisfactory": 526870, "armareforger": 1874880}
CSS = """*{margin:0;box-sizing:border-box}body{width:1200px;height:600px;overflow:hidden;background:#0b1220;position:relative}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,10,20,.10) 0%,rgba(6,10,20,.30) 45%,rgba(6,10,20,.78) 100%),radial-gradient(70% 60% at 50% 55%,rgba(6,10,20,.35),transparent 70%)}
.logo{position:absolute;left:50%;top:52%;transform:translate(-50%,-50%);max-width:66%;max-height:50%;filter:drop-shadow(0 6px 18px rgba(0,0,0,.65))}"""

def get(url, dest):
    if dest.exists() and dest.stat().st_size > 1000: return True
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        dest.write_bytes(urllib.request.urlopen(req, timeout=30).read()); return True
    except Exception as e:
        print("  no", url, e); return False

# no Steam art: the existing logo on a dark gradient (slug: (logo file on the site, gradient))
OWN = {"altv": ("altv.png", "radial-gradient(90% 120% at 50% 40%,#14532d 0%,#052e1b 55%,#020b07 100%)"),
       "mta": ("mta.png", "radial-gradient(90% 120% at 50% 40%,#3b3b3b 0%,#161616 55%,#050505 100%)")}
for slug, (fname, grad) in OWN.items():
    logo = SRC / (slug + "_logo.png")
    if not get("https://mygamehost.net/assets/images/" + fname, logo): continue
    page = SRC / (slug + ".html")
    page.write_text('<!doctype html><meta charset=utf-8><style>%s body{background:%s}.logo{max-height:62%%;max-width:40%%;border-radius:26px}</style><div class=shade style="background:none"></div><img class=logo src="%s">' % (CSS, grad, logo.name))
    png = SRC / (slug + ".png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1200,600",
                    "--virtual-time-budget=4000", "--screenshot=%s" % png, "file://%s" % page], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-q:v", "3", str(OUT / (slug + ".jpg"))], check=True)
    print("ok", slug)

for slug, appid in STEAM.items():
    hero, logo = SRC / (slug + "_hero.jpg"), SRC / (slug + "_logo.png")
    if not get(CDN % (appid, "library_hero.jpg"), hero) or not get(CDN % (appid, "logo.png"), logo):
        print("skip", slug); continue
    page = SRC / (slug + ".html")
    page.write_text('<!doctype html><meta charset=utf-8><style>%s</style><img class=bg src="%s"><div class=shade></div><img class=logo src="%s">' % (CSS, hero.name, logo.name))
    png = SRC / (slug + ".png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=1200,600", "--virtual-time-budget=4000", "--screenshot=%s" % png, "file://%s" % page],
                   check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-q:v", "3", str(OUT / (slug + ".jpg"))], check=True)
    print("ok", slug)
