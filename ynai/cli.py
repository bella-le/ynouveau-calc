"""CLI: predict the AI's turn from a JSON scenario.

Usage:
    python -m ynai.cli scenario.json

Scenario format (see scenarios/example.json). The AI side can be given explicitly
or pulled from the trainer sheet via {"trainer": "<name>", "active": <idx>}.
"""
import json
import sys

from .data import dex
from .state import Battler, Field, Side, battler_from_sheet
from .resolver import predict_turn
from .gamedata import NATURES


def build_battler(spec: dict) -> Battler:
    plus, minus = spec.get("nature_plus"), spec.get("nature_minus")
    if spec.get("nature") and spec["nature"] in NATURES:
        plus, minus = NATURES[spec["nature"]]
    b = Battler(
        species=spec["species"],
        level=spec.get("level", 50),
        ivs=spec.get("ivs", 31),
        evs=spec.get("evs", {}) or {},
        base_stats=spec.get("base_stats") or {},
        types=spec.get("types") or [],
        nature_plus=plus,
        nature_minus=minus,
        ability=spec.get("ability") or None,
        item=spec.get("item") or None,
        status=spec.get("status") or None,
        moves=spec.get("moves", []),
    )
    if "hp_pct" in spec:
        b.cur_hp = max(1, int(b.max_hp * spec["hp_pct"] / 100))
    if "hp" in spec:
        b.cur_hp = spec["hp"]
    for k, v in (spec.get("boosts") or {}).items():
        b.boosts[k] = v
    for v in (spec.get("volatiles") or []):
        b.volatiles.add(v)
    b.first_turn = spec.get("first_turn", b.first_turn)
    b.perish_count = spec.get("perish_count")
    b.charging = spec.get("charging")
    b.trapped = spec.get("trapped", False)
    b.used_protect_last = spec.get("used_protect_last", False)
    b.used_destinybond_last = spec.get("used_destinybond_last", False)
    return b


def build_side(spec: dict) -> Side:
    spec = spec or {}
    return Side(
        hazards=spec.get("hazards", {}),
        reflect=spec.get("reflect", 0),
        lightscreen=spec.get("lightscreen", 0),
        tailwind=spec.get("tailwind", 0),
        safeguard=spec.get("safeguard", 0),
        mist=spec.get("mist", 0),
        switching_out=spec.get("switching_out", False),
        cheerleader=spec.get("cheerleader", False),
        flower_gift=spec.get("flower_gift", False),
        helping_hand=spec.get("helping_hand", False),
        foresight=spec.get("foresight", False),
        charge=spec.get("charge", False),
    )


def load_scenario(scn: dict):
    f = scn.get("field", {})
    field = Field(weather=f.get("weather"), weather_turns=f.get("weather_turns", 0),
                  terrain=f.get("terrain"), terrain_turns=f.get("terrain_turns", 0),
                  trick_room=f.get("trick_room", False), doubles=f.get("doubles", False))

    ai_spec = scn["ai"]
    bench = [build_battler(b) for b in scn.get("bench", [])]
    if "trainer" in ai_spec:
        d = dex()
        tname = ai_spec["trainer"]
        tr = next((t for t in d.trainers if t["name"].lower() == tname.lower()), None)
        if not tr:
            sys.exit(f"Trainer not found: {tname}")
        idx = ai_spec.get("active", 0)
        ai = battler_from_sheet(tr["pokemon"][idx])
        # overlay live-state fields if provided
        ai = _overlay(ai, ai_spec)
        if not bench:
            bench = [battler_from_sheet(m) for i, m in enumerate(tr["pokemon"]) if i != idx]
        print(f"Trainer: {tr['name']} ({tr['location']}) — active {ai.species}")
    else:
        ai = build_battler(ai_spec)

    opp = build_battler(scn["opponent"])
    return ai, opp, bench, field, scn


def _overlay(b: Battler, spec: dict) -> Battler:
    if "hp_pct" in spec:
        b.cur_hp = max(1, int(b.max_hp * spec["hp_pct"] / 100))
    if "status" in spec:
        b.status = spec["status"]
    for k, v in (spec.get("boosts") or {}).items():
        b.boosts[k] = v
    for v in (spec.get("volatiles") or []):
        b.volatiles.add(v)
    if "first_turn" in spec:
        b.first_turn = spec["first_turn"]
    if "perish_count" in spec:
        b.perish_count = spec["perish_count"]
    return b


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        sys.exit(__doc__)
    with open(argv[0]) as fh:
        scn = json.load(fh)
    ai, opp, bench, field, scn = load_scenario(scn)
    ai_side = build_side(scn.get("ai_side"))
    opp_side = build_side(scn.get("opp_side"))
    mode = scn.get("mode", "mts")
    print(f"AI {ai.species} (HP {ai.cur_hp}/{ai.max_hp}) vs {opp.species} "
          f"(HP {opp.cur_hp}/{opp.max_hp}) | bench: {[b.species for b in bench]}")
    print(f"Field: weather={field.weather} terrain={field.terrain} "
          f"TR={field.trick_room} doubles={field.doubles}\n")
    predict_turn(ai, opp, bench, field, ai_side, opp_side,
                 doubles=field.doubles, mode=mode)


if __name__ == "__main__":
    main()
