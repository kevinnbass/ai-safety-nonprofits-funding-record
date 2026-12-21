"""Recalculate Horizon grant tables offline. The default uses the included passages.
Pass --originals DIR to check all IRS returns and repeat the grant-group search.
The reader never downloads files or writes results to disk.
"""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import io
from pathlib import Path
import random
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
import zlib

HOME = Path(__file__).resolve().parent
SOURCES = HOME / "sources"
HORIZON = "874657441"
LEGAL = "HORIZON INSTITUTE FOR PUBLIC SERVICE"
VARIANT = "HORIZON INSTITUTE OF PUBLIC SERVICE"
NAMES = {LEGAL, LEGAL + "S", VARIANT}
SPONSOR = "DAF sponsor"
SCHEDULE_I = "IRS990ScheduleI/RecipientTable"
PAID = "IRS990PF/SupplementaryInformationGrp/GrantOrContributionPdDurYrGrp"
FUTURE = "IRS990PF/SupplementaryInformationGrp/GrantOrContriApprvForFutGrp"
GROUPS = {SCHEDULE_I: "schedule_I", PAID: "PF_paid", FUTURE: "PF_future"}
NOTES = "IRS990ScheduleI/SupplementalInformationDetail"
DATES = {"period_end": "period_end_set", "tax_year": "tax_year_set"}
TRUE = {"X", "1", "true"}
TABLES = ("comparisons", "grantmakers", "grant_lines", "sponsors", "coverage",
          "breakdowns", "horizon", "exclusions")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t" if path.suffix == ".tsv" else ","))


def encode(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def keyed(rows, *keys):
    result = {}
    for row in rows:
        key = tuple(row[k] for k in keys) if len(keys) > 1 else row[keys[0]]
        require(key not in result, f"Repeated key {key}")
        result[key] = row
    return result


def check_bytes(data, expected, what):
    require(digest(data) == expected, f"SHA-256 mismatch for {what}")


def manifest():
    lines = (HOME / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    paths = set()
    for line in lines:
        fingerprint, name = line.split("  ", 1)
        require(name not in paths, f"Duplicate manifest entry {name}")
        check_bytes((HOME / name).read_bytes(), fingerprint, name)
        paths.add(name)
    required = {"reader.py", "README.md", *(name + ".tsv" for name in TABLES)}
    required.update("sources/" + name for name in (
        "filings.tsv", "citations.tsv", "context.tsv", "passages.zip", "members.tsv",
        "archives.tsv", "index_exceptions.tsv", "screen.tsv", "website.tsv",
        "notice.tsv", "screen.sql", "inputs.tsv"))
    require(required == paths, f"Manifest inventory differs {sorted(required ^ paths)}")
    return len(paths)


def text(node, tag):
    return (node.findtext(tag) or "").strip() if node is not None else ""


def joined(node, tag):
    field = node.find(tag)
    return " ".join(s.strip() for s in field.itertext() if s.strip()) if field is not None else ""


def normalized(value):
    return " ".join(value.upper().split())


def integer(value):
    return int(value or "0")


def yes(value):
    return "yes" if value else "no"


def address_key(street):
    name = normalized(street).replace("AVENUE", "AVE").replace("STREET", "ST")
    return re.sub(r"[^A-Z0-9]", "", name)


def element(blob):
    # A slice may use a prefix declared on the original Return element.
    outer = ET.fromstring(b'<root xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
                          + blob + b'</root>')
    require(len(outer) == 1, "Expected a single XML element")
    return outer[0]


def fragment_name(oid, key):
    return f"{oid}/{key}.xml"


def grant_id(key):
    group, _, number = key.partition("[")
    if group in GROUPS and number.endswith("]"):
        return group, int(number[:-1])
    return None


def original_file(directory, filing):
    """Prefer uncompressed XMLs, then single-member packages, then the IRS ZIP."""
    leaf = Path(filing["member"]).name
    candidates = (directory / filing["member"], directory / leaf,
                  directory / (leaf + ".gz"), directory / (leaf + ".zip"),
                  directory / filing["irs_zip_url"].rsplit("/", 1)[-1])
    for path in candidates:
        if path.is_file():
            return path
    raise ValueError(f"Missing original {filing['member']} in {directory}")


def xml_file(path, filing):
    if path.suffix.lower() == ".xml":
        data = path.read_bytes()
    elif path.suffix.lower() == ".gz":
        with gzip.open(path, "rb") as stream:
            data = stream.read()
    else:
        with zipfile.ZipFile(path) as bundle:
            member = filing["member"]
            hits = [f for f in bundle.infolist() if f.filename == member]
            require(len(hits) == 1, f"{path.name} must contain {member} exactly once")
            item = hits[0]
            require(item.file_size == int(filing["xml_bytes"]), f"Wrong size for {member}")
            if item.compress_type == 9:
                # Deflate64 is unsupported by Python's standard zipfile module.
                try:
                    data = subprocess.check_output(["unzip", "-p", str(path.resolve()), member])
                except (OSError, subprocess.CalledProcessError) as exc:
                    raise ValueError(f"Deflate64 requires compatible unzip for {member}") from exc
            else:
                data = bundle.read(item)
            require(zlib.crc32(data) == item.CRC, f"ZIP CRC mismatch for {member}")
    require(len(data) == int(filing["xml_bytes"]), f"Wrong XML size for {path.name}")
    check_bytes(data, filing["xml_sha256"], filing["member"])
    return data


def grant_fields(blob):
    row = element(blob)
    place = "USAddress" if row.tag == "RecipientTable" else "RecipientUSAddress"
    return dict(recipient_name=joined(row, "RecipientBusinessName") or text(row, "RecipientPersonNm"),
                recipient_ein=text(row, "RecipientEIN"),
                address=joined(row, place), street=text(row, place + "/AddressLine1Txt"),
                city=text(row, place + "/CityNm"), state=text(row, place + "/StateAbbreviationCd"),
                zip=text(row, place + "/ZIPCd"),
                status=text(row, "IRCSectionDesc") or text(row, "RecipientFoundationStatusTxt"),
                cash=text(row, "CashGrantAmt") if row.tag == "RecipientTable" else text(row, "Amt"),
                noncash=text(row, "NonCashAssistanceAmt"),
                purpose=text(row, "PurposeOfGrantTxt") or text(row, "GrantOrContributionPurposeTxt"))


def name_hit(name, ein):
    return ein == HORIZON or normalized(name) in NAMES


def scan(xml, filing, cited):
    """Count every group in the pinned XML and check citations at their ordinals.

    The saved returns have plain, unprefixed tags for the three grant group types.
    Count opening and closing tags as a separate check. Read candidate XML fields
    with ElementTree even when a filing uses RecipientPersonNm for an organization.
    """
    counts, hits = {}, set()
    oid = filing["object_id"]
    for group, label in GROUPS.items():
        tag = group.rsplit("/", 1)[-1].encode()
        start_tag, stop_tag = b"<" + tag + b">", b"</" + tag + b">"
        opened = xml.count(start_tag)
        require(opened == xml.count(stop_tag), f"Unexpected {label} group format in {oid}")
        counts[label] = str(opened)
        if not opened:
            continue
        require((filing["form"] == "990") == (group == SCHEDULE_I), f"Unexpected schedule in {oid}")
        parent = group.rsplit("/", 2)[-2].encode()
        left = xml.index(b"<" + parent)
        right = xml.index(b"</" + parent + b">", left)
        pos = left
        for ordinal in range(1, opened + 1):
            i = xml.index(start_tag, pos, right)
            pos = xml.index(stop_tag, i, right) + len(stop_tag)
            key = f"{group}[{ordinal}]"
            if key in cited:
                c = cited[key]
                require((i, pos) == (int(c["start_byte"]), int(c["end_exclusive"])),
                        f"Incorrect ordinal {oid} {key}")
            raw = xml[i:pos]
            upper = raw.upper()
            if b"HORIZ" not in upper and b"874657441" not in upper and b"87-4657441" not in upper:
                continue
            values = grant_fields(raw)
            if name_hit(values["recipient_name"], values["recipient_ein"]):
                require(group != FUTURE, f"Review separate future approval {oid} {key}")
                hits.add(key)
        require(pos <= right, f"Group outside expected schedule in {oid}")
    return counts, hits


def extra_spans(xml, filing, cited):
    """Supplement the original citation map with headers and classification fields."""
    names = ["ReturnHeader"]
    if filing["role"] != "exclusion check":
        names += ["AmendedReturnInd", "MethodOfAccountingCashInd", "MethodOfAccountingAccrualInd",
                  "MethodOfAccountingOtherInd", "DonorAdvisedFundInd", "IRS990ScheduleD",
                  "DoingBusinessAsName"]
    spans = {}
    for name in names:
        if name in cited:
            continue
        tag = name.encode()
        match = re.compile(b"<" + tag + rb"(?=[ >])").search(xml, 0, 160000)
        if match:
            end = b"</" + tag + b">"
            stop = xml.index(end, match.end()) + len(end)
            spans[name] = (match.start(), stop)
    return spans


def source_sections(xml, filing, cited):
    """Validate the original line and byte positions, including nested slices."""
    oid = filing["object_id"]
    spans = {name: (int(c["start_byte"]), int(c["end_exclusive"])) for name, c in cited.items()}
    spans.update(extra_spans(xml, filing, cited))
    lines, previous, number = {}, 0, 1
    for offset in sorted({v for pair in spans.values() for v in pair}):
        number += xml.count(b"\n", previous, offset)
        lines[offset] = number
        previous = offset
    extra, parts = [], {}
    for name, (start, stop) in spans.items():
        require(0 <= start < stop <= len(xml), f"Invalid passage interval {oid} {name}")
        data = xml[start:stop]
        tag = name.rsplit("/", 1)[-1].split("[", 1)[0]
        require(data.startswith(b"<" + tag.encode()), f"Wrong passage {oid} {name}")
        first, last = lines[start], lines[stop]
        if name in cited:
            c = cited[name]
            numbers = c["lines"].split("-")
            require((int(numbers[0]), int(numbers[-1])) == (first, last), f"Line mismatch {oid} {name}")
            check_bytes(data, c["sha256"], f"{oid} {name}")
        else:
            extra.append(dict(object_id=oid, element=name, lines=f"{first}-{last}",
                              start_byte=str(start), end_exclusive=str(stop), sha256=digest(data)))
        parts[name] = data
    return parts, extra


def validate_header(filing, parts):
    header = element(parts["ReturnHeader"])
    for key, tag in (("ein", "Filer/EIN"), ("form", "ReturnTypeCd"),
                     ("tax_year", "TaxYr"), ("period_end", "TaxPeriodEndDt")):
        require(text(header, tag) == filing[key], f"{filing['object_id']} disagrees on {key}")
    require(joined(header, "Filer/BusinessName") == filing["filer"],
            f"Filer name differs in {filing['object_id']}")
    return header


def verify_document(xml, filing, cited):
    parts, extra = source_sections(xml, filing, cited)
    validate_header(filing, parts)
    counts, hits = scan(xml, filing, cited)
    expected = set()
    for key, data in parts.items():
        if grant_id(key):
            values = grant_fields(data)
            if name_hit(values["recipient_name"], values["recipient_ein"]):
                expected.add(key)
    require(hits == expected, f"Unmatched Horizon groups in {filing['object_id']}: {hits ^ expected}")
    return parts, extra, counts


class Evidence:
    """Read either the compact source set or the original XMLs against the same pins."""

    def __init__(self, originals=None, one=None):
        self.filings = keyed(table(SOURCES / "filings.tsv"), "object_id")
        self.members = keyed(table(SOURCES / "members.tsv"), "object_id")
        require(len(self.filings) == 99 and self.filings.keys() == self.members.keys(),
                "Filing inventory differs")
        require(not one or one in self.filings, f"Unknown filing {one}")
        archives = keyed(table(SOURCES / "archives.tsv"), "archive")
        uses = Counter(row["archive"] for row in self.members.values())
        require(uses == Counter({k: int(v["member_count"]) for k, v in archives.items()}),
                "Distribution counts differ")
        self.citations = defaultdict(dict)
        self.context = defaultdict(dict)
        self.parts = {}
        self.headers = {}
        for name, store in (("citations", self.citations), ("context", self.context)):
            for row in table(SOURCES / (name + ".tsv")):
                oid, key = row["object_id"], row["element"]
                require(oid in self.filings and key not in store[oid], f"Unexpected citation {oid} {key}")
                store[oid][key] = row
        require(sum(map(len, self.citations.values())) == 274, "Citation inventory differs")
        with zipfile.ZipFile(SOURCES / "passages.zip") as passages:
            for site in table(SOURCES / "website.tsv"):
                section = passages.read(site["member"])
                check_bytes(section, site["exact_section_sha256"], site["citation_url"])
                require(len(section) == int(site["end_exclusive"]) - int(site["start_byte"]),
                        "Wrong HTML section size")
            for oid, filing in self.filings.items():
                if one and one != oid:
                    continue
                meta = self.members[oid]
                archive = archives[meta["archive"]]
                require(filing["irs_zip_url"] == archive["irs_zip_url"] and
                        Path(filing["member"]).name == oid + "_public.xml", f"Wrong IRS locator {oid}")
                listed = self.citations[oid]
                context = self.context[oid]
                require(not listed.keys() & context.keys(), f"Duplicate citation {oid}")
                parts = {}
                for key, row in (listed | context).items():
                    blob = passages.read(fragment_name(oid, key))
                    require(len(blob) == int(row["end_exclusive"]) - int(row["start_byte"]),
                            f"Wrong passage size {oid} {key}")
                    check_bytes(blob, row["sha256"], f"{oid} {key}")
                    parts[key] = blob
                if originals is not None:
                    path = original_file(originals, filing) if originals.is_dir() else originals
                    data = xml_file(path, filing)
                    require(f"{zlib.crc32(data):08x}" == meta["crc32"], f"Wrong XML CRC {oid}")
                    full, extras, counts = verify_document(data, filing, listed)
                    del data
                    require(full == parts and keyed(extras, "element") == context,
                            f"Passages differ from original {oid}")
                    require(all(meta[k] == v for k, v in counts.items()), f"Grant counts differ in {oid}")
                    parts = full
                    meta.update(counts)
                self.headers[oid] = validate_header(filing, parts)
                self.parts[oid] = parts

    def lines(self, oid, key):
        record = self.citations[oid].get(key) or self.context[oid].get(key)
        return record["lines"] if record else ""

    def field(self, oid, key):
        data = self.parts[oid].get(key)
        return " ".join(t.strip() for t in element(data).itertext() if t.strip()) if data else ""

    def grant_groups(self, oid):
        for key, data in self.parts[oid].items():
            pair = grant_id(key)
            if pair:
                group, ordinal = pair
                require(0 < ordinal <= int(self.members[oid][GROUPS[group]]),
                        f"Grant ordinal outside the return {oid} {key}")
                yield key, grant_fields(data)

    def show(self, oid, key):
        filing = self.filings[oid]
        require(key in self.parts[oid], f"Unknown passage {oid} {key}")
        print(filing["irs_zip_url"], filing["member"], "lines", self.lines(oid, key), file=sys.stderr)
        sys.stdout.buffer.write(self.parts[oid][key])


def accounting(evidence, oid):
    methods = [m for m in ("Cash", "Accrual", "Other")
               if evidence.field(oid, "MethodOfAccounting" + m + "Ind") in TRUE]
    require(len(methods) == 1, f"Ambiguous filing method {oid}")
    return methods[0]


def recipient_returns(evidence):
    rows = []
    for oid, f in evidence.filings.items():
        if f["ein"] != HORIZON:
            continue
        p = evidence.parts[oid]
        face, a, b = (element(p[tag]) for tag in ("IRS990", "IRS990ScheduleA", "IRS990ScheduleB"))
        gifts = a.find("GiftsGrantsContriRcvd170Grp")
        amount = text(face, "CYContributionsGrantsAmt")
        require(amount == text(face, "TotalContributionsAmt") == text(gifts, "CurrentTaxYearAmt"),
                f"Horizon contributions differ in {oid}")
        income, support = text(a, "GrossInvestmentIncome170Grp/TotalAmt"), text(a, "TotalSupportAmt")
        require(integer(income) + int(text(gifts, "TotalAmt")) == int(support), f"Support in {oid}")
        contributor = b.find("ContributorInformationGrp")
        name = text(contributor, "ContributorBusinessName/BusinessNameLine1")
        value = text(contributor, "TotalContributionsAmt")
        require(name == value == "RESTRICTED", f"Review updated Schedule B {oid}")
        # These annual outgoing amounts are separate from incoming grants.
        outgoing = element(p["IRS990ScheduleI"]) if "IRS990ScheduleI" in p else ET.Element("empty")
        fellowship = outgoing.find("GrantsOtherAsstToIndivInUSGrp[GrantTypeTxt='FELLOWSHIP GRANT']")
        organizations = outgoing.findall("RecipientTable")
        listed = sum(integer(text(g, "CashGrantAmt")) for g in organizations)
        total = text(face, "GrantsToDomesticOrgsGrp/TotalAmt")
        rows.append(dict(year=f["tax_year"], object_id=oid, filer=f["filer"], ein=f["ein"],
                         address=joined(evidence.headers[oid], "Filer/USAddress"),
                         accounting=accounting(evidence, oid), contributions=int(amount),
                         cumulative_gifts=int(text(gifts, "TotalAmt")), cumulative_investment_income=income,
                         cumulative_total_support=int(support), public_support=text(a, "PublicSupportTotal170Amt"),
                         receivable_end=text(face, "PledgesAndGrantsReceivableGrp/EOYAmt"),
                         ScheduleB_name=name, ScheduleB_amount=value,
                         outgoing_fellowship_expense=text(face, "ExpenseAmt"),
                         outgoing_grants_in_expense=text(face, "GrantAmt"),
                         outgoing_individual_fellowship_count=text(fellowship, "RecipientCnt"),
                         outgoing_individual_fellowship_dollars=text(fellowship, "CashGrantAmt"),
                         outgoing_organizations_on_I=len(organizations) if organizations else "",
                         outgoing_organization_dollars_on_I=listed if organizations else "",
                         outgoing_organization_total_on_990=total,
                         outgoing_unallocated=integer(total)-listed if total else "",
                         schedule_A_lines=evidence.lines(oid, "IRS990ScheduleA"),
                         schedule_B_lines=evidence.lines(oid, "IRS990ScheduleB"),
                         schedule_I_lines=evidence.lines(oid, "IRS990ScheduleI"),
                         irs_zip_url=f["irs_zip_url"], member=f["member"]))
    rows.sort(key=lambda row: row["year"])
    require([row["year"] for row in rows] == ["2022", "2023", "2024"], "Recipient years")
    for i, row in enumerate(rows, 1):
        require(sum(y["contributions"] for y in rows[:i]) == row["cumulative_gifts"],
                "Cumulative gifts mismatch")
    return rows


def classify(form, indicator, count, grants):
    if form == "990PF":
        return "Private foundation"
    require(form == "990", "Unexpected return type")
    if indicator in TRUE and integer(count) > 0 and integer(grants) > 0:
        return SPONSOR
    return "Other Form 990 filer"


def panel(evidence, makers):
    # Group by complete fiscal period and form. A short second period stays separate.
    periods = defaultdict(list)
    for oid, f in evidence.filings.items():
        # Older records for the same EIN can be present solely as exclusion checks.
        eligible = "2022" <= f["period_end"][:4] <= "2024" or "2022" <= f["tax_year"] <= "2024"
        if f["ein"] in makers and eligible:
            begin = text(evidence.headers[oid], "TaxPeriodBeginDt")
            periods[f["ein"], f["form"], begin, f["period_end"]].append(oid)
    coverage = {}
    for (ein, form, begin, end), ids in sorted(periods.items()):
        amended = [i for i in ids if evidence.field(i, "AmendedReturnInd") in TRUE]
        require(len(ids) == 1 or (len(ids) == 2 and len(amended) == 1),
                f"Review apparent duplicate periods {ids}")
        active = amended[0] if amended else ids[0]
        for oid in ids:
            f = evidence.filings[oid]
            ind = evidence.field(oid, "DonorAdvisedFundInd")
            d = evidence.parts[oid].get("IRS990ScheduleD")
            schedule = element(d) if d else None
            count = text(schedule, "DonorAdvisedFundsHeldCnt")
            grants = text(schedule, "DonorAdvisedFundsGrantsAmt")
            tax = f["tax_year"]
            counts = evidence.members[oid]
            by_end, by_tax = "2022" <= end[:4] <= "2024", "2022" <= tax <= "2024"
            selection = ("superseded" if oid != active else "both" if by_end and by_tax else
                         "period end only" if by_end else "TaxYr only")
            coverage[oid] = dict(object_id=oid, ein=ein, filer=f["filer"], form=form,
                tax_year=tax, begin=begin, end=end, basis=accounting(evidence, oid),
                amendment=evidence.field(oid, "AmendedReturnInd"),
                effective="yes" if oid == active else "superseded",
                selection=selection, period_end_set=yes(oid == active and by_end),
                tax_year_set=yes(oid == active and by_tax),
                horizon_lines=0, horizon_dollars=0,
                schedule_I=int(counts["schedule_I"]), PF_paid=int(counts["PF_paid"]),
                PF_future=int(counts["PF_future"]),
                payer_class=classify(form, ind, count, grants),
                donor_advised_indicator=ind, scheduleD_DAF_count=count, scheduleD_DAF_grants=grants,
                scheduleD_other_count=text(schedule, "FundsAndOtherAccountsHeldCnt"),
                scheduleD_other_grants=text(schedule, "FundsAndOtherAccountsGrantsAmt"),
                header_lines=evidence.lines(oid, "ReturnHeader"),
                amendment_line=evidence.lines(oid, "AmendedReturnInd"),
                initial_if_cited=evidence.field(oid, "InitialReturnInd"),
                formation_year_if_cited=evidence.field(oid, "FormationYr"),
                prior_year_grants_if_cited=evidence.field(oid, "PYGrantsAndSimilarPaidAmt"),
                index_status=f["index_status"], irs_zip_url=f["irs_zip_url"], member=f["member"])
    require({v["ein"] for v in coverage.values()} == makers, "Missing grantmaker")
    return coverage


def supported_identity(values, streets, mission):
    if values["recipient_ein"]:
        require(values["recipient_ein"] == HORIZON, "Conflicting recipient EIN")
        return "filed EIN"
    name = normalized(values["recipient_name"])
    street = address_key(values["street"])
    require(values["state"].upper() == "DC" and values["zip"][:5] in {"20009", "20036"} and
            street and (street in streets or street + "FL2" in streets),
            f"Review recipient street {street}")
    if name == LEGAL:
        return "exact name and confirmed street"
    require(name == VARIANT and street == "1201CONNECTICUTAVENW200H" and
            values["purpose"] and normalized(values["purpose"]) in normalized(mission),
            "Unsupported name variant")
    return "OF variant, confirmed street and mission"


def grant_lines(evidence, coverage, own):
    candidates = [(oid, key, values) for oid in coverage for key, values in evidence.grant_groups(oid)
                  if name_hit(values["recipient_name"], values["recipient_ein"])]
    streets = {}
    for row in own:
        oid = row["object_id"]
        street = text(evidence.headers[oid], "Filer/USAddress/AddressLine1Txt")
        streets.setdefault(address_key(street), (oid, "ReturnHeader"))
    for oid, key, v in candidates:
        if v["recipient_ein"] == HORIZON:
            streets.setdefault(address_key(v["street"]), (oid, key))
    mission = evidence.field(own[1]["object_id"], "ActivityOrMissionDesc")
    rows, sponsors = [], []
    for oid, key, v in candidates:
        period, f = coverage[oid], evidence.filings[oid]
        group, ordinal = grant_id(key)
        require(group != FUTURE and period["effective"] == "yes", f"Not paid or superseded {oid}")
        require(group != SCHEDULE_I or v["recipient_ein"] == HORIZON, "Check Schedule I EIN")
        require(integer(v["noncash"]) == 0, f"Review noncash assistance {oid}")
        amount = int(v["cash"])
        period["horizon_lines"] += 1
        period["horizon_dollars"] += amount
        identity = supported_identity(v, streets, mission)
        support_id, support_element = oid, key
        if not v["recipient_ein"]:
            street = address_key(v["street"])
            support_id, support_element = streets.get(street) or streets[street + "FL2"]
        lines = evidence.lines(oid, key)
        sponsor = period["payer_class"] == SPONSOR
        cit = evidence.citations[oid][key]
        row = dict(payer_name=period["filer"], payer_ein=period["ein"], payer_class=period["payer_class"],
                   amount_usd=amount, period_end_set=period["period_end_set"], tax_year_set=period["tax_year_set"],
                   period_begin=period["begin"], period_end=period["end"], tax_year=period["tax_year"],
                   form=period["form"], accounting=period["basis"], doing_business_as=evidence.field(oid, "DoingBusinessAsName"),
                   recipient_name=v["recipient_name"], recipient_ein=v["recipient_ein"], address=v["address"],
                   recipient_status=v["status"], identity=identity, purpose=v["purpose"],
                   identity_source_id=support_id, identity_element=support_element,
                   mission_source_id=own[1]["object_id"] if normalized(v["recipient_name"]) == VARIANT else "",
                   noncash_as_filed=v["noncash"], account_link="not identified on this line" if sponsor else "",
                   object_id=oid, xml_group=group.rsplit("/", 1)[-1], group_ordinal=ordinal, element=key,
                   xml_lines=lines, irs_zip_url=f["irs_zip_url"], member=f["member"], fragment_sha256=cit["sha256"])
        rows.append(row)
        if sponsor:
            require(not any(re.search("donor|advis|account", n.tag, re.I)
                            for n in element(evidence.parts[oid][key]).iter()), "Review new account field")
            sponsors.append(dict(payer_name=period["filer"], payer_ein=period["ein"], period_end=period["end"],
                    tax_year=period["tax_year"], period_end_set=period["period_end_set"],
                    tax_year_set=period["tax_year_set"], amount_usd=amount,
                    object_id=oid, grant_lines=lines, indicator=period["donor_advised_indicator"],
                    indicator_line=evidence.lines(oid, "DonorAdvisedFundInd"),
                    scheduleD_DAF_count=period["scheduleD_DAF_count"],
                    scheduleD_DAF_grants=period["scheduleD_DAF_grants"],
                    scheduleD_other_count=period["scheduleD_other_count"],
                    scheduleD_other_grants=period["scheduleD_other_grants"],
                    form990_total_grants=evidence.field(oid, "CYGrantsAndSimilarPaidAmt"),
                    scheduleD_lines=evidence.lines(oid, "IRS990ScheduleD"),
                    scheduleI_notes_lines=evidence.lines(oid, NOTES), account_link=row["account_link"],
                    irs_zip_url=f["irs_zip_url"], member=f["member"]))
    keyed(rows, "object_id", "xml_group", "group_ordinal")
    rows.sort(key=lambda row: (row["period_end_set"] != "yes", -row["amount_usd"], row["object_id"]))
    sponsors.sort(key=lambda row: (row["period_end_set"] != "yes", -row["amount_usd"], row["object_id"]))
    return rows, sponsors


def screen_candidates(screen):
    """Reproduce the original excluded-record selection on the frozen row order."""
    groups, rest = {}, []
    for line, row in enumerate(screen, 2):
        require(str(line) == row["raw_csv_line"], "Candidate order changed")
        if name_hit(row["recipient_name"], row["recipient_ein"]):
            groups[line] = "included"
        elif integer(row["grant_amount"]) >= 500000:
            groups[line] = "large"
        elif row["recipient_zip"][:5] in {"20009", "20036"} or "GOVERNMENT AFFAIRS" in normalized(row["recipient_name"]):
            groups[line] = "near"
        else:
            rest.append(line)
    for line in random.Random(43220261220).sample(rest, 32):
        groups[line] = "random"
    for line, row in enumerate(screen, 2):
        require(groups.get(line, "screen only") == row["check"], f"Candidate classification {line}")
    return {row["ein"] for row in screen if row["check"] == "included"}


def aligns(row, key, values):
    group = SCHEDULE_I if row["schedule"] == "I" else PAID
    return (grant_id(key)[0] == group and
            normalized(values["recipient_name"]) == normalized(row["recipient_name"]) and
            values["recipient_ein"] == row["recipient_ein"] and
            integer(values["cash"]) == integer(row["cash_amount"]) and
            integer(values["noncash"]) == integer(row["noncash_amount"]) and
            integer(values["cash"]) + integer(values["noncash"]) == integer(row["grant_amount"]) and
            all(normalized(values[k]) == normalized(row["recipient_" + k]) for k in ("city", "state", "zip")))


def check_screen(evidence, screen, grants):
    exclusions, included, used = [], set(), set()
    for row in screen:
        check, oid, line = row["check"], row["object_id"], row["raw_csv_line"]
        if check == "screen only":
            continue
        filing = evidence.filings[oid]
        require((row["ein"], row["tax_year"]) == (filing["ein"], filing["tax_year"]), f"Filer {line}")
        matches = [(k, v) for k, v in evidence.grant_groups(oid) if aligns(row, k, v)]
        require(matches, f"No original for screen line {line}")
        exact = [(k, v) for k, v in matches if normalized(v["purpose"]) == normalized(row["grant_purpose"])]
        if exact:
            matches = exact
        else:
            require(row["recipient_name"] == "Horizon Government Affairs LLC" and len(matches) == 1,
                    f"Unexpected purpose difference {line}")
        for key, v in matches:
            require((oid, key) not in used, f"Repeated citation {oid} {key}")
            used.add((oid, key))
            require(name_hit(v["recipient_name"], v["recipient_ein"]) == (check == "included"),
                    f"Review screen line {line}")
        if check == "included":
            require(len(matches) == 1, f"Ambiguous inclusion {line}")
            included.add((oid, matches[0][0]))
            continue
        distinct = {tuple(v.items()) for _, v in matches}
        require(len(distinct) == 1, f"Conflicting original rows for {line}")
        v = matches[0][1]
        exclusions.append(dict(raw_csv_line=line, check=check, reason=row["reason"], object_id=oid,
            filer=filing["filer"], ein=filing["ein"], recipient_name=v["recipient_name"],
            recipient_ein=v["recipient_ein"], address=v["address"], cash_or_PF_paid=v["cash"],
            noncash=v["noncash"], xml_purpose=v["purpose"], locator_purpose=row["grant_purpose"],
            purpose_conflict=yes(not exact), matching_positions=len(matches),
            elements=" | ".join(k for k, _ in matches),
            xml_lines=" | ".join(evidence.lines(oid, k) for k, _ in matches),
            irs_zip_url=filing["irs_zip_url"], member=filing["member"]))
    require(included == {(g["object_id"], g["element"]) for g in grants if g["period_end_set"] == "yes"},
            "The original screen and period-end selection differ")
    expected = {(oid, key) for oid in evidence.parts for key, _ in evidence.grant_groups(oid)}
    require(expected == used | {(row["object_id"], row["element"]) for row in grants},
            "Unaccounted cited grant or exclusion")
    return exclusions


def aggregate(rows):
    sponsors = [row for row in rows if row["payer_class"] == SPONSOR]
    total = sum(row["amount_usd"] for row in rows)
    subtotal = sum(row["amount_usd"] for row in sponsors)
    return dict(lines=len(rows), filers=len({r["payer_ein"] for r in rows}), dollars=total,
                sponsor_lines=len(sponsors), sponsor_dollars=subtotal,
                sponsor_pct_of_subset=f"{100 * subtotal / total:.6f}" if total else "")


def compare(coverage, grants):
    comparisons, details = [], []
    for field, flag in DATES.items():
        active = [row for row in coverage.values() if row[flag] == "yes"]
        rows = [g for g in grants if g[flag] == "yes"]
        totals = aggregate(rows)
        require(totals["dollars"] == sum(row["horizon_dollars"] for row in active), "Period totals")
        name = field + "_2022_2024"
        counts = {label: sum(row[label] for row in active) for label in GROUPS.values()}
        comparisons.append(dict(selection=name, effective_returns=len(active),
            grantmakers=totals["filers"], grant_lines=totals["lines"], dollars=totals["dollars"],
            sponsor_count=len({r["payer_ein"] for r in rows if r["payer_class"] == SPONSOR}),
            sponsor_lines=totals["sponsor_lines"], sponsor_dollars=totals["sponsor_dollars"],
            sponsor_pct=totals["sponsor_pct_of_subset"], **counts))
        groups = [("all", "all", rows)]
        for scale in ("tax_year", "period_end", "accounting", "form", "payer_class",
                      "payer_name", "identity", "period_end_year"):
            buckets = defaultdict(list)
            for g in rows:
                bucket = g["period_end"][:4] if scale == "period_end_year" else g[scale]
                buckets[bucket].append(g)
            groups.extend((scale, key, buckets[key]) for key in sorted(buckets))
        for title, test in (
            ("EIN only", lambda g: g["recipient_ein"] == HORIZON),
            ("exact legal name", lambda g: normalized(g["recipient_name"]) == LEGAL),
            ("exact name or EIN", lambda g: normalized(g["recipient_name"]) == LEGAL or g["recipient_ein"] == HORIZON),
            ("sponsors reporting grants in both columns", lambda g: g["payer_class"] == SPONSOR
                and integer(coverage[g["object_id"]]["scheduleD_other_grants"]) > 0),
            ("sponsors without a positive other-account grant amount", lambda g: g["payer_class"] == SPONSOR
                and integer(coverage[g["object_id"]]["scheduleD_other_grants"]) == 0)):
            groups.append(("sensitivity", title, [g for g in rows if test(g)]))
        for scale, category, subset in groups:
            details.append(dict(universe=name, returns_in_universe=len(active), scale=scale,
                                category=category, **aggregate(subset)))
    return comparisons, details


def maker_totals(coverage, grants):
    def totals(items, flag):
        selected = [row for row in items if row[flag] == "yes"]
        return len(selected), sum(row["amount_usd"] for row in selected)
    results = []
    for ein in sorted({row["ein"] for row in coverage.values()}):
        items = [row for row in grants if row["payer_ein"] == ein]
        names = {row["payer_name"] for row in items}
        classes = {row["payer_class"] for row in items}
        require(len(classes) == 1 and len(names) == 1, f"Review filer names and classes for {ein}")
        p_count, p_amt = totals(items, "period_end_set")
        t_count, t_amt = totals(items, "tax_year_set")
        results.append(dict(payer_name=items[0]["payer_name"], payer_ein=ein,
                            payer_class=items[0]["payer_class"], period_end_lines=p_count,
                            period_end_dollars=p_amt, tax_year_lines=t_count, tax_year_dollars=t_amt,
                            difference_dollars=t_amt - p_amt,
                            grant_object_ids=" | ".join(g["object_id"] for g in items)))
    return sorted(results, key=lambda row: (-row["period_end_dollars"], row["payer_ein"]))


def recalculate(originals=None):
    evidence = Evidence(originals)
    screen = table(SOURCES / "screen.tsv")
    issuers = screen_candidates(screen)
    own = recipient_returns(evidence)
    coverage = panel(evidence, issuers)
    grants, sponsors = grant_lines(evidence, coverage, own)
    exclusions = check_screen(evidence, screen, grants)
    comparisons, breakdowns = compare(coverage, grants)
    return dict(comparisons=comparisons, grantmakers=maker_totals(coverage, grants),
                grant_lines=grants, sponsors=sponsors, coverage=list(coverage.values()),
                breakdowns=breakdowns, horizon=own, exclusions=exclusions)


def compare_file(path, rows):
    expected = encode(rows)
    require(path.read_bytes() == expected, f"Recalculation differs from {path.name}")
    return expected


def summary(result):
    for row in result["comparisons"]:
        print(f"{row['selection']}   {row['effective_returns']} returns   "
              f"{row['grantmakers']} grantmakers   {row['grant_lines']} lines   USD {row['dollars']:,}")
        print(f"  {row['sponsor_count']} sponsors   {row['sponsor_lines']} lines   "
              f"USD {row['sponsor_dollars']:,}   {row['sponsor_pct']}% of selected grant dollars")
    print("The selections overlap. The filings do not identify individual source accounts.")
    print("Horizon contributions, separate calendar-year total   "
          f"USD {sum(row['contributions'] for row in result['horizon']):,}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--originals", type=Path, metavar="DIR",
                     help="Check the complete set of local XMLs or IRS ZIPs. With --show a single file also works.")
    request = cli.add_mutually_exclusive_group()
    request.add_argument("--show", nargs=2, metavar=("OBJECT_ID", "ELEMENT"),
                         help="Print one exact XML passage. Choose the element in sources/citations.tsv or context.tsv.")
    request.add_argument("--table", choices=TABLES, help="Print a recalculated TSV instead of the summary.")
    args = cli.parse_args()
    count = manifest()
    if args.show:
        oid, key = args.show
        Evidence(args.originals, one=oid).show(oid, key)
        return
    if args.originals:
        require(args.originals.is_dir(), "For a full replay, supply the directory of original returns")
    result = recalculate(args.originals)
    tables = {key: compare_file(HOME / (key + ".tsv"), result[key]) for key in TABLES}
    if args.table:
        sys.stdout.buffer.write(tables[args.table])
        return
    mode = "99 complete XMLs and full grant-group search" if args.originals else "included passages and coverage counts"
    print(f"Matched {count} file hashes and {len(tables)} recalculated tables using {mode}.")
    summary(result)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, zipfile.BadZipFile, ET.ParseError) as exc:
        sys.exit(f"Stopped: {exc}")
