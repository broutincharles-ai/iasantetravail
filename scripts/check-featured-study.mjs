// Check the OccupationalHealthBench Employeur figures quoted on both homepages against the public per-scenario table, and build its CSV.
import { readFile, writeFile } from "node:fs/promises";
import assert from "node:assert/strict";

const directory = "benchmark/employeur/";
const study = await readFile(directory + "index.html", "utf8");
const table = study.match(/<table id="carte-cas"[\s\S]+?<\/table>/)?.[0];
assert.ok(table, "Public case table is missing");
const models = Array.from(table.matchAll(/<th scope="col" title="([^"]+)"/g), m => m[1]).slice(0, 5);
const groups = Array.from(table.matchAll(/<tbody>([\s\S]*?)<\/tbody>/g), m =>
  Array.from(m[1].matchAll(/<span class="emp-id">(E\d+)<\/span>(.*?)<\/tr>/g), r =>
    [r[1], ...Array.from(r[2].matchAll(/>(\d)\/3<\/td>/g), cell => Number(cell[1]))]
  )
);
assert.equal(models.length, 5);
assert.equal(groups.length, 6);
const cases = groups.flat();
assert.equal(cases.length, 50);
for (const [i, row] of cases.entries()) {
  assert.equal(row[0], "E" + String(i + 1).padStart(2, "0"));
  assert.equal(row.length, models.length + 1);
  assert.ok(row.slice(1).every(n => n >= 0 && n <= 3));
}
const sum = values => values.reduce((a, b) => a + b, 0);
const categories = [0, 1, 2, 5, 3, 4].map(i => {
  const group = groups[i];
  return [sum(group.map(row => sum(row.slice(1)))), group.length * models.length * 3];
});
const results = models.map((model, i) => [sum(cases.map(row => row[i + 1])), cases.length * 3]);
assert.equal(sum(results.map(a => a[0])), 664);
assert.equal(sum(cases[35].slice(1)), 2);
// The homepages quote the range across models in their "latest evaluations" list.
const pcts = results.map(([n, total]) => 100 * n / total);
const [low, high] = [Math.min(...pcts), Math.max(...pcts)].map(v => v.toFixed(1));
for (const [file, fmt] of [["index.html", v => v.replace(".", ",") + "\u00a0%"], ["en/index.html", v => v + "%"]]) {
  const html = (await readFile(file, "utf8")).replace(/&nbsp;|\u202f/g, "\u00a0");
  const row = html.match(/<a class="hv-row" href="\/(?:en\/)?benchmark\/(?:employeur|employer)\/"[\s\S]*?<\/a>/)?.[0];
  assert.ok(row, file + ": OccupationalHealthBench Employeur row is missing");
  const text = row.replace(/ /g, "\u00a0");
  for (const v of [low, high]) assert.ok(text.includes(fmt(v)), `${file}: ${fmt(v)} not found in the OccupationalHealthBench row`);
  assert.ok(row.includes("750") && row.includes("50"), file + ": response or scenario count missing");
}
const groupsEN = ["Health limits work tasks", "Return to work and retention", "Mental health and tensions", "Absence, accidents and turnover", "Organisational or tech change", "Special exposures and other cases"];
const data = [["scenario_id", "category", ...models, "runs_per_model", "source"],
  ...groups.flatMap((rows, i) => rows.map(([id, ...values]) =>
    [id, groupsEN[i], ...values, 3, "https://www.iasantetravail.com/benchmark/employeur/"]))
];
const csv = data.map(fields => fields.map(v => '"' + String(v).replaceAll('"', '""') + '"').join(",")).join("\n") + "\n";
const path = directory + "occupationalhealthbench-employer-v1-scenarios.csv";
if (process.argv.includes("--write")) await writeFile(path, csv);
else assert.equal(await readFile(path, "utf8"), csv, "Update the CSV with --write");
console.log(`Featured study verified: 50 scenarios, 750 responses, range ${low}–${high} % on both homepages, CSV.`);
