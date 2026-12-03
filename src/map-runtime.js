// Expand the transport representation once; filtering sees the original records.
export function decodeMapRuntime(bundle) {
  if (bundle.schema !== 2) throw new Error("地图数据版本不受支持");
  const slots = bundle.slots.map(([site, value, floors]) => {
    const [key, category, location] = bundle.sites[site];
    const slot = { key, category, location, value: bundle.values[value] };
    if (floors !== undefined) slot.floors = floors;
    return slot;
  });
  const iconRecords = {};
  const records = bundle.records.map(([id, values, slotIds, icons]) => {
    const record = { id };
    bundle.fields.forEach((field, i) => { record[field] = bundle.values[values[i]]; });
    record.slots = slotIds.map(index => slots[index]);
    iconRecords[id] = Object.fromEntries(icons.map(code => [
      bundle.keys[Math.floor(code / 256)], bundle.icons[code % 256],
    ]));
    return record;
  });
  return {
    labels: bundle.labels,
    metadata: bundle.metadata,
    woodPower: bundle.woodPower,
    circleCenters: bundle.circleCenters,
    eventPoints: bundle.eventPoints,
    eventSites: bundle.eventSites,
    records,
    iconRecords,
    facets: Object.fromEntries(
      [
        ["nightlords", "nightlord"],
        ["mapTypes", "mapType"],
        ["spawns", "spawn"],
      ].map(([plural, key]) => [
        plural,
        [...new Set(records.map((r) => r[key]))],
      ]),
    ),
  };
}
