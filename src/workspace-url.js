// An inactive tool may finish loading after the player has switched views.
// Keep its share URL without changing the address of the visible tool.
const urls = new Map();

export function toolAt(url) {
  return url.pathname.endsWith("/relic.html") ? "relic" : "map";
}

export function toolUrl(tool) {
  const current = new URL(location.href);
  if (toolAt(current) === tool) return current;
  return new URL(urls.get(tool) || (tool === "map" ? "./" : "relic.html"), current);
}

export function lastToolUrl(tool) {
  const href = urls.get(tool);
  return href ? new URL(href) : null;
}

export function rememberUrl(tool, url) {
  urls.set(tool, url.href);
}

export function replaceToolUrl(tool, url) {
  rememberUrl(tool, url);
  if (toolAt(new URL(location.href)) === tool) history.replaceState(null, "", url);
}
