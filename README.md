# Y Nouveau Trainer-AI Predictor

Predicts what the opposing trainer's AI will do on a given turn in the **Y Nouveau**
ROM hack of Pokémon Y. The hack's AI is deterministic and tier-based, so given a fully
specified battle state this computes the AI's chosen move (or switch).

## Layout
```
docs/        battle-ai.md, switch-ai.md, extended-ruleset.md   — the AI spec
scripts/     fetch_data.py                                       — rebuild data from the sheet
data/        species/ability/move/trainer JSON + raw CSV/Showdown caches
ynai/        the engine
scenarios/   example.json                                        — input format
```

## Engine modules
- `gamedata.py` — Gen 6 type chart, natures, AI-relevant item effects.
- `data.py` — loads sheet data + Showdown base; merges move overrides.
- `stats.py` — stat calc (IV/nature/level, 0 EVs as trainers use).
- `damage.py` — Gen 6 damage calc, full 16-roll spread.
- `speed.py` — effective speed + turn order (stages, paralysis, items, Tailwind, Trick Room).
- `battle_ai.py` — the 9-tier move classifier + Offensive Move Conditionality.
- `switch_ai.py` — bench +/- scoring, optimal target, MTS should-switch gate.
- `resolver.py` — merges move + switch actions, applies tier ordering.
- `cli.py` — run a JSON scenario.

## Web app (Showdown-style)
A dependency-free web UI that works as both a damage calculator and an AI move/switch
predictor — laid out like the Showdown calc (Pokémon 1 | Field | Pokémon 2), with
per-move damage rolls and a KO descriptor.
```bash
python3 -m web.server            # then open http://localhost:8000
```
- The panel outlined **orange** is treated as the AI; pick which side under "AI Decision".
- "Load AI team from trainer" auto-fills the AI's active mon + bench from the sheet.
- Endpoints: `GET /api/meta`, `GET /api/species?name=`, `GET /api/trainer?name=`,
  `POST /api/analyze` (damage matrix + prediction), `POST /api/predict`.
- Not yet deployed; the server is stdlib-only and will be made Railway-ready
  (bind `0.0.0.0:$PORT` + Procfile/requirements) on request.

## CLI usage
```bash
python3 scripts/fetch_data.py          # (re)build data/ from the Google Sheet
python3 -m ynai.cli scenarios/example.json
```
The AI side can be pulled from the trainer sheet (`{"trainer": "Lass Lise", "active": 1}`)
or specified manually. See `scenarios/example.json`. Because the AI is omniscient, give
the opponent (your) Pokémon's real moves/ability/item for accurate prediction.

## Assumptions & known limitations (verify in-game)
1. **Damage = Pokémon Showdown Gen 6.** Rounding follows Showdown (pokeRound half-down).
   Tiny rounding differences could flip a roll exactly at a 0.2% scoring boundary.
2. **"Optimal Target"** is interpreted as the Atk-vs-SpA bias rule defined inline in the
   docs; "more Atk than SpA" uses **computed stats including stat-stage changes**.
3. **Move reworks:** numeric changes (power/acc/PP) from the sheet are applied; **prose
   reworks** in the "Misc Changes" column are NOT auto-modeled. Reworked moves are tagged
   `hack_reworked` — treat their secondary-effect behavior as approximate.
4. **Ability damage mods** are minimal for v1 (the hack reworks many abilities in prose).
   STAB/Adaptability, type, weather, burn, screens, and common items are modeled.
5. **Damaging moves acting as status moves** (e.g. Nuzzle's paralysis routing it to
   Critical Status) are currently tiered by damage, not re-routed to the status tiers.
6. **OPEN QUESTION — switch tier of the perish/defensive triggers.** The docs clearly tier
   the *move-limited* switch (Incentivized between Semi-Lethal/Standard-Status; Standard
   Switch between Standard-Status/Chip), but do NOT explicitly tier a switch triggered by
   "perish count = 1" or the "all must pass" defensive case. This engine slots those at the
   Incentivized Switch tier, so a Lethal/Semi-Lethal/Critical-Status move still overrides
   them. **Confirm against in-game behavior** (e.g. does the AI switch or Will-O-Wisp when
   slower, about to die, but holding a strong status move?).
7. Only the first opposing Pokémon is scored in Doubles for some checks; the doubles-only
   "triggers twice" scoring is partially implemented.

Post-Gen-6 species (e.g. Pyukumuku) are not in Y Nouveau and will raise a clear error.
