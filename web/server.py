"""Dependency-free web app for the Y Nouveau AI predictor.

Run:   python3 -m web.server          (then open http://localhost:8000)
Uses only the Python standard library.
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ynai.data import dex
from ynai.state import Field, battler_from_sheet
from ynai.resolver import predict_turn
from ynai.cli import build_battler, build_side, _overlay
from ynai.damage import damage_rolls
from ynai.gamedata import ITEMS, NATURES, normalize
import math

HERE = os.path.dirname(os.path.abspath(__file__))


def _meta():
    d = dex()
    species, abilities, items, dexnum = [], set(), set(ITEMS.keys()), {}
    raw = json.load(open(os.path.join(os.path.dirname(HERE), "data", "species.json")))
    for s in raw:
        name = s["name"] if not s.get("form") else f"{s['name']}-{s['form']}"
        species.append(name)
        num = s.get("num")
        if isinstance(num, int):
            dexnum.setdefault(normalize(s["name"]), num)
            dexnum[normalize(s["name"] + (s.get("form") or ""))] = num
        for a in s.get("abilities", []):
            abilities.add(a)
        for it in s.get("items", []):
            items.add(it)
    moves = sorted({m["name"] for m in d.moves.values() if m.get("name")})
    trainers = [{"name": t["name"], "location": t["location"],
                 "team": [p["species"] for p in t["pokemon"]]} for t in d.trainers]
    return {"species": sorted(set(species)), "moves": moves,
            "abilities": sorted(abilities), "items": sorted(items),
            "natures": sorted(NATURES.keys()), "trainers": trainers, "dexnum": dexnum}


def _trainer_team(name):
    d = dex()
    tr = next((t for t in d.trainers if t["name"].lower() == name.lower()), None)
    if not tr:
        return None
    return tr


def _load_from_dict(scn):
    """Like cli.load_scenario but no printing; returns (ai, opp, bench, field, scn)."""
    f = scn.get("field", {})
    field = Field(weather=f.get("weather") or None, weather_turns=f.get("weather_turns", 0),
                  terrain=f.get("terrain") or None, terrain_turns=f.get("terrain_turns", 0),
                  trick_room=f.get("trick_room", False), doubles=f.get("doubles", False))
    ai_spec = scn["ai"]
    bench = [build_battler(b) for b in scn.get("bench", []) if b.get("species")]
    if ai_spec.get("trainer"):
        tr = _trainer_team(ai_spec["trainer"])
        if not tr:
            raise ValueError(f"Trainer not found: {ai_spec['trainer']}")
        idx = ai_spec.get("active", 0)
        from ynai.state import battler_from_sheet
        ai = _overlay(battler_from_sheet(tr["pokemon"][idx]), ai_spec)
        if not bench:
            bench = [battler_from_sheet(m) for i, m in enumerate(tr["pokemon"]) if i != idx]
    else:
        ai = build_battler(ai_spec)
    opp = build_battler(scn["opponent"])
    return ai, opp, bench, field, scn


def _species_info(name):
    sp = dex().get_species(name)
    if not sp:
        return None
    return {"name": sp["name"], "form": sp.get("form", ""), "types": sp["types"],
            "baseStats": sp["baseStats"], "abilities": sp.get("abilities", []),
            "items": sp.get("items", []), "num": sp.get("num")}


def _ko_desc(rolls, cur_hp):
    if not rolls or rolls[-1] <= 0:
        return ""
    lo, hi = rolls[0], rolls[-1]
    if lo >= cur_hp:
        return "guaranteed OHKO"
    if hi >= cur_hp:
        pct = sum(1 for r in rolls if r >= cur_hp) * 100 // len(rolls)
        return f"{pct}% chance to OHKO"
    n_guar = math.ceil(cur_hp / lo)
    n_poss = math.ceil(cur_hp / hi)
    return f"guaranteed {n_guar}HKO" if n_guar == n_poss else f"possible {n_poss}HKO"


def _move_results(attacker, defender, field, def_side, doubles, crits=None, atk_side=None):
    out = []
    crits = crits or []
    for i, mv in enumerate(attacker.move_objs()):
        if not mv:
            out.append(None); continue
        crit = bool(crits[i]) if i < len(crits) else False
        r = damage_rolls(attacker, defender, mv, field, def_side, doubles, crit, atk_side)
        dmax = defender.max_hp
        out.append({
            "name": mv.get("name") or mv.get("id"),
            "category": mv.get("category"),
            "min": r["min"], "max": r["max"],
            "minPct": round(100 * r["min"] / dmax, 1),
            "maxPct": round(100 * r["max"] / dmax, 1),
            "type_eff": r["type_eff"], "immune": r["immune"],
            "rolls": r["rolls"],
            "desc": _ko_desc(r["rolls"], defender.cur_hp),
            "reworked": mv.get("hack_reworked", False),
        })
    return out


def _analyze(scn):
    field_spec = scn.get("field", {})
    field = Field(weather=field_spec.get("weather") or None,
                  weather_turns=field_spec.get("weather_turns", 0),
                  terrain=field_spec.get("terrain") or None,
                  trick_room=field_spec.get("trick_room", False),
                  magic_room=field_spec.get("magic_room", False),
                  wonder_room=field_spec.get("wonder_room", False),
                  gravity=field_spec.get("gravity", False),
                  doubles=field_spec.get("doubles", False))
    p1 = build_battler(scn["p1"])
    p2 = build_battler(scn["p2"])
    s1 = build_side(scn.get("p1_side"))
    s2 = build_side(scn.get("p2_side"))
    dbl = field.doubles

    def stat_block(b):
        return {"species": b.species, "level": b.level, "types": b.types,
                "stats": b.stats, "max_hp": b.max_hp, "cur_hp": b.cur_hp,
                "ability": b.ability, "item": b.item}

    out = {
        "p1": stat_block(p1), "p2": stat_block(p2),
        "p1_moves": _move_results(p1, p2, field, s2, dbl, scn["p1"].get("crits"), s1),
        "p2_moves": _move_results(p2, p1, field, s1, dbl, scn["p2"].get("crits"), s2),
        "prediction": None,
    }

    ai_side = scn.get("ai")  # 'p1' | 'p2' | None
    if ai_side in ("p1", "p2"):
        ai = p1 if ai_side == "p1" else p2
        opp = p2 if ai_side == "p1" else p1
        ai_s = s1 if ai_side == "p1" else s2
        opp_s = s2 if ai_side == "p1" else s1
        bench = [build_battler(b) for b in scn.get("bench", []) if b.get("species")]
        res = predict_turn(ai, opp, bench, field, ai_s, opp_s,
                           doubles=dbl, mode=scn.get("mode", "mts"), verbose=False)
        pred = res.to_dict()
        pred["ai_side"] = ai_side
        pred["bench"] = [b.species for b in bench]
        out["prediction"] = pred
    return out


def _predict(scn):
    ai, opp, bench, field, scn = _load_from_dict(scn)
    ai_side = build_side(scn.get("ai_side"))
    opp_side = build_side(scn.get("opp_side"))
    res = predict_turn(ai, opp, bench, field, ai_side, opp_side,
                       doubles=field.doubles, mode=scn.get("mode", "mts"), verbose=False)
    out = res.to_dict()
    out["summary"] = {
        "ai": f"{ai.species} (HP {ai.cur_hp}/{ai.max_hp})",
        "opp": f"{opp.species} (HP {opp.cur_hp}/{opp.max_hp})",
        "bench": [b.species for b in bench],
    }
    return out


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/index"):
            with open(os.path.join(HERE, "index.html"), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if self.path == "/api/meta":
            return self._send(200, _meta())
        from urllib.parse import urlparse, parse_qs
        if self.path.startswith("/api/trainer"):
            q = parse_qs(urlparse(self.path).query)
            tr = _trainer_team((q.get("name") or [""])[0])
            return self._send(200 if tr else 404, tr or {"error": "not found"})
        if self.path.startswith("/api/species"):
            q = parse_qs(urlparse(self.path).query)
            info = _species_info((q.get("name") or [""])[0])
            return self._send(200 if info else 404, info or {"error": "not found"})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        try:
            scn = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/analyze":
                return self._send(200, _analyze(scn))
            if self.path == "/api/predict":
                return self._send(200, _predict(scn))
            return self._send(404, {"error": "not found"})
        except Exception as e:
            import traceback
            return self._send(400, {"error": str(e), "trace": traceback.format_exc()})


def main():
    # Railway/Heroku-style: honor $PORT and bind all interfaces; fall back to argv/localhost.
    port = int(os.environ.get("PORT") or (sys.argv[1] if len(sys.argv) > 1 else 8000))
    host = os.environ.get("HOST", "0.0.0.0")
    dex()  # warm the data cache
    srv = ThreadingHTTPServer((host, port), Handler)
    print(f"Y Nouveau AI predictor listening on {host}:{port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
