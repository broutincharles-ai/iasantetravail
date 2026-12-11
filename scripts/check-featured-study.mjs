// Check the bilingual homepage against the public per-scenario table and build its CSV.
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
for (const file of ["index.html", "en/index.html"]) {
  const html = await readFile(file, "utf8");
  const bars = Array.from(html.matchAll(/<button class="bar[^"]*" data-n="(\d+)" data-total="(\d+)"[^>]*><span>([^<]+)<\/span>.*?style="width:([\d.]+)%".*?<strong>([^<]+)<\/strong>/g));
  assert.deepEqual(bars.map(m => [+m[1], +m[2]]), [...categories, ...results], file);
  assert.deepEqual(bars.slice(6).map(m => m[3]), models);
  for (const [i, bar] of bars.entries()) {
    const pct = 100 * bar[1] / bar[2];
    assert.ok(Math.abs(+bar[4] - pct) < 0.0001);
    assert.equal(parseFloat(bar[5].replace(",", ".")), +pct.toFixed(i < 6 ? 0 : 1));
  }
  assert.doesNotMatch(html.match(/<section class="hero"[^>]*>[\s\S]*?<\/section>/)[0], /<(?:svg|img|canvas|video)\b/);
}
const groupsEN = ["Health limits work tasks", "Return to work and retention", "Mental health and tensions", "Absence, accidents and turnover", "Organisational or tech change", "Special exposures and other cases"];
const data = [["scenario_id", "category", ...models, "runs_per_model", "source"],
  ...groups.flatMap((rows, i) => rows.map(([id, ...values]) =>
    [id, groupsEN[i], ...values, 3, "https://www.iasantetravail.com/benchmark/employeur/"]))
];
const csv = data.map(fields => fields.map(v => '"' + String(v).replaceAll('"', '""') + '"').join(",")).join("\n") + "\n";
const path = directory + "benchmedtrav-employeur-v1-scenarios.csv";
if (process.argv.includes("--write")) await writeFile(path, csv);
else assert.equal(await readFile(path, "utf8"), csv, "Update the CSV with --write");
console.log("Featured study verified: 50 scenarios, 750 responses, 22 bars and counts in FR/EN, CSV.");
