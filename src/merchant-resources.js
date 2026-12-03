// The panel and background preload share the same in-flight or completed request.
function cachedResource(url, read) {
  let pending;
  return (priority = "auto") => {
    if (!pending) {
      pending = fetch(url, { priority })
        .then((response) => {
          if (!response.ok) throw Error(`商店资源加载失败（${response.status}）`);
          return read(response);
        })
        .catch((error) => {
          pending = undefined;
          throw error;
        });
    }
    return pending;
  };
}

export const merchantCatalog = cachedResource(
  "data/merchants.json?v=merchant-1", (response) => response.json(),
);
export const merchantTemplate = cachedResource(
  "merchant.html?v=startup-2", (response) => response.text(),
);
export const merchantModule = new URL("./merchant.js?v=shop-preload-1", import.meta.url).href;

export function preloadMerchant() {
  const link = document.createElement("link");
  link.rel = "modulepreload";
  link.href = merchantModule;
  link.fetchPriority = "low";
  document.head.append(link);
  return Promise.allSettled([merchantCatalog("low"), merchantTemplate("low")]);
}
