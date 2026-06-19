"""Battle-AI move classifier: buckets each AI move into the 9 tiers with intra-tier
ordering, the extended-ruleset conditions, and Offensive Move Conditionality.

Tier ranks (lower = chosen first):
 0 ONLY_CHOICE  1 LETHAL  2 SPECIAL_CASE  3 CRITICAL_STATUS  4 SEMI_LETHAL
 5 INCENTIVIZED_SWITCH  6 STANDARD_STATUS  7 STANDARD_SWITCH  8 CHIP
"""
from dataclasses import dataclass, field
from typing import Optional

from .damage import damage_rolls
from .speed import is_faster, is_slower
from .gamedata import normalize
from . import abilities as _ab

ONLY_CHOICE, LETHAL, SPECIAL_CASE, CRITICAL_STATUS, SEMI_LETHAL = 0, 1, 2, 3, 4
INCENTIVIZED_SWITCH, STANDARD_STATUS, STANDARD_SWITCH, CHIP = 5, 6, 7, 8
UNUSABLE = 99  # condition not met / pointless this turn

TIER_NAMES = {0: "Only Choice", 1: "Lethal", 2: "Special Case", 3: "Critical Status",
              4: "Semi-Lethal", 5: "Incentivized Switch", 6: "Standard Status",
              7: "Standard Switch", 8: "Chip Damage", 99: "Unusable"}

# ---- move name sets ----
PROTECT_MOVES = {"protect", "detect", "kingsshield", "spikyshield", "banefulbunker",
                 "obstruct", "silktrap", "burningbulwark"}
TRAP_MOVES = {"firespin", "whirlpool", "bind", "wrap", "clamp", "sandtomb",
              "magmastorm", "infestation", "thundercage", "snaptrap"}
HEAL_MOVES = {"recover", "roost", "softboiled", "milkdrink", "slackoff", "moonlight",
              "morningsun", "synthesis", "shoreup", "healorder", "junglehealing",
              "lunarblessing", "wish"}
WEATHER_MOVES = {"sunnyday", "raindance", "hail", "sandstorm", "snowscape", "chillyreception"}
TERRAIN_MOVES = {"electricterrain", "grassyterrain", "mistyterrain", "psychicterrain"}
PHAZE_MOVES = {"whirlwind", "roar", "dragontail", "circlethrow"}
SLEEP_MOVES = {"spore", "sleeppowder", "hypnosis", "lovelykiss", "grasswhistle",
               "sing", "darkvoid", "yawn"}
STATUS_BOOST_ABILITIES = {"guts", "quickfeet", "marvelscale", "flareboost", "toxicboost",
                          "channel"}
STATDROP_BENEFIT_ABILITIES = {"defiant", "competitive"}


@dataclass
class Candidate:
    label: str
    tier: int
    order: float = 0.0          # intra-tier rank; lower = preferred
    score: float = 0.0          # damage % (for tiebreak / display)
    kind: str = "move"          # 'move' or 'switch'
    move: Optional[dict] = None
    target: Optional[object] = None    # switch target battler
    notes: list = field(default_factory=list)

    def sortkey(self):
        # within a tier, lower order first; ties broken by higher score
        return (self.tier, self.order, -self.score)


# ---------- helpers ----------
def _mid(move):
    return normalize(move.get("name") or move.get("id") or "")


def _best_rolls(ai, opp, move, field, opp_side, doubles, ai_side=None):
    return damage_rolls(ai, opp, move, field, opp_side, doubles, atk_side=ai_side)


def _status_boost_ability(b):
    return b.ability and normalize(b.ability) in STATUS_BOOST_ABILITIES


def _self_boosts(move):
    """Return dict of self stat boosts if the move boosts the user, else {}."""
    if move.get("boosts") and move.get("target") in ("self", None) and move.get("category") == "Status":
        return {k: v for k, v in move["boosts"].items() if v}
    b = move.get("self") or {}
    return {k: v for k, v in (b.get("boosts") or {}).items() if v}


def _target_drops(move):
    """Return dict of stat drops applied to the target (status move), else {}."""
    if move.get("category") == "Status" and move.get("boosts") and move.get("target") == "normal":
        return {k: -v for k, v in move["boosts"].items() if v < 0}
    return {}


# ---------- Offensive Move Conditionality ----------
def offensive_delta(ai, opp, move, field, tier, opp_side):
    """Return (delta_pct, override) for a damaging move.
    override: None | ('nouse',) | ('fixed', pct) | ('tier', tier, order_label)."""
    delta = 0.0
    notes = []
    faster = is_faster(ai, opp, field)
    mid = _mid(move)
    sec = move.get("secondary") or {}
    flags = move.get("flags", {})

    def major_inc(): nonlocal delta; delta += 30
    def minor_inc(): nonlocal delta; delta += 10
    def minor_dec(): nonlocal delta; delta -= 10
    def major_dec(): nonlocal delta; delta -= 30

    # target ability contact/non-contact punishers
    opp_ab = normalize(opp.ability or "")
    contact = flags.get("contact")
    if contact and opp_ab in ("flamebody", "static", "poisonpoint", "cute charm", "effectspore", "rough skin", "ironbarbs", "backlash", "magmasplash"):
        minor_dec(); notes.append("contact punisher")
    if not contact and opp_ab == "enervate":
        minor_dec(); notes.append("non-contact punisher (Enervate)")

    # flinch (secondary volatileStatus flinch)
    if (sec.get("volatileStatus") == "flinch") and faster and opp_ab not in ("innerfocus", "shielddust") and normalize(opp.item or "") != "covertcloak" and not opp.has_ability("Fur Coat"):
        minor_inc(); notes.append("flinch (faster)")

    # multi-hit
    if move.get("multihit"):
        opp_item = normalize(opp.item or "")
        if opp.has_ability("Sturdy") or "substitute" in opp.volatiles or opp_item in ("focusband", "focussash"):
            major_inc(); notes.append("multi-hit vs sash/sturdy/sub")
        if opp_ab in ("ironbarbs", "roughskin", "backlash", "magmasplash") or opp_item == "rockyhelmet":
            major_dec(); notes.append("multi-hit vs contact punisher")

    # priority
    if _ab.effective_priority(ai, move) > 0 and tier <= SEMI_LETHAL and ai.hp_frac < 0.5 and is_slower(ai, opp, field):
        major_inc(); notes.append("priority (low HP, slower)")

    # drains
    if move.get("drain"):
        if (ai.hp_frac < 1.0 and normalize(ai.item or "") == "bigroot") or ai.hp_frac < 0.75:
            minor_inc(); notes.append("drain")

    # recoil kills user
    if move.get("recoil") and not (ai.has_ability("Rock Head") or ai.has_ability("Magic Guard")):
        notes.append("recoil (verify lethal-to-self)")  # needs recoil calc; flagged

    # recharge / sharply lowers user's stat — only relevant when not Lethal
    if tier != LETHAL:
        if mid in ("hyperbeam", "gigaimpact", "blastburn", "hydrocannon", "frenzyplant",
                   "rockwrecker", "roaroftime", "eternabeam", "prismaticlaser"):
            major_dec(); notes.append("recharge")
        self_drop = (move.get("self") or {}).get("boosts") or {}
        if any(v <= -2 for v in self_drop.values()) and not ai.has_ability("Contrary"):
            major_dec(); notes.append("sharply lowers user stat")

    # secondary status onto status-boosting ability
    if sec.get("status") in ("brn", "par", "psn", "tox") and _status_boost_ability(opp):
        major_dec(); notes.append("status secondary vs Guts-like")

    # force switch secondary (Dragon Tail / Circle Throw) when target boosted
    if move.get("forceSwitch") and opp.total_boosts() >= 2:
        major_inc(); notes.append("phaze vs boosted target")

    # shatters barrier
    if mid in ("brickbreak", "psychicfangs", "ragingbull") and (opp_side and (opp_side.reflect or opp_side.lightscreen)):
        major_inc(); notes.append("shatters screen")

    # two-turn charge without power herb
    if flags.get("charge") and normalize(ai.item or "") != "powerherb":
        if mid in ("solarbeam", "solarblade") and (field and field.weather == "sun"):
            pass
        else:
            minor_dec(); notes.append("two-turn charge")

    # sucker punch fails if target likely status
    if mid == "suckerpunch" and ai.used_suckerpunch_last:
        return delta, ("nouse",)

    return delta, (("note", notes) if notes else None)


# ---------- status-move detectors ----------
def _self_raise(move, stats, amount):
    b = _self_boosts(move)
    return any(b.get(s, 0) >= amount for s in stats)


def _offensive_setup_ge2(move):
    """Single offensive stat +>=2, OR multiple of Atk/SpA/Spe each +>=1 (DD, Quiver)."""
    b = _self_boosts(move)
    off = {k: b.get(k, 0) for k in ("atk", "spa", "spe")}
    if any(v >= 2 for v in off.values()):
        return True
    return sum(1 for v in off.values() if v >= 1) >= 2


def _crit_offensive_cond(move, c):
    b = _self_boosts(move)
    ai = c["ai"]
    nonspe = [k for k in ("atk", "spa") if b.get(k, 0) >= 1]
    if nonspe:
        return any(ai.boosts.get(k, 0) < 1 for k in nonspe)
    if b.get("spe", 0) >= 1:
        return c["slower"]
    return True


def _target_lower(move, stats, amount):
    d = _target_drops(move)
    return any(d.get(s, 0) >= amount for s in stats)


def _applies(move, status):
    return move.get("status") == status


def _vol(move, v):
    return move.get("volatileStatus") == v


def _side(move, s):
    return move.get("sideCondition") == s


def _optimal_def(opp, stat):
    """Optimal target for a defensive boost/screen: matches the threat's bias."""
    bias = opp.offense_bias()
    return (stat == "def" and bias == "phys") or (stat == "spd" and bias == "spec")


def _ctx(ai, opp, field):
    return {"ai": ai, "opp": opp, "field": field,
            "faster": is_faster(ai, opp, field), "slower": is_slower(ai, opp, field)}


# Each rule: (label, match(move)->bool, cond(move,ctx)->bool). Order = list index.
def _no_statboost_ability(opp):
    return not _status_boost_ability(opp)


def _no_magicbounce(opp):
    return not opp.has_ability("Magic Bounce")


CRITICAL_RULES = [
    ("Change Weather (High)", lambda m: _mid(m) in WEATHER_MOVES,
     lambda m, c: c.get("weather_score", 0) >= 4),
    ("Trick", lambda m: _mid(m) in ("trick", "switcheroo"), lambda m, c: True),
    ("Trick Room", lambda m: _mid(m) == "trickroom", lambda m, c: c["slower"]),
    ("Substitute", lambda m: _vol(m, "substitute"),
     lambda m, c: c["ai"].hp_frac > 0.90),
    ("Rest", lambda m: _mid(m) == "rest",
     lambda m, c: c["ai"].hp_frac < 0.40 or (c["ai"].hp_frac < 0.60 and (c["ai"].status or c["slower"]))),
    ("Destiny Bond (Low)", lambda m: _mid(m) == "destinybond",
     lambda m, c: not c["ai"].used_destinybond_last and (c["ai"].hp_frac < 0.20 or (c["ai"].hp_frac < 0.40 and c["slower"]))),
    ("Heal (Low)", lambda m: _mid(m) in HEAL_MOVES or m.get("heal"),
     lambda m, c: c["ai"].hp_frac < 0.33 or (c["ai"].hp_frac < 0.50 and c["slower"])),
    ("Pain Split", lambda m: _mid(m) == "painsplit",
     lambda m, c: (c["ai"].hp_frac < 0.33 and c["opp"].hp_frac > 0.66) or (c["ai"].hp_frac < 0.40 and c["opp"].hp_frac > 0.66 and c["slower"])),
    ("Change Weather (Med)", lambda m: _mid(m) in WEATHER_MOVES,
     lambda m, c: 2 <= c.get("weather_score", 0) <= 3),
    ("Change Terrain", lambda m: _mid(m) in TERRAIN_MOVES, lambda m, c: True),
    ("Apply Sleep", lambda m: _applies(m, "slp") or _mid(m) in SLEEP_MOVES, lambda m, c: True),
    ("Trapping + Status", lambda m: _mid(m) in TRAP_MOVES,
     lambda m, c: (c["opp"].status or "leechseed" in c["opp"].volatiles) and not c["opp"].is_type("Ghost") and not c["opp"].has_ability("Magic Guard")),
    ("Curse (Ghost)", lambda m: _mid(m) == "curse",
     lambda m, c: c["ai"].is_type("Ghost") and c["ai"].hp_frac > 0.75),
    ("Apply Paralyze", lambda m: _applies(m, "par"), lambda m, c: _no_statboost_ability(c["opp"])),
    ("Burn Physical Attacker", lambda m: _applies(m, "brn"),
     lambda m, c: c["opp"].offense_bias() == "phys" and _no_statboost_ability(c["opp"])),
    ("Tailwind", lambda m: _side(m, "tailwind"),
     lambda m, c: not (c["field"] and c["field"].trick_room)),
    ("Reflect/Screen (Optimal)", lambda m: _side(m, "reflect") or _side(m, "lightscreen"),
     lambda m, c: not c["opp"].has_ability("Infiltrator") and _optimal_def(c["opp"], "def" if _side(m, "reflect") else "spd")),
    ("Leech Seed", lambda m: _vol(m, "leechseed"),
     lambda m, c: not c["opp"].has_ability("Magic Guard")),
    ("Protect", lambda m: _mid(m) in PROTECT_MOVES,
     lambda m, c: not c["ai"].used_protect_last),
    ("Magnet Rise", lambda m: _mid(m) == "magnetrise",
     lambda m, c: any(c["ai"].is_type(t) for t in ("Fire", "Electric", "Poison", "Rock", "Steel"))),
    ("Confusion", lambda m: _vol(m, "confusion") or _mid(m) in ("swagger", "flatter"),
     lambda m, c: True),
    ("Stealth Rock", lambda m: _side(m, "stealthrock"), lambda m, c: _no_magicbounce(c["opp"])),
    ("Sticky Web", lambda m: _side(m, "stickyweb"), lambda m, c: _no_magicbounce(c["opp"])),
    ("Spikes/TSpikes (1st)", lambda m: _side(m, "spikes") or _side(m, "toxicspikes"),
     lambda m, c: _no_magicbounce(c["opp"])),
    ("Attract", lambda m: _vol(m, "attract") or _mid(m) == "attract",
     lambda m, c: normalize(c["opp"].item or "") != "mentalherb"),
    ("Change Weather (Low)", lambda m: _mid(m) in WEATHER_MOVES,
     lambda m, c: c.get("weather_score", 0) <= 1),
    ("Belly Drum", lambda m: _mid(m) == "bellydrum",
     lambda m, c: c["ai"].hp_frac > 0.50 and c["ai"].first_turn),
    ("Shell Smash", lambda m: _mid(m) == "shellsmash",
     lambda m, c: c["ai"].boosts.get("atk", 0) < 1 and c["ai"].boosts.get("spa", 0) < 1),
    ("Geomancy", lambda m: _mid(m) == "geomancy",
     lambda m, c: all(c["ai"].boosts.get(s, 0) < 1 for s in ("spa", "spd", "spe"))),
    ("Raise Atk/SpA/Spe >=2", _offensive_setup_ge2, _crit_offensive_cond),
    ("Raise Def/SpD >=2 (Optimal)", lambda m: _self_raise(m, ("def", "spd"), 2),
     lambda m, c: any(c["ai"].boosts.get(s, 0) < 1 and _optimal_def(c["opp"], s)
                      for s in ("def", "spd") if _self_boosts(m).get(s, 0) >= 2)),
    ("Lower Def/SpD >=2", lambda m: _target_lower(m, ("def", "spd"), 2),
     lambda m, c: c["opp"].total_boosts() > -1 and not (normalize(c["opp"].ability or "") in STATDROP_BENEFIT_ABILITIES)),
    ("Baton Pass", lambda m: _mid(m) == "batonpass", lambda m, c: c["ai"].total_boosts() >= 2),
    ("Trapping Move", lambda m: _mid(m) in TRAP_MOVES,
     lambda m, c: not c["opp"].is_type("Ghost") and not c["opp"].has_ability("Magic Guard")),
    ("Rapid Spin (clear)", lambda m: _mid(m) == "rapidspin",
     lambda m, c: bool(c.get("our_hazards"))),
    ("Destiny Bond (High)", lambda m: _mid(m) == "destinybond",
     lambda m, c: not c["ai"].used_destinybond_last and (c["ai"].hp_frac < 0.40 or (c["ai"].hp_frac < 0.70 and c["slower"]))),
    ("Heal (High)", lambda m: _mid(m) in HEAL_MOVES or m.get("heal"),
     lambda m, c: c["ai"].hp_frac < 0.50 or (c["ai"].hp_frac < 0.75 and c["slower"])),
    ("Recycle", lambda m: _mid(m) == "recycle", lambda m, c: True),
]

STANDARD_RULES = [
    ("Metronome", lambda m: _mid(m) == "metronome", lambda m, c: True),
    ("Yawn", lambda m: _mid(m) == "yawn", lambda m, c: True),
    ("Raise Spe by 1", lambda m: _self_raise(m, ("spe",), 1) and not _self_raise(m, ("spe",), 2),
     lambda m, c: c["slower"]),
    ("Lower Def/SpD/Spe by 1", lambda m: _target_lower(m, ("def", "spd", "spe"), 1) and not _target_lower(m, ("def", "spd", "spe"), 2),
     lambda m, c: c["opp"].total_boosts() > -1),
    ("Lower Atk/SpA/Spe by >=2", lambda m: _target_lower(m, ("atk", "spa", "spe"), 2),
     lambda m, c: c["opp"].total_boosts() > -1),
    ("Confusion (Non-Optimal)", lambda m: _mid(m) in ("swagger", "flatter"), lambda m, c: True),
    ("Apply Poison", lambda m: _applies(m, "psn") or _applies(m, "tox"),
     lambda m, c: _no_statboost_ability(c["opp"])),
    ("Spikes/TSpikes (2nd/3rd)", lambda m: _side(m, "spikes") or _side(m, "toxicspikes"),
     lambda m, c: _no_magicbounce(c["opp"])),
    ("Cure Team", lambda m: _mid(m) in ("healbell", "aromatherapy"), lambda m, c: True),
    ("Force Switch + Hazards", lambda m: _mid(m) in PHAZE_MOVES and m.get("forceSwitch"),
     lambda m, c: bool(c.get("their_hazards")) and _no_magicbounce(c["opp"])),
    ("Safeguard", lambda m: _side(m, "safeguard"),
     lambda m, c: not c["opp"].has_ability("Infiltrator")),
    ("Raise Atk/SpA by 1", lambda m: _self_raise(m, ("atk", "spa"), 1) and not _offensive_setup_ge2(m),
     lambda m, c: any(c["ai"].boosts.get(s, 0) < 1 for s in ("atk", "spa") if _self_boosts(m).get(s, 0) >= 1)),
    ("Raise Def/SpD by 1 (Optimal)", lambda m: _self_raise(m, ("def", "spd"), 1) and not _self_raise(m, ("def", "spd"), 2),
     lambda m, c: any(c["ai"].boosts.get(s, 0) < 1 and _optimal_def(c["opp"], s)
                      for s in ("def", "spd") if _self_boosts(m).get(s, 0) >= 1)),
    ("Haze", lambda m: _mid(m) == "haze" or _mid(m) == "clearsmog",
     lambda m, c: c["ai"].total_boosts() <= -2 or c["opp"].total_boosts() >= 2),
    ("Burn Special Attacker", lambda m: _applies(m, "brn"),
     lambda m, c: c["opp"].offense_bias() == "spec" and _no_statboost_ability(c["opp"])),
    ("Reflect/Screen (Non-Optimal)", lambda m: _side(m, "reflect") or _side(m, "lightscreen"),
     lambda m, c: not c["opp"].has_ability("Infiltrator")),
    ("Cure Self", lambda m: _mid(m) in ("refresh",), lambda m, c: bool(c["ai"].status)),
    ("Mist", lambda m: _side(m, "mist"), lambda m, c: not c["opp"].has_ability("Infiltrator")),
    ("Lower Atk/SpA by 1", lambda m: _target_lower(m, ("atk", "spa"), 1) and not _target_lower(m, ("atk", "spa"), 2),
     lambda m, c: c["opp"].total_boosts() > -1),
    ("Aqua Ring/Ingrain", lambda m: _mid(m) in ("aquaring", "ingrain"), lambda m, c: True),
    ("Defog (Positive)", lambda m: _mid(m) == "defog", lambda m, c: bool(c.get("their_hazards") or (c.get("opp_side") and (c["opp_side"].reflect or c["opp_side"].lightscreen)))),
    ("Focus Energy", lambda m: _mid(m) == "focusenergy", lambda m, c: c["faster"]),
    ("Force Switch", lambda m: _mid(m) in PHAZE_MOVES and m.get("forceSwitch"),
     lambda m, c: _no_magicbounce(c["opp"])),
    ("Disable", lambda m: _mid(m) == "disable", lambda m, c: c["faster"]),
    ("Encore", lambda m: _mid(m) == "encore", lambda m, c: c["faster"]),
    ("Taunt", lambda m: _mid(m) == "taunt",
     lambda m, c: normalize(c["opp"].item or "") != "mentalherb"),
    ("Defog (Neutral)", lambda m: _mid(m) == "defog", lambda m, c: True),
]


def _is_stat_change_move(move):
    """A status move whose primary purpose is changing stat stages."""
    if _mid(move) in ("bellydrum", "shellsmash", "geomancy", "acupressure", "haze"):
        return True
    if not (_self_boosts(move) or _target_drops(move)):
        return False
    other = any(move.get(k) for k in ("status", "volatileStatus", "sideCondition",
                "weather", "terrain", "forceSwitch", "selfSwitch", "heal", "drain"))
    return not other


_SETUP_GE2_ORDER = next((i for i, (lbl, _m, _c) in enumerate(CRITICAL_RULES)
                         if lbl == "Raise Atk/SpA/Spe >=2"), 30)


def _contrary_setup(ai, move):
    """Contrary (unactivated) turns a self-lowering damaging move into a setup move,
    routing it into the Critical Status 'Raise Atk/SpA/Spe >=2' tier (Overheat, etc.)."""
    if not ai.has_ability("Contrary") or "contrary_used" in ai.volatiles:
        return False
    sb = (move.get("self") or {}).get("boosts") or {}
    return sum(v for v in sb.values() if v < 0) <= -2


def classify_status_move(move, ai, opp, field, extra):
    """Walk Critical then Standard ordered rules. Return (tier, order, label) or UNUSABLE."""
    # Twilight Terrain prevents stat changes -> pure stat-change moves do nothing
    if field and field.terrain == "twilight" and _is_stat_change_move(move):
        return UNUSABLE, 0, "stat change prevented by Twilight Terrain"
    c = _ctx(ai, opp, field)
    c.update(extra)
    for idx, (label, match, cond) in enumerate(CRITICAL_RULES):
        if match(move):
            if cond(move, c):
                return CRITICAL_STATUS, idx, label
            # matched but conditions failed: keep scanning standard for a weaker slot
            break
    for idx, (label, match, cond) in enumerate(STANDARD_RULES):
        if match(move):
            if cond(move, c):
                return STANDARD_STATUS, idx, label
            return UNUSABLE, idx, label + " (conditions unmet)"
    return UNUSABLE, 0, "unclassified status move"


# ---------- top-level ----------
def _restricted_moves(ai, opp, field):
    """Only Choice tier: returns set of move-ids the AI is forced to consider, or None."""
    if ai.status == "slp":
        return {"snore", "sleeptalk"}
    if opp.charging and is_faster(ai, opp, field):
        air = {"gust", "hurricane", "skyuppercut", "smackdown", "thousandarrows", "thunder", "twister"}
        dig = {"earthquake", "fissure", "magnitude"}
        dive = {"surf", "whirlpool"}
        return {"air": air, "sky": air, "dig": dig, "dive": dive}.get(ai_charge_kind(opp.charging))
    return None


def ai_charge_kind(charging):
    c = (charging or "").lower()
    if c in ("fly", "bounce", "sky", "skydrop"):
        return "air"
    if c in ("dig",):
        return "dig"
    if c in ("dive",):
        return "dive"
    return None


def classify_moves(ai, opp, field=None, ai_side=None, opp_side=None, doubles=False, extra=None):
    """Return list of Candidate for each of the AI's moves, sorted best-first."""
    from .state import Field
    field = field or Field(doubles=doubles)
    extra = extra or {}
    extra.setdefault("their_hazards", bool(opp_side and opp_side.hazards))
    extra.setdefault("our_hazards", bool(ai_side and ai_side.hazards))
    extra.setdefault("opp_side", opp_side)

    restricted = _restricted_moves(ai, opp, field)
    cands = []
    for move in ai.move_objs():
        if not move:
            continue
        mid = _mid(move)
        if restricted is not None:
            if mid in restricted:
                cands.append(Candidate(move.get("name"), ONLY_CHOICE, 0, 0, move=move))
            continue

        cat = move.get("category")
        # Special Case tier
        if mid == "fakeout" and ai.first_turn and not (opp.has_ability("Fur Coat") or opp.has_ability("Inner Focus") or opp.has_ability("Shield Dust")):
            cands.append(Candidate("Fake Out", SPECIAL_CASE, 0, 0, move=move)); continue
        if mid == "perishsong" and "perishsong" not in ai.volatiles:
            cands.append(Candidate("Perish Song", SPECIAL_CASE, 1, 0, move=move)); continue

        if cat == "Status":
            tier, order, label = classify_status_move(move, ai, opp, field, extra)
            cands.append(Candidate(f"{move.get('name')} [{label}]", tier, order, 0, move=move))
            continue

        # damaging move
        r = _best_rolls(ai, opp, move, field, opp_side, doubles, ai_side)
        if r["max"] <= 0:
            cands.append(Candidate(f"{move.get('name')} (no effect)", UNUSABLE, 0, 0, move=move))
            continue
        rem = max(1, opp.cur_hp)
        pct_rem = 100.0 * r["max"] / rem
        pct_max = 100.0 * r["max"] / opp.max_hp
        delta, override = offensive_delta(ai, opp, move, field, _provisional_tier(r, rem), opp_side)
        notes = []
        if override and override[0] == "note":
            notes = override[1]; override = None
        if override and override[0] == "nouse":
            cands.append(Candidate(f"{move.get('name')} (won't use)", UNUSABLE, 0, 0, move=move)); continue

        score = pct_rem + delta
        # tier by raw rolls
        if r["max"] >= rem:
            tier = LETHAL
            order = _lethal_order(ai, move, r, rem)
        elif r["max"] >= 0.5 * rem:
            tier = SEMI_LETHAL
            order = -score
        else:
            tier = CHIP
            order = -score
        # Contrary: self-lowering moves act as setup -> Critical Status (unless a KO is available)
        if _contrary_setup(ai, move) and tier > CRITICAL_STATUS:
            tier = CRITICAL_STATUS
            order = _SETUP_GE2_ORDER
            notes = notes + ["Contrary setup"]
        # switch-out move fixed placement handled in resolver
        cands.append(Candidate(f"{move.get('name')} ({pct_rem:.0f}% rem)", tier, order, score,
                               move=move, notes=notes))

    cands.sort(key=lambda c: c.sortkey())
    return cands


def _provisional_tier(r, rem):
    if r["max"] >= rem:
        return LETHAL
    if r["max"] >= 0.5 * rem:
        return SEMI_LETHAL
    return CHIP


def _lethal_order(attacker, move, r, rem):
    """Lethal intra-tier: priority < Fell Stinger < Pursuit < damage-sorted."""
    mid = _mid(move)
    if _ab.effective_priority(attacker, move) > 0:
        group = 0
    elif mid == "fellstinger":
        group = 1
    elif mid == "pursuit":
        group = 2
    else:
        group = 3
    # within damage-sorted, prefer most damage to remaining HP; past 200% use max-HP damage
    dmg_rem = r["max"]
    if 100.0 * r["max"] / rem >= 200:
        return (group, -r["max"])  # compare by raw damage (≈ damage to max HP)
    return (group, -dmg_rem)

