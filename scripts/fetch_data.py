#!/usr/bin/env python3
"""Fetch Y Nouveau data tabs from the public Google Sheet and parse into JSON.

Outputs to data/:
  species.json          - base stats, types, abilities, possible items
  ability_overrides.json - reworked/custom ability descriptions
  move_overrides.json   - changed/new moves (old -> new values + effects)
  trainers.json         - parsed trainer teams (stateful parse of the human-formatted tab)
Raw CSVs are cached in data/raw/ for inspection.
"""
import csv
import io
import json
import os
import re
import urllib.request

SHEET_ID = "1o77BZDyBUaQRodOemIoT5VVggzIvDSfcxfa0BvlEyW8"
TABS = {
    "stats":     "1846318382",
    "learnsets": "1126108119",
    "abilities": "1579548294",
    "moves":     "778369812",
    "trainers":  "962217338",
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
RAW = os.path.join(DATA, "raw")


def fetch_csv(gid: str) -> str:
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={gid}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8")


def rows_of(text: str):
    return list(csv.reader(io.StringIO(text)))


def nonempty(cells):
    return [c.strip() for c in cells if c.strip()]


# ---------- parsers ----------

def parse_species(rows):
    out = []
    header = rows[0]
    for row in rows[1:]:
        if len(row) < 12 or not row[1].strip():
            continue
        num = row[0].strip()
        if not num and not row[1].strip():
            continue
        t1, t2 = row[3].strip(), row[4].strip()
        types = [t1] + ([t2] if t2 and t2 != t1 else [])
        try:
            stats = {k: int(row[i]) for k, i in
                     (("hp", 5), ("atk", 6), ("def", 7), ("spa", 8), ("spd", 9), ("spe", 10))}
        except ValueError:
            continue
        abilities = nonempty([row[12], row[13], row[14]]) if len(row) > 14 else []
        items = nonempty(row[15:18]) if len(row) > 17 else []
        out.append({
            "num": int(num) if num.isdigit() else num,
            "name": row[1].strip(),
            "form": row[2].strip(),
            "types": types,
            "baseStats": stats,
            "bst": int(row[11]) if row[11].strip().isdigit() else None,
            "abilities": abilities,
            "items": items,
        })
    return out


def parse_abilities(rows):
    out = {}
    for row in rows[1:]:
        if len(row) < 2 or not row[0].strip():
            continue
        name = row[0].strip()
        desc = row[1].strip() if len(row) > 1 else ""
        changes = row[2].strip() if len(row) > 2 else ""
        # skip section header rows like "Reworked" with no description
        if not desc and not changes:
            continue
        out[name] = {"description": desc, "changes": changes}
    return out


def parse_moves(rows):
    out = {}
    section = None
    for row in rows[1:]:
        cells = [c.strip() for c in row]
        if not cells or not cells[0]:
            continue
        # section header: only first column filled
        if len(nonempty(cells)) == 1:
            section = cells[0]
            continue
        name = cells[0]

        def g(i):
            return cells[i] if i < len(cells) and cells[i] else None
        out[name] = {
            "section": section,
            "type": g(1), "category": g(2),
            "old": {"pp": g(3), "pow": g(4), "acc": g(5)},
            "new": {"pp": g(6), "pow": g(7), "acc": g(8)},
            "misc": g(9), "replaces": g(10),
        }
    return out


NATURE_RE = re.compile(r"^(.*?)\s*\((.*?)\)\s*$")


def parse_trainers(rows):
    trainers = []
    location = None
    pending_location = None
    cur = None
    money_re = re.compile(r"^\$[\d,]+$")

    for row in rows:
        cells = (row + [""] * 12)[:12]
        cells = [c.strip() for c in cells]
        colA, money, species = cells[0], cells[1], cells[2]
        filled = nonempty(cells)

        if not filled:
            continue
        # Pokemon row: has a species in column C
        if species:
            note = colA if (colA and not money_re.match(money)) else None
            nat = cells[6]
            m = NATURE_RE.match(nat)
            mon = {
                "species": species,
                "level": cells[3] or None,
                "ivs": cells[4] or None,
                "ability": cells[5] or None,
                "nature": m.group(1).strip() if m else (nat or None),
                "natureEffect": m.group(2).strip() if m else None,
                "item": None if cells[7] in ("", "None") else cells[7],
                "moves": nonempty(cells[8:12]),
            }
            if note:
                mon["note"] = note
            if cur is not None:
                cur["pokemon"].append(mon)
            continue
        # Trainer header: name in col A + money in col B
        if colA and money_re.match(money):
            cur = {"name": colA, "money": money, "location": pending_location or location,
                   "pokemon": []}
            location = pending_location or location
            trainers.append(cur)
            continue
        # Otherwise a lone label in col A -> candidate location (or annotation we ignore)
        if colA and len(filled) == 1:
            pending_location = colA
            continue
        # trainer-level annotation rows (e.g. "Reward: ...") with no species: attach to trainer
        if colA and cur is not None and not species:
            cur.setdefault("notes", []).append(colA)
    # drop trainers with no pokemon (stray legend artifacts)
    return [t for t in trainers if t["pokemon"]]


def main():
    os.makedirs(RAW, exist_ok=True)
    raw = {}
    for key, gid in TABS.items():
        text = fetch_csv(gid)
        with open(os.path.join(RAW, f"{key}.csv"), "w") as f:
            f.write(text)
        raw[key] = rows_of(text)
        print(f"fetched {key}: {len(raw[key])} rows")

    species = parse_species(raw["stats"])
    abilities = parse_abilities(raw["abilities"])
    moves = parse_moves(raw["moves"])
    trainers = parse_trainers(raw["trainers"])

    outputs = {
        "species.json": species,
        "ability_overrides.json": abilities,
        "move_overrides.json": moves,
        "trainers.json": trainers,
    }
    for fname, obj in outputs.items():
        with open(os.path.join(DATA, fname), "w") as f:
            json.dump(obj, f, indent=2, ensure_ascii=False)
        n = len(obj)
        print(f"wrote {fname}: {n} entries")

    # quick sanity summary
    print("\n--- sanity ---")
    print("sample species:", species[0]["name"], species[0]["baseStats"])
    print("ability overrides:", list(abilities)[:5])
    print("move overrides:", list(moves)[:5])
    print("trainers:", len(trainers),
          "| total mons:", sum(len(t["pokemon"]) for t in trainers))
    print("first trainer:", json.dumps(trainers[0], ensure_ascii=False))


if __name__ == "__main__":
    main()
