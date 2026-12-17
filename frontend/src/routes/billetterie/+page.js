import { getEvenements } from '#lib/api.js';

export async function load({ fetch, url }) {
	const selection = Number(url.searchParams.get('evenement')) || null;
	try {
		return { evenements: await getEvenements(fetch), selection, erreur: null };
	} catch (e) {
		return { evenements: [], selection, erreur: e.message };
	}
}
