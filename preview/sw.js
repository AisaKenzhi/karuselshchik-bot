/* WorthIt? service worker: offline app shell. Never touches canister/backend calls. */
const VERSION = "worthit-v2";
const SHELL_CACHE = `${VERSION}-shell`;
const ASSET_CACHE = `${VERSION}-assets`;

const SHELL_URLS = [
  "./",
  "./index.html",
  "./manifest.json",
  "./icon.svg",
  "./icon-192.png",
  "./icon-512.png",
  "./apple-touch-icon.png",
];

// Built bundle URLs (hashed JS/CSS) are discovered from index.html so the very first
// visit can already be reloaded offline.
async function discoverBuiltAssets() {
  try {
    const response = await fetch("./index.html", { cache: "reload" });
    const html = await response.text();
    const urls = [];
    const pattern = /(?:src|href)="([^"]+\.(?:js|css|woff2|png|svg))"/g;
    let match = pattern.exec(html);
    while (match) {
      const resolved = new URL(match[1], self.location.href);
      if (resolved.origin === self.location.origin) urls.push(resolved.href);
      match = pattern.exec(html);
    }
    return urls;
  } catch {
    return [];
  }
}

self.addEventListener("install", (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(SHELL_CACHE);
      const built = await discoverBuiltAssets();
      await Promise.all(
        [...SHELL_URLS, "./mobile.css", ...built].map((url) =>
          cache.add(new Request(url, { cache: "reload" })).catch(() => undefined),
        ),
      );
      await self.skipWaiting();
    })(),
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((k) => k.startsWith("worthit-") && k !== SHELL_CACHE && k !== ASSET_CACHE)
            .map((k) => caches.delete(k)),
        ),
      )
      .then(() => self.clients.claim()),
  );
});

function isBackendCall(url) {
  return (
    url.pathname.startsWith("/api/") ||
    url.pathname.includes("/api/v2/") ||
    url.pathname.includes("/api/v3/") ||
    url.hostname.endsWith("ic0.app") ||
    url.hostname.endsWith("icp0.io") ||
    url.hostname.endsWith("icp-api.io") ||
    url.hostname.endsWith("id.ai")
  );
}

function withTimeout(promise, ms) {
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error("timeout")), ms);
    promise.then(
      (v) => {
        clearTimeout(t);
        resolve(v);
      },
      (e) => {
        clearTimeout(t);
        reject(e);
      },
    );
  });
}

async function networkFirst(request, cacheName, fallbackUrl) {
  const cache = await caches.open(cacheName);
  try {
    const response = await withTimeout(fetch(request), 4000);
    if (response && response.ok) cache.put(request, response.clone());
    return response;
  } catch (err) {
    const cached = (await cache.match(request)) || (fallbackUrl ? await cache.match(fallbackUrl) : undefined);
    if (cached) return cached;
    const shell = await caches.open(SHELL_CACHE);
    const index = fallbackUrl ? await shell.match(fallbackUrl) : undefined;
    if (index) return index;
    throw err;
  }
}

async function staleWhileRevalidate(request) {
  const cache = await caches.open(ASSET_CACHE);
  const cached = (await cache.match(request)) || (await (await caches.open(SHELL_CACHE)).match(request));
  const refresh = fetch(request)
    .then((response) => {
      if (response && response.ok && response.type === "basic") cache.put(request, response.clone());
      return response;
    })
    .catch(() => undefined);
  if (cached) {
    refresh.catch(() => undefined);
    return cached;
  }
  const fresh = await refresh;
  if (fresh) return fresh;
  return Response.error();
}

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (isBackendCall(url)) return;

  if (request.mode === "navigate") {
    event.respondWith(networkFirst(new Request("./index.html"), SHELL_CACHE, "./index.html"));
    return;
  }

  if (url.pathname.endsWith("/env.json")) {
    event.respondWith(networkFirst(request, ASSET_CACHE));
    return;
  }

  event.respondWith(staleWhileRevalidate(request));
});
