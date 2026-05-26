const CACHE = 'friday-v1';
const ASSETS = [
  '/',
  '/static/css/style.css',
  '/static/js/app-core.js',
  '/static/js/app.js',
  '/static/js/system-status.js',
  '/static/js/activity.js',
  '/static/js/gemini-nano.js',
  '/static/js/settings.js',
  '/static/js/voice-tts.js',
  '/static/js/voice-transcript.js',
  '/static/js/voice-visualizer.js',
  '/static/js/ui.js',
  '/static/js/diagnostics.js',
  '/static/js/screenshots.js',
  '/static/js/reminders.js',
  '/static/js/bootstrap.js',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(clients.claim());
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;
  event.respondWith(
    caches.match(request).then((cached) => cached || fetch(request))
  );
});
