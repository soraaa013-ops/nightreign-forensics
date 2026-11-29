# Third-party data notices

## Elden Ring Nightreign Legal Relic Generator

The generated relic ruleset uses factual parameter records transformed from
[`ip1259/Elden-Ring-Nightreign-Legal-Relic-Generator`](https://github.com/ip1259/Elden-Ring-Nightreign-Legal-Relic-Generator),
licensed under GPL-3.0. The source commit and SHA-256 of every imported file are
embedded in `data/game-data.json`. No game executable, archive, save file, or
`regulation.bin` is included.

The project is unofficial and is not affiliated with FromSoftware or Bandai
Namco. Game names and extracted text remain the property of their respective
owners.

## Nightreign Map Router

The base-game map pattern prototype transforms the pattern catalogue published
by [`NikVince/nightreign-map-router`](https://github.com/NikVince/nightreign-map-router),
licensed under the MIT License. That catalogue credits thefifthmatt as its early
data source. It supplies the original 320 base-game layouts. The DLC extension below is stored separately.


### Interactive map assets

`data/map-geometry.json` and `assets/maps/` use the same pinned upstream commit
`268bca49a963d9d8fab31ea169db9097019e3174`. The importer reads the active
`public/assets/maps/poi_coordinates_with_ids.json` and `src/utils/poiLocationMapping.ts`,
including category-specific Minor Erdtree and separate spawn mappings.
The upstream MIT notice is retained at `assets/maps/LICENSE.txt`.
Game map imagery remains the property of FromSoftware and Bandai Namco; the
repository license is not a claim of ownership of those game assets.

The 180 original WebP tiles cover five surface terrains. They are stored locally,
without runtime hotlinking. `tools/import-map-geometry.py` records asset SHA-256
checksums. Normalized point coordinates use `(x - 507) / 1690, y / 1690` from the
upstream coordinate alignment guide. The tile grid uses source indices
`(column, 5 - row)`, following the upstream MapCanvas renderer; images themselves
are not rotated. These assets add spatial interaction, not new layout records.

## The Forsaken Hollows map facts

`data/map-dlc.json`, `data/map-dlc-geometry.json`, and `data/sources/nightreign-dlc/`
transform public factual parameter CSVs from [xqfinxd/NightreignApp](https://github.com/xqfinxd/NightreignApp/tree/80ea5b3d7492acb15512cac05d6c91dba9f6c82a/nightreign/assets/datas), pinned to `80ea5b3d7492acb15512cac05d6c91dba9f6c82a`.
No application implementation code from that repository is incorporated.
The extension includes patterns 1000–1199 (80 Great Hollow, 120 other terrains),
combined with the unchanged original base catalogue. Original base IDs remain 1–320.
Shared values are aligned using overlapping base-game facts and nearby coordinates;
new sites use the game grid coordinate system with 256-unit tiles.

The 36 surface tiles and underground overlays in `assets/maps/great_hollow*`
come from the same commit's `nightreign/assets/textures/4/MENU_MapTile_L0_*`.
They are losslessly encoded as WebP; underground tiles composite the B1 overlay
onto the corresponding surface tile. They are game imagery owned by FromSoftware
and Bandai Namco, not project-created artwork or covered by the base router's MIT notice.
Source and generated asset hashes are retained in `data/map-dlc-provenance.json`.

The two daily final centers use the playArea1 and playArea2 grid positions from the pinned pattern CSV. Invasion candidate sites join the catalogued event to matching variation and attachment coordinates in the same terrain and DLC set. Unmatched events have no location marker. Catalogue counts and random outer-circle behavior were cross-checked against
[thefifthmatt's layout catalogue](https://thefifthmatt.github.io/nightreign/).
New Nightlord labels follow the simplified Chinese names “安定者们” and “废弃物之王”
([Chinese guide](https://www.gamersky.com/handbook/202512/2054550.shtml)).
Random crystal positions and unidentified internal components are not asserted as fixed observations.

### Divine tower floors

Great Hollow attachment IDs 1114–1116 identify the northwest divine tower's
three floors; 1111–1113 identify the southeast tower's floors. They share one
geographic anchor per tower. This grouping is documented by the pinned upstream
[source mapping](https://github.com/xqfinxd/NightreignApp/blob/80ea5b3d7492acb15512cac05d6c91dba9f6c82a/scripts/generate_spot_list.py).
Floor order and example encounters were cross-checked with the
[annotated layout 1005](https://thefifthmatt.github.io/nightreign/gladius/1005.html).
`floors` preserves all three ordered encounters in each slot. The existing
observation value still represents the third-floor boss, preserving saved links.
Each floor's displayed certainty is evaluated separately across the current candidates.

腐败森林增益使用同一固定版本的 [autogen_rotted_power.csv](https://github.com/xqfinxd/NightreignApp/blob/80ea5b3d7492acb15512cac05d6c91dba9f6c82a/nightreign/assets/datas/autogen_rotted_power.csv)。每份腐败森林档案对应一处坐标，本体参数编号加一后与档案编号对应，扩展档案沿用参数编号。

### Game map pictograms

`assets/map-icons/` contains unmodified game pictograms from the pinned
NightreignApp `nightreign/assets/textures/spots/` directory above, plus the base
router's `public/POI_icons/Spawn_Location.png`. Exact URLs and SHA-256 hashes
are stored in `assets/map-icons/provenance.json`; download with
`tools/import-map-icon-assets.py`. These are game assets owned by FromSoftware
and Bandai Namco, not original artwork of this project.

`tools/import-map-icons.py` associates the existing pinned parameter facts with
existing layout slots and writes `data/map-icons.json`. The `boss` and
`danger_boss` distinctions come from each layout's variation/attachment facts,
not a difficulty ranking invented from an enemy name. Conflicting or missing
facts remain neutral. DLC bound encounters use their own explicit icon field.
The building-symbol vocabulary was cross-checked with the
[official starter guide](https://media-center.bandainamcoent.eu/games/elden-ring-nightreign/ERN_FuturePress_StarterGuide.pdf).

### Lightweight map previews

`assets/maps/previews/` is generated from the existing map tiles by
`tools/build-map-previews.py`, preserving the same `(column, 5 - row)` ordering.
The 512-pixel previews composite transparency onto the viewer's `#252c2a`
background before WebP encoding. Source/output hashes are recorded in
`assets/maps/previews/provenance.json`. These remain derived game map imagery,
with the ownership and sources documented above.

## 浏览器图片派生资源

`assets/maps/hd/` 由原有每图 36 张切片按原方向拼合，保留 1536×1536 分辨率，使用 WebP 质量 88。`assets/map-icons/ui/` 由原有 PNG 图标生成，最长边 128 像素、保留透明度，使用 WebP 质量 85。各目录的 `provenance.json` 记录来源与校验和；原文件保留，授权及归属沿用上述来源。

## 拼音搜索字典

`src/search-initials.js` 使用 pypinyin 0.55.0 为项目现有中文内容生成首字母表，包含多音字读音。pypinyin 采用 MIT 许可证，版权及许可全文见 [licenses/pypinyin-MIT.txt](licenses/pypinyin-MIT.txt)。浏览器无需加载完整拼音库或调用外部服务。

## 商人货物组合

商品事实、价格、战技、普通出击／深夜效果与游戏中文名称取自 [Nightreign Seed Finder 商人目录](https://nightreign-seed-finder.com/merchant-patterns)，页面版本 1.6.15，读取日期 2026-11-23。原站说明其资料由 Marco1522_、ababab777 分享，Artimuz 整理、修正及补全。仅保存商品事实与游戏名称，未复用其页面代码、样式或图片；游戏内容归 FromSoftware／Bandai Namco 所有。

`data/sources/merchants/catalog.json` 与 `data/merchant-zh.json` 是事实及中文名称快照；`provenance.json` 记录公开页面资源标识与校验和。来源编号 1–21 是商人货物组合编号，不是地图编号。目录只列随组合变化的商品，不代表固定补给品的完整库存。

交叉参考 [Hushade/nightreign-merchants-master](https://github.com/Hushade/nightreign-merchants-master/tree/53e0413027f8c06f6383605a68a2efa26f8ac11e) 的三份 CSV，按其 MIT 许可证保存于来源目录，许可全文为同目录 `LICENSE`。该表使用零起始编号，且部分对应关系与当前目录不同，因此不混合两套编号或用其缺失项推断无货。旧表只用于交叉核对，不作为网页运行数据。

据点属性角标使用 [nightreign-mapgen 的游戏状态图标](https://github.com/RandomAlicia/nightreign-mapgen/tree/4f878b1f23dbd73c0feb2b8ca5d5444f44ef065e/assets/icon/status)，缩为 48 像素 WebP。基础据点属性按[该版本的据点索引](https://github.com/RandomAlicia/nightreign-mapgen/blob/4f878b1f23dbd73c0feb2b8ca5d5444f44ef065e/data/index.json)中的建筑图标取值。扩展教堂和遗迹使用本地参数的明确属性；村落和洞窟依据 [Nightreign Seed Finder](https://nightreign-seed-finder.com/) 的 forge、marsh 图标，按相同种子与槽位对应[敌人记录](https://nightreign-seed-finder.com/data/trusted/v2/poiLabels.assignments_v2.json)。
