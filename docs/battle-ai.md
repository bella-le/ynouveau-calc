# Y Nouveau — Battle AI

Y Nouveau's AI is deterministic, fully custom, and covers both Battle AI and Switch AI.
This page covers the Battle AI. There is a separate Switch AI page and an additional
page covering the **extended ruleset** (not yet captured here).

## Priority Tiers

Actions are bucketed into 9 tiers. The tiers are **always explicitly separated**: any
move in a higher tier beats any move in a lower tier. Within a tier there is an internal
sort that may deviate based on additional factors.

1. Only Choice tier
2. Lethal tier
3. Special Case tier
4. Critical Status tier
5. Semi-Lethal tier
6. Incentivized Switch tier
7. Standard Status tier
8. Standard Switch tier
9. Chip Damage tier

## Only Choice Tier

For moves the AI is "restricted" into using because it is sleeping or the target is
mid-air / mid-dig / mid-dive. No internal priority (a Pokémon shouldn't have more than one).

- If the AI is **sleeping**: Snore, Sleep Talk
- If target is **mid-air** and AI is faster: Gust, Hurricane, Sky Uppercut, Smack Down,
  Thousand Arrows, Thunder, Twister
- If target is **mid-dig** and AI is faster: Earthquake, Fissure, Magnitude
- If target is **mid-dive** and AI is faster: Surf, Whirlpool

## Lethal Tier

Damaging moves with at least 1 of their 16 rolls calculated to KO. Internal order based
on move factors.

Scores are marked in **0.2% damage intervals**. A move dealing 60% top roll ties with one
dealing 60.1%, but a 60.2% move scores higher.

**Order:**
1. The move has increased move priority (Quick Attack, Aqua Jet, etc.)
2. Fell Stinger
3. Pursuit (the 2x power boost from switching is NOT calculated)
4. Otherwise sorted by damage to target's **remaining HP**; tiebreakers over a **200%
   threshold** go to moves dealing the most damage to the target's **maximum HP**.

- Example 1: target has 10 HP, top rolls 15 vs 20 → 20 chosen.
- Example 2: target has 10 HP, top rolls 20 vs 25 → 25 chosen.
- Explanation: handles cases where target HP is very low, so remaining-HP alone isn't a
  good enough indicator.

## Special Case Tier

Two moves used over all other non-lethal moves if ALL conditions are met.

- **Fake Out** — Condition: User's first turn on the battlefield; Target lacks Fur Coat,
  Inner Focus, Shield Dust.
- **Perish Song** — Condition: User is not affected by Perish Song.

## Critical Status Tier

Non-damaging moves the Pokémon is competitively designed around, intended to strongly
influence the battle. Also includes damaging moves whose secondary effects are equivalent
to Critical Status moves (if the secondary effect can be relevant).

Internal logic splits moves into two groups: either **assumed always used unless hindering
conditions are met**, or **never used unless beneficial conditions are met**.

**Damaging moves as status moves:** e.g. Nuzzle — if it doesn't KO and target can be
paralyzed and isn't, it falls into Critical Status; otherwise it's treated as a plain
damage move in a lower tier.

**Always/Never use:** Will-O-Wisp used by default unless hindering (target Fire-type/can't
be burned, or has Guts). Rest never used unless beneficial (HP below 40/60% threshold).

**Weather Factors:** factors raise/lower the internal score of a weather move; needs a
positive aggregate to be used. In doubles, all 4 Pokémon's abilities/items factor in.
(See extended "Weather Factors" page.)

**Order** (deviances possible; see extended "Critical Status" page):
- Change Weather - High Value
- Trick
- Trick Room
- Substitute
- Rest
- Destiny Bond - Low HP (not used twice in a row)
- Heal - Low HP
- Pain Split
- Change Weather - Medium Value
- Change Terrain
- Apply Sleep
- Trapping Move while Target affected by Non-Volatile Status or Leech Seed
- Curse as Ghost
- Apply Paralyze
- Apply Burn to Physical Attacker
- Apply Fatigue to Special Attacker
- Tailwind
- Reflect or Light Screen against Optimal Target
- Leech Seed
- Protect
- Magnet Rise
- Apply Confusion
- Stealth Rock
- Sticky Web
- 1st Use of Spikes or Toxic Spikes
- Attract
- Change Weather - Low Value
- Geomancy
- Shell Smash
- Belly Drum
- Raise Atk/SpA/Spe by >= 2 (Swords Dance, Dragon Dance, Quiver Dance; Acupressure too)
  - Bulk Up vs Special Attacker → treated as +1 Atk → Standard Status tier instead.
  - Coil still falls here even if Def boost non-optimal.
  - Contrary (not yet activated) + self-lowering-by-2 moves (Overheat, Superpower) fall here.
  - Context: these are high base power moves, so strong buff + likely damage qualifies them.
- Raise Def/SpD by >= 2 against Optimal Target (Cosmic Power, Iron Defense)
  - Moves raising both Def & SpD (Cosmic Power, Stockpile, Defend Order) = +2 → stays here.
- Lower Def/SpD by >= 2 (Screech, Metal Sound)
- Baton Pass
- Trapping Move (Fire Spin, Whirlpool)
- Rapid Spin with Hazard Clearing
- Destiny Bond - High HP (not used twice in a row)
- Heal - High HP
- Recycle

## Semi-Lethal Tier

Damaging moves with at least 1 of 16 rolls dealing >= 50% of target's **remaining HP** but
not a KO. Always prioritized over Standard Status and Chip Damage.

Sorted by damage dealt (highest usually selected), with deviances:
- Multi-hit moves (Tail Slap, Pin Missile) gain score vs Focus Sash/Focus Band/Sturdy/Substitute.
- Counter, Mirror Coat, Metal Burst fall here, valued as an 80%-of-remaining-HP move, but
  have conditions before use (like status moves).

## Incentivized Switch Tier

When options are limited to a Standard Status move, the AI may instead switch out if
specific conditions are met (more restrictive than Standard Switch), revolving around
switch-benefit abilities (Regenerator, Natural Cure, etc.). See Switch AI page.

## Standard Status Tier

Same rules as Critical Status tier, but moves have typically weaker effects that don't
significantly affect battle flow.

**Order:**
- Metronome
- Yawn
- Raise Spe by 1 (Flame Charge, Aqua Step)
- Lower Def/SpD/Spe by 1 (Tail Whip, Leer; also Rock Smash, Bulldoze when status; Venom
  Drench if Speed drop relevant)
- Lower Atk/SpA/Spe by >= 2 (Charm, String Shot)
  - Noble Roar / Venom Drench → treated as -1 Atk or SpA → "Lower Atk/SpA/Acc by 1" rule.
- Apply Confusion w/ Swagger or Flatter on Non-Optimal Target
- Apply Poison
- 2nd or 3rd Use of Spikes or Toxic Spikes
- Cure Self of Condition and Cure Team (Heal Bell, Aromatherapy)
- Force Switch with Hazards Active (Whirlwind, Roar)
- Safeguard
- Raise Atk/SpA by 1 (Howl, Growth; also Power-Up Punch, Charge Beam; Hone Claws, Growth)
- Raise Def/SpD by 1 against Optimal Target (Harden, Charge; Diamond Storm when status)
- Haze (Clear Smog when status)
- Apply Burn to Special Attacker
- Reflect or Light Screen against Non-Optimal Target
- Cure Self of Condition (Refresh, Heal Bell)
- Mist
- Lower Atk/SpA by 1 (Growl, Confide; also Struggle Bug)
- Aqua Ring or Ingrain
- Defog with Positive Outcome (enemy beneficial effects removed)
- Focus Energy
- Force Switch (Whirlwind, Roar)
- Apply Fatigue to Physical Attacker
- Disable
- Encore
- Taunt
- Defog with Neutral Outcome (enemy and friendly effects removed)

## Standard Switch Tier

When the only remaining option is a Chip Damage move, the AI instead attempts to switch
out if conditions are met. See Switch AI page.

## Chip Damage Tier

Damaging moves dealing less than 50% of target's remaining HP. Being forced here means the
AI is in a dire situation.
