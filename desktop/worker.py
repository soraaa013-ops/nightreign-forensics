"""One local worker; input is a length-prefixed image, zero resets the session."""
import json
import struct
import sys
from pathlib import Path

import cv2
import numpy as np

from recognition import Atlas


def reply(result):
    print(json.dumps(result, ensure_ascii=True, separators=(",", ":")), flush=True)


def main():
    root = Path(__file__).resolve().parent.parent
    atlas = Atlas(root / "web", root / "engine/features.npz")
    stream = sys.stdin.buffer
    while header := stream.read(4):
        size, = struct.unpack("<I", header)
        if size == 0:
            atlas.reset()
            continue
        if size > 160_000_000:
            raise ValueError("画面尺寸超出范围")
        image = stream.read(size)
        if len(image) != size:
            return
        try:
            pixels = cv2.imdecode(np.frombuffer(image, dtype=np.uint8), cv2.IMREAD_COLOR)
            if pixels is None:
                raise ValueError("图片解码失败")
            reply(atlas.analyze(pixels))
        except (ValueError, cv2.error) as error:
            atlas.reset()
            reply({"status": "画面读取失败", "marks": [], "error": str(error)})


if __name__ == "__main__":
    main()
