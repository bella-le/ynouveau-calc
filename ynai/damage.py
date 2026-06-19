"""Gen 6 damage calculator returning the full 16-roll spread.

Faithful to the standard Gen 5/6 formula and modifier order. Models the modifiers
that matter for AI tiering: STAB (+Adaptability), type effectiveness, weather, burn,
screens, and the common damage items. Ability-based damage mods are minimal for v1
(documented gap) since the hack reworks many abilities in prose.
"""
import math

from .gamedata import (type_multiplier, ITEMS, normalize, TYPE_CHART,
                       TYPE_ITEMS, RESIST_BERRIES)
from . import abilities as ab


def _pround(x):
    """Showdown pokeRound: round half DOWN."""
    frac = x - math.floor(x)
    return math.ceil(x) if frac > 0.5 else math.floor(x)


def boost_mult(stage):
    # Y Nouveau rebases stat stages to /3 (0 stage = 3/3).
    if stage >= 0:
        return (3 + stage) / 3
    return 3 / (3 - stage)


WEATHER_TYPE_MOD = {
    "rain": {"Water": 1.2, "Fire": 0.5},
    "sun":  {"Fire": 1.2, "Water": 0.5},
}


def _ground_immune(defender, move, mold_breaker=False):
    if move["type"] != "Ground":
        return False
    if defender.has_ability("Levitate") and not mold_breaker:
        return True
    if defender.item and ITEMS.get(defender.item, {}).get("ground_immune"):
        return True
    return False


# ability -> the move type it grants immunity to (absorbing/redirecting abilities)
IMMUNITY_ABILITY = {
    "flashfire": "Fire", "voltabsorb": "Electric", "lightningrod": "Electric",
    "motordrive": "Electric", "waterabsorb": "Water", "stormdrain": "Water",
    "evaporation": "Water", "dryskin": "Water", "sapsipper": "Grass",
}


def _ability_immune(defender, move):
    ab = normalize(defender.ability or "")
    if IMMUNITY_ABILITY.get(ab) == move.get("type"):
        return True
    flags = move.get("flags", {})
    if ab == "bulletproof" and flags.get("bullet"):
        return True
    if ab == "soundproof" and flags.get("sound"):
        return True
    return False


def _weight(b):
    from .data import dex
    return dex().weight(b.species) or 50.0


def fixed_damage(attacker, defender, move):
    """Return fixed HP damage for level/fixed/%-based/OHKO moves, else None."""
    mid = normalize(move.get("name") or move.get("id") or "")
    if mid in ("seismictoss", "nightshade"):
        return attacker.level
    if mid == "dragonrage":
        return 40
    if mid == "sonicboom":
        return 20
    if mid in ("superfang", "naturesmadness", "ruination"):
        return max(1, defender.cur_hp // 2)
    if mid == "finalgambit":
        return attacker.cur_hp
    if mid == "endeavor":
        return max(0, defender.cur_hp - attacker.cur_hp)
    if mid in ("guillotine", "horndrill", "fissure", "sheercold"):
        return defender.cur_hp        # guaranteed KO if it lands
    return None


def variable_power(attacker, defender, move, fieldobj):
    """Effective base power for state-dependent moves; falls back to move's basePower."""
    bp = move.get("basePower") or 0
    mid = normalize(move.get("name") or move.get("id") or "")
    if mid in ("lowkick", "grassknot"):
        w = _weight(defender)
        return 20 if w < 10 else 40 if w < 25 else 60 if w < 50 else 80 if w < 100 else 100 if w < 200 else 120
    if mid in ("heavyslam", "heatcrash"):
        ratio = _weight(attacker) / max(0.1, _weight(defender))
        return 120 if ratio >= 5 else 100 if ratio >= 4 else 80 if ratio >= 3 else 60 if ratio >= 2 else 40
    if mid == "gyroball":
        from .speed import effective_speed
        return min(150, max(1, int(25 * effective_speed(defender, fieldobj) / max(1, effective_speed(attacker, fieldobj)))))
    if mid == "electroball":
        from .speed import effective_speed
        r = effective_speed(attacker, fieldobj) / max(1, effective_speed(defender, fieldobj))
        return 150 if r >= 4 else 120 if r >= 3 else 80 if r >= 2 else 60 if r > 1 else 40
    if mid in ("eruption", "waterspout", "dragonenergy"):
        return max(1, int(150 * attacker.cur_hp / attacker.max_hp))
    if mid in ("flail", "reversal"):
        p = 48 * attacker.cur_hp / attacker.max_hp
        return 200 if p <= 1 else 150 if p <= 4 else 100 if p <= 9 else 80 if p <= 16 else 40 if p <= 32 else 20
    if mid in ("storedpower", "powertrip"):
        return 20 + 20 * sum(v for v in attacker.boosts.values() if v > 0)
    if mid == "punishment":
        return min(200, 60 + 20 * sum(v for v in defender.boosts.values() if v > 0))
    if mid == "acrobatics":
        return 110 if not attacker.item else 55
    if mid == "facade":
        return 140 if attacker.status else 70
    if mid in ("hex", "infernalparade"):
        return bp * 2 if defender.status else bp
    if mid == "brine":
        return bp * 2 if defender.hp_frac < 0.5 else bp
    if mid == "venoshock":
        return bp * 2 if defender.status in ("psn", "tox") else bp
    if mid == "knockoff":
        return int(bp * 1.5) if (defender.item and not ITEMS.get(defender.item, {}).get("nfe_only")) else bp
    return bp


def _hit_count(attacker, move):
    mh = move.get("multihit")
    if mh is None:
        return 1
    if isinstance(mh, (list, tuple)):
        return mh[-1] if attacker.has_ability("Skill Link") else 3   # Gen6 avg = 3.0
    return mh


def _grounded(b, gravity=False):
    if gravity:
        return True
    if b.has_ability("Levitate"):
        return False
    if normalize(b.item or "") == "airballoon":
        return False
    if "magnetrise" in b.volatiles:
        return False
    return not b.is_type("Flying")


def _type_eff(move_type, def_types, gravity=False, foresight=False, corrosion=False):
    """Type effectiveness with Gravity (Ground hits grounded Flying), Foresight
    (Normal/Fighting hit Ghost), and Corrosion (Poison hits Steel) overrides."""
    mult = 1.0
    row = TYPE_CHART.get(move_type, {})
    for dt in def_types:
        base = row.get(dt, 1.0)
        if move_type == "Poison" and dt == "Steel" and corrosion:
            base = 2.0
        elif base == 0:
            if move_type == "Ground" and dt == "Flying" and gravity:
                base = 1.0
            elif move_type in ("Normal", "Fighting") and dt == "Ghost" and foresight:
                base = 1.0
        mult *= base
    return mult


def damage_rolls(attacker, defender, move, fieldobj=None, def_side=None,
                 doubles=False, crit=False, atk_side=None):
    """Return dict: rolls (16, ascending), max, min, type_eff, category, immune."""
    zero = {"rolls": [0] * 16, "max": 0, "min": 0, "type_eff": 1.0,
            "category": move.get("category"), "immune": False, "move": move.get("name")}
    cat = move.get("category")
    if cat == "Status" or move.get("type") is None:
        return zero

    F = fieldobj
    mtype = ab.move_type_for(attacker, move)   # -ate / Liquid Voice / Normalize
    gravity = bool(F and F.gravity)
    magic_room = bool(F and F.magic_room)
    wonder_room = bool(F and F.wonder_room)
    foresight = bool(def_side and def_side.foresight)
    mb = ab.is_mold_breaker(attacker)
    corrosion = normalize(attacker.ability or "") == "corrosion"

    teff = _type_eff(mtype, defender.types, gravity, foresight, corrosion)
    ground_immune = (not gravity) and _ground_immune(defender, move, mb)
    if ab.vigilance_blocks(defender, move) and not mb:
        z = dict(zero); z["immune"] = True; z["type_eff"] = 0.0
        return z
    if (teff == 0 or ground_immune
            or (not mb and _ability_immune(defender, move))
            or (not mb and ab.wonder_guard_immune(defender, teff))):
        z = dict(zero); z["immune"] = True; z["type_eff"] = 0.0
        return z

    # fixed / level / %-based / OHKO damage bypasses the standard formula
    fd = fixed_damage(attacker, defender, move)
    if fd is not None:
        val = max(0, int(fd))
        return {"rolls": [val] * 16, "max": val, "min": val, "type_eff": teff,
                "category": cat, "immune": False, "move": move.get("name")}

    bp = variable_power(attacker, defender, move, fieldobj)
    if bp <= 0:
        return zero

    # attack / defense stats with stage boosts
    if cat == "Physical":
        a_key, d_key = "atk", "def"
    else:
        a_key, d_key = "spa", "spd"
    # Wonder Room swaps Def and SpD raw stats (boosts stay with their slot)
    d_stat_key = {"def": "spd", "spd": "def"}[d_key] if wonder_room else d_key
    A = attacker.stats[a_key] * boost_mult(attacker.boosts.get(a_key, 0))
    D = defender.stats[d_stat_key] * boost_mult(defender.boosts.get(d_key, 0))

    # item stat mods (suppressed under Magic Room)
    a_item = {} if magic_room else ITEMS.get(attacker.item or "", {})
    d_item = {} if magic_room else ITEMS.get(defender.item or "", {})
    A *= a_item.get(f"{a_key}_mod", 1.0)
    D *= d_item.get(f"{d_stat_key}_mod", 1.0)
    # ability stat modifiers (Huge Power, Hustle, Guts, Channel, Marvel Scale, ...)
    A *= ab.atk_stat_mult(attacker, defender, F, cat)
    if not mb:
        D *= ab.def_stat_mult(defender, F, cat)
    # Flower Gift side toggle: +25% Atk in sun (ally's Flower Gift)
    if cat == "Physical" and atk_side and atk_side.flower_gift and F and F.weather == "sun":
        A *= 1.25
    # sandstorm: Rock-type gets +50% SpD
    if F and F.weather == "sand" and cat == "Special" and defender.is_type("Rock"):
        D *= 1.5
    # hail (Y Nouveau): Ice-type gets +50% Def
    if F and F.weather == "hail" and cat == "Physical" and defender.is_type("Ice"):
        D *= 1.5

    A, D = int(A), max(1, int(D))
    base = math.floor(math.floor(math.floor(2 * attacker.level / 5 + 2) * bp * A / D) / 50) + 2

    # spread
    if doubles and move.get("target") in ("allAdjacentFoes", "allAdjacent"):
        base = _pround(base * 0.75)
    # weather
    if F and F.weather in WEATHER_TYPE_MOD:
        wmod = WEATHER_TYPE_MOD[F.weather].get(mtype)
        if wmod:
            base = _pround(base * wmod)
    if crit or ab.auto_crit(attacker, defender):   # Merciless
        base = _pround(base * 1.5)

    # STAB (Adaptability is reworked in Y Nouveau and does NOT boost STAB; Protean does)
    stab = ab.stab_for(attacker, move, mtype)

    # other multiplier chain
    other = 1.0
    if a_item.get("dmg_mod"):
        other *= a_item["dmg_mod"]
    if teff > 1 and a_item.get("se_mod"):
        other *= a_item["se_mod"]
    if cat == "Physical" and a_item.get("phys_mod"):
        other *= a_item["phys_mod"]
    if cat == "Special" and a_item.get("spec_mod"):
        other *= a_item["spec_mod"]
    # type-boosting items / gems (suppressed by Magic Room)
    if not magic_room and attacker.item:
        aid = normalize(attacker.item)
        if TYPE_ITEMS.get(aid) == mtype:
            other *= 1.2
        elif aid.endswith("gem") and aid[:-3] == normalize(mtype):
            other *= 1.3
    # defender resist berry (suppressed by Magic Room)
    if not magic_room and defender.item:
        did = normalize(defender.item)
        bt = RESIST_BERRIES.get(did)
        if bt == mtype and (teff > 1 or bt == "Normal"):
            other *= 0.5
    # screens (singles halve; ignored on crit)
    if def_side and not crit:
        if cat == "Physical" and def_side.reflect:
            other *= 0.5
        elif cat == "Special" and def_side.lightscreen:
            other *= 0.5
    # terrain (attacker must be grounded for the offensive boost). Y Nouveau uses x1.2.
    if F and F.terrain and _grounded(attacker, gravity):
        if (F.terrain, mtype) in (("electric", "Electric"), ("grassy", "Grass"),
                                  ("psychic", "Psychic"), ("misty", "Fairy"),
                                  ("twilight", "Dark")):
            other *= 1.2
    # attacker-side helpers
    if atk_side:
        if atk_side.helping_hand:
            other *= 1.5
        if atk_side.cheerleader:                 # custom: +20% to this side's moves
            other *= 1.2
        if atk_side.charge and mtype == "Electric":
            other *= 2.0
    # Pursuit doubles on a switching target (calc only; AI ignores this per docs)
    if def_side and def_side.switching_out and normalize(move.get("name") or "") == "pursuit":
        other *= 2.0
    # ability damage modifiers (offensive + defensive)
    from .speed import is_slower
    slower = is_slower(attacker, defender, F)
    other *= ab.power_mult(attacker, defender, move, F, mtype, bp, teff, slower)
    if not mb:
        other *= ab.def_damage_mult(defender, move, F, mtype, teff)
    # burn (physical) / fatigue (special) each halve damage
    burned = (attacker.status == "brn" and cat == "Physical"
              and not attacker.has_ability("Guts"))
    fatigued = (attacker.status == "fatigue" and cat == "Special")
    hits = _hit_count(attacker, move)

    rolls = []
    for i in range(16):
        d = math.floor(base * (85 + i) / 100)
        d = _pround(d * stab)
        d = math.floor(d * teff)
        if burned or fatigued:
            d = math.floor(d * 0.5)
        d = _pround(d * other)
        rolls.append(max(1, d) * hits)
    rolls.sort()
    return {"rolls": rolls, "max": rolls[-1], "min": rolls[0], "type_eff": teff,
            "category": cat, "immune": False, "move": move.get("name")}
