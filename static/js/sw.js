// Service Worker for AVN School CMS
// Smart caching: Cache visited pages for offline access

const CACHE_NAME = 'avn-pwa-v1';
const STATIC_CACHE = 'avn-static-v1';

// Static assets to cache immediately on install
const STATIC_ASSETS = [
  '/',
  '/static/favicon.ico',
  '/static/android-chrome-192x192.png',
  '/static/android-chrome-512x512.png',
  '/static/site.webmanifest'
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

// Activate event - clean old caches
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(cacheNames => {
      return Promise.all(
        cacheNames
          .filter(name => name !== CACHE_NAME && name !== STATIC_CACHE)
          .map(name => caches.delete(name))
      );
    }).then(() => self.clients.claim())
  );
});

// Fetch event - smart caching strategy
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);

  // Skip non-GET requests
  if (event.request.method !== 'GET') return;

  // Skip external requests
  if (url.origin !== location.origin) return;

  // Network-only pages (results, admin, api)
  if (NETWORK_ONLY.some(path => url.pathname.startsWith(path))) {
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

  // For everything else: Cache-first, then network
  event.respondWith(
    caches.match(event.request).then(cachedResponse => {
      if (cachedResponse) {
        // Return cache, but also update cache in background
        fetch(event.request).then(response => {
          if (response.ok) {
            caches.open(CACHE_NAME).then(cache => {
              cache.put(event.request, response);
            });
          }
        }).catch(() => { });
        return cachedResponse;
      }

      // Not in cache - fetch and cache
      return fetch(event.request).then(response => {
        // Only cache successful HTML responses
        if (response.ok && response.headers.get('content-type')?.includes('text/html')) {
          const responseClone = response.clone();
          caches.open(CACHE_NAME).then(cache => {
            cache.put(event.request, responseClone);
          });
        }
        return response;
      }).catch(() => {
        // Offline fallback for HTML pages
        if (event.request.headers.get('accept')?.includes('text/html')) {
          return new Response(
            '<html><body style="font-family:sans-serif;text-align:center;padding:50px;">' +
            '<h1>📵 You\'re Offline</h1>' +
            '<p>Please check your internet connection.</p>' +
            '<p><small>Pages you\'ve visited before will still work offline.</small></p>' +
            '<button onclick="location.reload()">Retry</button></body></html>',
            { headers: { 'Content-Type': 'text/html' } }
          );
        }
      });
    })
  );
});

// ==========================================
// PUSH NOTIFICATIONS
// ==========================================

// Push event - receive notification from server
self.addEventListener('push', event => {
  console.log('[SW] Push notification received');

  let data = {
    title: 'AVN School',
    body: 'You have a new notification',
    url: '/',
    icon: '/static/android-chrome-192x192.png',
    badge: '/static/favicon-32x32.png',
    tag: 'avn-notification'
  };

  // Parse push data if available
  if (event.data) {
    try {
      data = { ...data, ...event.data.json() };
    } catch (e) {
      console.error('[SW] Error parsing push data:', e);
      data.body = event.data.text();
    }
  }

  const options = {
    body: data.body,
    icon: data.icon,
    badge: data.badge,
    tag: data.tag,
    requireInteraction: true,
    vibrate: [200, 100, 200],
    data: {
      url: data.url
    },
    actions: [
      { action: 'open', title: 'View' },
      { action: 'close', title: 'Dismiss' }
    ]
  };

  event.waitUntil(
    self.registration.showNotification(data.title, options)
  );
});

// Notification click - open the relevant page
self.addEventListener('notificationclick', event => {
  console.log('[SW] Notification clicked:', event.action);

  event.notification.close();

  if (event.action === 'close') {
    return;
  }

  // Get URL from notification data
  const urlToOpen = event.notification.data?.url || '/';

  event.waitUntil(
    clients.matchAll({ type: 'window', includeUncontrolled: true })
      .then(clientList => {
        // Check if there's already a window open with this URL
        for (const client of clientList) {
          if (client.url.includes(urlToOpen) && 'focus' in client) {
            return client.focus();
          }
        }
        // If no window is open, open a new one
        if (clients.openWindow) {
          return clients.openWindow(urlToOpen);
        }
      })
  );
});

// Handle push subscription change (e.g., when token is refreshed)
self.addEventListener('pushsubscriptionchange', event => {
  console.log('[SW] Push subscription changed');

  event.waitUntil(
    self.registration.pushManager.subscribe({
      userVisibleOnly: true,
      applicationServerKey: null // Will be set from client
    }).then(subscription => {
      // Re-subscribe on the server
      return fetch('/api/push/subscribe/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(subscription.toJSON())
      });
    })
  );
});
