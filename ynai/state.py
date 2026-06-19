"""Battle-state model: Battler, Side, Field, plus a builder from trainer-sheet mons."""
from dataclasses import dataclass, field
from typing import Optional

from .data import dex
from .gamedata import STAT_KEYS, parse_nature_effect, normalize
from .stats import compute_stats


@dataclass
class Battler:
    species: str
    level: int = 50
    types: list = field(default_factory=list)
    base_stats: dict = field(default_factory=dict)
    ivs: object = 31
    evs: dict = field(default_factory=dict)
    nature_plus: Optional[str] = None
    nature_minus: Optional[str] = None
    ability: Optional[str] = None
    item: Optional[str] = None
    status: Optional[str] = None          # 'brn','par','psn','tox','slp','frz'
    moves: list = field(default_factory=list)
    # live battle state
    cur_hp: Optional[int] = None          # absolute; defaults to max
    boosts: dict = field(default_factory=lambda: {k: 0 for k in
                         ("atk", "def", "spa", "spd", "spe", "acc", "eva")})
    volatiles: set = field(default_factory=set)   # 'substitute','leechseed','confusion','magnetrise',...
    perish_count: Optional[int] = None
    first_turn: bool = True
    last_move: Optional[str] = None
    used_protect_last: bool = False
    used_destinybond_last: bool = False
    used_suckerpunch_last: bool = False
    charging: Optional[str] = None        # 'fly','dig','dive','sky' etc. (semi-invulnerable)
    choice_locked: Optional[str] = None
    trapped: bool = False
    stats: dict = field(default_factory=dict)

    def __post_init__(self):
        d = dex()
        sp = d.get_species(self.species)
        if not sp and not self.base_stats:
            raise ValueError(
                f"Unknown species '{self.species}' — not in Y Nouveau data "
                f"(is it a post-Gen-6 Pokémon, or misspelled?).")
        if sp:
            if not self.types:
                self.types = list(sp["types"])
            if not self.base_stats:
                self.base_stats = dict(sp["baseStats"])
            if self.ability is None and sp.get("abilities"):
                self.ability = sp["abilities"][0]
        if not self.stats and self.base_stats:
            self.stats = compute_stats(self.base_stats, self.ivs, self.level,
                                       self.nature_plus, self.nature_minus, self.evs)
        if self.cur_hp is None:
            self.cur_hp = self.stats.get("hp")

    # ---- convenience ----
    @property
    def max_hp(self):
        return self.stats["hp"]

    @property
    def hp_frac(self):
        return self.cur_hp / self.max_hp if self.max_hp else 0.0

    def has_ability(self, name):
        return self.ability and normalize(self.ability) == normalize(name)

    def is_type(self, t):
        return t in self.types

    def offense_bias(self):
        """'phys' if Atk > SpA else 'spec' (uses computed stats)."""
        return "phys" if self.stats.get("atk", 0) > self.stats.get("spa", 0) else "spec"

    def total_boosts(self):
        return sum(self.boosts.get(k, 0) for k in ("atk", "def", "spa", "spd", "spe"))

    def move_objs(self):
        d = dex()
        return [d.get_move(m) for m in self.moves]


@dataclass
class Side:
    hazards: dict = field(default_factory=dict)   # 'stealthrock':1,'spikes':n,'toxicspikes':n,'stickyweb':1
    reflect: int = 0
    lightscreen: int = 0
    tailwind: int = 0
    safeguard: int = 0
    mist: int = 0
    switching_out: bool = False
    cheerleader: bool = False
    flower_gift: bool = False
    helping_hand: bool = False
    foresight: bool = False
    charge: bool = False


@dataclass
class Field:
    weather: Optional[str] = None          # 'sun','rain','hail','sand'
    weather_turns: int = 0
    terrain: Optional[str] = None          # 'electric','grassy','misty','psychic','twilight'
    terrain_turns: int = 0
    trick_room: bool = False
    magic_room: bool = False
    wonder_room: bool = False
    gravity: bool = False
    doubles: bool = False


def battler_from_sheet(mon: dict, level: Optional[int] = None) -> Battler:
    """Build a Battler from a parsed trainer-sheet pokemon dict."""
    plus, minus = parse_nature_effect(mon.get("natureEffect") or "")
    lvl = level or (int(mon["level"]) if mon.get("level") else 50)
    ivs = int(mon["ivs"]) if mon.get("ivs") else 31
    return Battler(
        species=mon["species"], level=lvl, ivs=ivs,
        nature_plus=plus, nature_minus=minus,
        ability=mon.get("ability"), item=mon.get("item"),
        moves=list(mon.get("moves", [])),
    )
