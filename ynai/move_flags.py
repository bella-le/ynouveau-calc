"""Authoritative Y Nouveau move-flag sets (from the official move list).

These drive the flag-based ability boosts. Keys are normalized move ids
(lowercase alphanumerics). They intentionally override Showdown's flags, since
the hack uses custom flag sets (e.g. its own Illuminate flag, an expanded
Mega Launcher list that includes Hydro Pump, etc.).
"""
from .gamedata import normalize


def _s(*names):
    return {normalize(n) for n in names}


ILLUMINATE = _s(
    "Aurora Beam", "Bolt Kick", "Bolt Strike", "Charge Beam", "Dazzling Gleam",
    "Flash Cannon", "Fusion Bolt", "Light of Ruin", "Mirror Shot", "Moonblast",
    "Signal Beam", "Solar Beam", "Solar Blade", "Thunder", "Thunder Fang",
    "Thunder Punch", "Thunderbolt",
)

STRONG_JAW = _s(
    "Bite", "Crunch", "Fire Fang", "Hyper Fang", "Ice Fang", "Poison Fang",
    "Psychic Fangs", "Thunder Fang",
)

MEGA_LAUNCHER = _s(
    "Aura Sphere", "Barrage", "Bullet Seed", "Egg Bomb", "Electro Ball", "Energy Ball",
    "Flash Cannon", "Focus Blast", "Hydro Pump", "Magnet Bomb", "Mist Ball", "Mud Bomb",
    "Octazooka", "Seed Bomb", "Shadow Ball", "Sludge Bomb", "Water Pulse", "Weather Ball",
    "Zap Cannon",
)

SHARPNESS = _s(
    "Aerial Ace", "Air Cutter", "Air Slash", "Aqua Cutter", "Bitter Blade", "Cross Poison",
    "Cut", "Drill Peck", "Drill Run", "Fate's Flourish", "Fell Stinger", "Horn Drill",
    "Horn Leech", "Icicle Spear", "Leaf Blade", "Megahorn", "Needle Arm", "Night Slash",
    "Pin Missile", "Poison Jab", "Psycho Cut", "Razor Leaf", "Razor Shell", "Sacred Sword",
    "Secret Sword", "Slash", "Solar Blade", "Spike Cannon", "Twineedle", "X-Scissor",
)

KICK = _s(
    "Aqua Step", "Blaze Kick", "Bolt Kick", "Double Kick", "Flame Wheel", "High Jump Kick",
    "Jump Kick", "Low Kick", "Low Sweep", "Mega Kick", "Rapid Spin", "Trailblaze",
    "Triple Kick", "Trop Kick",
)

PUNCH = _s(
    "Bullet Punch", "Comet Punch", "Dizzy Punch", "Drain Punch", "Dynamic Punch",
    "Fire Punch", "Focus Punch", "Hammer Arm", "Headlong Rush", "Ice Hammer", "Ice Punch",
    "Mach Punch", "Mega Punch", "Meteor Mash", "Power-Up Punch", "Shadow Punch",
    "Sky Uppercut", "Thunder Punch",
)

SOUND = _s(
    "Boomburst", "Bug Buzz", "Chatter", "Confide", "Disarming Voice", "Echoed Voice",
    "Grass Whistle", "Growl", "Heal Bell", "Hyper Voice", "Metal Sound", "Noble Roar",
    "Parting Shot", "Perish Song", "Relic Song", "Roar", "Round", "Screech", "Sing",
    "Snarl", "Snore", "Supersonic", "Synchronoise", "Uproar",
)

RECKLESS = _s(
    "Brave Bird", "Double-Edge", "Flare Blitz", "Head Charge", "Head Smash",
    "High Jump Kick", "Jump Kick", "Submission", "Take Down", "Volt Tackle",
    "Wave Crash", "Wild Charge", "Wood Hammer",
)
