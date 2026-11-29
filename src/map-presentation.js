import { pointConsensus } from "./map-spatial.js?v=perf-1";
import { towerFloors } from "./map-tower.js?v=towers-1";

import { baseAffinity, typeIcon } from "./map-icons.js?v=implied-1";

export function isBaseEnemy(point) {
  return ["Major Base", "Minor Base", "Castle"].includes(point.category);
}

// Compare against the full catalogue, even when the current search has one result.
export function indexBaseEncounters(records, iconRecords, points) {
  const parents = new Map(points.filter(p => p.baseKey).map(p => [p.key, p.baseKey]));
  const encounters = new Map();
  const signature = (terrain, icon, affinity, child) => [terrain, icon, affinity, child].join("|");
  for (const record of records) {
    const slots = new Map(record.slots.map(slot => [slot.key, slot]));
    for (const slot of record.slots) {
      const parent = parents.get(slot.key);
      if (!parent && !isBaseEnemy(slot)) continue;
      const base = parent ? slots.get(parent) : slot;
      if (!base?.value) continue;
      const icon = iconRecords[record.id]?.[base.key] || typeIcon(base.value);
      if (!icon || icon === "unknown") continue;
      const key = signature(record.mapType, icon, baseAffinity(base.value), parent ? slot.key : "");
      if (!encounters.has(key)) encounters.set(key, slot.value);
      else if (encounters.get(key) !== slot.value) encounters.set(key, null);
    }
  }
  return (terrains, icon, affinity, child, value) =>
    Boolean(value && terrains.length && terrains.every(terrain =>
      encounters.get(signature(terrain, icon, affinity, child)) === value));
}

// Only resolved enemies earn map labels. Building types are not enemy identities.
export function pointTitle(point, records, state, zh) {
  if (point.spawn) return "";
  if (point.tower)
    return towerFloors(records, point.key)
      .filter((floor) => floor.certain)
      .map((floor) => `${floor.floor}层：${zh(floor.values[0])}`)
      .join("；");
  const known = pointConsensus(records, point);
  const marked = state.observations.find(
    (o) => o.key === point.key && o.match !== "type",
  )?.value;
  const value = known || marked;
  if (!value || value === "empty") return "";
  if (value.startsWith("Map Event - ")) return "";
  const parts = value.split(" - ");
  if (point.category === "Major Base" && parts.length < 2) return "";
  const enemy = parts.at(-1);
  if (
    point.category === "Minor Base" &&
    (!["Church", "教堂", "普通教堂"].includes(parts[0]) ||
      parts.length < 2 ||
      ["Normal", "Rats", "普通", "老鼠"].includes(enemy))
  )
    return "";
  if (["冻伤", "圣", "睡眠", "雷", "出血", "毒", "魔法"].includes(enemy))
    return "";
  return zh(value).split(" · ").at(-1).split(" - ").at(-1);
}
