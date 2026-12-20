"""Turn the raw What a Waste 3.0 file into the results tables and the dashboard data.

Run from anywhere:  python src/build.py
"""
import json

import pandas as pd

import worldbank as wb

FILE = wb.RAW / "what_a_waste_3_country.xlsx"
REGION = {"Sub-Saharan Africa": "SSF", "S. Asia": "SAS", "E. Asia & Pacific": "EAS", "L. Amer. & the Caribbean": "LCN",
          "Eur. & Cent. Asia": "ECS", "Mid. East & N. Africa": "MEA", "N. Amer.": "NAC"}
GROUPS = {"LIC": "Low income", "LMIC": "Lower middle income", "UMIC": "Upper middle income", "HIC": "High income"}
KINDS = {"food": "food_organic_waste", "paper": "paper_cardboard", "plastic": "plastic", "glass": "glass", "metal": "metal", "textiles": "textile_waste"}


def load():
    """One row per country, with plain column names and shares as percentages."""
    raw = pd.read_excel(FILE, sheet_name="Country dataset", header=1, keep_default_na=False, na_values=[""]).set_index("iso3c")
    def number(name):
        return pd.to_numeric(raw[name], errors="coerce")
    table = pd.DataFrame({
        "country": raw["country_name"].str.strip(), "region": raw["region_id"].map(REGION), "group": raw["income_id_2022"],
        "year": number("msw_total_msw_generation_year"), "kg": number("msw_total_msw_generated_kg_per_cap_per_day"),
        "income": number("gdp") / number("population_number_of_people"), "uncollected": 100 * number("waste_uncollected_percent"),
    })
    for key, name in KINDS.items():
        table[key] = 100 * number(f"composition_msw_{name}_percent")
    whole = table["food"].notna() & table["paper"].notna() & table["plastic"].notna()
    table["else"] = (100 - table[list(KINDS)].sum(axis=1)).where(whole)
    return table


def counted(table):
    """Countries with a real waste figure. Zero with no year means no data."""
    return table[(table["kg"] > 0) & table["year"].notna()]


def main():
    """Build everything."""
    table = load()
    kept = counted(table)
    middle = kept.groupby("group")["kg"].median()
    food = table.groupby("group")["food"].median()
    both, left = kept.dropna(subset=["income"]), table["uncollected"].dropna()
    odd = kept[~kept["group"].isin(GROUPS)]
    head = {
        "countries": len(kept), "missing": len(table) - len(kept), "oldest": int(kept["year"].min()), "newest": int(kept["year"].max()),
        "high": round(float(middle["HIC"]), 1), "low": round(float(middle["LIC"]), 1), "times": round(float(middle["HIC"] / middle["LIC"])),
        "link": round(float(both["income"].corr(both["kg"], method="spearman")), 2), "link_n": len(both),
        "food_low": round(float(food["LIC"])), "food_high": round(float(food["HIC"])),
        "kenya": round(float(table.loc["KEN", "kg"]), 2), "uganda": round(float(table.loc["UGA", "kg"]), 2), "kenya_left": round(float(table.loc["KEN", "uncollected"])),
        "left_n": len(left), "left_third": int((left >= 100 / 3).sum()), "odd": " and ".join(odd["country"]),
    }
    digits = {"kg": 3, "income": 0} | dict.fromkeys(["uncollected", *KINDS, "else"], 1)
    wb.write_table("waste_by_country", table.round(digits).astype({"year": "Int64"}).rename_axis("code").reset_index())
    wb.write_json(wb.ROOT / "results" / "headline.json", head)
    mixed = table.dropna(subset=["else"])
    wb.write_dashboard({
        "goal": 12, "head": head, "regions": {c: {"name": n} for c, n in wb.REGIONS.items() if c != "WLD"},
        "countries": {c: {"name": r["country"], "region": r["region"]} for c, r in table.iterrows()},
        "waste": {c: [int(r["year"]), round(r["kg"], 3), None if pd.isna(r["income"]) else round(r["income"])] for c, r in kept.iterrows()},
        "groups": [[name, round(float(middle[g]), 2), int((kept["group"] == g).sum())] for g, name in GROUPS.items()],
        "mix": {c: [None if pd.isna(r[k]) else round(float(r[k]), 1) for k in [*KINDS, "else"]] for c, r in mixed.iterrows()},
        "left": {c: round(float(v), 1) for c, v in left.items()},
    })
    print(json.dumps(head, indent=2))
    return table


if __name__ == "__main__":
    main()
