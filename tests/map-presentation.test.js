import test from "node:test";
import assert from "node:assert/strict";
import { pointAffinity, pointIcon, typeIcon } from "../src/map-icons.js";
import { readFileSync } from "node:fs";
import { indexBaseEncounters, pointTitle } from "../src/map-presentation.js";
const p = { key: "site", category: "Major Base", location: "圣人桥西侧" };
const state = { observations: [] },
  zh = (v) => v;
const records = (...values) =>
  values.map((value) => ({ slots: [{ key: "site", value }] }));
test("only resolved enemies receive a headline, without building or location text", () => {
  assert.equal(pointTitle(p, records("遗迹 - 卢恩熊"), state, zh), "卢恩熊");
  assert.equal(
    pointTitle(p, records("遗迹 - 卢恩熊", "遗迹 - 魔像"), state, zh),
    "",
  );
  assert.equal(
    pointTitle(
      p,
      [],
      { observations: [{ key: "site", value: "Ruins", match: "type" }] },
      zh,
    ),
    "",
  );
  assert.equal(pointTitle(p, records("遗迹 - 睡眠"), state, zh), "");
  assert.equal(
    pointTitle(p, records("Map Event - West Mistwood"), state, zh),
    "",
  );
  assert.equal(
    pointTitle(
      { ...p, category: "Minor Base" },
      records("教堂 - 老鼠"),
      state,
      zh,
    ),
    "",
  );
  assert.equal(pointTitle({ ...p, spawn: "圣人桥" }, [], state, zh), "");
  assert.equal(pointTitle(p, records(null), state, zh), "");
  assert.equal(pointTitle({ ...p, tower: true }, [], state, zh), "");
  const towers = [
    { slots: [{ key: "site", floors: ["甲", "乙", "丙"] }] },
    { slots: [{ key: "site", floors: ["甲", "丁", "戊"] }] },
  ];
  assert.equal(pointTitle({ ...p, tower: true }, towers, state, zh), "1层：甲");
});

test("confirmed black knife and church golem keep only the enemy name", () => {
  assert.equal(
    pointIcon(
      { ...p, category: "Minor Base" },
      records("普通教堂 - 魔像"),
      state,
      {},
    ),
    "church",
  );
  assert.equal(
    pointTitle(
      { ...p, category: "Field Boss" },
      records("黑刀刺客"),
      state,
      zh,
    ),
    "黑刀刺客",
  );
  assert.equal(
    pointTitle(
      { ...p, category: "Minor Base" },
      records("普通教堂 - 魔像"),
      state,
      zh,
    ),
    "魔像",
  );
  assert.equal(
    pointTitle(
      { ...p, category: "Minor Base" },
      records("Church - Normal"),
      state,
      zh,
    ),
    "",
  );
});

test("a building and its badge suppress only catalogue-wide implied encounters", () => {
  const read = name => JSON.parse(readFileSync(new URL(`../data/${name}.json`, import.meta.url)));
  const layouts = [...read("map-data").records, ...read("map-dlc").records];
  const points = read("map-dlc-geometry").points;
  const implied = indexBaseEncounters(layouts, read("map-icons").records, points);
  for (const [icon, affinity, value] of [
    ["temple", "fire", "Great Church - Fire Monk"],
    ["ruins", "holy", "Ruins - Albinaurics"],
    ["ruins", "magic", "Ruins - Battlemages"],
    ["encampment", "madness", "Camp - Frenzied Flame Troll"],
    ["fort", "magic", "Fort - Crystalians"],
    ["ruins", "", "Ruins - Erdtree Burial Watchdogs"],
  ]) assert.ok(implied(["Default"], icon, affinity, "", value), value);
  assert.equal(implied(["Default"], "ruins", "poison", "", "Ruins - Perfumer"), false);
  assert.equal(implied(["Default"], "encampment", "fire", "", "Camp - Flame Chariots"), false);
  const hollow = layouts.filter(r => r.mapType === "Great Hollow");
  for (const point of points.filter(p => p.baseKey)) {
    for (const record of hollow) {
      const value = record.slots.find(s => s.key === point.key)?.value;
      if (!value) continue;
      const base = record.slots.find(s => s.key === point.baseKey);
      const affinity = pointAffinity({key: base.key, category: base.category}, [record]);
      const icon = typeIcon(base.value);
      assert.ok(implied(["Great Hollow"], icon, affinity, point.key, value), value);
    }
  }
  assert.equal(implied(["Great Hollow"], "ruins", "bleed", "", "血鸦群"), false);
});
