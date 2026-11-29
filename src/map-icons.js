const TYPES = {
  Camp: "encampment",
  小营地: "smallcamp",
  "Small Camp": "smallcamp",
  Ruins: "ruins",
  Fort: "fort",
  "Great Church": "temple",
  Church: "church",
  教堂: "church",
  普通教堂: "church",
  "Sorcerer's Rise": "sorcerers-rise",
  "Difficult Sorcerer's Rise": "rare-sorcerers-rise",
  Township: "township",
  "Map Event": "mark",
  主城: "castle",
  城寨: "city1",
  大教堂: "temple",
  遗迹: "ruins",
  洞窟: "cave",
  村落: "village",
  魔法师塔: "sorcerers-rise",
  鳞片商人: "scale-bearing-merchant",
};
const BASE_AFFINITIES = {
  "Camp - Flame Chariots": "fire",
  "Camp - Frenzied Flame Troll": "madness",
  "Camp - Redmane Knights": "fire",
  "Camp - Royal Army Knights": "lightning",
  "Fort - Crystalians": "magic",
  "Great Church - Fire Monk": "fire",
  "Great Church - Oracle Envoys": "holy",
  "Ruins - Albinauric Archers": "frostbite",
  "Ruins - Albinaurics": "holy",
  "Ruins - Ancient Heroes of Zamor": "frostbite",
  "Ruins - Battlemages": "magic",
  "Ruins - Beastmen of Farum Azula": "lightning",
  "Ruins - Depraved Perfumer": "poison",
  "Ruins - Perfumer": "poison",
  "Ruins - Runebear": "sleep",
  "Ruins - Sanguine Noble": "bleed",
  "Ruins - Wormface": "death",
  "村落 - 黑焰修习武士": "fire",
  "村落 - 祖灵之民战士": "lightning",
  "村落 - 死骑士": "lightning",
  "大教堂 - 雷": "lightning",
  "村落 - 神鸟战士": "holy",
  "大教堂 - 圣": "holy",
  "村落 - 噩兆之子猎人": "poison",
  "洞窟 - 腐败眷属": "poison",
  "洞窟 - 蜘蛛和蝎子": "poison",
  "遗迹 - 毒": "poison",
  "村落 - 血怪": "bleed",
  "洞窟 - 鲜血贵族": "bleed",
  "遗迹 - 出血": "bleed",
  "洞窟 - 寒冰鳌虾": "frostbite",
  "大教堂 - 冻伤": "frostbite",
  "洞窟 - 流放民族": "madness",
  "洞窟 - 尊腐骑士": "rot",
  "洞窟 - 杜鹃骑士": "sleep",
  "大教堂 - 睡眠": "sleep",
  "遗迹 - 睡眠": "sleep",
  "遗迹 - 魔法": "magic"
};

export const affinityNames = {
  fire: "火焰", lightning: "雷电", madness: "癫火", magic: "魔力", holy: "神圣",
  frostbite: "冻伤", poison: "毒", bleed: "出血", rot: "猩红腐败", sleep: "睡眠", death: "咒死",
};

export function baseAffinity(value) {
  return BASE_AFFINITIES[value] || "";
}

export function pointAffinity(point, records) {
  if (point.category !== "Major Base") return "";
  let common = "";
  for (const record of records) {
    const slot = record.slots.find(s => s.key === point.key);
    const affinity = baseAffinity(slot?.value);
    if (!affinity || (common && common !== affinity)) return "";
    common = affinity;
  }
  return common;
}

export function typeIcon(value) {
  return TYPES[value?.split(" - ")[0]] || null;
}
export function pointIcon(point, records, state, facts) {
  if (point.spawn) return "spawn";
  if (point.tower) return "tower";
  if (point.category === "Castle") return "castle";
  if (point.category === "Evergaol") return "evergaol";
  const marked = state.observations.find((o) => o.key === point.key);
  // A building observation is enough to identify its icon; its boss may still vary.
  if (marked && typeIcon(marked.value)) return typeIcon(marked.value);
  let common;
  for (const record of records) {
    const slot = record.slots.find((s) => s.key === point.key);
    if (!slot?.value) return "unknown";
    const icon =
      facts[String(record.id)]?.[point.key] ||
      typeIcon(slot.value) ||
      "unknown";
    if (icon === "unknown" || (common && common !== icon)) return "unknown";
    common = icon;
  }
  return common || "unknown";
}
export function iconPath(icon) {
  return icon && icon !== "unknown" ? `assets/map-icons/ui/${icon}.webp` : null;
}

// Accessible names are not rendered as map text or hover tooltips.
export function iconLabel(icon) {
  return (
    {
      spawn: "出生点",
      encampment: "营地",
      smallcamp: "小营地",
      ruins: "遗迹",
      fort: "要塞",
      temple: "大教堂",
      church: "教堂",
      castle: "城堡",
      cave: "洞窟",
      township: "大商店",
      village: "村落",
      city1: "城寨",
      city2: "城寨",
      tower: "神授塔",
      evergaol: "封印监牢",
      boss: "白名首领",
      "danger-boss": "红名首领",
      "sorcerers-rise": "魔法师塔",
      "rare-sorcerers-rise": "魔法师塔",
      cart: "车队",
      cabin: "小屋",
      mark: "特殊事件",
      "scale-bearing-merchant": "鳞片商人",
      "star-merchant": "传奇商店",
    }[icon] || "记录点位"
  );
}

export function merchantEmphasis(icon) {
  return icon === "township"
    ? "large"
    : icon === "star-merchant"
      ? "legendary"
      : "";
}
