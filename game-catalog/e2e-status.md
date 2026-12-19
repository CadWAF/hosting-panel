# E2E status (node-pl-1, small tariff, install + visibility)

**57 of 85 games pass.**

## Pass

Valheim, V Rising, ARK: Survival Ascended, Abiotic Factor, Soulmask, Icarus, The Forest, Core Keeper, Empyrion: Galactic Survival, Vintage Story, Stationeers, VEIN, Nightingale, Windrose, StarRupture, RuneScape: Dragonwilds, Terraria (vanilla / tShock / tModLoader), Factorio, Necesse, Hurtworld, Smalland: Survive the Wilds, Myth of Empires, Wurm Unlimited, Rising World, StarMade, Space Station 14, Veloren, Mindustry, CryoFall, Mordhau, Insurgency (2014), Insurgency: Sandstorm, Post Scriptum, Black Mesa, No More Room in Hell, Left 4 Dead, Fistful of Frags, Quake Live, Xonotic, Urban Terror, OpenArena, AssaultCube, Medal of Honor: Allied Assault, SCP: Secret Laboratory, Ground Branch, Operation: Harsh Doorstop, BATTALION: Legacy, The Front, Wreckfest, Wreckfest 2, ETS2 / ATS Convoy, Stormworks, OpenTTD, Teeworlds / DDNet / DDRace, Soldat, The Isle: Evrima, Among Us (Impostor)


## Need your credentials (not invented by the test)

- Don't Starve Together: SERVER_TOKEN (Klei)
- Eco: Strange Cloud account
- Subnautica (Nitrox): Steam login
- Brickadia: BRICKADIA_TOKEN
- Starbound: Steam login
- Pavlov VR: Steam/server token
- Banana Shooter: Steam login
- Tower Unite: token/key
- BeamNG: BeamMP: AUTHKEY
- Trackmania (2020): Nadeo server account
- Mount & Blade II: Bannerlord: AUTH_TOKEN
- Path of Titans: AG_AUTH_TOKEN

## Egg / game / image problems to decide on

- Enshrouded: under Proton only the wrapper stays alive, no game process, no log folder (steamcmd_proton_py312)
- HumanitZ: Linux server binary missing after install
- Hytale: panel returned HTTP 504 (Cloudflare) on the order
- Longvinter: git-lfs does not deliver the server binary
- Midnight Ghost Hunt: under Proton the game process exits silently after Vulkan/DLSS init (steamcmd_proton_py312)
- Sven Co-op: svends_i686 segfaults right after Steam init, also in a bare container
- Team Fortress 2 Classic: upstream moved to wiki.tf2classified.com, versions.json is now a wiki page: egg is stale
- ET: Legacy: etlded missing after install
- Zandronum (Doom): runtime image lacks libjpeg.so.8
- CS2D: download page changed, client.zip not found
- IOSoccer: srcds_run missing after install (egg lacks the Source base appids)
- Neverwinter Nights: EE: nwserver-linux segfaults at start
- OpenRA: ready line never seen
- Luanti (Minetest): game "minetest" not found in Luanti (needs a subgame)
- The Battle for Wesnoth: built from source in the installer, binary missing
- RimWorld Together: GameServer not found after unzip

## Other


## Catalog changes made because of tests
- Stationeers base RAM 2 -> 4 GB; Black Mesa disk 12 -> 40 GB; Post Scriptum disk 30 -> 45 GB; StarRupture disk 20 -> 30 GB.
- Images: yolks:steamcmd_proton_py312, yolks:wine_staging and installers:java_8/11/17/21 verified in Harbor; no temporary swaps left except steamcmd_proton -> steamcmd_proton_py312 (make it the default image name when the old tag is rebuilt).

