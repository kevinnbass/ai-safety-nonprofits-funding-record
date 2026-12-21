"""Recalculate the Horizon tables and figure from the records supplied here.
This command reads files and compares results in memory. It never downloads data.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import sys
import zipfile
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "records"))
import reader


def check_files():
    """The two top-level inventories describe the same files and exclude one another."""
    inventory = reader.keyed(reader.table(ROOT / "MANIFEST.tsv"), "path")
    sums = []
    for name, row in sorted(inventory.items()):
        content = (ROOT / name).read_bytes()
        reader.require(len(content) == int(row["bytes"]), f"Size differs for {name}")
        reader.check_bytes(content, row["sha256"], name)
        sums.append(row["sha256"] + "  " + name)
    reader.require(sums == (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines(),
                   "The two inventories differ")
    reader.manifest()


def derive(tables):
    """Use only effective period-end returns. Each grant carries links to the XML in passages.zip."""
    filings = reader.keyed(reader.table(reader.SOURCES / "filings.tsv"), "object_id")
    citations = reader.keyed(reader.table(reader.SOURCES / "citations.tsv") +
                             reader.table(reader.SOURCES / "context.tsv"), "object_id", "element")

    def reference(oid, element):
        cited = citations[oid, element]
        return dict(path=reader.fragment_name(oid, element), xml_lines=cited["lines"], sha256=cited["sha256"])

    returns = []
    for item in tables["coverage"]:
        if item["period_end_set"] != "yes":
            continue
        oid = item["object_id"]
        reader.require(item["effective"] == "yes" and "2022" <= item["end"][:4] <= "2024",
                       f"Unexpected period or superseded return {oid}")
        fields = ("object_id", "ein", "filer", "begin", "end", "form", "basis",
                  "horizon_dollars", "horizon_lines")
        returns.append({**{k: str(item[k]) for k in fields}, "xml_sha256": filings[oid]["xml_sha256"]})

    grants = []
    for item in tables["grant_lines"]:
        if item["period_end_set"] != "yes":
            continue
        oid = item["object_id"]
        position = (item["xml_group"], str(item["group_ordinal"]))
        key = "/".join((oid, *position))
        sections = ["ReturnHeader", "DonorAdvisedFundInd"]
        if item["payer_class"] == reader.SPONSOR:
            sections.append("IRS990ScheduleD")
        fragments = {section: reference(oid, section) for section in sections}
        grant = reference(oid, item["element"])
        reader.require(grant["sha256"] == item["fragment_sha256"], f"Wrong grant reference {key}")
        fragments["_".join(position)] = grant
        grants.append(dict(key=key, object_id=oid, name=item["payer_name"], ein=item["payer_ein"],
                           amount=item["amount_usd"], category=item["payer_class"],
                           recipient=item["recipient_name"], identity=item["identity"],
                           account_link=item["account_link"] or "not classified as DAF sponsor",
                           fragments=fragments))
    return dict(period_end_years=[2022, 2024], returns=sorted(returns, key=lambda f: f["object_id"]),
                lines=sorted(grants, key=lambda g: g["key"]))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data-only", action="store_true", help="Check records and figure data without Pillow.")
    cli.add_argument("--originals", type=Path, metavar="DIR", help="Repeat the search using all 99 complete returns.")
    args = cli.parse_args()
    check_files()
    if args.originals is not None:
        reader.require(args.originals.is_dir(), "Supply the directory holding the complete returns.")
    tables = reader.recalculate(args.originals)
    for name in reader.TABLES:
        reader.compare_file(reader.HOME / (name + ".tsv"), tables[name])
    data = derive(tables)
    encoded = (json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()
    reader.require(encoded == (ROOT / "data.json").read_bytes(), "The derived figure data differ.")
    reader.summary(tables)
    source = "complete returns" if args.originals else "included passages"
    print(f"Matched {len(reader.TABLES)} tables and data.json using {source}.")
    if args.data_only:
        return

    sys.path.insert(0, str(ROOT))
    try:
        import draw
        from PIL import features
    except ImportError:
        raise SystemExit("Pillow is required to render the figure. Use --data-only to check the records.")
    reader.require(features.check("raqm"), "Rendering requires a Pillow build with RAQM.")
    summary = draw.summarize(data)
    row = next(r for r in tables["comparisons"] if r["selection"] == "period_end_2022_2024")
    reader.require((summary["part"], summary["total"], summary["count"], summary["filings"], summary["percent"]) ==
                   (row["sponsor_dollars"], row["dollars"], row["grantmakers"], row["effective_returns"],
                    f"{Decimal(row['sponsor_pct']):.1f}%"), "The figure totals differ from the table.")
    rendered = draw.generated(data)
    for name in ("marks.json", "Horizon.png"):
        reader.require(rendered[name] == (ROOT / name).read_bytes(),
                       f"Rendered {name} differs. Check the font and library versions in README.md.")
        print(name, "matched SHA-256", reader.digest(rendered[name]))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, zipfile.BadZipFile, ElementTree.ParseError) as error:
        sys.exit(f"Stopped: {error}")
