// Keeps the game on the phone after the first time, so that it opens quickly and also without a connection.
// Large files carry the version in their address and never change; everything else is asked for first and kept as a reserve.
const STORE = 'izba-0.19.0';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', event => event.waitUntil((async () => {
	for (const name of await caches.keys()) if (name.startsWith('izba-') && name !== STORE) await caches.delete(name);
	await self.clients.claim();
})()));
self.addEventListener('fetch', event => {
	const url = new URL(event.request.url);
	if (event.request.method !== 'GET' || url.origin !== location.origin || url.pathname.endsWith('.apk')) return;
	event.respondWith((async () => {
		const store = await caches.open(STORE);
		const keep = async () => {
			// a page that was asked for minutes ago may be an older version: always ask whether there is a newer one
			const answer = await fetch(url.searchParams.has('v') ? event.request : new Request(event.request.url, { cache: 'no-cache' }));
			if (answer.status === 200) event.waitUntil(store.put(event.request, answer.clone()).catch(() => {}));
			return answer;
		};
		if (url.searchParams.has('v')) return await store.match(event.request) || keep();
		try { return await keep(); } catch (error) {
			const kept = await store.match(event.request, { ignoreSearch: true });
			if (kept) return kept;
			throw error;
		}
	})());
});
