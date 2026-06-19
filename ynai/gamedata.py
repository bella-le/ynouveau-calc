"""Static game data: Gen 6 type chart, natures, and AI-relevant item effects.

Type chart and item effects are hardcoded (Showdown's separate JSONs 404 on the
play server). The type chart is the stable Gen 6 chart (Fairy added; Steel no longer
resists Ghost/Dark).
"""
import re

TYPES = ["Normal", "Fire", "Water", "Electric", "Grass", "Ice", "Fighting", "Poison",
         "Ground", "Flying", "Psychic", "Bug", "Rock", "Ghost", "Dragon", "Dark",
         "Steel", "Fairy"]

# attacker -> {defender: multiplier} (only non-1.0 entries)
TYPE_CHART = {
    "Normal":   {"Rock": .5, "Ghost": 0, "Steel": .5},
    "Fire":     {"Fire": .5, "Water": .5, "Grass": 2, "Ice": 2, "Bug": 2, "Rock": .5, "Dragon": .5, "Steel": 2},
    "Water":    {"Fire": 2, "Water": .5, "Grass": .5, "Ground": 2, "Rock": 2, "Dragon": .5},
    "Electric": {"Water": 2, "Electric": .5, "Grass": .5, "Ground": 0, "Flying": 2, "Dragon": .5},
    "Grass":    {"Fire": .5, "Water": 2, "Grass": .5, "Poison": .5, "Ground": 2, "Flying": .5, "Bug": .5, "Rock": 2, "Dragon": .5, "Steel": .5},
    "Ice":      {"Fire": .5, "Water": .5, "Grass": 2, "Ice": .5, "Ground": 2, "Flying": 2, "Dragon": 2, "Steel": .5},
    "Fighting": {"Normal": 2, "Ice": 2, "Poison": .5, "Flying": .5, "Psychic": .5, "Bug": .5, "Rock": 2, "Ghost": 0, "Dark": 2, "Steel": 2, "Fairy": .5},
    "Poison":   {"Grass": 2, "Poison": .5, "Ground": .5, "Rock": .5, "Ghost": .5, "Steel": 0, "Fairy": 2},
    "Ground":   {"Fire": 2, "Electric": 2, "Grass": .5, "Poison": 2, "Flying": 0, "Bug": .5, "Rock": 2, "Steel": 2},
    "Flying":   {"Electric": .5, "Grass": 2, "Fighting": 2, "Bug": 2, "Rock": .5, "Steel": .5},
    "Psychic":  {"Fighting": 2, "Poison": 2, "Psychic": .5, "Dark": 0, "Steel": .5},
    "Bug":      {"Fire": .5, "Grass": 2, "Fighting": .5, "Poison": .5, "Flying": .5, "Psychic": 2, "Ghost": .5, "Dark": 2, "Steel": .5, "Fairy": .5},
    "Rock":     {"Fire": 2, "Ice": 2, "Fighting": .5, "Ground": .5, "Flying": 2, "Bug": 2, "Steel": .5},
    "Ghost":    {"Normal": 0, "Psychic": 2, "Ghost": 2, "Dark": .5},
    "Dragon":   {"Dragon": 2, "Steel": .5, "Fairy": 0},
    "Dark":     {"Fighting": .5, "Psychic": 2, "Ghost": 2, "Dark": .5, "Fairy": .5},
    "Steel":    {"Fire": .5, "Water": .5, "Electric": .5, "Ice": 2, "Rock": 2, "Steel": .5, "Fairy": 2},
    "Fairy":    {"Fire": .5, "Fighting": 2, "Poison": .5, "Dragon": 2, "Dark": 2, "Steel": .5},
}

# nature -> (boosted_stat, lowered_stat); neutral natures map to (None, None)
NATURES = {
    "Hardy": (None, None), "Docile": (None, None), "Serious": (None, None),
    "Bashful": (None, None), "Quirky": (None, None),
    "Lonely": ("atk", "def"), "Brave": ("atk", "spe"), "Adamant": ("atk", "spa"),
    "Naughty": ("atk", "spd"), "Bold": ("def", "atk"), "Relaxed": ("def", "spe"),
    "Impish": ("def", "spa"), "Lax": ("def", "spd"), "Timid": ("spe", "atk"),
    "Hasty": ("spe", "def"), "Jolly": ("spe", "spa"), "Naive": ("spe", "spd"),
    "Modest": ("spa", "atk"), "Mild": ("spa", "def"), "Quiet": ("spa", "spe"),
    "Rash": ("spa", "spd"), "Calm": ("spd", "atk"), "Gentle": ("spd", "def"),
    "Sassy": ("spd", "spe"), "Careful": ("spd", "spa"),
}

STAT_KEYS = ["hp", "atk", "def", "spa", "spd", "spe"]
# parse "+Spe / -Def" style effect strings from the trainer sheet
_EFFECT_MAP = {"atk": "atk", "def": "def", "spa": "spa", "spatk": "spa", "spA": "spa",
               "spd": "spd", "spdef": "spd", "spD": "spd", "spe": "spe", "speed": "spe"}


def parse_nature_effect(effect: str):
    """'+Spe / -Def' -> ('spe','def'); 'Neutral' -> (None, None)."""
    if not effect or "neutral" in effect.lower():
        return (None, None)
    plus = minus = None
    for sign, stat in re.findall(r"([+-])\s*([A-Za-z]+)", effect):
        key = _EFFECT_MAP.get(stat.lower())
        if not key:
            continue
        if sign == "+":
            plus = key
        else:
            minus = key
    return (plus, minus)


# AI-relevant item effects. mods apply multiplicatively in the damage/speed calc.
ITEMS = {
    "Choice Band":   {"atk_mod": 1.5, "choice": True},
    "Choice Specs":  {"spa_mod": 1.5, "choice": True},
    "Choice Scarf":  {"spe_mod": 1.5, "choice": True},
    "Life Orb":      {"dmg_mod": 1.3, "recoil_frac": 0.1},
    "Expert Belt":   {"se_mod": 1.2},
    "Muscle Band":   {"phys_mod": 1.1},
    "Wise Glasses":  {"spec_mod": 1.1},
    "Assault Vest":  {"spd_mod": 1.5, "no_status": True},
    "Eviolite":      {"def_mod": 1.5, "spd_mod": 1.5, "nfe_only": True},
    "Focus Sash":    {"survive_full_hp": True, "consumed": True},
    "Focus Band":    {"survive_chance": True},
    "Air Balloon":   {"ground_immune": True},
    "Rocky Helmet":  {"contact_punish": True},
    "Big Root":      {"drain_boost": True},
    "Mental Herb":   {"mental_herb": True},
    "Power Herb":    {"power_herb": True},
    "Safety Goggles": {"weather_immune": True, "powder_immune": True},
    "Bright Powder": {"evasion": True},
    "Heat Rock":   {"weather_rock": "sun"},
    "Damp Rock":   {"weather_rock": "rain"},
    "Icy Rock":    {"weather_rock": "hail"},
    "Smooth Rock": {"weather_rock": "sand"},
    "Toxic Orb":   {"detrimental_item": True, "status": "tox"},
    "Flame Orb":   {"detrimental_item": True, "status": "brn"},
    "Ring Target": {"detrimental_item": True},
    "Shed Shell":  {"shed_shell": True},
}


# type-boosting held items (+20% to matching-type moves), keyed by normalized id
TYPE_ITEMS = {
    "silkscarf": "Normal", "charcoal": "Fire", "mysticwater": "Water", "magnet": "Electric",
    "miracleseed": "Grass", "nevermeltice": "Ice", "blackbelt": "Fighting", "poisonbarb": "Poison",
    "softsand": "Ground", "sharpbeak": "Flying", "twistedspoon": "Psychic", "silverpowder": "Bug",
    "hardstone": "Rock", "spelltag": "Ghost", "dragonfang": "Dragon", "blackglasses": "Dark",
    "metalcoat": "Steel", "pixieplate": "Fairy", "seaincense": "Water", "waveincense": "Water",
    "roseincense": "Grass", "oddincense": "Psychic", "rockincense": "Rock",
}
# resist berries: halve a super-effective hit of the given type (Chilan halves Normal always)
RESIST_BERRIES = {
    "occaberry": "Fire", "passhoberry": "Water", "wacanberry": "Electric", "rindoberry": "Grass",
    "yacheberry": "Ice", "chopleberry": "Fighting", "kebiaberry": "Poison", "shucaberry": "Ground",
    "cobaberry": "Flying", "payapaberry": "Psychic", "tangaberry": "Bug", "chartiberry": "Rock",
    "kasibberry": "Ghost", "habanberry": "Dragon", "colburberry": "Dark", "babiriberry": "Steel",
    "roseliberry": "Fairy", "chilanberry": "Normal",
}


def normalize(name: str) -> str:
    """Showdown-style id: lowercase alphanumerics only."""
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def type_multiplier(atk_type: str, def_types) -> float:
    mult = 1.0
    row = TYPE_CHART.get(atk_type, {})
    for dt in def_types:
        mult *= row.get(dt, 1.0)
    return mult
