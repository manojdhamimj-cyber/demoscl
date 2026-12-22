// Service Worker for AVN School CMS
// Smart caching: Cache visited pages for offline access
// Auto-updates when server files change

const CACHE_NAME = 'avn-pwa-v10';
const STATIC_CACHE = 'avn-static-v10';
let CURRENT_VERSION = null;

// Check for updates every time SW activates or page loads
async function checkForUpdates() {
  try {
    const response = await fetch('/api/site-version/', { cache: 'no-store' });
    const data = await response.json();
    const storedVersion = CURRENT_VERSION;

    if (storedVersion && storedVersion !== data.version) {
      console.log('[SW] New version detected! Clearing caches...');
      // Clear all caches
      const cacheNames = await caches.keys();
      await Promise.all(cacheNames.map(name => caches.delete(name)));
      // Notify all clients to refresh
      const clients = await self.clients.matchAll();
      clients.forEach(client => {
        client.postMessage({ type: 'UPDATE_AVAILABLE', version: data.version });
      });
    }
    CURRENT_VERSION = data.version;
  } catch (e) {
    console.log('[SW] Version check failed (offline?)');
  }
}

// Static assets to cache immediately on install
const STATIC_ASSETS = [
  '/',
  '/static/favicon.ico',
  '/static/android-chrome-192x192.png',
  '/static/android-chrome-512x512.png',
  '/static/site.webmanifest',
  'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css',
  'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css',
  'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Poppins:wght@600;700;800&family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap',
  'https://cdn.jsdelivr.net/npm/aos@2.3.4/dist/aos.css'
];

// Pages that ALWAYS need network (database queries)
const NETWORK_ONLY = [
  '/academics/results/',
  '/admin/',
  '/api/'
];

// Install event - cache static assets
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(STATIC_CACHE)
      .then(cache => cache.addAll(STATIC_ASSETS))
      .then(() => self.skipWaiting())
  );
});

// Activate event - clean old caches and check for updates
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(cacheNames => {
      return Promise.all(
        cacheNames
          .filter(name => name !== CACHE_NAME && name !== STATIC_CACHE)
          .map(name => caches.delete(name))
      );
    }).then(() => self.clients.claim())
      .then(() => checkForUpdates())
  );
});

// Fetch event - smart caching strategy
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);

  // Skip non-GET requests
  if (event.request.method !== 'GET') return;

  const isSameOrigin = url.origin === location.origin;

  // Network-only pages (results, admin, api)
  if (isSameOrigin && NETWORK_ONLY.some(path => url.pathname.startsWith(path))) {
    event.respondWith(
      fetch(event.request).catch(() => {
        return new Response(
          '<html><body style="font-family:sans-serif;text-align:center;padding:50px;">' +
          '<h1>📡 Internet Required</h1>' +
          '<p>This feature requires an internet connection.</p>' +
          '<button onclick="location.reload()">Try Again</button></body></html>',
          { headers: { 'Content-Type': 'text/html' } }
        );
      })
    );
    return;
  }

  // For HTML pages: NETWORK-FIRST (always try fresh, fallback to cache)
  if (isSameOrigin && event.request.headers.get('accept')?.includes('text/html')) {
    event.respondWith(
      fetch(event.request)
        .then(response => {
          if (response.ok) {
            const clone = response.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
          }
          return response;
        })
        .catch(() => caches.match(event.request).then(cached => {
          if (cached) return cached;
          return new Response(
            '<html><body style="font-family:sans-serif;text-align:center;padding:50px;">' +
            '<h1>📵 Offline</h1><p>Check your connection.</p>' +
            '<button onclick="location.reload()">Retry</button></body></html>',
            { headers: { 'Content-Type': 'text/html' } }
          );
        }))
    );
    return;
  }

  // For static assets (CSS, JS, images) and external CDNs: Stale-while-revalidate
  event.respondWith(
    caches.match(event.request).then(cached => {
      const fetchPromise = fetch(event.request).then(response => {
        // Cache successful responses or opaque responses (from CDNs)
        if (response.ok || response.type === 'opaque') {
          caches.open(STATIC_CACHE).then(cache => cache.put(event.request, response.clone()));
        }
        return response;
      }).catch(() => {
        if (cached) return cached;
        return Response.error();
      });
      return cached || fetchPromise;
    })
  );
});

// ==================== PUSH NOTIFICATIONS ====================
self.addEventListener('push', function (event) {
  if (event.data) {
    const data = event.data.json();
    const options = {
      body: data.body,
      icon: data.icon || '/static/android-chrome-192x192.png',
      badge: data.badge || '/static/badge.png',
      vibrate: data.vibrate || [200, 100, 200, 100, 200],
      silent: data.silent === false ? false : undefined,
      renovate: data.renovate || false,
      data: {
        dateOfArrival: Date.now(),
        url: data.url || '/'
      },
      requireInteraction: data.requireInteraction || true
    };

    // Set app badge count (the number on the home screen icon)
    if ('setAppBadge' in navigator) {
      navigator.setAppBadge(1).catch(e => { });
    }

    event.waitUntil(
      self.registration.showNotification(data.title, options)
    );
  }
});

self.addEventListener('notificationclick', function (event) {
  event.notification.close();

  // Clear PWA badge count
  if ('clearAppBadge' in navigator) {
    navigator.clearAppBadge().catch(error => {
      console.error('Error clearing badge:', error);
    });
  }

  event.waitUntil(
    clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (clientList) {
      // Check if validation url is already open
      const urlToOpen = event.notification.data.url;

      for (var i = 0; i < clientList.length; i++) {
        var client = clientList[i];
        if (client.url.includes(urlToOpen) && 'focus' in client)
          return client.focus();
      }

      if (clients.openWindow)
        return clients.openWindow(urlToOpen);
    })
  );
});
