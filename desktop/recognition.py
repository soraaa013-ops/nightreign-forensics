"""Register a visible game map to the packaged atlas and read building symbols."""
import json
from pathlib import Path

import cv2
import numpy as np

REF_SIZE = 1280
FRAME_WIDTH = 1100
BUILDINGS = {
    "encampment": ("Camp", "营地"), "fort": ("Fort", "要塞"),
    "ruins": ("Ruins", "遗迹"), "temple": ("Great Church", "大教堂"),
    "cave": ("洞窟",), "village": ("村落",),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_pixels(path, mode):
    return cv2.imdecode(np.fromfile(path, np.uint8), mode)


def image_features(gray):
    keys, desc = cv2.SIFT_create(nfeatures=4200, contrastThreshold=.025).detectAndCompute(gray, None)
    return np.float32([k.pt for k in keys]), desc


class Atlas:
    def __init__(self, root, feature_cache=None):
        cv2.setNumThreads(2)
        root = Path(root)
        self.layers = {}
        self.points = []
        self.refs = {}
        for name in ("map-geometry", "map-dlc-geometry"):
            geometry = read_json(root / f"data/{name}.json")
            self.layers.update({v: k for k, v in geometry["layouts"].items()})
            self.points.extend(p for p in geometry["points"] if p.get("key"))
        self.layers["great_hollow_under"] = "Great Hollow"
        cached = np.load(feature_cache, allow_pickle=False) if feature_cache else None
        try:
            for layer in self.layers:
                path = root / f"assets/maps/hd/{layer}.webp"
                image = cv2.resize(read_pixels(path, 0), (REF_SIZE, REF_SIZE))
                if cached is None:
                    xy, desc = image_features(image)
                else:
                    xy, desc = cached[layer + "_xy"], cached[layer + "_desc"].astype(np.float32)
                matcher = cv2.FlannBasedMatcher(dict(algorithm=1, trees=3), dict(checks=40))
                matcher.add([desc])
                matcher.train()
                self.refs[layer] = (xy, matcher, image)
        finally:
            if cached is not None:
                cached.close()
        data = read_json(root / "data/map-runtime-v2.json")
        self.labels = data["labels"]
        self.centers = data["circleCenters"]
        self.wood = data["woodPower"]
        self.records = []
        for rid, meta, slots, _ in data["records"]:
            values = {}
            for slot in slots:
                site, value, *_ = data["slots"][slot]
                values[data["sites"][site][0]] = data["values"][value]
            terrain = data["values"][meta[data["fields"].index("mapType")]]
            self.records.append((rid, terrain, values))
        self.templates = {}
        for name in BUILDINGS:
            icon = read_pixels(root / f"assets/map-icons/{name}.png", -1)
            alpha = icon[:, :, 3].astype(np.float32) / 255
            gray = cv2.cvtColor(icon[:, :, :3], cv2.COLOR_BGR2GRAY)
            x, y, w, h = cv2.boundingRect(np.uint8(alpha > .15))
            self.templates[name] = (gray[y:y+h, x:x+w], alpha[y:y+h, x:x+w])
        self.symbols = {}
        self.reset()

    def reset(self):
        self.evidence = {}
        self.possible_layers = set(self.layers)

    def alignment(self, frame):
        xy, desc = image_features(frame)
        if desc is None or len(desc) < 18:
            return []
        matches = []
        for layer, (ref_xy, matcher, image) in self.refs.items():
            pairs = matcher.knnMatch(desc, k=2)
            good = [a for a, b in pairs if a.distance < .74 * b.distance]
            if len(good) < 14:
                continue
            src = ref_xy[[m.trainIdx for m in good]]
            dst = xy[[m.queryIdx for m in good]]
            matrix, mask = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC,
                                                      ransacReprojThreshold=3.2)
            if matrix is None:
                continue
            keep = mask.ravel().astype(bool)
            inliers = int(keep.sum())
            scale, skew = matrix[0, 0], matrix[1, 0]
            if not (.13 < scale < 12 and abs(skew) < .045 * scale):
                continue
            if inliers < 12 or inliers < .34 * len(good):
                continue
            hull = cv2.convexHull(dst[keep])
            if cv2.contourArea(hull) < frame.size * .012:
                continue
            # Compare local contrast to distinguish terrains that share parts of the coastline.
            small = cv2.resize(frame, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
            projected = cv2.warpAffine(image, matrix * .5, small.shape[::-1])
            # Contrast-normalized 20 px windows sampled on a 24 px grid.
            def blocks(im):
                rows, cols = im.shape[0]//24, im.shape[1]//24
                tiles = im[:rows*24,:cols*24].reshape(rows,24,cols,24).transpose(0,2,1,3)
                return tiles[:,:,:20,:20].reshape(-1,400).astype(np.float32)
            a, b = blocks(projected), blocks(small)
            valid = (a.min(axis=1)>1) & (a.std(axis=1)>8) & (b.std(axis=1)>6)
            if valid.sum() < 6:
                continue
            a, b = a[valid], b[valid]
            a -= a.mean(axis=1, keepdims=True)
            b -= b.mean(axis=1, keepdims=True)
            ncc = (a*b).mean(axis=1) / (a.std(axis=1)*b.std(axis=1))
            score = float(np.clip(ncc, 0, 1).mean())
            if score >= .24:
                matches.append((score, inliers, layer, matrix))
        matches.sort(key=lambda m: m[0], reverse=True)
        if not matches:
            return []
        return [m for m in matches if m[0] >= matches[0][0] - .045]

    def building(self, frame, x, y, sizes, tolerance):
        scores = []
        radius = max(sizes) // 2 + tolerance
        area = frame[max(0, round(y)-radius):round(y)+radius+1,
                     max(0, round(x)-radius):round(x)+radius+1]
        if not area.size:
            return None
        background = int(np.median(area)) // 24 * 24 + 12
        for name, (gray, alpha) in self.templates.items():
            best = 0.
            for width in sizes:
                key = (name, width, background)
                if key not in self.symbols:
                    height = max(5, round(width * gray.shape[0] / gray.shape[1]))
                    size = (width, height)
                    composite = gray * alpha + background * (1-alpha)
                    self.symbols[key] = cv2.resize(composite, size, interpolation=cv2.INTER_AREA).astype(np.uint8)
                symbol = self.symbols[key]
                h, w = symbol.shape
                left, top = round(x-w/2)-tolerance, round(y-h/2)-tolerance
                if left < 0 or top < 0:
                    continue
                patch = frame[top:top+h+2*tolerance+1, left:left+w+2*tolerance+1]
                if patch.shape[0] < h or patch.shape[1] < w:
                    continue
                full = cv2.matchTemplate(patch, symbol, cv2.TM_CCOEFF_NORMED)
                # The HUD can cover a symbol's left edge. Both scores use the same anchor.
                cut = w // 4
                partial = cv2.matchTemplate(patch[:, cut:], symbol[:, cut:], cv2.TM_CCOEFF_NORMED)
                best = max(best, float(np.maximum(full, .25*full+.75*partial).max()))
            scores.append((best, name))
        scores.sort(reverse=True)
        if scores[0][0] >= .78 and scores[0][0]-scores[1][0] >= .085:
            return scores[0][1]
        return None

    def analyze(self, pixels):
        height, width = pixels.shape[:2]
        if min(height,width) < 100:
            self.reset()
            return {"status": "画面太小", "marks": []}
        factor = min(1., FRAME_WIDTH / width, 950 / height)
        gray = cv2.cvtColor(pixels, cv2.COLOR_BGR2GRAY)
        frame = cv2.resize(gray, None, fx=factor, fy=factor, interpolation=cv2.INTER_AREA)
        matches = self.alignment(frame)
        if not matches:
            self.reset()
            return {"status": "未识别到地图", "marks": []}
        visible = {m[2] for m in matches}
        if not visible & self.possible_layers:
            self.reset()
        self.possible_layers &= visible
        active = [m for m in matches if m[2] in self.possible_layers]
        _, _, layer, matrix = active[0]
        terrains = {self.layers[m[2]] for m in active}
        records = [r for r in self.records if r[1] in terrains]

        def project(x, y):
            return matrix @ [x*REF_SIZE, y*REF_SIZE, 1.]

        points = [p for p in self.points if terrains.issubset(p["terrains"]) and
                  all((p.get("level") == "地下") == m[2].endswith("_under") for m in active)]
        # Reject annotations where two plausible registrations disagree on screen position.
        points = [p for p in points if all(
            np.linalg.norm((matrix - m[3]) @ [p["x"]*REF_SIZE, p["y"]*REF_SIZE, 1]) < 5
            for m in active[1:])]
        current = {}
        # Game icons may keep a constant HUD size or grow with map zoom.
        widths = tuple(sorted({max(12,round(w*frame.shape[0]/680)) for w in range(16, 68, 3)}))
        for p in points:
            if p["category"] != "Major Base":
                continue
            x, y = project(p["x"], p["y"])
            if 12 < x < frame.shape[1]-12 and 12 < y < frame.shape[0]-12:
                name = self.building(frame, x, y, widths, max(4, round(frame.shape[0]*.018)))
                if name:
                    current[p["key"]] = name

        def compatible(record, evidence):
            return all((record[2].get(k) or "").split(" - ")[0] in BUILDINGS[v] for k,v in evidence.items())

        if any(k in self.evidence and self.evidence[k] != v for k,v in current.items()):
            self.evidence.clear()
        evidence = {**self.evidence, **current}
        candidates = [r for r in records if compatible(r, evidence)]
        if not candidates:
            self.evidence.clear()
            return {"status": "识别线索冲突，等待下一帧", "marks": []}
        self.evidence = evidence
        marks = []

        def mark(x, y, label):
            sx, sy = project(x, y) / factor
            if 0 <= sx < width and 0 <= sy < height:
                marks.append({"x": round(sx), "y": round(sy), "text": label})

        for p in points:
            values = {r[2].get(p["key"]) for r in candidates}
            if len(values) == 1 and next(iter(values)) not in (None, "", "empty"):
                value = next(iter(values))
                mark(p["x"], p["y"], self.labels.get(value, value))
            elif None not in values and "" not in values and p["category"] in ("Castle", "Evergaol"):
                mark(p["x"], p["y"], {"Castle": "城堡", "Evergaol": "封印监牢"}[p["category"]])
            elif p["key"] in evidence:
                mark(p["x"], p["y"], BUILDINGS[evidence[p["key"]]][-1])
        if len(candidates) == 1:
            rid = str(candidates[0][0])
            for day, xy in enumerate(self.centers.get(rid, []), 1):
                if xy:
                    mark(*xy, f"第{day}夜圈心")
            if rid in self.wood:
                mark(*self.wood[rid], "森林增益")
        observations = []
        for key in evidence:
            types = {r[2][key].split(" - ")[0] for r in candidates}
            if len(types) == 1:
                observations.append(dict(key=key, category="Major Base", value=types.pop(), match="type"))
        terrain = next(iter(terrains)) if len(terrains) == 1 else ""
        state = dict(nightlord="", spawn="", mapType=terrain, observations=observations)
        return {"status": f"{self.labels.get(terrain, terrain) or '地形待确认'} · {len(candidates)} 份候选 · {len(evidence)} 条建筑线索",
                "marks": marks, "state": state, "count": len(candidates)}
