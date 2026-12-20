/* SDG 12 dashboard. Every figure shown comes from data.js, which src/build.py writes. */
(function () {
  "use strict";
  const { el, scatter, bars, countryList, guess, dates } = window.SDGKit;
  const D = window.SDG_DATA, H = D.head;
  const $ = (id) => document.getElementById(id);
  const names = Object.fromEntries(Object.entries(D.regions).map(([k, r]) => [k, r.name]));
  const dollars = (v) => `$${v.toLocaleString("en-GB")}`;

  guess({ shape: "M7 2h6l-1.500 4c4 2 6 6 6 9.500c0 3.500-2 4.500-7.500 4.500s-7.500-1-7.500-4.500c0-3.500 2-7.500 6-9.500Z", size: [20, 24], columns: 20, truth: H.kenya_left, near: 4,
    reveal: [`It is about ${H.kenya_left} of 100.`, "Bags nobody collects are often burned, buried or dumped nearby."] });

  /* Income against rubbish */
  const dots = Object.entries(D.waste).filter(([, w]) => w[2] !== null).map(([id, [year, kg, income]]) => ({ id, year, name: D.countries[id].name, x: income, y: kg, colour: D.countries[id].region === "SSF" ? "var(--c2)" : "var(--c1)" }));
  const country = $("country");
  countryList(country, D.countries, names, (id) => dots.some((p) => p.id === id));
  const plot = scatter($("scatter"), { points: dots, chosen: "KEN", log: true, x: [300, 350000], y: [0.045, 6], xTicks: [500, 2000, 10000, 50000, 200000], xTicksSmall: [1000, 10000, 100000], yTicks: [0.05, 0.1, 0.2, 0.5, 1, 2, 5],
    xTick: (t) => (t >= 1000 ? `$${t / 1000}k` : `$${t}`), yTick: (t) => `${t} kg`, xName: "Income per person (up: rubbish per person a day)", key: [["Sub-Saharan Africa", "var(--c2)"], ["Other places", "var(--c1)"]],
    describe: (p) => `${p.y.toFixed(2)} kg of rubbish per person a day, with income of ${dollars(p.x)} per person, in ${p.year}.`,
    columns: [["Country", (p) => p.name], ["Year", (p) => p.year], ["Rubbish, kg per person a day", (p) => p.y.toFixed(2)], ["Income per person", (p) => dollars(p.x)]],
    label: "Rubbish per person a day against income per person, by country. Both scales grow by multiples.", onPick: (id) => { country.value = id; plot.update({ chosen: id }); } });
  country.value = "KEN"; country.addEventListener("change", () => plot.update({ chosen: country.value }));

  bars($("groups"), { rows: D.groups.map(([name, kg, n]) => ({ name: `${name} (${n} places)`, values: [{ value: kg, text: `${kg.toFixed(2)} kg`, colour: "var(--c1)" }] })) });

  /* What is in the bin */
  const first = $("first"), second = $("second");
  for (const s of [first, second]) countryList(s, D.countries, names, (id) => id in D.mix);
  function mix() {
    const ids = [...new Set([first.value, second.value])];
    bars($("mix"), { max: 100, rows: ["Food", "Paper and card", "Plastic", "Glass", "Metal", "Textiles", "Everything else"].map((name, k) => ({ name,
      values: ids.map((id, i) => { const v = D.mix[id][k]; return { value: Math.max(0, v || 0), text: `${v === null ? "not listed," : `${Math.abs(v).toFixed(1)}%`} ${D.countries[id].name}`, colour: i ? "var(--c2)" : "var(--c1)" }; }) })) });
  }
  first.value = "KEN"; second.value = "USA";
  first.addEventListener("change", mix); second.addEventListener("change", mix); mix();

  /* Never collected */
  const region = $("region");
  for (const r of ["SSF", "MEA", "SAS", "EAS", "LCN", "ECS", "NAC"]) if (Object.keys(D.left).some((id) => D.countries[id].region === r)) region.append(el("option", { value: r }, names[r]));
  const left = () => bars($("left"), { max: 100, rows: Object.entries(D.left).filter(([id]) => D.countries[id].region === region.value).sort((a, b) => b[1] - a[1])
    .map(([id, v]) => ({ name: D.countries[id].name, strong: id === "KEN", values: [{ value: v, text: `${v.toFixed(1)}%`, colour: "var(--c4)" }] })) });
  region.addEventListener("change", left); left();

  $("dates").textContent = dates(D.sources);
})();
