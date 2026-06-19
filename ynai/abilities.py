"""Damage/stat/speed-relevant ability effects, encoded from the Y Nouveau reworks
(source of truth: each ability's description in data/ability_overrides.json).

Every ability in that file exists in the hack; "N/A" in its changes column just means
vanilla behavior. Adaptability is reworked (stat-raiser, NO STAB bonus); the renamed
STAB ability is **Mastery** (x1.8).
"""
from .gamedata import normalize
from . import move_flags as mf

PINCH_TYPE = {"overgrow": "Grass", "blaze": "Fire", "torrent": "Water", "swarm": "Bug"}
# -ate abilities: Normal moves become this type and gain +20%
ATE = {"aerilate": "Flying", "pixilate": "Fairy", "refrigerate": "Ice",
       "galvanize": "Electric", "wyvernize": "Dragon"}
# field-wide aura boosts (x1.33 if EITHER active mon has it)
AURA = {"darkaura": "Dark", "fairyaura": "Fairy"}
MOLD_BREAKERS = {"moldbreaker", "teravolt", "turboblaze"}
SECOND_STRIKE = {"parentalbond", "forceofwill"}


def _ab(b):
    return normalize(b.ability or "")


def is_mold_breaker(attacker):
    return _ab(attacker) in MOLD_BREAKERS


def move_type_for(attacker, move):
    """Effective move type after type-changing abilities."""
    ab = _ab(attacker)
    t = move.get("type")
    if t == "Normal" and ab in ATE:
        return ATE[ab]
    if ab == "liquidvoice" and move.get("flags", {}).get("sound"):
        return "Water"
    if ab == "normalize":
        return "Normal"
    return t


def corrosion_override(attacker, move, eff_type, defender):
    """Corrosion: this Pokemon's Poison moves hit Steel super-effectively."""
    if _ab(attacker) == "corrosion" and eff_type == "Poison" and defender.is_type("Steel"):
        return 2.0   # replaces the 0x Steel immunity
    return None


def vigilance_blocks(defender, move):
    return _ab(defender) == "vigilance" and move.get("priority", 0) > 0


def _ate_active(attacker, move):
    return move.get("type") == "Normal" and _ab(attacker) in ATE


def atk_stat_mult(attacker, defender, field, cat):
    ab = _ab(attacker)
    m = 1.0
    sun = field and field.weather == "sun"
    if cat == "Physical":
        if ab in ("hugepower", "purepower"):
            m *= 2.0
        if ab == "hustle":
            m *= 1.5
        if ab == "guts" and attacker.status:
            m *= 1.5
        if ab == "flowergift" and sun:
            m *= 1.25
    else:
        if ab == "solarpower" and sun:
            m *= 1.5
        if ab == "channel" and attacker.status:
            m *= 1.5
        if ab == "flareboost" and attacker.status == "brn":
            m *= 1.5
    if ab == "defeatist" and attacker.hp_frac < 0.5:
        m *= 0.5
    if ab == "kingfisher" and defender.is_type("Water"):
        m *= 1.5
    return m


def def_stat_mult(defender, field, cat):
    ab = _ab(defender)
    m = 1.0
    if cat == "Physical" and ab == "marvelscale" and defender.status:
        m *= 1.5
    if cat == "Special" and ab == "flowergift" and field and field.weather == "sun":
        m *= 1.25
    if ab == "sandveil" and field and field.weather == "sand":
        m *= 1.25
    if ab == "snowcloak" and field and field.weather == "hail":
        m *= 1.25
    return m


def power_mult(attacker, defender, move, field, eff_type, eff_bp, teff, slower):
    ab = _ab(attacker)
    flags = move.get("flags", {})
    name = normalize(move.get("name") or move.get("id") or "")
    m = 1.0
    # pinch / flat type boosts
    if PINCH_TYPE.get(ab) == eff_type:
        m *= 1.5 if attacker.hp_frac < 1/3 else 1.2
    if ab == "tectonic" and eff_type == "Ground":
        m *= 1.2
    if ab == "waterbubble" and eff_type == "Water":
        m *= 1.3
    if _ate_active(attacker, move):
        m *= 1.2
    # flag / category boosts (flag sets are the hack's authoritative move lists)
    if ab == "technician" and eff_bp <= 60:
        m *= 1.5
    if ab == "toughclaws" and flags.get("contact"):
        m *= 1.2
    if ab == "strongjaw" and name in mf.STRONG_JAW:
        m *= 1.3
    if ab == "megalauncher" and name in mf.MEGA_LAUNCHER:
        m *= 1.3
    if ab == "ironfist" and name in mf.PUNCH:
        m *= 1.3
    if ab == "amplifier" and name in mf.SOUND:
        m *= 1.3
    if ab == "sharpness" and name in mf.SHARPNESS:
        m *= 1.2
    if ab == "steeltoe" and name in mf.KICK:
        m *= 1.2
    if ab == "illuminate" and name in mf.ILLUMINATE:
        m *= 1.2
    if ab == "reckless" and name in mf.RECKLESS:
        m *= 1.2
    if ab == "sheerforce" and move.get("secondary"):
        m *= 1.3
    if ab == "sandforce" and field and field.weather == "sand" and eff_type in ("Ground", "Rock", "Steel"):
        m *= 1.5
    if ab == "analytic" and slower:
        m *= 1.3
    if ab == "tintedlens" and teff < 1:
        m *= 2.0
    if ab == "toxicboost" and attacker.status in ("psn", "tox") and move.get("category") == "Physical":
        m *= 1.5
    # second-strike abilities add ~25% on single-strike damaging moves
    if ab in SECOND_STRIKE and not move.get("multihit") and \
            normalize(move.get("name") or "") not in ("selfdestruct", "explosion", "mistyexplosion"):
        m *= 1.25
    # auras (field-wide: attacker or defender has it)
    for src in (attacker, defender):
        if AURA.get(_ab(src)) == eff_type:
            m *= 1.33
            break
    return m


def def_damage_mult(defender, move, field, eff_type, teff):
    ab = _ab(defender)
    m = 1.0
    if ab == "thickfat" and eff_type in ("Fire", "Ice"):
        m *= 0.5
    if ab == "heatproof" and eff_type == "Fire":
        m *= 0.5
    if ab == "waterbubble" and eff_type == "Fire":
        m *= 0.5
    if ab == "dryskin" and eff_type == "Fire":
        m *= 1.25
    if ab == "grasspelt" and eff_type in ("Grass", "Water"):
        m *= 0.5
    if ab == "tectonic" and eff_type == "Ground":
        m *= 0.5
    if ab == "amplifier" and normalize(move.get("name") or "") in mf.SOUND:
        m *= 0.5
    if ab in ("multiscale", "mysticshroud") and defender.hp_frac >= 1.0:
        m *= 0.5
    if ab in ("filter", "solidrock") and teff > 1:
        m *= 0.75
    return m


def stab_for(attacker, move, eff_type):
    ab = _ab(attacker)
    is_stab = eff_type in attacker.types or ab in ("protean", "libero")
    if not is_stab:
        return 1.0
    return 1.8 if ab == "mastery" else 1.5


def wonder_guard_immune(defender, teff):
    return _ab(defender) == "wonderguard" and teff <= 1


def effective_priority(attacker, move):
    """Move priority including Gale Wings (+1 to Flying moves at full HP)."""
    pr = move.get("priority", 0)
    if _ab(attacker) == "galewings" and move.get("type") == "Flying" and attacker.hp_frac >= 1.0:
        pr += 1
    return pr


def auto_crit(attacker, defender):
    """Merciless: always crits a poisoned target."""
    return _ab(attacker) == "merciless" and defender.status in ("psn", "tox")
