"""Builds wiki-catalog.json (draft wiki for the catalog games) + lang keys for the site.

Per game: a category <key> and its child <key>-guides, and ONE article "getting started, ports and settings" in en/ru/de/ua.
Everything is made from checked data only (egg variables, ports.json, the tariff spec, research notes): no invented steps.
Categories are created inactive and articles unpublished by the site command; nothing is shown until they are switched on.
Run: python3 -I build_wiki.py
"""
import json, os, re, sys, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D

HERE = os.path.dirname(os.path.abspath(__file__))
PANEL = "/Users/nikita/NewProjects/MyGameHost/Panel/New_Panel-v2"
SITE = "/Users/nikita/NewProjects/MyGameHost/New Site/src"
LOC = ("en", "ru", "de", "ua")
spec = json.load(open(os.path.join(HERE, "billing-catalog.json")))["games"]
ports = {g["key"]: g for g in json.load(open(os.path.join(HERE, "ports.json")))["games"]}
tr = {l: json.load(open(os.path.join(HERE, "translations/%s.json" % l))) for l in LOC}
cat = json.load(open(os.path.join(PANEL, "database/eggs-catalog/catalog.json")))
meta = {g["key"]: g for g in D.G}
CRED = re.compile(r"STEAM_USER|STEAM_PASS|STEAM_AUTH|STEAM_LOGIN|STEAM_TOKEN|TOKEN|LICENSE|API_KEY|SERVER_KEY|GSLT|MASTER_SERVER_LOGIN")

T = {
 "title": {"en": "%s server: getting started, ports and settings", "ru": "Сервер %s: быстрый старт, порты и настройки",
           "de": "%s-Server: Schnellstart, Ports und Einstellungen", "ua": "Сервер %s: швидкий старт, порти та налаштування"},
 "excerpt": {"en": "How to start a %s server at MyGameHost: resources, ports, the settings you can change and what to check if players cannot connect.",
             "ru": "Как запустить сервер %s на MyGameHost: ресурсы, порты, доступные настройки и что проверить, если игроки не заходят.",
             "de": "So startest du einen %s-Server bei MyGameHost: Ressourcen, Ports, änderbare Einstellungen und was du prüfst, wenn Spieler sich nicht verbinden.",
             "ua": "Як запустити сервер %s на MyGameHost: ресурси, порти, доступні налаштування та що перевірити, якщо гравці не заходять."},
 "h_over": {"en": "Overview", "ru": "Обзор", "de": "Überblick", "ua": "Огляд"},
 "players": {"en": "Up to %d players per server are offered in the tariffs.", "ru": "В тарифах предлагается до %d игроков на сервер.",
             "de": "In den Tarifen sind bis zu %d Spieler pro Server vorgesehen.", "ua": "У тарифах пропонується до %d гравців на сервер."},
 "mods": {"en": "Mods and plugins mentioned for this game: %s.", "ru": "Моды и плагины для этой игры: %s.",
          "de": "Mods und Plugins für dieses Spiel: %s.", "ua": "Моди та плагіни для цієї гри: %s."},
 "h_res": {"en": "Resources", "ru": "Ресурсы", "de": "Ressourcen", "ua": "Ресурси"},
 "res_intro": {"en": "The tariffs are built from CPU, RAM and disk; the price is calculated from these resources when you order. Starting points for this game:",
               "ru": "Тарифы собираются из процессора, памяти и диска, цена считается из этих ресурсов при заказе. Отправные точки для этой игры:",
               "de": "Die Tarife bestehen aus CPU, RAM und Speicher; der Preis wird bei der Bestellung aus diesen Ressourcen berechnet. Ausgangspunkte für dieses Spiel:",
               "ua": "Тарифи складаються з процесора, пам'яті та диска, ціна рахується з цих ресурсів під час замовлення. Відправні точки для цієї гри:"},
 "cols": {"en": "| Tariff | CPU threads | RAM | Disk | Players |", "ru": "| Тариф | Потоки CPU | ОЗУ | Диск | Игроков |",
          "de": "| Tarif | CPU-Threads | RAM | Speicher | Spieler |", "ua": "| Тариф | Потоки CPU | ОЗП | Диск | Гравців |"},
 "res_more": {"en": "Memory use grows with the number of players, loaded world and mods: if the server runs out of memory, raise RAM first. Besides the ready tariffs you can compose your own with the sliders on the order page.",
              "ru": "Потребление памяти растёт с числом игроков, размером мира и модами: если серверу не хватает памяти, сначала увеличьте ОЗУ. Кроме готовых тарифов можно собрать свой ползунками на странице заказа.",
              "de": "Der Speicherbedarf wächst mit Spielerzahl, Welt und Mods: Wenn dem Server der Speicher ausgeht, erhöhe zuerst den RAM. Neben den fertigen Tarifen kannst du mit den Reglern auf der Bestellseite einen eigenen zusammenstellen.",
              "ua": "Споживання пам'яті росте з кількістю гравців, розміром світу та модами: якщо серверу не вистачає пам'яті, спершу збільшіть ОЗП. Крім готових тарифів можна зібрати свій повзунками на сторінці замовлення."},
 "h_start": {"en": "Starting the server", "ru": "Запуск сервера", "de": "Server starten", "ua": "Запуск сервера"},
 "start": {"en": "1. Order the tariff. The server is created in the game panel automatically and the game files are installed on the first start (this can take several minutes for large games).\n2. Open the server in the panel and wait until the status is **Running**; the console shows the game's own log.\n3. Connect with the address and port shown on the server's **Network** tab.",
           "ru": "1. Закажите тариф. Сервер создаётся в игровой панели автоматически, файлы игры устанавливаются при первом запуске (у больших игр это занимает несколько минут).\n2. Откройте сервер в панели и дождитесь статуса **В работе**; в консоли виден собственный лог игры.\n3. Подключайтесь по адресу и порту, указанным на вкладке **Сеть** сервера.",
           "de": "1. Bestelle den Tarif. Der Server wird automatisch im Spiele-Panel angelegt, die Spieldateien werden beim ersten Start installiert (bei großen Spielen dauert das einige Minuten).\n2. Öffne den Server im Panel und warte, bis der Status **Läuft** lautet; die Konsole zeigt das Log des Spiels.\n3. Verbinde dich mit der Adresse und dem Port auf dem Reiter **Netzwerk** des Servers.",
           "ua": "1. Замовте тариф. Сервер створюється в ігровій панелі автоматично, файли гри встановлюються під час першого запуску (у великих ігор це займає кілька хвилин).\n2. Відкрийте сервер у панелі та дочекайтесь статусу **Працює**; у консолі видно власний лог гри.\n3. Підключайтесь за адресою та портом, указаними на вкладці **Мережа** сервера."},
 "h_cred": {"en": "Fields that need your own data", "ru": "Поля, где нужны ваши данные", "de": "Felder mit eigenen Daten", "ua": "Поля, де потрібні ваші дані"},
 "cred": {"en": "The startup settings of this game have fields that can need your own account data or keys (we never provide them): %s. Fill in what the game requires on the **Startup** tab before the first start.",
          "ru": "В настройках запуска этой игры есть поля, где могут понадобиться ваши данные аккаунта или ключи (мы их не выдаём): %s. Заполните нужные игре на вкладке **Параметры запуска** до первого запуска.",
          "de": "In den Starteinstellungen dieses Spiels gibt es Felder, die eigene Kontodaten oder Schlüssel erfordern können (wir stellen sie nicht bereit): %s. Fülle vor dem ersten Start auf dem Reiter **Startup** aus, was das Spiel verlangt.",
          "ua": "У параметрах запуску цієї гри є поля, де можуть знадобитися ваші дані акаунта або ключі (ми їх не видаємо): %s. Заповніть потрібні грі на вкладці **Запуск** до першого запуску."},
 "h_ports": {"en": "Ports", "ru": "Порты", "de": "Ports", "ua": "Порти"},
 "ports_intro": {"en": "The panel assigns the ports itself; every port below gets its own number on your server. Do not change them by hand, use the numbers from the **Network** tab.",
                 "ru": "Порты назначает панель, каждому порту ниже выдаётся свой номер на вашем сервере. Не меняйте их вручную, берите номера на вкладке **Сеть**.",
                 "de": "Die Ports vergibt das Panel selbst; jeder Port unten bekommt eine eigene Nummer auf deinem Server. Ändere sie nicht von Hand, nutze die Nummern vom Reiter **Netzwerk**.",
                 "ua": "Порти призначає панель, кожному порту нижче видається свій номер на вашому сервері. Не змінюйте їх вручну, беріть номери на вкладці **Мережа**."},
 "pcols": {"en": "| Setting | Purpose | Protocol |", "ru": "| Параметр | Назначение | Протокол |", "de": "| Einstellung | Zweck | Protokoll |", "ua": "| Параметр | Призначення | Протокол |"},
 "roles": {"game": {"en": "game connection", "ru": "подключение к игре", "de": "Spielverbindung", "ua": "підключення до гри"},
           "query": {"en": "server list / query", "ru": "список серверов / запросы", "de": "Serverliste / Abfrage", "ua": "список серверів / запити"},
           "rcon": {"en": "remote console (RCON)", "ru": "удалённая консоль (RCON)", "de": "Fernkonsole (RCON)", "ua": "віддалена консоль (RCON)"},
           "beacon": {"en": "beacon", "ru": "служебный порт (beacon)", "de": "Beacon", "ua": "службовий порт (beacon)"},
           "steam": {"en": "Steam", "ru": "Steam", "de": "Steam", "ua": "Steam"},
           "web": {"en": "web interface", "ru": "веб-интерфейс", "de": "Weboberfläche", "ua": "веб-інтерфейс"},
           "admin": {"en": "local administration (not for players)", "ru": "локальное администрирование (не для игроков)", "de": "lokale Verwaltung (nicht für Spieler)", "ua": "локальне адміністрування (не для гравців)"},
           "extra": {"en": "additional port of the game", "ru": "дополнительный порт игры", "de": "zusätzlicher Spielport", "ua": "додатковий порт гри"}},
 "h_set": {"en": "Settings you can change", "ru": "Настройки, которые можно менять", "de": "Einstellungen, die du ändern kannst", "ua": "Налаштування, які можна змінювати"},
 "set_intro": {"en": "Open the **Startup** tab of the server. The names of the fields are shown in English, as the game's own settings are:",
               "ru": "Откройте вкладку **Параметры запуска** сервера. Названия полей показаны на английском, как и сами настройки игры:",
               "de": "Öffne den Reiter **Startup** des Servers. Die Feldnamen werden auf Englisch angezeigt, wie die Spieleinstellungen selbst:",
               "ua": "Відкрийте вкладку **Параметри запуску** сервера. Назви полів показано англійською, як і самі налаштування гри:"},
 "scols": {"en": "| Field | Variable | Default |", "ru": "| Поле | Переменная | По умолчанию |", "de": "| Feld | Variable | Standard |", "ua": "| Поле | Змінна | За замовчуванням |"},
 "h_fix": {"en": "If players cannot connect", "ru": "Если игроки не могут зайти", "de": "Wenn Spieler sich nicht verbinden können", "ua": "Якщо гравці не можуть зайти"},
 "fix": {"en": "- Check that the server status is **Running** and the console shows no errors after the start.\n- Use the address and the port of the **game connection** from the **Network** tab, not the default port from the game's guide.\n- Some games need a minute or more after the start before they accept players; wait for the ready line in the console.\n- Server lists show a server only after the query port answers; a server that is not in the list can still be joined by its address.\n- If the console shows the game running out of memory, raise the RAM of the tariff.",
         "ru": "- Убедитесь, что статус сервера **В работе**, а в консоли после старта нет ошибок.\n- Используйте адрес и порт **подключения к игре** с вкладки **Сеть**, а не порт по умолчанию из гайдов по игре.\n- Некоторым играм после старта нужна минута или больше, прежде чем они принимают игроков; дождитесь строки готовности в консоли.\n- В списках серверов сервер появляется только после ответа порта запросов; к серверу, которого нет в списке, всё равно можно зайти по адресу.\n- Если в консоли видно, что игре не хватает памяти, увеличьте ОЗУ тарифа.",
         "de": "- Prüfe, dass der Serverstatus **Läuft** ist und die Konsole nach dem Start keine Fehler zeigt.\n- Nutze Adresse und Port der **Spielverbindung** vom Reiter **Netzwerk**, nicht den Standardport aus Anleitungen zum Spiel.\n- Manche Spiele brauchen nach dem Start eine Minute oder länger, bis sie Spieler annehmen; warte auf die Bereitschaftszeile in der Konsole.\n- Serverlisten zeigen einen Server erst, wenn der Query-Port antwortet; ein Server, der nicht in der Liste steht, ist trotzdem per Adresse erreichbar.\n- Meldet die Konsole Speichermangel des Spiels, erhöhe den RAM des Tarifs.",
         "ua": "- Переконайтесь, що статус сервера **Працює**, а в консолі після старту немає помилок.\n- Використовуйте адресу та порт **підключення до гри** з вкладки **Мережа**, а не порт за замовчуванням із гайдів до гри.\n- Деяким іграм після старту потрібна хвилина або більше, перш ніж вони приймають гравців; дочекайтесь рядка готовності в консолі.\n- У списках серверів сервер з'являється лише після відповіді порту запитів; на сервер, якого немає у списку, все одно можна зайти за адресою.\n- Якщо в консолі видно, що грі не вистачає пам'яті, збільште ОЗП тарифу."},
 "guides": {"en": "Guides", "ru": "Гайды", "de": "Anleitungen", "ua": "Гайди"},
}


def esc(s): return str(s).replace("|", "/").replace("\n", " ").strip()


def first_sentence(text):
    t = re.sub(r"\s+", " ", (text or "").replace("\\r", " ")).strip()
    return (t[:170] + "…") if len(t) > 170 else t


def article(key, loc):
    g = next(x for x in spec if x["key"] == key); m = meta[key]
    e = next(x for x in cat["eggs"] if x["key"] == key and x["name"] == g["egg"])
    ej = json.load(open(os.path.join(PANEL, "database/eggs-catalog", e["file"])))
    name = m["name"]
    out = ["## " + T["h_over"][loc], "", tr[loc]["game_%s_desc" % key], "", T["players"][loc] % m["maxp"]]
    if m.get("mods"): out += ["", T["mods"][loc] % m["mods"]]
    out += ["", "## " + T["h_res"][loc], "", T["res_intro"][loc], "", T["cols"][loc], "|---|---|---|---|---|"]
    for v in g["variants"]:
        out.append("| %s | %s | %s GB | %s GB | %s |" % (v["name"], ('%g' % round(v["cpu"] / 100, 1)), v["memory"], v["disk"], v["players"]))
    out += ["", T["res_more"][loc], "", "## " + T["h_start"][loc], "", T["start"][loc]]
    cred = [v["env_variable"] for v in ej["variables"] if CRED.search(v["env_variable"])]
    if cred: out += ["", "## " + T["h_cred"][loc], "", T["cred"][loc] % ", ".join("`%s`" % c for c in cred)]
    out += ["", "## " + T["h_ports"][loc], "", T["ports_intro"][loc], "", T["pcols"][loc], "|---|---|---|"]
    for a in ports[key]["allocations_per_server"]:
        role = a["role"].split(" ")[0]
        proto = a["protocol"] if "check" not in a["protocol"] and "unknown" not in a["protocol"] else "-"
        out.append("| `%s` | %s | %s |" % (a["variable"], T["roles"].get(role, T["roles"]["extra"])[loc], proto.upper().replace(",", ", ")))
    rows = [v for v in ej["variables"] if str(v.get("user_editable")).lower() in ("true", "1") and not v["env_variable"].endswith("_PORT") and not CRED.search(v["env_variable"])][:12]
    if rows:
        out += ["", "## " + T["h_set"][loc], "", T["set_intro"][loc], "", T["scols"][loc], "|---|---|---|"]
        for v in rows:
            out.append("| %s | `%s` | %s |" % (esc(v["name"]), v["env_variable"], "`%s`" % esc(v["default_value"])[:60] if str(v.get("default_value", "")) != "" else "-"))
        if loc == "en":
            out += [""] + ["- **%s**: %s" % (esc(v["name"]), esc(first_sentence(v.get("description")))) for v in rows if v.get("description")]
    out += ["", "## " + T["h_fix"][loc], "", T["fix"][loc]]
    return "\n".join(out) + "\n"


cats, arts, keys = [], [], {l: {} for l in LOC}
for i, g in enumerate(spec):
    k = g["key"]; m = meta[k]; n = 1000 + i * 10; kk = k.replace("-", "_")
    cats.append({"slug": k, "name_key": "wiki_category_%s_name" % kk, "parent": None, "sort_order": n})
    cats.append({"slug": k + "-guides", "name_key": "wiki_category_%s_guides_name" % kk, "parent": k, "sort_order": n})
    for l in LOC:
        keys[l]["wiki_category_%s_name" % kk] = m["name"]; keys[l]["wiki_category_%s_guides_name" % kk] = T["guides"][l]
    gid = str(uuid.uuid5(uuid.NAMESPACE_URL, "mygamehost-wiki-start-" + k))
    loc = {}
    for l in LOC:
        loc[l] = {"slug": "%s-server-getting-started-ports-settings" % k, "title": T["title"][l] % m["name"], "excerpt": T["excerpt"][l] % m["name"],
                  "seo_title": T["title"][l] % m["name"], "seo_description": T["excerpt"][l] % m["name"], "content_markdown": article(k, l)}
    arts.append({"group": gid, "category": k + "-guides", "locales": loc})
json.dump({"categories": cats, "articles": arts}, open(os.path.join(SITE, "database/data/wiki-catalog.json"), "w"), ensure_ascii=False, indent=1)
for l in LOC:
    f = os.path.join(SITE, "resources/lang/%s.json" % l); cur = json.load(open(f))
    clash = [x for x in keys[l] if x in cur and cur[x] != keys[l][x]]
    if clash: sys.exit("clash %s %s" % (l, clash[:3]))
    cur.update({x: v for x, v in keys[l].items() if x not in cur}); open(f, "w").write(json.dumps(cur, ensure_ascii=False, indent=4) + "\n")
print("categories", len(cats), "articles", len(arts) * 4)
