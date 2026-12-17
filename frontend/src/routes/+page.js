import { getEvenements } from '#lib/api.js';

export async function load({ fetch }) {
	try {
		return { evenements: await getEvenements(fetch), erreur: null };
	} catch (e) {
		return { evenements: [], erreur: e.message };
	}
}
