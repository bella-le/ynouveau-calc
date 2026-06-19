# Y Nouveau — Switch AI

Entirely custom. Two kinds:

- **Force Switch AI (FS AI):** a Pokémon faints and a replacement must come in.
- **Mid-turn Switch AI (MTS AI):** a Pokémon is on the field and chooses to switch out as
  its action for the turn.

MTS AI has sharper restrictions (it adds the Incentivized Switch and Standard Switch tiers,
which are irrelevant to FS AI). Considerations like whether the AI can make use of an
immunity ability (Flash Fire) or whether it gets killed switching in are MTS-only.
FS AI is a slightly reduced version of MTS AI.

## Force Switch AI (FS AI)

If the AI cannot switch, either the battle is over or there's an empty spot in a Double
battle. No question of *whether* to switch — it's required.

## Mid-turn Switch AI (MTS AI)

### Can the AI switch out?
Won't switch if physically incapable. Non-comprehensive reasons:
- Trapped (Shadow Tag, Fire Spin, etc.)
- Locked into a move (Outrage, Petal Dance, etc.)
- No party members alive on the bench.

### Should the AI switch out?
Three cases trigger a swap:
1. The AI action falls into the Incentivized Switch or Standard Switch tier.
2. The AI's Perish Count is at 1.
3. ALL must pass:
   - AI has more than 33% of max HP.
   - AI gets killed from one of the Opponent's moves.
   - AI is slower.
   - AI does NOT have a priority move that would: KO the Opponent, OR deal at least 50% of
     the Opponent's Max HP.
   - Note: Fake Out and First Impression only calculated if it's the AI's first turn on the
     battlefield.

If any case is true, the AI checks for an optimal target on the bench. This does NOT
guarantee a switch — if no optimal target is found, the AI stays in.

## Incentivized Switch Tier

The AI switches here if it has an ability strong on switch out or switch in.

- **Health Benefit:**
  - Natural Cure — Condition: AI has a non-volatile status condition.
  - Regenerator — Condition: AI's HP below 100%.
- **Resets on Switch In:** Color Change, Contrary, Protean
- **Stat Drop:** Fearsome, Intimidate, Vex
- **Terrain Setting:** Electric Surge, Grassy Surge, Misty Surge, Psychic Surge, Twilight Surge
- **Weather Setting:** Drizzle, Drought, Sand Stream, Snow Warning

## Standard Switch Tier

If none of the above abilities are relevant, switch priority falls into Standard Switch.

### What is an Optimal Pokémon?
+/- point system, default rating 0. An **optimal** Pokémon scores **>= 0** (we assume the
currently active Pokémon has a negative value given the circumstances).

### Switching via Move
Flip Turn, U-turn, Volt Switch are special cases (they switch the user out):
- If they'd normally be Semi-Lethal tier or above → no change; treated as damaging moves,
  FS AI triggers normally on use.
- If NOT at least Semi-Lethal AND the AI is faster → marked at the lowest threshold above
  manual switch-in = bottom of the Standard Status tier.
- For Pokémon qualifying for Incentivized Switch → marked at bottom of Semi-Lethal tier.
  Parting Shot also gets this bump, but only if its required conditions are fulfilled.
- If the AI is slower → no change; AI uses a Standard Status move or manually switches.

## Switch Scoring

In Doubles, all values can trigger twice (once per opposing Pokémon) if relevant.
Additional scores are only valid if the corresponding Base Score above it is also valid.

| Score | Name | Condition |
|-------|------|-----------|
| +3 | Strong Moves | Benched Pokémon has >=1 move dealing >= 50% of Target's current HP. |
| +2 | Lethal Potential | Benched Pokémon has >=1 move dealing 100% of Target's current HP. |
| +2 | Faster | Benched Pokémon is faster than the Target. |
| +2 | Bulky | Benched Pokémon takes under 50% of its max HP from EVERY move the Target knows. |
| +1 | Beneficial Ability | See ability lists below. |
| -1 | Detrimental Ability | Weather: Dry Skin (if >=1 remaining weather turn). |
| -2 | Squishy | Benched Pokémon takes over 50% of its max HP from at least one Target move. |
| -2 | Slower | Benched Pokémon is slower than the Target. |
| -3 | Weak Moves | Benched Pokémon has no move dealing >= 50% of Target's current HP. |

**Beneficial Ability (+1) details:**
- Misc (if expected useful): Download, Enervate, Fearsome, Flame Body, Infiltrator,
  Intimidate, Static, Unnerve, Vex
- Terrain Setting (no active terrain, or active terrain differs): Electric/Grassy/Misty/
  Psychic/Twilight Surge
- Weather Setting (no active weather, or active weather differs): Drizzle, Drought,
  Sand Stream, Snow Warning
- Weather Curing (>=1 remaining weather turn incl. switch-in + benched has non-volatile
  status): Hydration, Leaf Guard
- Weather Healing (>=2 remaining weather turns incl. switch-in): Dry Skin, Ice Body,
  Rain Dish

### MTS AI Additional Scoring
| Score | Name | Condition |
|-------|------|-----------|
| +2 | Prevents Damage | Benched Pokémon has ability/item preventing damage from an incoming move (Flash Fire, Air Balloon). Prediction based on Target's highest-damage move vs AI's active Pokémon. |
| -15 | Gets Killed | Benched Pokémon gets killed switching in. Based on Target's highest-damage move vs AI's active Pokémon. Stealth Rock + Spikes damage included. |

### Ties
If two+ bench Pokémon have the same Switch Score, the one with the highest damaging move
against the Opponent is sent out.
