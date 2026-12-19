import math
TIER_NAMES = ["Seed", "Starter", "Basic", "Plus", "Advanced", "Pro"]
NAMESETS = {3: ["Seed", "Basic", "Advanced"], 4: ["Seed", "Starter", "Plus", "Advanced"], 5: ["Seed", "Starter", "Basic", "Plus", "Advanced"], 6: TIER_NAMES}
TIER_DESC = {
    "en": ["Entry plan: a small group of friends, up to {n} players.", "For a growing community, up to {n} players.",
           "Balanced choice for an active server, up to {n} players.", "Extra headroom for mods and busy hours, up to {n} players.",
           "Large community server, up to {n} players.", "Maximum plan, up to {n} players."],
    "ru": ["Стартовый тариф: компания друзей, до {n} игроков.", "Для растущего сообщества, до {n} игроков.",
           "Сбалансированный выбор для активного сервера, до {n} игроков.", "Запас под моды и пиковые часы, до {n} игроков.",
           "Большое сообщество, до {n} игроков.", "Максимальный тариф, до {n} игроков."],
}

def ceil5(x): return int(math.ceil(x / 5.0) * 5)

def tariffs(gm):
    tiers = list(gm["tiers"])
    if len(tiers) < 3:
        tiers = [max(1, tiers[0] // 2)] + tiers
    rows = []
    for i, n in enumerate(tiers):
        ram_mb = gm["ram0"] + gm["rampp"] * n
        ram = max(1, math.ceil(ram_mb * 1.10 / 1024))
        cpu = gm["cpu0"] + gm["cpupp"] * n
        cores = max(1, math.ceil(cpu / 100))
        if gm["st"] and ram >= 4: cores = max(cores, 2)
        cores = min(cores, max(2, math.ceil(ram / 2)))
        disk = ceil5(max(5, gm["disk"] * (1 + 0.2 * i)))
        name = NAMESETS[min(len(tiers), 6)][i]
        rows.append(dict(name=name, players=n, cores=cores, ram=ram, disk=disk,
                         en=TIER_DESC["en"][round(i*5/max(1,len(tiers)-1))].format(n=n), ru=TIER_DESC["ru"][round(i*5/max(1,len(tiers)-1))].format(n=n)))
    return rows

