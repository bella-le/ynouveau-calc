# Y Nouveau — Extended Ruleset

Not fully comprehensive — "common sense" rules are omitted (e.g. Will-O-Wisp into a
Substitute is ineffective and won't be used).

## Weather Factors

Factors raise/lower the internal score of a weather move. Needs a **positive aggregate**
to be used. In Doubles, all 4 Pokémon's abilities and items factor in.

**+2 / -2 — Highly Beneficial/Detrimental Ability** (User or Target has it):
- Sun: Chlorophyll, Flower Gift, Solar Power
- Rain: Swift Swim
- Hail: Slush Rush
- Sandstorm: Sand Force, Sand Rush

**+2 / -2 — Highly Beneficial/Detrimental Typings** (User or Target):
- Hail: Ice-type — Condition: opposing Pokémon is a Physical Attacker.
- Sandstorm: Rock-type — Condition: opposing Pokémon is a Special Attacker.

**+1 / -1 — Beneficial/Detrimental Abilities** (User or Target):
- Sun: Dry Skin, Harvest, Leaf Guard
- Rain: Dry Skin, Hydration, Rain Dish
- Hail: Ice Body, Magic Guard, Snow Cloak
- Sandstorm: Magic Guard, Sand Veil

**+1 / -1 — Beneficial/Detrimental Typings** (User or Target):
- Sun: Fire (+) / Water (-)
- Rain: Water (+) / Fire (-)
- Hail: Ice (+) / not Ice-type (-)
- Sandstorm: Ground/Rock/Steel (+) / not one of those (-)

**+1 / -1 — Safety Goggles:** User or Target holds Safety Goggles in Hail or Sandstorm.

**+1 — Weather Rock:** User holds the matching rock — Sun: Heat Rock, Rain: Damp Rock,
Hail: Icy Rock, Sandstorm: Smooth Rock.

## Critical Status (intra-tier order + conditions)

- **Change Weather - High Value** — Weather Score >= 4.
- **Trick** — Target lacks a limiting/detrimental item (Choice, Ring Target, Toxic Orb);
  User HAS a limiting/detrimental item AND Target lacks an ability that benefits from it
  (Toxic Orb + Poison Heal).
- **Trick Room** — User is slower.
- **Substitute** — User HP >90%; Target has no multi-hit move.
- **Rest** — User HP <40%; OR User HP <60% AND (beneficial ability/item/move like Early
  Bird/Lum/Snore, OR has a non-volatile status, OR is slower).
- **Destiny Bond - Low HP** — didn't use Destiny Bond last turn; AND (HP <20%, OR HP <40%
  and slower).
- **Heal - Low HP** — HP <33%; OR HP <50% and slower.
  - **Life Dew** — HP <33%; OR (Dbl) Ally <33%; OR (Dbl) both <50%; OR HP <50% and slower;
    OR (Dbl) Ally <50% and slower; OR (Dbl) both <75% and slower.
- **Pain Split** — (HP <33% and Target >66%); OR (HP <40% and Target >66% and slower).
- **Change Weather - Medium Value** — Weather Score 2 or 3.
- **Change Terrain**
- **Apply Sleep**
- **Trapping Move while Target has Non-Volatile Status or Leech Seed** — Target not Ghost;
  no Magic Guard; no Shed Shell.
- **Curse as Ghost** — User HP >75%.
- **Apply Paralyze** — Target lacks a status-boosting ability (Guts, Quick Feet).
- **Apply Burn to Physical Attacker** — Target lacks status-boosting ability.
- **Apply Fatigue to Special Attacker** — Target lacks status-boosting ability.
- **Tailwind** — Trick Room not in effect.
- **Reflect or Light Screen against Optimal Target** — Target lacks Infiltrator;
  (Reflect) Target Atk > SpA; (Light Screen) Target SpA > Atk.
- **Leech Seed** — Target lacks Magic Guard.
- **Protect** — didn't use a Protect-move last turn; Target not sleeping; AND one of:
  User has Adaptability; Speed Boost and slower; first turn + Flame/Toxic Orb + Channel/
  Guts/Quick Feet/Poison Heal; (King's Shield) not first turn; (Dbl) Ally alive; Target
  afflicted by Burn/Poison/Bind/Curse/Leech Seed/Perish Song; Target used Wish last turn;
  (Obstruct/Spiky Shield) Target used a Contact move last turn.
- **Magnet Rise** — User is Fire/Electric/Poison/Rock/Steel.
- **Apply Confusion** — (Swagger) Target SpA > Atk; (Flatter) Target Atk > SpA.
- **Stealth Rock** — Target lacks Magic Bounce.
- **Sticky Web** — Target lacks Magic Bounce.
- **1st Use of Spikes or Toxic Spikes** — Target lacks Magic Bounce.
- **Attract** — Target lacks a Mental Herb.
- **Change Weather - Low Value** — Weather Score 0 or 1.
- **Geomancy** — User's SpA, SpD, Spe all < +1.
- **Shell Smash** — User's Atk and SpA < +1.
- **Belly Drum** — User HP >50%; first turn on field.
- **Raise Atk/SpA/Spe by >= 2** (Swords Dance, DD, Quiver Dance):
  - Single stat: (Non-Spe) stat < +1; (Spe) User slower.
  - Multiple stats: (Non-Spe) stat < +1; (Spe) slower; (Def) Target Atk > SpA; (SpD)
    Target SpA > Atk.
- **Raise Def/SpD by >= 2 against Optimal Target** — stat < +1; (Def) Target Atk > SpA;
  (SpD) Target SpA > Atk.
- **Lower Def/SpD by >= 2** — Target lacks a stat-drop-benefitting ability (Defiant,
  Competitive); Target's stat > -1.
- **Baton Pass** — User's total stat stages >= +2.
- **Trapping Move** (Fire Spin) — Target not Ghost; no Magic Guard; no Shed Shell.
- **Rapid Spin with Hazard Clearing**
- **Destiny Bond - High HP** — didn't use last turn; (HP <40%, OR HP <70% and slower).
- **Heal - High HP** — HP <50%; OR HP <75% and slower.
  - **Life Dew** — HP <50%; OR (Dbl) Ally <50%; OR HP <75% and slower; OR (Dbl) Ally
    <75% and slower.
- **Recycle**

## Standard Status (intra-tier order + conditions)

- **Metronome**
- **Yawn**
- **Raise Spe by 1** (Flame Charge) — User is slower.
- **Lower Def/SpD/Spe by 1** (Tail Whip, Leer) — Target lacks stat-drop ability; stat > -1.
- **Lower Atk/SpA/Spe by >= 2** (Charm, String Shot) — Target lacks stat-drop ability;
  stat > -1; (Atk) Target Atk > SpA; (SpA) Target SpA > Atk; (Spe) User slower.
- **Apply Confusion w/ Swagger or Flatter on Non-Optimal Target**
- **Apply Poison** — Target lacks status-boosting ability.
- **2nd or 3rd Use of Spikes or Toxic Spikes** — Target lacks Magic Bounce.
- **Cure Self & Team of Condition** (Heal Bell, Aromatherapy)
- **Force Switch with Hazards Active** (Whirlwind, Roar) — Target lacks Magic Bounce.
- **Safeguard** — Target lacks Infiltrator.
- **Raise Atk/SpA by 1** (Howl, Growth) — stat < +1.
- **Raise Def/SpD by 1 against Optimal Target** — stat < +1; (Def) Target Atk > SpA;
  (SpD) Target SpA > Atk.
- **Haze** — User's total stat stages <= -2; OR Target's >= +2.
- **Apply Burn to Special Attacker** — Target lacks status-boosting ability.
- **Reflect or Light Screen against Non-Optimal Target** — Target lacks Infiltrator.
- **Cure Self of Condition** (Refresh)
- **Mist** — Target lacks Infiltrator.
- **Lower Atk/SpA by 1** (Growl, Confide) — Target lacks stat-drop ability; stat > -1;
  (Atk) Target Atk > SpA; (SpA) Target SpA > Atk.
- **Aqua Ring or Ingrain**
- **Defog with Positive Outcome** (enemy beneficial effects removed)
- **Focus Energy** — User is faster.
- **Force Switch** (Whirlwind, Roar) — Target lacks Magic Bounce.
- **Apply Fatigue to Physical Attacker** — Target lacks status-boosting ability.
- **Disable** — User faster; Target used a Physical/Special move last turn; Target lacks
  Mental Herb.
- **Encore** — User faster; Target used a Status move last turn; Target's previous move
  was not a sleeping move/Substitute/Encore; Target lacks Mental Herb.
- **Taunt** — Target lacks Mental Herb.
- **Defog with Neutral Outcome** (enemy and friendly effects removed)

## Offensive Move Conditionality

Damage-score modifiers (applied to the move's damage % for tiering/sorting):
- **Major Increase: +30% damage. Minor Increase: +10%. Minor Decrease: -10%. Major
  Decrease: -30%.**
- Example: faster user with Dark Pulse (50%) + Aura Sphere (55%). Flinch (faster) = Minor
  Increase → Dark Pulse calc'd at 60% > 55%, so Dark Pulse is chosen.

### Ability Modifiers
- **Contact Abilities** (target's Flame Body, Static): User's move is Contact → Minor Decrease.
- **Non-Contact Abilities** (Enervate): User's move is non-Contact → Minor Decrease.
- **Illusion:** AI doesn't see through it initially; if it hits with a 0-effect move it
  sees through on future turns (then avoids the useless move).
- **Rattled:** User's move is super effective; (slower) Minor Decrease; (faster) Major Decrease.

### Secondary Effects
**Status Conditions:**
- **Burns Target** (Inferno): Target Magic Guard → Minor Decrease; Target status-boosting
  ability (Guts) → Major Decrease.
- **Paralyzes Target** (Nuzzle, Zap Cannon): Target status-boosting ability → Major Decrease.

**Stat Raises/Drops:**
- **Lowers Target's Stat** (Breaking Swipe, Low Sweep): Target stat-drop-benefitting
  ability (Defiant) → Major Decrease.
- **Sharply Lowers User's Stat** (Overheat, Draco Meteor): move not in Lethal tier → Major Decrease.

**Miscellaneous:**
- **Always Hits** (Swift, Aerial Ace): cumulative — Target holds Bright Powder (Minor
  Increase) + Target evasion >= +1 (Minor Increase).
- **Crash Damage** (Jump Kick, HJK): Target has a Protect-move → Major Decrease.
- **Drains HP** (Giga Drain): (User <100% HP + Big Root) OR (User <75% HP) → Minor Increase.
- **Flinch Chance** (Dark Pulse, Waterfall): Target lacks Fur Coat/Inner Focus/Shield Dust;
  User faster → Minor Increase.
- **Force Switch** (Circle Throw, Dragon Tail): Target's total stat stages >= +2 → Major Increase.
- **Kamikaze** (Self-Destruct, Explosion): all must pass — Target lacks Protect-move; User
  <50% HP.
- **Knock Off:** Target has Unburden → Major Decrease.
- **Multi-Hit** (Double Kick): Target has Sturdy/Substitute/Focus Band/Focus Sash → Major
  Increase; Target has Backlash/Iron Barbs/Magma Splash/Rough Skin/Rocky Helmet → Major Decrease.
- **Priority** (Quick Attack, Sucker Punch): move at least Semi-Lethal; User <50% HP; User
  slower → Major Increase.
- **Rage:** first turn on field → Major Increase.
- **Recharge** (Hyper Beam): move not in Lethal tier → Major Decrease.
- **Recoil** (Take Down, Flare Blitz): User lacks Rock Head/Magic Guard; recoil will KO
  User → Major Decrease. (Steel Beam counts here despite not being recoil.)
- **Retaliatory** (Counter, Mirror Coat, Metal Burst): (Counter) Target used Physical last
  turn; (Mirror Coat) Target used Special last turn; (Metal Burst) User slower and Target
  used Physical/Special last turn → Fixed Value 80% damage. User <50% HP → Major Decrease.
- **Shatters Barrier** (Brick Break, Psychic Fangs): Target's side has Reflect/Light Screen
  → Major Increase.
- **Steals Berry** (Pluck, Bug Bite, Incinerate): Target Unburden → Major Decrease; Target
  has a Berry → Major Increase.
- **Steals Item** (Thief, Covet): Target Unburden → Major Decrease; Target has removable
  item → Major Increase.
- **Sucker Punch:** User used Sucker Punch last turn; Target used a Status move last turn →
  Sucker Punch will NOT be used.
- **Switch User Out** (Flip Turn, U-turn, Volt Switch): User has >=1 bench member; User
  faster; move in Chip Damage tier; → (qualifies for Incentivized Switch) Fixed Value bottom
  of Semi-Lethal; (doesn't qualify) Fixed Value bottom of Standard Status. (See Switching
  via Move.)
- **Two Turn Charge** (Fly, Shadow Force): (Solar Beam/Blade) Sun not active; OR User lacks
  Power Herb → Minor Decrease.

## Note: "Optimal Target" definition
Not given as a standalone definition; it is defined inline per move by the Atk-vs-SpA
condition attached to each "Optimal/Non-Optimal Target" rule (see analysis in notes).
