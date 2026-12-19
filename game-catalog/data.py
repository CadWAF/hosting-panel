# Single source of truth for the new-games catalog.
# Resource model (matches panel eggs.load_profile + billing "Resources" tab):
#   ram0   = MB the server takes with 0 players (world loaded)
#   rampp  = MB per extra player
#   cpu0   = % of ONE thread at rest (100 = one thread)
#   cpupp  = % of one thread per player
#   disk   = GB for install + saves + a little headroom
#   tiers  = player counts for the ready-made tariffs (plan i = server that fits that many players)
#   conf   = H (official or many agreeing sources) / M (hosting guides, agree roughly) / L (estimate, sources conflict)
#   rt     = native (Linux) / wine / proton / java / dotnet / mono
# fields: key, name, cat, prio, egg dirs (prefix match in pelican-eggs), rt, maxp, tiers, ram0, rampp, cpu0, cpupp, disk, st, conf, ports, mods, en, ru, note

G = []
def g(key, name, cat, prio, egg, rt, maxp, tiers, ram0, rampp, cpu0, cpupp, disk, st, conf, ports, mods, en, ru, note=""):
    G.append(dict(key=key, name=name, cat=cat, prio=prio, egg=egg if isinstance(egg, list) else [egg], rt=rt, maxp=maxp,
                  tiers=tiers, ram0=ram0, rampp=rampp, cpu0=cpu0, cpupp=cpupp, disk=disk, st=st, conf=conf, ports=ports,
                  mods=mods, en=en, ru=ru, note=note))

S = "Survival & Sandbox"; SH = "Shooters"; RC = "Racing & Sim"; ST = "Strategy & Arcade"; CO = "Co-op & Indie"

# ---------------- Survival & Sandbox (priority A) ----------------
g("valheim","Valheim",S,"A","valheim","native",20,[4,6,10,20],3000,300,100,20,10,True,"M","2456-2458/udp","BepInEx, Valheim Plus",
  "Viking survival co-op: build, sail, fight bosses. Up to 10 friends on a dedicated world with BepInEx mod support.",
  "Выживание викингов в коопе: стройте, плавайте, убивайте боссов. До 10 игроков, поддержка модов BepInEx.",
  "Eggs: vanilla / BepInEx / Valheim Plus = cores. Real load grows with mods and world age.")
g("vrising","V Rising",S,"A","v_rising","wine",60,[10,20,40,60],4000,200,150,15,15,True,"M","9876-9877/udp","BepInEx",
  "Vampire survival with castle building. Server simulates every castle, including offline players.",
  "Выживание за вампира со строительством замков. Сервер считает все замки, в том числе офлайн-игроков.",
  "Windows server under Wine: CPU is heavier than a native Linux server. RAM driven by castle count.")
g("enshrouded","Enshrouded",S,"A","enshrouded","proton",16,[4,8,16],4500,150,200,25,20,True,"H","15636-15637/udp","—",
  "Voxel survival RPG with a huge flame-altar world. Keen Games formula: ~4.4 GB + 100 MB per player.",
  "Воксельная выживалка-RPG с огромным миром. Формула Keen Games: ~4,4 ГБ + 100 МБ на игрока.",
  "Proton image. Single-core clock matters more than core count.")
g("asa","ARK: Survival Ascended",S,"A","ark_survival_ascended","proton",70,[10,20,40,70],11000,250,200,25,40,True,"M","7777/udp, 27020/tcp (RCON)","CurseForge mods",
  "Dinosaur survival on Unreal Engine 5. One map needs ~10-11 GB RAM before the first player joins.",
  "Выживание с динозаврами на Unreal Engine 5. Одна карта занимает ~10-11 ГБ ОЗУ ещё до входа игроков.",
  "Cluster = one server per map (RAM x number of maps). Big mods (Primal Fear etc.) can double RAM.")
g("abiotic","Abiotic Factor",S,"A","abiotic_factor","proton",24,[4,6,12],3000,700,150,30,20,True,"M","7777/udp, 27015/udp","—",
  "Co-op sci-fi survival in an underground research facility, up to 6-24 players.",
  "Кооперативное sci-fi выживание в подземной лаборатории, до 6-24 игроков.",
  "Hosting guides: 8 GB for 6 players, 16 GB for 12. We use the lower, measured-style estimate.")
g("soulmask","Soulmask",S,"A","soulmask","native",50,[10,20,50],12000,300,200,30,30,True,"M","8777/udp, 27015/udp","Workshop, PvE/PvP",
  "Tribal survival with controllable NPCs and a huge map. Heavy server: ~11-12 GB used before anyone joins.",
  "Племенное выживание с управляемыми NPC и огромной картой. Тяжёлый сервер: ~11-12 ГБ ОЗУ до входа игроков.",
  "Developer guidance: 16 GB and 2-4 cores for one server process.")
g("icarus","Icarus",S,"A","icarus","wine",8,[4,8],6000,1000,200,60,25,True,"M","17777/udp, 27015/udp","—",
  "Session-based survival on a hostile alien planet by Dean Hall, up to 8 players per prospect.",
  "Сессионное выживание на враждебной планете от Дина Холла, до 8 игроков на прилёт.",
  "CPU-hungry (single thread). Several sources recommend 16 GB for 8 players.")
g("theforest","The Forest",S,"B","the_forest","wine",8,[4,8],2500,400,150,20,10,True,"M","8766/udp, 27015/udp, 27016/udp","—",
  "Plane crash on a cannibal-infested island. Co-op for up to 8 players.",
  "Крушение самолёта на острове с каннибалами. Кооператив до 8 игроков.","Old Unity server, runs under Wine.")
g("dst","Don't Starve Together",S,"A","dont_starve","native",64,[6,12,24],2000,100,100,10,5,True,"M","10999/udp (+10998 caves)","Workshop mods, Caves shard",
  "Co-op survival with a hand-drawn art style. Master + Caves shards, Workshop mod support.",
  "Кооперативное выживание в рисованном стиле. Шарды Master + Caves, моды из Workshop.","Caves shard doubles the RAM.")
g("corekeeper","Core Keeper",S,"B","core_keeper","native",100,[4,8,16],1200,100,100,10,6,True,"M","UDP via Steam Datagram / direct","—",
  "Top-down mining sandbox in an underground world, 2-100 players.",
  "Подземная 2D-песочница с добычей ресурсов, 2-100 игроков.","")
g("eco","Eco",S,"B","eco","dotnet",100,[10,25,50],3000,100,150,10,10,True,"M","3000/udp, 3001/tcp, 3001/udp","Mods, web UI",
  "Society simulation about ecology and economy: the players build a civilisation and save the planet.",
  "Симулятор общества: игроки строят цивилизацию и спасают планету, экология и экономика.","")
g("empyrion","Empyrion: Galactic Survival",S,"B","empyrion","wine",20,[6,12,20],4000,300,150,25,20,True,"M","30000/udp+","Scenarios, mods",
  "Space survival: ships, planets, bases, factions.","Космическое выживание: корабли, планеты, базы, фракции.","Windows server under Wine.")
g("vintagestory","Vintage Story",S,"B","vintage_story","dotnet",20,[6,12,24],1500,150,100,10,5,True,"M","42420/tcp","Mods",
  "Voxel survival with realistic crafting, temperature and seasons.",
  "Воксельное выживание с реалистичным крафтом, температурой и сезонами.","")
g("stationeers","Stationeers",S,"B","stationeers","native",10,[4,8,10],4000,200,100,20,10,True,"M","27016/udp, 27500/udp","BepInEx",
  "Space-station engineering and survival with a detailed atmosphere simulation.",
  "Инженерное выживание на космической станции с детальной симуляцией атмосферы.","")
g("vein","VEIN",S,"A","vein","native",16,[4,8,16],3500,300,150,20,15,True,"L","7777/udp, 27015/udp","—",
  "Post-apocalyptic co-op survival with a living, parasite-infested world.",
  "Постапокалиптическое кооперативное выживание в мире, заражённом паразитами.","Early Access: numbers change between patches (sources say 4-16 GB).")
g("humanitz","HumanitZ",S,"B","humanitz","native",24,[6,12,24],3500,250,150,15,15,True,"M","7777/udp, 27015/udp","—",
  "Top-down zombie survival with base building, up to 24 players.",
  "Зомби-выживание с видом сверху и строительством баз, до 24 игроков.","")
g("nightingale","Nightingale",S,"B","nightingale","native",6,[2,4,6],6000,800,200,40,30,True,"L","7777/udp","—",
  "Gaslamp-fantasy survival crafting through fae realms.","Выживание в мире фей и викторианского фэнтези, крафт и миры-реалмы.","Guides: 8-16 GB. Sources not official.")
g("hytale","Hytale",S,"A","hytale","java",50,[5,15,50],3000,200,150,20,10,True,"M","5520/udp (QUIC)","Mods, plugins",
  "Block adventure RPG from Hypixel Studios. Java 25 server, view distance is the main load lever.",
  "Блочная приключенческая RPG от Hypixel Studios. Java-сервер, главный рычаг нагрузки - дальность прорисовки.",
  "Image games:hytale already in Harbor. Cutting view distance 480 -> 192 blocks cuts CPU/RAM dramatically.")
g("windrose","Windrose",S,"B","windrose","proton",10,[2,4,10],6000,1000,200,50,35,True,"M","7777/udp","—",
  "Pirate-themed co-op survival, up to 8-10 players.","Пиратское кооперативное выживание, до 8-10 игроков.","Sources: 8 GB for 2, 12 GB for 4, 16 GB for 8-10.")
g("starrupture","StarRupture",S,"B","star_rupture","proton",4,[2,4],6000,1000,200,40,30,True,"L","7777/udp","—",
  "Co-op factory building and survival on a hostile planet.","Кооперативное строительство заводов и выживание на враждебной планете.","Early Access; sources range from 4 to 20 GB. Verify before launch.")
g("dragonwilds","RuneScape: Dragonwilds",S,"B","runescape_dragonwilds","native",10,[4,6,10],2000,1000,150,30,15,True,"H","7777/udp","—",
  "Co-op survival crafting set in Gielinor. Jagex formula: 2 GB base + 1 GB per player.",
  "Кооперативная выживалка в мире RuneScape. Формула Jagex: 2 ГБ база + 1 ГБ на игрока.","")
g("terraria","Terraria (vanilla / tShock / tModLoader)",S,"A",["terraria"],"native",16,[4,8,16],1500,150,100,10,5,True,"M","7777/tcp","tShock plugins, tModLoader mods",
  "2D sandbox adventure. Cores: vanilla, tShock (plugins), tModLoader (Calamity, Thorium...).",
  "2D-песочница. Ядра: vanilla, tShock (плагины), tModLoader (Calamity, Thorium и др.).",
  "Sized for tModLoader (heavy case). Vanilla needs ~0.5-1 GB. 64-bit tModLoader needed above 4 GB.")
g("factorio","Factorio",S,"A","factorio/factorio","native",50,[5,10,25],800,100,100,10,5,True,"M","34197/udp","Mods (Krastorio, SE...)",
  "Factory-building classic. Load depends on factory size and single-core speed, not on player count.",
  "Классика про постройку фабрик. Нагрузка зависит от размера фабрики и скорости одного ядра, а не от числа игроков.",
  "Use the debian egg (box64 ARM image not needed). Mega-bases: 8-16 GB, 3.8 GHz+.")
g("necesse","Necesse",S,"C","necesse","native",100,[4,10,20],600,15,100,3,3,False,"M","14159/udp","Mods",
  "Cosy 2D settlement + adventure co-op.","Уютная 2D-игра про поселения и приключения в коопе.","")
g("longvinter","Longvinter",S,"C","longvinter","native",32,[8,16,32],1500,50,100,10,5,True,"L","7777/udp, 27016/udp","—",
  "Cozy multiplayer survival with a trading economy.","Уютное мультиплеерное выживание с торговлей.","")
g("hurtworld","Hurtworld",S,"C","hurtworld","native",100,[20,50,100],2000,40,100,10,10,True,"L","12871/udp","—",
  "Open-world survival, Rust-like PvP.","Выживание в открытом мире с PvP, похоже на Rust.","Old game: low demand.")
g("smalland","Smalland: Survive the Wilds",S,"C","smalland_survive_the_wilds","native",10,[4,6,10],5000,300,200,30,25,True,"L","7777/udp","—",
  "Tiny-hero survival in a giant world.","Выживание в роли крошечного героя в гигантском мире.","")
g("myth","Myth of Empires",S,"C","myth_of_empires","proton",100,[10,20,50],8000,100,200,20,40,True,"L","12888/udp+","—",
  "Chinese-style PvP/PvE survival with sieges.","Китайское PvP/PvE-выживание с осадами.","Heavy server; small audience.")
g("wurm","Wurm Unlimited",S,"C","wurm_unlimited","java",20,[6,12,20],1500,60,100,10,5,True,"L","3724/tcp, 27016/udp","Mods",
  "Sandbox MMO where you shape everything.","Песочница-MMO, в которой можно изменить всё.","")
g("risingworld","Rising World",S,"C","rising_world","native",25,[6,12,25],1000,50,100,10,5,True,"L","4255/tcp+udp","Plugins",
  "Voxel survival-sandbox.","Воксельная песочница с выживанием.","")
g("starmade","StarMade",S,"C","starmade","java",32,[6,12,32],2000,100,150,15,5,True,"L","4242/tcp","Mods",
  "Space-ship building sandbox.","Песочница про постройку космических кораблей.","Egg uses eclipse-temurin image: we use Harbor java_16 instead.")
g("subnautica","Subnautica (Nitrox)",S,"C","subnautica_nitrox_mod","dotnet",8,[2,4,8],1000,100,100,10,5,True,"L","11000/udp","Nitrox",
  "Underwater survival co-op through the Nitrox mod.","Подводное выживание в коопе через мод Nitrox.","")
g("brickadia","Brickadia",S,"C","brickadia","mono",32,[8,16,32],2500,100,150,15,10,True,"L","7777/udp","—",
  "Brick-building multiplayer sandbox.","Мультиплеерная песочница из кирпичиков.","")
g("spacestation14","Space Station 14",S,"B","spacestation_14","dotnet",100,[20,50,100],2000,25,200,5,5,True,"M","1212/tcp+udp","Content packs",
  "Open-source roleplay sim on a space station.","Открытая ролевая симуляция на космической станции.","")
g("veloren","Veloren",S,"C","veloren","native",100,[20,50,100],1500,15,150,10,5,True,"L","14004/tcp+udp","—",
  "Open-source voxel RPG.","Открытая воксельная RPG.","")
g("starbound","Starbound",S,"C","starbound","native",16,[4,8,16],600,20,100,5,5,False,"M","21025/tcp","Workshop mods",
  "2D space exploration sandbox.","2D-песочница про исследование космоса.","Egg uses games:source image (available).")
g("mindustry","Mindustry",S,"C","mindustry","java",50,[8,20,50],400,8,100,3,1,False,"M","6567/tcp+udp","Plugins",
  "Tower-defence factory game.","Тауэр-дефенс с фабриками.","")
g("cryofall","CryoFall",S,"C","cryofall","dotnet",100,[10,25,50],800,15,100,3,3,False,"L","6000/udp","—",
  "2D sci-fi survival.","2D sci-fi выживание.","")
g("midnightghost","Midnight Ghost Hunt",CO,"C","midnight_ghost_hunt","proton",10,[4,6,10],2000,100,150,15,10,True,"L","7777/udp","—",
  "Asymmetric ghost-hunt party game.","Асимметричная игра про охоту на призраков.","")

# ---------------- Shooters ----------------
g("mordhau","Mordhau",SH,"A","mordhau","native",40,[16,32,40],2500,50,150,10,20,True,"M","7777/udp, 15000/udp","Maps, mods",
  "Medieval multiplayer melee, up to 40+ players with big team battles.",
  "Средневековая мультиплеерная рубка, до 40+ игроков и большие командные бои.","")
g("insurgency","Insurgency (2014)",SH,"A","insurgency","native",32,[16,24,32],800,25,100,5,8,True,"M","27015/udp","SourceMod, maps",
  "Tactical Source-engine shooter.","Тактический шутер на движке Source.","")
g("sandstorm","Insurgency: Sandstorm",SH,"A","insurgency_sandstorm","native",32,[16,24,32],3500,100,200,15,25,True,"M","27102/udp, 27131/udp","Mods (mod.io), Checkpoint/Push/...",
  "Modern tactical FPS, co-op and PvP.","Современный тактический шутер, кооператив и PvP.","")
g("postscriptum","Post Scriptum",SH,"B","post_scriptum","native",80,[40,64,80],4500,40,200,10,45,True,"M","10037/udp, 7787/udp","Maps",
  "WWII large-scale infantry shooter.","Масштабный шутер про пехоту Второй мировой.","")
g("blackmesa","Black Mesa",SH,"B","black_mesa","native",32,[16,24,32],800,25,100,5,40,True,"M","27015/udp","SourceMod",
  "Half-Life remake, multiplayer deathmatch.","Ремейк Half-Life, мультиплеерный дезматч.","")
g("svencoop","Sven Co-op",SH,"B","svencoop","native",32,[8,16,32],300,10,60,3,3,False,"H","27015/udp","AngelScript, maps",
  "Half-Life co-op with thousands of maps.","Кооператив по Half-Life с тысячами карт.","")
g("nmrih","No More Room in Hell",SH,"C","nmrih","native",16,[8,12,16],600,20,100,5,8,True,"M","27015/udp","SourceMod",
  "Realistic zombie survival co-op.","Реалистичный зомби-кооператив на выживание.","")
g("l4d1","Left 4 Dead",SH,"C","left4dead","native",8,[4,8],600,50,100,10,6,True,"M","27015/udp","SourceMod",
  "Classic zombie co-op.","Классический кооператив про зомби.","L4D2 is already on the site.")
g("fof","Fistful of Frags",SH,"C","fof","native",32,[12,24,32],500,15,100,5,5,True,"M","27015/udp","SourceMod",
  "Wild-West arena shooter.","Аркадный шутер на Диком Западе.","")
g("tf2","Team Fortress 2 Classic",SH,"B","team_fortress_2_classic","native",32,[16,24,32],800,30,100,8,15,True,"M","27015/udp","SourceMod, MvM, custom maps",
  "Class-based team shooter (TF2 Classic mod). Vanilla TF2 egg already exists in the panel (Source nest).",
  "Командный шутер с классами (мод TF2 Classic). Яйцо ванильного TF2 уже есть в панели (Source).","Also run CS:GO legacy, DoD:S, HL2DM via the custom Source egg.")
g("quakelive","Quake Live",SH,"C","quake_live","native",16,[8,16],400,20,80,10,3,True,"M","27960/udp","Maps",
  "Arena FPS.","Аренный шутер.","")
g("xonotic","Xonotic",SH,"C","xonotic","native",32,[12,24,32],300,15,60,8,2,True,"M","26000/udp","Maps",
  "Free fast arena shooter.","Бесплатный быстрый аренный шутер.","")
g("urbanterror","Urban Terror",SH,"C","urbanterror","native",32,[12,24,32],200,8,60,5,2,True,"M","27960/udp","Maps",
  "Tactical Quake 3 mod.","Тактический шутер на движке Quake 3.","")
g("openarena","OpenArena",SH,"C","openarena","native",32,[12,24,32],200,6,60,5,1,True,"M","27960/udp","Maps",
  "Free Quake 3-style deathmatch.","Бесплатный дезматч в стиле Quake 3.","")
g("assaultcube","AssaultCube",SH,"C","cubeengine","native",20,[10,20],128,4,50,3,1,False,"M","28763/udp","Maps",
  "Lightweight FPS (also Cube 2: Sauerbraten).","Лёгкий FPS (и Cube 2: Sauerbraten).","")
g("etlegacy","ET: Legacy",SH,"C","wolfenstein_enemy_territory","native",64,[16,32,64],300,6,60,5,2,True,"M","27960/udp","Maps, lua",
  "Wolfenstein: Enemy Territory community engine.","Движок сообщества для Wolfenstein: Enemy Territory.","")
g("zandronum","Zandronum (Doom)",SH,"C","doom","native",32,[8,16,32],250,8,60,5,2,False,"M","10666/udp","WADs",
  "Multiplayer Doom, co-op and deathmatch. Harbor image games:zandronum exists.","Мультиплеерный Doom, кооператив и дезматч. Образ games:zandronum уже есть в Harbor.","")
g("mohaa","Medal of Honor: Allied Assault",SH,"C","mohaa","native",64,[16,32,64],200,4,60,5,2,False,"M","12203/udp","Maps",
  "Classic WWII FPS. Harbor image games:mohaa exists.","Классический шутер про Вторую мировую. Образ games:mohaa уже есть в Harbor.","")
g("scpsl","SCP: Secret Laboratory",SH,"A","scpsl","mono",35,[10,20,35],1500,60,150,10,6,True,"M","7777/udp","EXILED plugins",
  "Asymmetric horror: SCPs vs humans.","Асимметричный хоррор: SCP против людей.","")
g("pavlov","Pavlov VR",SH,"C","pavlov_vr","native",24,[10,16,24],2500,100,150,10,20,True,"L","7777/udp, 8177/udp","Workshop maps",
  "VR tactical shooter.","VR-тактический шутер.","")
g("groundbranch","Ground Branch",SH,"C","ground_branch","wine",16,[8,12,16],3000,120,150,15,20,True,"L","7777/udp","—",
  "Tactical SWAT-like shooter.","Тактический шутер в стиле SWAT.","")
g("harshdoorstop","Operation: Harsh Doorstop",SH,"C","operation_harsh_doorstop","native",32,[16,24,32],3500,100,150,10,15,True,"L","7777/udp","—",
  "Free tactical shooter.","Бесплатный тактический шутер.","")
g("battalion","BATTALION: Legacy",SH,"C","battalion_legacy","native",32,[16,24,32],3000,100,150,10,20,True,"L","7777/udp","—",
  "Tactical FPS.","Тактический FPS.","")
g("thefront","The Front",SH,"C","thefront","native",50,[16,32,50],6000,100,200,10,30,True,"L","7777/udp","—",
  "Survival shooter.","Шутер-выживание.","")
g("banana","Banana Shooter",SH,"C","banana_shooter","native",16,[8,12,16],800,40,100,5,3,True,"L","7777/udp","—",
  "Fast arcade FPS.","Быстрый аркадный FPS.","")
g("tower","Tower Unite",CO,"C","tower_unite","native",24,[8,16,24],2000,80,100,10,10,True,"L","7777/udp","Workshop",
  "Social multiplayer game with a casino and minigames.","Социальная мультиплеерная игра с казино и мини-играми.","")
g("cs2d","CS2D",SH,"C","cs2d","native",32,[16,32],150,2,50,3,1,False,"M","36963/udp","Lua",
  "2D Counter-Strike lookalike.","2D-аналог Counter-Strike.","")
g("iosoccer","IOSoccer",SH,"C","iosoccer","native",24,[12,24],600,20,100,5,5,True,"L","27015/udp","—",
  "Multiplayer football.","Мультиплеерный футбол.","")
g("nwn","Neverwinter Nights: EE",CO,"C","neverwinter_nights_ee","native",96,[16,48,96],400,10,60,5,5,False,"M","5121/udp","Modules",
  "Persistent-world RPG.","RPG с постоянными мирами.","")

# ---------------- Racing & Sim ----------------
g("beammp","BeamNG: BeamMP",RC,"A","beamng/beammp","native",40,[10,20,40],500,40,100,10,15,True,"M","30814/tcp+udp","Resources, mods",
  "BeamNG.drive multiplayer.","Мультиплеер для BeamNG.drive.","")
g("wreckfest","Wreckfest",RC,"B","wreckfest","wine",24,[8,16,24],1200,80,150,15,10,True,"L","33540/udp","Workshop",
  "Destruction derby racing.","Гонки с разрушениями.","")
g("wreckfest2","Wreckfest 2",RC,"C","wreckfest_2","wine",24,[8,16,24],2000,100,150,15,15,True,"L","7777/udp","—",
  "Destruction derby racing, new generation.","Гонки с разрушениями, новое поколение.","")
g("trucks","ETS2 / ATS Convoy",RC,"B","truck-simulator","native",8,[4,8],600,60,100,10,6,True,"M","27015/udp, 27016/udp","Mods",
  "Euro Truck Simulator 2 / American Truck Simulator convoy servers.","Конвой-серверы для Euro Truck Simulator 2 и American Truck Simulator.","")
g("trackmania","Trackmania (2020)",RC,"B","trackmania2020","native",100,[20,50,100],800,10,100,3,3,True,"M","2350/udp+tcp","Plugins",
  "Racing with custom tracks and plugins.","Гонки с кастомными трассами и плагинами.","")
g("stormworks","Stormworks",RC,"C","stormworks","wine",16,[4,8,16],800,40,100,10,3,True,"L","25564/udp","—",
  "Vehicle building and rescue sim.","Симулятор строительства техники и спасательных операций.","")
g("openttd","OpenTTD",ST,"C","openttd","native",255,[10,25,50],250,10,60,5,1,False,"M","3979/tcp+udp","NewGRF",
  "Open transport tycoon.","Открытый транспортный тайкун.","Egg uses alpine:latest for the installer (public Docker image).")
g("openra","OpenRA",ST,"C","openra","mono",32,[8,16,32],300,15,80,5,2,False,"M","1234/tcp","Maps",
  "Red Alert / C&C / Dune 2000 RTS.","RTS по Red Alert / C&C / Dune 2000.","")

# ---------------- Strategy & Arcade ----------------
g("teeworlds","Teeworlds / DDNet / DDRace",ST,"B",["teeworlds","ddnet","ddracenetwork"],"native",64,[16,32,64],100,2,40,3,1,False,"H","8303/udp","Maps",
  "Cute multiplayer platformer shooter with huge DDRace community.","Милый мультиплеерный платформер-шутер с огромным DDRace-сообществом.","")
g("soldat","Soldat",ST,"C","soldat","native",32,[8,16,32],150,3,40,3,1,False,"M","23073/udp","Maps",
  "2D deathmatch shooter.","2D-шутер в формате дезматча.","")
g("minetest","Luanti (Minetest)",ST,"B","minetest","native",50,[10,25,50],300,20,80,5,3,False,"M","30000/udp","Mods",
  "Open voxel engine with thousands of mods. Harbor image games:minetest exists.","Открытый воксельный движок с тысячами модов. Образ games:minetest уже есть в Harbor.","")
g("wesnoth","The Battle for Wesnoth",ST,"C","thebattleforwesnoth","native",8,[4,8],150,10,40,3,1,False,"M","15000/tcp","Add-ons",
  "Turn-based fantasy strategy. Harbor image exists.","Пошаговая фэнтези-стратегия. Образ уже есть в Harbor.","")
g("rimworld","RimWorld Together",CO,"C","rimworld","dotnet",50,[10,25,50],500,15,80,5,3,False,"L","25555/tcp","Mods",
  "RimWorld multiplayer mod server.","Сервер мультиплеерного мода для RimWorld.","")
g("bannerlord","Mount & Blade II: Bannerlord",SH,"B","mount_blade_II_bannerlord","wine",120,[32,64,120],2500,20,200,5,15,True,"L","7210/udp","Modules",
  "Medieval battles with up to 120 players.","Средневековые битвы до 120 игроков.","")
g("isle","The Isle: Evrima",S,"B","the_isle","native",100,[25,50,100],6000,100,200,10,25,True,"M","7777/udp","—",
  "Dinosaur survival.","Выживание за динозавров.","")
g("pot","Path of Titans",S,"C","path_of_titans","native",100,[25,50,100],3000,50,150,10,15,True,"L","7777/udp","Mods",
  "Dinosaur MMO.","MMO про динозавров.","")
g("impostor","Among Us (Impostor)",CO,"C","among_us/impostor_server","dotnet",15,[10,50,100],150,2,40,3,1,False,"M","22023/udp, 22024/udp","Plugins",
  "Custom Among Us server hosting many lobbies.","Кастомный сервер Among Us для многих лобби.","Player counts = lobbies x 15.")

# ---------------- Minecraft cores (use existing Minecraft tariffs; no new plans) ----------------
MC = [
  ("Purpur","java/purpur","Paper fork with many gameplay options"),("Folia","java/folia","Multi-threaded Paper fork, big servers"),
  ("Spigot","java/spigot","Classic plugin server"),("Fabric","java/fabric","Lightweight mod loader"),
  ("NeoForge","java/neoforge","Modern Forge successor"),("Quilt","java/quilt","Fabric-compatible loader"),
  ("Mohist","java/mohist","Forge + Bukkit plugins hybrid"),("Magma","java/magma","Forge + Bukkit hybrid"),
  ("Ketting","java/ketting","Forge + Bukkit hybrid"),("CurseForge modpack","java/curseforge","Any CurseForge modpack by ID"),
  ("Modrinth modpack","java/modrinth","Any Modrinth modpack"),("FTB modpacks","java/ftb","Feed The Beast packs"),
  ("Technic / Tekkit","java/technic","Tekkit, Hexxit, Blightfall...(legacy packs)"),
  ("Vanilla Bedrock","bedrock/bedrock","Official Bedrock server"),("PocketMine-MP","bedrock/pocketmine_mp","Bedrock PHP server"),
  ("Nukkit / PowerNukkitX","bedrock/nukkit","Bedrock Java servers"),("Geyser + Floodgate (Purpur)","crossplay","Java+Bedrock crossplay"),
  ("Velocity","proxy/java/velocity","Modern proxy"),("Waterfall / Travertine","proxy/java/waterfall","Legacy proxy"),
  ("Cuberite","java/cuberite","C++ lightweight server"),("Limbo / NanoLimbo","java/limbo","Lobby/AFK server"),
]
