"""Effective speed and turn-order comparison (stages, paralysis, items, Tailwind, Trick Room)."""
from .damage import boost_mult
from .gamedata import ITEMS, normalize


def effective_speed(b, fieldobj=None, side=None):
    spe = b.stats["spe"] * boost_mult(b.boosts.get("spe", 0))
    item = ITEMS.get(b.item or "", {})
    spe *= item.get("spe_mod", 1.0)
    # paralysis halves speed (Gen 6), unless Quick Feet
    if b.status == "par" and not b.has_ability("Quick Feet"):
        spe *= 0.5
    # status speed abilities
    if b.status and b.has_ability("Quick Feet"):
        spe *= 1.5
    # weather speed abilities
    if fieldobj:
        if fieldobj.weather == "rain" and b.has_ability("Swift Swim"):
            spe *= 2
        elif fieldobj.weather == "sun" and b.has_ability("Chlorophyll"):
            spe *= 2
        elif fieldobj.weather == "sand" and b.has_ability("Sand Rush"):
            spe *= 2
        elif fieldobj.weather == "hail" and b.has_ability("Slush Rush"):
            spe *= 2
        # Surge Surfer: any terrain present (Y Nouveau)
        if fieldobj.terrain and b.has_ability("Surge Surfer"):
            spe *= 2
    if side and side.tailwind:
        spe *= 2
    return int(spe)


def order_compare(a, b, fieldobj=None, a_side=None, b_side=None):
    """Return 1 if a acts before b, -1 if after, 0 if speed tie (priority ignored)."""
    sa = effective_speed(a, fieldobj, a_side)
    sb = effective_speed(b, fieldobj, b_side)
    if sa == sb:
        return 0
    faster = sa > sb
    if fieldobj and fieldobj.trick_room:
        faster = not faster
    return 1 if faster else -1


def is_faster(a, b, fieldobj=None, a_side=None, b_side=None):
    return order_compare(a, b, fieldobj, a_side, b_side) == 1


def is_slower(a, b, fieldobj=None, a_side=None, b_side=None):
    return order_compare(a, b, fieldobj, a_side, b_side) == -1
