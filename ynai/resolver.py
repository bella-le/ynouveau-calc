"""Turn resolver: merges Battle-AI move candidates with the Switch-AI decision and
applies tier ordering to predict the AI's action for the turn.

mode='mts' (mid-turn, choosing an action) or 'fs' (force switch after a faint)."""
from .state import Field
from .battle_ai import (classify_moves, Candidate, TIER_NAMES, UNUSABLE,
                        CHIP, SEMI_LETHAL, STANDARD_STATUS, INCENTIVIZED_SWITCH,
                        STANDARD_SWITCH)
from .switch_ai import (best_switch_target, has_incentivized_ability,
                        gets_killed_by_opp, has_saving_priority)
from .gamedata import normalize

BOTTOM = 1e6  # "bottom of tier" order for bumped self-switch moves


def _can_switch(ai, bench):
    if ai.trapped:
        return False
    return any(b and b.cur_hp and b.cur_hp > 0 for b in (bench or []))


def predict_turn(ai, opp, bench=None, field=None, ai_side=None, opp_side=None,
                 doubles=False, mode="mts", verbose=True):
    field = field or Field(doubles=doubles)
    bench = bench or []

    if mode == "fs":
        tgt = best_switch_target(ai, bench, opp, field, opp_side, ai_side,
                                 mts=False, doubles=doubles)
        if tgt:
            t, s, notes = tgt
            return _result([Candidate(f"Switch -> {t.species}", INCENTIVIZED_SWITCH, 0, s,
                                      kind="switch", target=t, notes=notes)], field, verbose)
        return _result([Candidate("No legal switch", UNUSABLE, 0, 0)], field, verbose)

    cands = classify_moves(ai, opp, field, ai_side, opp_side, doubles)

    # self-switch move bumps (U-turn etc.)
    from .speed import is_faster
    if _can_switch(ai, bench):
        inc = has_incentivized_ability(ai, field)
        for c in cands:
            mv = c.move
            if not mv:
                continue
            is_self = mv.get("selfSwitch") or normalize(mv.get("name") or "") == "partingshot"
            if is_self and c.tier == CHIP and is_faster(ai, opp, field):
                c.tier = SEMI_LETHAL if inc else STANDARD_STATUS
                c.order = BOTTOM
                c.notes = (c.notes or []) + ["self-switch bump"]

    # best non-switch action
    usable = [c for c in cands if c.tier < UNUSABLE]
    best = min(usable, key=lambda c: c.sortkey()) if usable else None

    # ---- switch decision (MTS) ----
    switch_cand = None
    if _can_switch(ai, bench):
        reason = None
        tier = None
        if best is not None and best.tier == STANDARD_STATUS and has_incentivized_ability(ai, field):
            reason, tier = "options limited to Standard Status", INCENTIVIZED_SWITCH
        elif best is not None and best.tier == CHIP:
            reason, tier = "options limited to Chip Damage", STANDARD_SWITCH
        elif ai.perish_count == 1:
            reason, tier = "perish count at 1", INCENTIVIZED_SWITCH
        elif (ai.hp_frac > 0.33 and gets_killed_by_opp(ai, opp, field, ai_side, doubles, opp_side)
              and _is_slower(ai, opp, field)
              and not has_saving_priority(ai, opp, field, opp_side, doubles, ai_side)):
            reason, tier = "gets killed, slower, no saving priority", INCENTIVIZED_SWITCH

        if reason:
            tgt = best_switch_target(ai, bench, opp, field, opp_side, ai_side,
                                     mts=True, doubles=doubles)
            if tgt:
                t, s, notes = tgt
                switch_cand = Candidate(f"Switch -> {t.species}", tier, 0, s,
                                        kind="switch", target=t,
                                        notes=[reason] + notes)

    all_cands = list(cands)
    if switch_cand:
        all_cands.append(switch_cand)
    all_cands.sort(key=lambda c: c.sortkey())
    return _result(all_cands, field, verbose)


def _is_slower(ai, opp, field):
    from .speed import is_slower
    return is_slower(ai, opp, field)


class TurnResult:
    def __init__(self, ranked):
        self.ranked = ranked
        self.action = next((c for c in ranked if c.tier < UNUSABLE), ranked[0] if ranked else None)

    def __repr__(self):
        return f"<predicted: {self.action.label if self.action else 'none'}>"

    def to_dict(self):
        def cand(c):
            return {
                "label": c.label,
                "tier": c.tier,
                "tier_name": TIER_NAMES[c.tier],
                "kind": c.kind,
                "score": round(c.score, 1),
                "notes": c.notes or [],
                "target": c.target.species if c.target else None,
                "is_action": c is self.action,
            }
        return {
            "action": cand(self.action) if self.action else None,
            "ranked": [cand(c) for c in self.ranked],
        }


def _result(ranked, field, verbose):
    res = TurnResult(ranked)
    if verbose:
        print(f"Predicted action: {res.action.label if res.action else 'none'}")
        print("Ranked options:")
        for c in ranked:
            note = f"  ({'; '.join(c.notes)})" if c.notes else ""
            print(f"  [{TIER_NAMES[c.tier]:18}] {c.label}{note}")
    return res
