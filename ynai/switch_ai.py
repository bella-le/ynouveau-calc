"""Switch AI: bench scoring (+/- point system), optimal-target selection, and the
MTS should-switch gate. Produces a switch Candidate slotted into its tier."""
from .damage import damage_rolls
from .speed import is_faster, is_slower
from .gamedata import type_multiplier, ITEMS, normalize
from .battle_ai import (Candidate, INCENTIVIZED_SWITCH, STANDARD_SWITCH,
                        STATUS_BOOST_ABILITIES)

# abilities that grant the Incentivized Switch tier (strong on switch in/out)
INCENTIVIZED_ABILITIES = {
    "naturalcure", "regenerator", "colorchange", "contrary", "protean",
    "fearsome", "intimidate", "vex",
    "electricsurge", "grassysurge", "mistysurge", "psychicsurge", "twilightsurge",
    "drizzle", "drought", "sandstream", "snowwarning",
}
BENEFICIAL_MISC = {"download", "enervate", "fearsome", "flamebody", "infiltrator",
                   "intimidate", "static", "unnerve", "vex"}
TERRAIN_ABILITIES = {"electricsurge": "electric", "grassysurge": "grassy",
                     "mistysurge": "misty", "psychicsurge": "psychic",
                     "twilightsurge": "twilight"}
WEATHER_ABILITIES = {"drizzle": "rain", "drought": "sun", "sandstream": "sand",
                     "snowwarning": "hail"}
# ability/item -> immune move type (for Prevents Damage / hazard-immune logic)
IMMUNITY_ABILITY_TYPE = {
    "flashfire": "Fire", "waterabsorb": "Water", "stormdrain": "Water", "dryskin": "Water",
    "voltabsorb": "Electric", "lightningrod": "Electric", "motordrive": "Electric",
    "sapsipper": "Grass", "levitate": "Ground",
}


def best_damage(attacker, defender, field, def_side=None, doubles=False, atk_side=None):
    """Highest max-roll damaging move of attacker vs defender. Returns (dmg, move)."""
    best, bmove = 0, None
    for mv in attacker.move_objs():
        if not mv or mv.get("category") == "Status":
            continue
        r = damage_rolls(attacker, defender, mv, field, def_side, doubles, atk_side=atk_side)
        if r["max"] > best:
            best, bmove = r["max"], mv
    return best, bmove


def _grounded(b):
    if b.has_ability("Levitate"):
        return False
    if normalize(b.item or "") == "airballoon":
        return False
    if "magnetrise" in b.volatiles:
        return False
    return not b.is_type("Flying")


def switchin_hazard_damage(bench, side):
    """HP lost to hazards on switch-in (absolute)."""
    if not side or not side.hazards:
        return 0
    dmg = 0
    haz = side.hazards
    if haz.get("stealthrock"):
        eff = type_multiplier("Rock", bench.types)
        dmg += int(bench.max_hp * 0.125 * eff)
    if _grounded(bench):
        layers = haz.get("spikes", 0)
        frac = {1: 1/8, 2: 1/6, 3: 1/4}.get(layers, 0)
        dmg += int(bench.max_hp * frac)
    return dmg


def beneficial_ability_score(bench, opp, field):
    ab = normalize(bench.ability or "")
    if not ab:
        return 0
    # detrimental: Dry Skin in active weather (sun damages)
    if ab == "dryskin" and field and field.weather in ("sun",):
        return -1
    if ab in BENEFICIAL_MISC:
        return 1
    if ab in TERRAIN_ABILITIES:
        t = TERRAIN_ABILITIES[ab]
        if not field or not field.terrain or field.terrain != t:
            return 1
    if ab in WEATHER_ABILITIES:
        w = WEATHER_ABILITIES[ab]
        if not field or not field.weather or field.weather != w:
            return 1
    if ab in ("hydration", "leafguard") and field and field.weather and bench.status:
        return 1
    if ab in ("dryskin", "icebody", "raindish") and field and field.weather_turns >= 2:
        return 1
    return 0


def score_bench(bench, opp, field, opp_side=None, mts=False, ai_active=None,
                bench_side=None, doubles=False):
    """Return (score, best_dmg_vs_opp) for one bench Pokemon against one target."""
    score = 0
    notes = []
    # Moves vs target's current HP (bench is on the AI's side)
    best, _ = best_damage(bench, opp, field, opp_side, doubles, atk_side=bench_side)
    if best >= opp.cur_hp:
        score += 3 + 2; notes.append("lethal potential (+5)")
    elif best >= 0.5 * opp.cur_hp:
        score += 3; notes.append("strong moves (+3)")
    else:
        score += -3; notes.append("weak moves (-3)")
    # Speed
    if is_faster(bench, opp, field):
        score += 2; notes.append("faster (+2)")
    elif is_slower(bench, opp, field):
        score += -2; notes.append("slower (-2)")
    # Bulk: vs every move the Target knows (opponent is the attacker here)
    worst = 0
    for mv in opp.move_objs():
        if not mv or mv.get("category") == "Status":
            continue
        r = damage_rolls(opp, bench, mv, field, bench_side, doubles, atk_side=opp_side)
        worst = max(worst, r["max"])
    if worst < 0.5 * bench.max_hp:
        score += 2; notes.append("bulky (+2)")
    elif worst > 0.5 * bench.max_hp:
        score += -2; notes.append("squishy (-2)")
    # Ability
    ab = beneficial_ability_score(bench, opp, field)
    if ab:
        score += ab; notes.append(f"ability ({ab:+d})")

    if mts and ai_active is not None:
        # highest-damage opp move vs current active determines incoming threat type
        _, threat = best_damage(opp, ai_active, field, doubles=doubles, atk_side=opp_side)
        if threat:
            tt = threat.get("type")
            ab_n = normalize(bench.ability or "")
            it_n = normalize(bench.item or "")
            prevents = (IMMUNITY_ABILITY_TYPE.get(ab_n) == tt) or \
                       (it_n == "airballoon" and tt == "Ground")
            if prevents:
                score += 2; notes.append("prevents damage (+2)")
        # gets killed switching in (incl hazards)
        incoming, _ = best_damage(opp, bench, field, bench_side, doubles, atk_side=opp_side)
        incoming += switchin_hazard_damage(bench, bench_side)
        if incoming >= bench.cur_hp:
            score += -15; notes.append("gets killed (-15)")
    return score, best, notes


def best_switch_target(ai_active, bench_list, opp, field, opp_side=None,
                       bench_side=None, mts=False, doubles=False):
    """Return (target_battler, score, notes) for the optimal bench mon, or None."""
    scored = []
    for b in bench_list:
        if b is None or b.cur_hp is None or b.cur_hp <= 0:
            continue
        s, dmg, notes = score_bench(b, opp, field, opp_side, mts, ai_active, bench_side, doubles)
        scored.append((s, dmg, b, notes))
    if not scored:
        return None
    # optimal = score >= 0; tie-break by highest damage vs opponent
    optimal = [x for x in scored if x[0] >= 0]
    if not optimal:
        return None
    optimal.sort(key=lambda x: (-x[0], -x[1]))
    s, dmg, b, notes = optimal[0]
    return b, s, notes


def has_incentivized_ability(ai, field):
    ab = normalize(ai.ability or "")
    if ab == "naturalcure":
        return bool(ai.status)
    if ab == "regenerator":
        return ai.hp_frac < 1.0
    return ab in INCENTIVIZED_ABILITIES


def gets_killed_by_opp(ai, opp, field, ai_side=None, doubles=False, opp_side=None):
    dmg, _ = best_damage(opp, ai, field, ai_side, doubles, atk_side=opp_side)
    return dmg >= ai.cur_hp


def has_saving_priority(ai, opp, field, opp_side=None, doubles=False, ai_side=None):
    """A priority move that KOs the opponent or deals >=50% of its MAX HP."""
    from . import abilities as _ab
    for mv in ai.move_objs():
        if not mv or mv.get("category") == "Status" or _ab.effective_priority(ai, mv) <= 0:
            continue
        mid = normalize(mv.get("name") or mv.get("id") or "")
        if mid in ("fakeout", "firstimpression") and not ai.first_turn:
            continue
        r = damage_rolls(ai, opp, mv, field, opp_side, doubles, atk_side=ai_side)
        if r["max"] >= opp.cur_hp or r["max"] >= 0.5 * opp.max_hp:
            return True
    return False
