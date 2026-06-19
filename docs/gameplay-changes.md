# Y Nouveau — Gameplay Changes (calc-relevant)

## Battle

### Dynamic Speed
Full dynamic speed: mid-turn speed changes apply immediately (Mega Evolution speed,
Tailwind in doubles, etc.).

### Stat Rank Stages
Stages scale at a **lower rate**, rebased to (3/3) instead of (2/2):

| Rank | Frac | % |
|---|---|---|
| +6 | 9/3 | 300% |
| +5 | 8/3 | 266% |
| +4 | 7/3 | 233% |
| +3 | 6/3 | 200% |
| +2 | 5/3 | 166% |
| +1 | 4/3 | 133% |
| 0 | 3/3 | 100% |
| -1 | 3/4 | 75% |
| -2 | 3/5 | 60% |
| -3 | 3/6 | 50% |
| -4 | 3/7 | 42.9% |
| -5 | 3/8 | 37.5% |
| -6 | 3/9 | 33% |

Formula: positive `(3+stage)/3`, negative `3/(3-stage)`.

## Status
- **Cured on switch-in**: Pokémon are cured of status when they enter battle (nerfs Guts & Channel).
- **Burn**: end-of-turn damage 1/8 → **1/12** (8.33%). (Still halves physical attack.)
- **Confusion**: always 2–3 turns; self-hit chance 50% → **33%**.
- **Fatigue** (replaces Frozen): reduces **Special** move damage by **50%**; +1 PP consumption
  per move; **Psychic-types immune**.
- **Frozen**: removed.
- **Paralysis**: speed multiplier 25% → **50%**.
- **Sleep**: always 2 turns.

## Terrains (all boosts now ×1.2; grounded only)
- **Electric**: Electric moves +50% → **+20%**.
- **Grassy**: Grass moves +50% → **+20%**; **no longer** weakens Bulldoze/Earthquake/Magnitude.
- **Misty**: **no longer** weakens Dragon; now raises **Fairy** moves +20%.
- **Psychic**: Psychic moves +50% → **+20%**.
- **Twilight**: Dark moves **+20%**; **prevents stat changes** while in effect.

## Weather
- **Sun**: Fire moves +50% → **+20%** (Water still ×0.5 — assumed unchanged).
- **Rain**: Water moves +50% → **+20%** (Fire still ×0.5 — assumed unchanged).
- **Hail**: raises **Defense of Ice-type** Pokémon by 50%.
- (Sandstorm: Rock SpD +50% — vanilla, assumed unchanged.)
