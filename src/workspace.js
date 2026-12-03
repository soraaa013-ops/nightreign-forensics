import { lastToolUrl, rememberUrl, toolAt, toolUrl } from "./workspace-url.js?v=startup-2";

const initial = document.querySelector("[data-workspace]");
let active = initial.dataset.workspace;
let navigation = 0;
const views = new Map([[active, { element: initial, title: document.title }]]);
rememberUrl(active, new URL(location.href));

async function loadView(tool, url) {
  const response = await fetch(url.pathname);
  if (!response.ok) throw Error("workspace");
  const html = new DOMParser().parseFromString(await response.text(), "text/html");
  const element = html.querySelector(`[data-workspace="${tool}"]`);
  if (!element) throw Error("workspace");
  return {
    element: document.importNode(element, true),
    title: html.title,
    modules: [...html.querySelectorAll("script[data-workspace-module]")].map(script => script.getAttribute("src")),
  };
}

function show(tool, view) {
  views.get(active).element.hidden = true;
  active = tool;
  document.body.classList.toggle("map-page", tool === "map");
  view.element.hidden = false;
  document.title = view.title;
  const heading = view.element.querySelector("h1");
  heading.tabIndex = -1;
  heading.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

document.addEventListener("click", async event => {
  const link = event.target.closest("a[data-switch]");
  if (!link || event.defaultPrevented || event.button !== 0 || event.ctrlKey ||
      event.metaKey || event.shiftKey || event.altKey) return;
  const target = link.dataset.switch;
  event.preventDefault();
  const ticket = ++navigation;
  if (target === active) return;
  const url = toolUrl(target);
  try {
    const fresh = !views.has(target);
    const view = views.get(target) || await loadView(target, url);
    if (ticket !== navigation) return;
    rememberUrl(active, new URL(location.href));
    history.pushState(null, "", url);
    if (fresh) {
      views.set(target, view);
      document.body.append(view.element);
    }
    show(target, view);
    if (fresh) await Promise.all(view.modules.map(path => import(new URL(path, location.href))));
  } catch {
    if (ticket === navigation) location.assign(url.href);
  }
});

window.addEventListener("popstate", () => {
  navigation++;
  const url = new URL(location.href);
  const target = toolAt(url);
  const saved = lastToolUrl(target);
  if (target === active && saved?.search === url.search) return; // In-page anchor.
  if (saved?.search === url.search && views.has(target)) {
    show(target, views.get(target));
  } else {
    // Older history entries may describe different filters or a different report.
    location.reload();
  }
});
