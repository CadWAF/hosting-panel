import math
TIER_NAMES = ["Seed", "Starter", "Basic", "Plus", "Advanced", "Pro"]
NAMESETS = {3: ["Seed", "Basic", "Advanced"], 4: ["Seed", "Starter", "Plus", "Advanced"], 5: ["Seed", "Starter", "Basic", "Plus", "Advanced"], 6: TIER_NAMES}
TIER_DESC = {
    "en": ["Entry plan: a small group of friends, up to {n} players.", "For a growing community, up to {n} players.",
           "Balanced choice for an active server, up to {n} players.", "Extra headroom for mods and busy hours, up to {n} players.",
           "Large community server, up to {n} players.", "Maximum plan, up to {n} players."],
    "de": ["Einstieg: kleine Runde mit Freunden, bis zu {n} Spieler.", "Für eine wachsende Community, bis zu {n} Spieler.",
           "Ausgewogene Wahl für einen aktiven Server, bis zu {n} Spieler.", "Reserve für Mods und Stoßzeiten, bis zu {n} Spieler.",
           "Für große Communitys, bis zu {n} Spieler.", "Maximaler Tarif, bis zu {n} Spieler."],
    "ua": ["Стартовий тариф: компанія друзів, до {n} гравців.", "Для спільноти, що росте, до {n} гравців.",
           "Збалансований вибір для активного сервера, до {n} гравців.", "Запас під моди та пікові години, до {n} гравців.",
           "Велика спільнота, до {n} гравців.", "Максимальний тариф, до {n} гравців."],
    "ru": ["Стартовый тариф: компания друзей, до {n} игроков.", "Для растущего сообщества, до {n} игроков.",
           "Сбалансированный выбор для активного сервера, до {n} игроков.", "Запас под моды и пиковые часы, до {n} игроков.",
           "Большое сообщество, до {n} игроков.", "Максимальный тариф, до {n} игроков."],
}

def ceil5(x): return int(math.ceil(x / 5.0) * 5)


def nice_ram(x):
    """Round a RAM size (GB) up to a round number: any integer up to 6, even up to 12, then multiples of 4, above 32 of 8."""
    x = int(math.ceil(x))
    if x <= 6: return x
    if x <= 12: return x + x % 2
    if x <= 32: return int(math.ceil(x / 4.0) * 4)
    return int(math.ceil(x / 8.0) * 8)


def nice_cores(x):
    x = int(math.ceil(x))
    return x if x <= 8 else x + x % 2


def nice_disk(x):
    x = int(math.ceil(x))
    return int(math.ceil(x / 5.0) * 5) if x <= 50 else int(math.ceil(x / 10.0) * 10)


def ceil_to(x, steps):
    """The smallest of the round limits that is >= x (multiples of the last one beyond the list)."""
    for s in steps:
        if s >= x: return s
    return int(math.ceil(x / float(steps[-1])) * steps[-1])


RAM_LIMITS = [4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128]
CPU_LIMITS = [4, 6, 8, 12, 16]
DISK_LIMITS = [10, 20, 30, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300, 400, 500]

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
        raw_ram = ram
        if gm["st"] and ram >= 4: cores = max(cores, 2)
        cores = min(cores, max(2, math.ceil(ram / 2)))
        disk = ceil5(max(5, gm["disk"] * (1 + 0.2 * i)))
        ram, cores, disk = nice_ram(ram), nice_cores(cores), nice_disk(disk)
        if rows and raw_ram > rows[-1]["raw_ram"] and ram <= rows[-1]["ram"]:
            ram = nice_ram(rows[-1]["ram"] + 1)
        name = NAMESETS[min(len(tiers), 6)][i]
        k = round(i * 5 / max(1, len(tiers) - 1))
        rows.append(dict(name=name, players=n, cores=cores, ram=ram, disk=disk, raw_ram=raw_ram,
                         **{l: TIER_DESC[l][k].format(n=n) for l in TIER_DESC}))
    return rows

