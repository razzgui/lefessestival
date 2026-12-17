// Client pour l'API Django (voir backend/festival/urls.py).
// En dev, /api est redirigé vers http://127.0.0.1:8000 par le proxy de vite.config.js.

const BASE = '/api';

export class ApiError extends Error {
	constructor(status, data) {
		super(data?.erreur ?? `Erreur ${status}`);
		this.status = status;
		this.data = data;
	}
}

function getCookie(name) {
	const match = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'));
	return match ? decodeURIComponent(match[1]) : null;
}

async function request(path, { method = 'GET', body, fetch: f = fetch } = {}) {
	const headers = { Accept: 'application/json' };
	if (method !== 'GET') {
		// Django exige un jeton CSRF pour les POST : on le récupère une fois via /api/csrf/
		if (!getCookie('csrftoken')) await f(`${BASE}/csrf/`, { credentials: 'same-origin' });
		headers['Content-Type'] = 'application/json';
		headers['X-CSRFToken'] = getCookie('csrftoken') ?? '';
	}

	let res;
	try {
		res = await f(BASE + path, {
			method,
			headers,
			credentials: 'same-origin',
			body: body === undefined ? undefined : JSON.stringify(body)
		});
	} catch {
		throw new ApiError(0, { erreur: 'Impossible de contacter le serveur.' });
	}

	const data = await res.json().catch(() => null);
	if (!res.ok) {
		throw new ApiError(res.status, data ?? { erreur: res.status === 502 || res.status === 504 ? 'Le serveur Django ne répond pas.' : undefined });
	}
	return data;
}

export const getEvenements = (f) => request('/evenements/', { fetch: f });
export const getEvenement = (id, f) => request(`/evenements/${id}/`, { fetch: f });
export const getBillets = (f) => request('/billets/', { fetch: f });
export const getCommande = (reference, f) => request(`/commandes/${reference}/`, { fetch: f });

/** @param {{nom: string, prenom: string, email: string, articles: {billet_id: number, quantite: number}[]}} commande */
export const passerCommande = (commande) => request('/commandes/', { method: 'POST', body: commande });

// --- Formatage ---------------------------------------------------------------

export const formatPrix = (v) =>
	new Intl.NumberFormat('fr-CH', { style: 'currency', currency: 'CHF' }).format(Number(v));

export const formatDate = (iso) =>
	new Intl.DateTimeFormat('fr-CH', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(new Date(iso));

export const formatHeure = (iso) =>
	new Intl.DateTimeFormat('fr-CH', { hour: '2-digit', minute: '2-digit' }).format(new Date(iso));
