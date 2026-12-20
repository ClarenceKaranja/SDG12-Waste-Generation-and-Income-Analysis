"""Check the published figures against the raw file, without using build.py or pandas.

Run:  python src/check.py
"""
import re
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile

from checklib import ROOT, claims, expect, finish, headline, opening

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
LINK = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def read_sheet(path, title):
    """Return {country code: {column: text}} from one sheet of an Excel file, using only the standard library."""
    with zipfile.ZipFile(path) as z:
        words = ["".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS)]
        sheet = next(s.get(LINK) for s in ET.fromstring(z.read("xl/workbook.xml")).iter(f"{{{NS['m']}}}sheet") if s.get("name") == title)
        target = next(r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")) if r.get("Id") == sheet)
        rows = ET.fromstring(z.read("xl/" + target.removeprefix("/xl/"))).iter(f"{{{NS['m']}}}row")
        cells = []
        for row in rows:
            line = {}
            for c in row.findall("m:c", NS):
                v = c.find("m:v", NS)
                if v is not None and v.text:
                    line[re.match(r"[A-Z]+", c.get("r")).group()] = words[int(v.text)] if c.get("t") == "s" else v.text
            cells.append(line)
    names = cells[1]
    return {row["A"]: {names[k]: v for k, v in row.items() if k in names} for row in cells[2:] if "A" in row}


def ranks(values):
    """Average ranks, so ties share a rank."""
    order = sorted(values)
    return [order.index(v) + (order.count(v) + 1) / 2 for v in values]


def main():
    """Run every check."""
    head, data = opening()
    raw = read_sheet(ROOT / data["sources"][0]["file"], "Country dataset")

    def number(code, name):
        try:
            return float(raw[code][name])
        except (KeyError, ValueError):
            return None

    kg = {c: number(c, "msw_total_msw_generated_kg_per_cap_per_day") for c in raw}
    year = {c: number(c, "msw_total_msw_generation_year") for c in raw}
    kept = {c: v for c, v in kg.items() if v and year[c]}
    people = {c: number(c, "population_number_of_people") for c in raw}
    income = {c: number(c, "gdp") / people[c] for c in kept if number(c, "gdp") and people[c]}
    tonnes = {c: number(c, "msw_total_msw_generated_tonnes_year") for c in kept}
    expect(all(abs(tonnes[c] * 1000 / people[c] / 365 - v) < 0.02 for c, v in kept.items() if tonnes[c] and people[c]), "waste per person agrees with tonnes and population")
    expect(set(data["waste"]) == set(kept) and all(abs(data["waste"][c][1] - v) < 0.000501 and data["waste"][c][0] == year[c] for c, v in kept.items()), "waste figures match the raw file")
    expect(all((data["waste"][c][2] is None) == (c not in income) and (c not in income or abs(data["waste"][c][2] - income[c]) < 0.501) for c in kept), "income figures match the raw file")
    parts = ["food_organic_waste", "paper_cardboard", "plastic", "glass", "metal", "textile_waste"]
    mix = {c: [number(c, f"composition_msw_{p}_percent") for p in parts] for c in data["mix"]}
    expect(len(mix) > 150 and all(all((a is None) == (b is None) and (b is None or abs(a - 100 * b) < 0.0501) for a, b in zip(data["mix"][c], m)) and abs(sum(v or 0 for v in data["mix"][c]) - 100) < 0.5 for c, m in mix.items()), "every bin adds up to 100% and matches the raw file")
    left = {c: 100 * number(c, "waste_uncollected_percent") for c in raw if number(c, "waste_uncollected_percent") is not None}
    expect(set(left) == set(data["left"]) and all(abs(data["left"][c] - v) < 0.0501 for c, v in left.items()), "uncollected waste matches the raw file")

    group = {c: raw[c].get("income_id_2022") for c in raw}
    middle = {g: statistics.median(v for c, v in kept.items() if group[c] == g) for g in ("LIC", "LMIC", "UMIC", "HIC")}
    expect(all(abs(shown - middle[g]) < 0.00501 for (_, shown, _), g in zip(data["groups"], middle)), "income group figures match")
    food = {g: statistics.median(100 * number(c, "composition_msw_food_organic_waste_percent") for c in raw if group[c] == g and number(c, "composition_msw_food_organic_waste_percent") is not None) for g in ("LIC", "HIC")}
    a, b = ranks([income[c] for c in income]), ranks([kept[c] for c in income])
    ma, mb = statistics.mean(a), statistics.mean(b)
    rho = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    expect(head.pop("odd") == " and ".join(raw[c]["country_name"].strip() for c in kept if group[c] not in middle), "countries without an income group are named correctly")
    headline(head, {
        "countries": len(kept), "missing": len(raw) - len(kept), "oldest": min(year[c] for c in kept), "newest": max(year[c] for c in kept),
        "high": middle["HIC"], "low": middle["LIC"], "times": middle["HIC"] / middle["LIC"], "link": rho, "link_n": len(income),
        "food_low": food["LIC"], "food_high": food["HIC"], "kenya": kg["KEN"], "uganda": kg["UGA"], "kenya_left": left["KEN"],
        "left_n": len(left), "left_third": sum(v >= 100 / 3 for v in left.values()),
    }, dict.fromkeys(("times", "food_low", "food_high", "kenya_left"), 0.5001) | dict.fromkeys(("link", "kenya", "uganda"), 0.00501))
    claims(f"The typical high-income country makes {head['high']} kg of rubbish per person a day, about {head['times']} times the {head['low']} kg in the typical low-income country.")
    return finish()


if __name__ == "__main__":
    sys.exit(main())
