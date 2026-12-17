import { error } from '@sveltejs/kit';
import { getCommande } from '#lib/api.js';

export async function load({ fetch, params }) {
	try {
		return { commande: await getCommande(params.reference, fetch) };
	} catch (e) {
		error(e.status || 500, e.status === 404 ? 'Commande introuvable' : e.message);
	}
}
