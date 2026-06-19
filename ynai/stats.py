"""Stat calculation (Gen 3+ formula). Trainers use 0 EVs (per the sheet)."""
import math

from .gamedata import STAT_KEYS


def _iv_for(ivs, stat):
    if isinstance(ivs, dict):
        return int(ivs.get(stat, 31))
    if ivs is None:
        return 31
    return int(ivs)  # sheet gives a single uniform IV value


def compute_stats(base_stats, ivs=31, level=50, plus=None, minus=None, evs=None):
    """Return final stats dict. evs defaults to 0 for every stat."""
    evs = evs or {}
    out = {}
    for stat in STAT_KEYS:
        base = base_stats[stat]
        iv = _iv_for(ivs, stat)
        ev = int(evs.get(stat, 0))
        common = math.floor((2 * base + iv + ev // 4) * level / 100)
        if stat == "hp":
            out[stat] = common + level + 10
        else:
            nature = 1.1 if stat == plus else (0.9 if stat == minus else 1.0)
            out[stat] = math.floor((common + 5) * nature)
    return out
