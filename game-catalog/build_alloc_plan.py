"""Plans the port pools of the catalog games on node-pl-1 (node 8): build_alloc_plan.py -> alloc-plan.json.

One pool (a block of ports) per game and per own-allocation variable, so a server always gets its ports from the right pool.
Pools start at 9100 and never touch ports that are allocated or listening already; they stay below the Linux ephemeral range (32768).
POOL = servers per game on the node (the node cannot hold more of one game anyway); STRIDE = ports a server takes in a row
(the game derives other ports from its game port: the pool then holds every STRIDE-th port and the firewall opens the whole block).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
games = json.load(open(os.path.join(HERE, "ports.json")))["games"]
POOL = 20
BIG = {"valheim": 30, "vrising": 30, "asa": 30, "abiotic": 30, "soulmask": 30, "icarus": 30, "theforest": 30, "terraria": 30, "factorio": 30, "dst": 30, "enshrouded": 30}
STRIDE = {("valheim", "SERVER_PORT"): 4, ("dst", "SERVER_PORT"): 2, ("empyrion", "SERVER_PORT"): 4, ("myth", "SERVER_PORT"): 4,
          ("theforest", "SERVER_PORT"): 2}
NOT_PUBLIC = ("rcon", "admin", "metrics", "shutdown")  # allocated, never opened in the firewall
USED = [(2001, 2021), (2300, 2362), (3000, 3100), (3300, 3349), (7777, 7801), (8888, 8912), (17777, 17797), (19800, 19820), (22001, 22050),
        (25565, 25650), (27001, 27098), (27100, 27120), (28015, 28150)]
LISTEN = {22, 53, 80, 2022, 8080, 8443, 8766, 8767, 9090, 27001, 27002, 27051, 27052, 61209}


def proto(p):
    p = (p or "").lower()
    has_t, has_u = "tcp" in p, "udp" in p
    return "both" if (has_t and has_u) or not (has_t or has_u) else ("tcp" if has_t else "udp")


def blocked(a, b):
    return any(not (b < lo or a > hi) for lo, hi in USED) or any(a <= x <= b for x in LISTEN) or any(a <= x <= b for x in (2022, 8080, 8443, 9090))


cur = 9100
pools = []
for g in games:
    for a in g["allocations_per_server"]:
        if not a.get("own_allocation"):
            continue
        n = BIG.get(g["key"], POOL)
        stride = STRIDE.get((g["key"], a["variable"]), 1)
        span = n * stride
        while blocked(cur, cur + span - 1):
            cur += 1
        role = (a.get("role") or "").split(" ")[0].lower()
        pools.append({"game": g["key"], "variable": a["variable"], "role": role, "first": cur, "last": cur + span - 1, "stride": stride,
                      "ports": [cur + i * stride for i in range(n)], "proto": proto(a.get("protocol")), "public": role not in NOT_PUBLIC and not any(w in a["variable"] for w in ("RCON", "ECHO", "TELNET", "METRICS", "SHUTDOWN", "XMLRPC"))})
        cur += span + 1
assert cur < 32000, cur
json.dump({"version": 1, "node": 8, "pools": pools}, open(os.path.join(HERE, "alloc-plan.json"), "w"), indent=1)
alloc = sum(len(p["ports"]) for p in pools)
print("pools", len(pools), "allocations", alloc, "ports", pools[0]["first"], "-", pools[-1]["last"])
print("public pools", sum(p["public"] for p in pools), "not public", [(p["game"], p["variable"]) for p in pools if not p["public"]])
print("roles", sorted({p["role"] for p in pools}))
