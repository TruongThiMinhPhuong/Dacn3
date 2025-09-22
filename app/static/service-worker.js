self.addEventListener('install', function(e) {
  e.waitUntil(
    caches.open('sign-lang-cache').then(function(cache) {
      return cache.addAll([
        '/',
        '/static/style.css',
        '/static/script.js',
        '/static/icon-192.png',
        '/static/icon-512.png'
      ]);
    })
  );
});

self.addEventListener('fetch', function(e) {
  e.respondWith(
    caches.match(e.request).then(function(response) {
      return response || fetch(e.request);
    })
  );
});
