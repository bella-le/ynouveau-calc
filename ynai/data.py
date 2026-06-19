"""Loads parsed sheet data + Showdown base data into a queryable Dex.

Moves = Showdown base merged with the hack's move_overrides (numeric power/acc/pp
changes applied; prose reworks tagged as `hack_reworked`).
"""
import json
import os

from .gamedata import normalize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
PS = os.path.join(DATA, "raw", "ps")


def _load(path):
    with open(path) as f:
        return json.load(f)


def _to_int(v):
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return None


class Dex:
    def __init__(self):
        self.species = self._build_species()
        self.weights = self._build_weights()
        self.abilities = _load(os.path.join(DATA, "ability_overrides.json"))
        self.moves = self._build_moves()
        self.trainers = _load(os.path.join(DATA, "trainers.json"))

    # ---- species ----
    def _build_species(self):
        raw = _load(os.path.join(DATA, "species.json"))
        out = {}
        for s in raw:
            base = normalize(s["name"])
            if s.get("form"):
                out[normalize(s["name"] + s["form"])] = s
                out.setdefault(base, s)  # base form fallback
            else:
                out[base] = s
        return out

    def _build_weights(self):
        try:
            dex = _load(os.path.join(PS, "pokedex.json"))
        except FileNotFoundError:
            return {}
        return {k: v.get("weightkg") for k, v in dex.items()}

    # ---- moves ----
    def _build_moves(self):
        base = _load(os.path.join(PS, "moves.json"))
        overrides = _load(os.path.join(DATA, "move_overrides.json"))
        ov_by_id = {normalize(name): ov for name, ov in overrides.items()}

        moves = {}
        for mid, m in base.items():
            mv = {
                "id": mid,
                "name": m.get("name"),
                "type": m.get("type"),
                "category": m.get("category"),
                "basePower": m.get("basePower", 0),
                "accuracy": m.get("accuracy"),  # True = never misses
                "pp": m.get("pp"),
                "priority": m.get("priority", 0),
                "target": m.get("target"),
                "flags": m.get("flags", {}) or {},
                "secondary": m.get("secondary"),
                "secondaries": m.get("secondaries"),
                "self": m.get("self"),
                "boosts": m.get("boosts"),
                "status": m.get("status"),
                "volatileStatus": m.get("volatileStatus"),
                "sideCondition": m.get("sideCondition"),
                "weather": m.get("weather"),
                "terrain": m.get("terrain"),
                "forceSwitch": m.get("forceSwitch"),
                "selfSwitch": m.get("selfSwitch"),
                "drain": m.get("drain"),
                "recoil": m.get("recoil"),
                "multihit": m.get("multihit"),
                "heal": m.get("heal"),
                "ohko": m.get("ohko"),
                "hack_reworked": False,
                "hack_misc": None,
            }
            moves[mid] = mv

        # apply hack overrides
        for mid, ov in ov_by_id.items():
            mv = moves.get(mid)
            if mv is None:
                # new move not present in Showdown base — create a minimal record
                mv = {"id": mid, "name": None, "flags": {}, "priority": 0,
                      "basePower": 0, "hack_reworked": True}
                moves[mid] = mv
            new, old = ov.get("new", {}), ov.get("old", {})
            pow_ = _to_int(new.get("pow")) or _to_int(old.get("pow"))
            acc_ = new.get("acc") or old.get("acc")
            pp_ = _to_int(new.get("pp")) or _to_int(old.get("pp"))
            if pow_ is not None:
                mv["basePower"] = pow_
            if acc_ is not None:
                mv["accuracy"] = True if str(acc_).strip() in ("—", "-", "") else (_to_int(acc_) or mv.get("accuracy"))
            if pp_ is not None:
                mv["pp"] = pp_
            if ov.get("type"):
                mv["type"] = ov["type"]
            if ov.get("category"):
                mv["category"] = ov["category"]
            mv["hack_misc"] = ov.get("misc")
            mv["hack_reworked"] = bool(ov.get("misc")) or mv.get("hack_reworked", False)

        # authoritative type/category from the official move list (if present)
        try:
            move_types = _load(os.path.join(DATA, "move_types.json"))
        except FileNotFoundError:
            move_types = {}
        for mid, info in move_types.items():
            mv = moves.get(mid)
            if mv is None:
                mv = {"id": mid, "name": info["name"], "flags": {}, "priority": 0,
                      "basePower": 0, "hack_reworked": True}
                moves[mid] = mv
            mv["type"] = info["type"]
            mv["category"] = info["category"]
            mv["name"] = mv.get("name") or info["name"]
        return moves

    # ---- lookups ----
    def get_species(self, name):
        return self.species.get(normalize(name))

    def get_move(self, name):
        return self.moves.get(normalize(name))

    def get_ability(self, name):
        return self.abilities.get(name)

    def weight(self, name):
        return self.weights.get(normalize(name))


_DEX = None


def dex():
    global _DEX
    if _DEX is None:
        _DEX = Dex()
    return _DEX
