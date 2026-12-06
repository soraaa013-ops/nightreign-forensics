"""Generate file:// entry points. CSS and map tiles remain ordinary local files."""
import json
from pathlib import Path
import re

MODULE_PATH = re.compile(r"""(["'])\./([\w-]+\.js)(?:\?[^"']*)?\1""")
SCRIPT = re.compile(r'<script[^>]*src="src/([\w-]+)\.js[^"]*"[^>]*>\s*</script>', re.S)
FILE_URLS = """
export function toolUrl(tool) {
  const path = tool === 'map' ? '' : 'relic.html';
  const url = new URL(path, 'https://soraaa013-ops.github.io/nightreign-forensics/');
  url.search = location.hash.startsWith('#?') ? location.hash.slice(1) : location.search;
  return url;
}
export function replaceToolUrl(tool, url) {
  history.replaceState(null, '', location.pathname + (url.search ? '#' + url.search : ''));
}
"""


def make_file_web(web):
    modules = {}
    for path in (web / "src").glob("*.js"):
        if path.stem in {"workspace", "merchant-redirect"}:
            continue
        code = path.read_text(encoding="utf-8")
        if path.stem == "workspace-url":
            code = FILE_URLS
        if path.stem == "merchant-resources":
            code = re.sub(r'new URL\("\./merchant\.js[^"]*", import.meta.url\).href', '"nr/merchant.js"', code)
            code = code.replace("document.head.append(link);", "")
        if path.stem in ("merchant", "app", "map"):
            tool = "relic" if path.stem == "app" else "map"
            code = code.replace("location.href", f'toolUrl("{tool}").href')
        modules["nr/"+path.name] = MODULE_PATH.sub(r'"nr/\2"', code)

    payload = {f"data/{p.name}": p.read_text(encoding="utf-8") for p in (web/"data").glob("*.json")}
    payload["merchant.html"] = (web/"merchant.html").read_text(encoding="utf-8")
    js = """const moduleMap = Object.fromEntries(Object.entries(MODULES).map(([id, text]) =>
  [id, URL.createObjectURL(new Blob([text], {type:'text/javascript'}))]));
const imports = document.createElement('script');
imports.type = 'importmap';
imports.textContent = JSON.stringify({imports: moduleMap});
document.head.append(imports);
const localFiles = PAYLOAD;
window.fetch = async (path) => {
  const key = String(path).split('?')[0];
  if (!Object.hasOwn(localFiles,key)) throw new Error('缺少离线资源 ' + key);
  return new Response(localFiles[key], {status:200});
};
"""
    (web/"file-resources.js").write_text(js.replace("MODULES",json.dumps(modules,ensure_ascii=False))
                                        .replace("PAYLOAD",json.dumps(payload,ensure_ascii=False)),encoding="utf-8")
    for name, entry in (("index","map"),("relic","relic")):
        original = web / (name+".html")
        source = original.read_text(encoding="utf-8")
        html = re.sub(r'<link rel="(?:modulepreload|preload)"[^>]*>', '', source)
        html = SCRIPT.sub(lambda m: '' if m[1]=='workspace' else
                          f'<script type="module">import "nr/{m[1]}.js";</script>', html)
        html = html.replace('href="./"', 'href="file-map.html"').replace('href="relic.html"', 'href="file-relic.html"')
        html = html.replace('<head>', '<head><script src="file-resources.js"></script>', 1)
        (web/f"file-{entry}.html").write_text(html, encoding="utf-8")
        redirect = f'<script>if(location.protocol==="file:") location.replace("file-{entry}.html"+location.search+location.hash);</script>'
        original.write_text(source.replace('<head>', '<head>'+redirect, 1),encoding="utf-8")

    (web.parent / "打开网页.html").write_text(
        '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>黑夜君临工具</title>'
        '<meta http-equiv="refresh" content="0;url=web/file-map.html"><a href="web/file-map.html">打开地图</a></html>',
        encoding="utf-8")
