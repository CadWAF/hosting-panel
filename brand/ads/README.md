# MyGameHost ad creatives (EN / DE)

Six layouts, identical set in `en/` and `de/`. Style: brand blue `#1d4ed8` gradient, white logo mark from `brand/mygamehost-mark.svg`, system Helvetica Neue. No prices, no stock images, no claims beyond what the project materials state (DDoS protection, backups, free server, multi-server panel, mods/plugins, supported games).

| File | Size | Headline EN | Headline DE |
|---|---|---|---|
| 01-square-main | 1080x1080 | Your game server. Online in minutes. | Dein Gameserver. In Minuten online. |
| 02-banner-ddos | 1200x628 | Keep your server online. Always. | Dein Server bleibt online. |
| 03-story-free | 1080x1920 | Start for free. | Starte kostenlos. |
| 04-square-backups | 1080x1080 | Never lose your world. | Verliere nie deine Welt. |
| 05-portrait-games | 1080x1350 | Your game. Your server. | Dein Spiel. Dein Server. |
| 06-banner-panel | 1500x500 | One panel. Many servers. | Ein Panel. Viele Server. |
| 07-square-deal | 1080x1080 | Great games. Affordable plans. (badge: Special offer) | Starke Spiele. Faire Tarife. (Sonderangebot) |
| 08-banner-deal | 1200x628 | same as 07 | same as 07 |

Promo layouts 07/08 contain no prices or discount figures (none exist in the project materials). To add one, edit `badge`/`h_deal`/`s_deal` in `src/build.py` and rebuild.

CTA: "Get started at mygamehost.net" / "Jetzt starten auf mygamehost.net".

## Rebuild

```bash
python3 brand/ads/src/build.py
```

Texts live in the `T` dict in `src/build.py`; it writes HTML to `src/<lang>/` and renders PNGs with headless Google Chrome.
