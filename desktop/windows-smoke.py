"""Run with the bundled Windows interpreter from an extracted client."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import urllib.request

import cv2
import numpy as np

root = Path(__file__).resolve().parent
# Exercise the shipped worker through the identical binary protocol used by WinForms.
im = cv2.imdecode(np.fromfile(root/"web/assets/maps/hd/default.webp",np.uint8),1)
raw = cv2.imencode(".bmp",cv2.resize(im,(760,760)))[1].tobytes()
blank = cv2.imencode(".bmp",np.zeros((360,640,3),np.uint8))[1].tobytes()
packet = struct.pack("<I",len(raw))+raw+struct.pack("<II",0,len(blank))+blank
child = subprocess.run([sys.executable,"-B","-u","engine/worker.py"],cwd=root,input=packet,
                       capture_output=True,timeout=90,check=True)
mapped, other = map(json.loads, child.stdout.splitlines())
assert mapped["state"]["mapType"]=="Default" and mapped["count"] and mapped["marks"], mapped
assert not other["marks"] and "state" not in other,other
print("Windows worker loaded, registered the reference and rejected a non-map frame.")

# Exercise the .NET sender, child process, image encoder and JSON result reader together.
import tempfile
with tempfile.TemporaryDirectory() as temp:
    sample = Path(temp)/"map.bmp"
    sample.write_bytes(raw)
    report = Path(temp)/"result.json"
    check = subprocess.run([str(root/"NightreignMap.exe"),"--check-image",str(sample),str(report)],cwd=root,
                           timeout=90)
    assert report.exists(),check.returncode
    result = report.read_text(encoding="utf-8-sig")
    assert check.returncode == 0,result
    assert json.loads(result)["state"]["mapType"]=="Default"
print("Packaged .NET client read a screenshot using the bundled engine.")

# The desktop window starts the loopback web host before the user starts capture.
import time
program=subprocess.Popen([str(root/"NightreignMap.exe")],cwd=root)
try:
    for attempt in range(50):
        if program.poll() is not None:
            raise RuntimeError(f"Client exited before starting: {program.returncode:#x}")
        try:
            with urllib.request.urlopen("http://127.0.0.1:41953/data/map-runtime-v2.json",timeout=2) as response:
                assert len(json.load(response)["records"])==520
            break
        except OSError:
            time.sleep(.2)
    else:
        raise RuntimeError("Local client web server did not respond on the default port")
    print("Windows client started and served 520 offline records.")
finally:
    program.terminate()
    program.wait(timeout=10)
