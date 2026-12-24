#!/usr/bin/env python3
"""Draw the four panels of the card again, each one alone and large, and compare them with panels/.

    python3 -IB build/panels.py [--out NEW_FOLDER]

It's the program of the card with the same tables and the same settings, one panel at a time. The words of the four stand in build/card_settings.json under "alone"."""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def alone(settings, k):
    """The settings of the card with one panel left."""
    a = settings["picture"]["alone"]
    p = a["panels"][k]
    return dict(settings, card=dict(settings["card"], title=p["title"], foot=p["foot"]), picture=dict(settings["picture"], only=k, high=a["high"], place=a["place"]))


def pictures(settings, tables, draw):
    return {p["name"] + ".png": draw(alone(settings, k), tables, {})["CARD.png"] for k, p in enumerate(settings["picture"]["alone"]["panels"])}


def main():
    import draw_card
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path)
    a, folder = cli.parse_args(), HERE.parent
    settings = json.loads((HERE / "card_settings.json").read_text(encoding="utf-8"))
    made = pictures(settings, {n: (folder / f"tables/{n}.tsv").read_bytes() for n in draw_card.claim_tables(settings)}, draw_card.outputs)
    if a.out:
        if a.out.resolve().is_relative_to(folder):
            raise SystemExit("use a new folder outside this one")
        a.out.mkdir(parents=True, exist_ok=True)
        for name, data in made.items():
            (a.out / name).write_bytes(data)
    wrong = [n for n, data in made.items() if not (folder / "panels" / n).exists() or (folder / "panels" / n).read_bytes() != data]
    print("\n".join(("OTHER " if n in wrong else "SAME  ") + n for n in made))
    if wrong or {p.name for p in (folder / "panels").glob("*")} != set(made):
        raise SystemExit("panels: DIFFERENT")
    print("panels: PASS")


if __name__ == "__main__":
    main()
