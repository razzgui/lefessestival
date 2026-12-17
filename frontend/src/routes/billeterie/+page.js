import { redirect } from '@sveltejs/kit';

// Ancienne adresse (avec un seul t) : on redirige vers /billetterie
export function load({ url }) {
	redirect(308, '/billetterie' + url.search);
}
