# SDG 12: Who throws away the most, rich countries or poor ones?

An interactive dashboard on how much rubbish people make, what is in it and how much is never collected. Part of a series with one project for each Sustainable Development Goal.

**Finding.** Rich ones, per person. The typical high-income country makes 1.5 kg of rubbish per person a day, about 4 times the 0.4 kg in the typical low-income country.

![Two charts. Left: rubbish per person a day against income per person, by country, rising with income. Right: rubbish per person a day in the typical country of each income group, from low to high.](results/waste_and_income.png)

## Open the dashboard

Download the project and open `dashboard/index.html` in a browser. It needs no server and no internet connection. You can:

- guess how much of Kenya's rubbish is never collected, then check
- see rubbish per person against income for every country
- compare what two countries throw away
- see where rubbish is left uncollected

## Problem

SDG 12 asks the world to waste less. This project looks at who makes the most rubbish, what it is made of and what happens when nobody collects it.

## Key findings

- The typical high-income country makes 1.5 kg of rubbish per person a day, against 0.4 kg in the typical low-income country.
- Rubbish per person rises closely with income (rank correlation 0.84 across 197 countries and territories).
- Food makes up 57% of rubbish in the typical low-income country and 31% in the typical high-income country.
- In Kenya, 32 of every 100 kg of rubbish are never collected.
- Of 80 countries with a figure, 29 leave at least a third of their rubbish uncollected.

## Data and ethics

| Series | Code | Original source |
|---|---|---|
| Municipal waste per person, kg a day | `msw_total_msw_generated_kg_per_cap_per_day` | World Bank, What a Waste 3.0 |
| Income (GDP) and population in the same year | `gdp, population_number_of_people` | World Bank, What a Waste 3.0 |
| What waste is made of, % by weight | `composition_msw_*` | World Bank, What a Waste 3.0 |
| Waste never collected, % by weight | `waste_uncollected_percent` | World Bank, What a Waste 3.0 |

Licence: CC BY 4.0, as stated in the file itself. © March 2026 World Bank Group. Download date, web address and checksum for each file are in [`data/sources.json`](data/sources.json).

The data are national and regional figures, with no personal information. Limits to keep in mind:

- Countries measure rubbish in different ways. Some estimate what homes throw away, and others weigh only what arrives at a dump. Very low figures may simply be rubbish that was not counted.
- Compare groups of countries rather than neighbours. Kenya's figure is 0.18 kg and Uganda's is 0.62 kg, and a gap that wide may come from how each was measured.
- Some small islands have high figures partly because visitors' rubbish is divided among few residents.
- The figures cover rubbish from homes, shops and offices. Building, farm and factory waste is left out.
- 16 countries and territories have no figure and are left out. The source file shows some of them as zero.
- The World Bank publishes its own projections to 2050. This page does not repeat them, because one figure for each country is not enough to test a forecast.

## Methods

1. **Countries kept.** Those with a waste figure above zero and a year for it. The file shows zero for some countries with no data.
2. **Typical country.** The median of each 2022 income group in the file. Venezuela, RB has no 2022 group in the file and is left out of the groups.
3. **Income per person.** GDP divided by population, in current US dollars for the year of the waste figure.
4. **Link.** Spearman rank correlation between income per person and waste per person.
5. **No forecast.** There is one figure for each country, so none can be tested.

## Reproduce it

Python 3.13.

```
pip install -r requirements.txt
python src/build.py
python src/check.py
```

`build.py` rebuilds every table and the dashboard data from the files in `data/raw`. `check.py` recalculates the published figures with separate code and confirms they match. To refresh the data, run `python src/download_data.py` first; newer files will change the results. [`notebooks/main.ipynb`](notebooks/main.ipynb) walks through the analysis.

## Future improvements

- Add city figures from the same source.
- Compare with national waste surveys for Kenya.

Author: Clarence Karanja
