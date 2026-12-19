# Docker images to add to Harbor (harbor.mygamehost.net/mygamehost/…)

Checked against Harbor on 2026-12-17: 172 tags in projects `games`, `yolks`, `installers`, `apps`.
Mapping rule used by our fork (`Eggs/yolks`): `ghcr.io/<owner>/steamcmd:X` → `yolks:steamcmd_X`, `…/yolks:X` → `yolks:X`, `…/games:X` → `games:X`, `…/installers:X` → `installers:X`.

## Missing (needed by the games in this catalog)

| Harbor target | Source / how to build | Needed by |
|---|---|---|
| `harbor.mygamehost.net/mygamehost/installers:java_11` | `ghcr.io/pelican-eggs/installers:java_11` | Minecraft: Fabric |
| `harbor.mygamehost.net/mygamehost/installers:java_17` | `ghcr.io/pelican-eggs/installers:java_17` | Minecraft: Modrinth modpack |
| `harbor.mygamehost.net/mygamehost/installers:java_21` | `ghcr.io/pelican-eggs/installers:java_21` | Minecraft: FTB modpacks, Minecraft: Quilt |
| `harbor.mygamehost.net/mygamehost/installers:java_8` | `ghcr.io/pelican-eggs/installers:java_8` | Minecraft: CurseForge modpack, Minecraft: FTB modpacks |

## Do NOT add: swap the image inside the egg instead

| Image in egg | Used by | What to do |
|---|---|---|
| `yolks:box64` | Factorio, Minecraft: Vanilla Bedrock | ARM64-only variant of the egg (Factorio ARM64, Bedrock ARM64). No ARM nodes: import the amd64 egg variant instead. |
| `eclipse-temurin:16-jdk-focal` | StarMade | StarMade egg: replace with harbor yolks:java_16 (exists). |
| `alpine:latest` | OpenTTD | OpenTTD egg installer: replace with harbor installers:alpine (exists). |

## Everything else is already in Harbor

| Harbor tag | Games |
|---|---|
| `games:hytale` | Hytale |
| `games:minetest` | Luanti (Minetest) |
| `games:mohaa` | Medal of Honor: Allied Assault |
| `games:source` | Black Mesa, CS2D, Fistful of Frags, Left 4 Dead, No More Room in Hell, Rising World, Starbound |
| `games:thebattleforwesnoth` | The Battle for Wesnoth |
| `games:valheim` | Valheim |
| `installers:alpine` | Medal of Honor: Allied Assault, Xonotic, Zandronum (Doom) |
| `installers:debian` | ARK: Survival Ascended, Abiotic Factor, Among Us (Impostor), AssaultCube, BATTALION: Legacy, Banana Shooter, BeamNG: BeamMP, Black Mesa, Brickadia, CS2D, Core Keeper, CryoFall, Don't Starve Together, ET: Legacy, ETS2 / ATS Convoy, Eco, Empyrion: Galactic Survival, Enshrouded, Factorio, Fistful of Frags, Ground Branch, HumanitZ, Hurtworld, Hytale, IOSoccer, Icarus, Insurgency (2014), Insurgency: Sandstorm, Left 4 Dead, Longvinter, Luanti (Minetest), Midnight Ghost Hunt, Mindustry, Mordhau, Mount & Blade II: Bannerlord, Myth of Empires, Necesse, Neverwinter Nights: EE, Nightingale, No More Room in Hell, OpenArena, OpenRA, Operation: Harsh Doorstop, Path of Titans, Pavlov VR, Post Scriptum, Quake Live, RimWorld Together, Rising World, RuneScape: Dragonwilds, SCP: Secret Laboratory, Smalland: Survive the Wilds, Soldat, Soulmask, Space Station 14, StarRupture, Starbound, Stationeers, Stormworks, Subnautica (Nitrox), Sven Co-op, Team Fortress 2 Classic, Teeworlds / DDNet / DDRace, Terraria (vanilla / tShock / tModLoader), The Battle for Wesnoth, The Forest, The Front, The Isle: Evrima, Tower Unite, Trackmania (2020), Urban Terror, V Rising, VEIN, Valheim, Veloren, Vintage Story, Windrose, Wreckfest, Wreckfest 2, Wurm Unlimited |
| `yolks:debian` | AssaultCube, BeamNG: BeamMP, Factorio, Longvinter, Neverwinter Nights: EE, OpenArena, OpenTTD, Path of Titans, Teeworlds / DDNet / DDRace, Terraria (vanilla / tShock / tModLoader), Trackmania (2020), Urban Terror, Zandronum (Doom) |
| `yolks:dotnet_10` | Space Station 14, Vintage Story |
| `yolks:dotnet_3.1` | RimWorld Together |
| `yolks:dotnet_6` | Among Us (Impostor), CryoFall, RimWorld Together, Terraria (vanilla / tShock / tModLoader) |
| `yolks:dotnet_7` | Among Us (Impostor), RimWorld Together, Vintage Story |
| `yolks:dotnet_8` | Among Us (Impostor), Space Station 14, Terraria (vanilla / tShock / tModLoader), Vintage Story |
| `yolks:dotnet_9` | Space Station 14, Subnautica (Nitrox), Terraria (vanilla / tShock / tModLoader) |
| `yolks:java_11` | Mindustry |
| `yolks:java_16` | StarMade |
| `yolks:java_8` | Rising World |
| `yolks:mono_latest` | Brickadia, OpenRA, SCP: Secret Laboratory, Subnautica (Nitrox), Terraria (vanilla / tShock / tModLoader) |
| `yolks:steamcmd_debian` | BATTALION: Legacy, Banana Shooter, Core Keeper, Don't Starve Together, ET: Legacy, ETS2 / ATS Convoy, HumanitZ, Hurtworld, IOSoccer, Insurgency (2014), Mordhau, Necesse, Nightingale, Operation: Harsh Doorstop, Post Scriptum, Quake Live, RuneScape: Dragonwilds, Smalland: Survive the Wilds, Soldat, Soulmask, Sven Co-op, Team Fortress 2 Classic, Teeworlds / DDNet / DDRace, The Front, The Isle: Evrima, Tower Unite, VEIN, Wurm Unlimited, Xonotic |
| `yolks:steamcmd_dotnet` | Eco |
| `yolks:steamcmd_proton` | ARK: Survival Ascended, Abiotic Factor, Enshrouded, Midnight Ghost Hunt, Myth of Empires, StarRupture, Windrose |
| `yolks:steamcmd_ubuntu` | Insurgency: Sandstorm, Pavlov VR, Stationeers |
| `yolks:ubuntu` | Veloren |
| `yolks:wine_latest` | Icarus, Mordhau, Mount & Blade II: Bannerlord, The Forest, V Rising, Wreckfest, Wreckfest 2 |
| `yolks:wine_staging` | Empyrion: Galactic Survival, Ground Branch, Stormworks, V Rising |
