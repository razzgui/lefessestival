<script>
	import { goto, invalidateAll } from '$app/navigation';
	import { formatDate, formatPrix, passerCommande } from '#lib/api.js';

	const MAX = 10;

	let { data } = $props();

	// quantites : { [billet_id]: quantite }
	let quantites = $state({});
	let client = $state({ prenom: '', nom: '', email: '' });
	let envoi = $state(false);
	let erreur = $state(null);
	let erreursChamps = $state({});

	// La soirée choisie depuis l'accueil (?evenement=id) est affichée en premier
	const evenements = $derived([
		...data.evenements.filter((ev) => ev.id === data.selection),
		...data.evenements.filter((ev) => ev.id !== data.selection)
	]);
	// Un billet valable plusieurs soirs (Pass VIP) apparaît dans chaque soirée : on garde un seul exemplaire
	const billets = $derived([
		...new Map(data.evenements.flatMap((ev) => ev.billets).map((b) => [b.id, b])).values()
	]);
	const pass = $derived(billets.filter((b) => b.multi_soirees));
	const billetsSoiree = (ev) => ev.billets.filter((b) => !b.multi_soirees);
	// « vendredi 16 et samedi 17 juillet 2027 »
	const datesPass = (b) => {
		const dates = data.evenements.filter((ev) => b.evenements.some((e) => e.id === ev.id)).map((ev) => new Date(ev.date_debut));
		const jour = (d) => d.toLocaleDateString('fr-CH', { weekday: 'long', day: 'numeric' });
		const fin = dates.at(-1)?.toLocaleDateString('fr-CH', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
		return [...dates.slice(0, -1).map(jour), fin].join(' et ');
	};
	const libelleSoirees = (b) => (b.multi_soirees ? `les ${b.evenements.length} soirs` : b.evenement);
	const lignes = $derived(
		billets.filter((b) => quantites[b.id] > 0).map((b) => ({ ...b, quantite: quantites[b.id] }))
	);
	const total = $derived(lignes.reduce((s, l) => s + Number(l.prix) * l.quantite, 0));
	const nbBillets = $derived(lignes.reduce((s, l) => s + l.quantite, 0));

	const maxPour = (b) => Math.min(MAX, b.quantite_dispo);

	function changer(b, delta) {
		quantites[b.id] = Math.max(0, Math.min(maxPour(b), (quantites[b.id] ?? 0) + delta));
	}

	async function commander(e) {
		e.preventDefault();
		if (nbBillets === 0) return;
		erreur = null;
		erreursChamps = {};
		envoi = true;
		try {
			const commande = await passerCommande({
				...client,
				articles: lignes.map((l) => ({ billet_id: l.id, quantite: l.quantite }))
			});
			await goto(`/billetterie/commande/${commande.reference}`);
		} catch (err) {
			erreur = err.message;
			erreursChamps = err.data?.champs ?? {};
			// Le stock a pu changer (ex. billets épuisés entre-temps) : on recharge les quantités
			if (err.status === 409) await invalidateAll();
		} finally {
			envoi = false;
		}
	}
</script>

<svelte:head>
	<title>Billetterie — Le Fessestival</title>
</svelte:head>

<h1>Billetterie</h1>
<p class="sous-titre">Le Fessestival</p>

{#if data.erreur}
	<p class="erreur" role="alert">{data.erreur}</p>
{/if}

{#snippet carteBillet(b)}
	<article class="carte" class:actif={quantites[b.id] > 0} class:epuise={b.epuise}>
		<h2>{b.type}</h2>
		{#if b.description}<p>{b.description}</p>{/if}
		<p class="prix">{formatPrix(b.prix)}</p>
		{#if b.epuise}
			<p class="stock">Épuisé</p>
		{:else}
			<div class="quantite">
				<button type="button" onclick={() => changer(b, -1)} disabled={!quantites[b.id]} aria-label="Retirer un {b.type}">−</button>
				<span aria-live="polite">{quantites[b.id] ?? 0}</span>
				<button type="button" onclick={() => changer(b, 1)} disabled={(quantites[b.id] ?? 0) >= maxPour(b)} aria-label="Ajouter un {b.type}">+</button>
			</div>
			{#if b.quantite_dispo <= 20}<p class="stock">Plus que {b.quantite_dispo} places</p>{/if}
		{/if}
	</article>
{/snippet}

<form onsubmit={commander} novalidate>
	{#each evenements as ev (ev.id)}
		<section class="soiree" class:selection={ev.id === data.selection}>
			<h2>{ev.nom}</h2>
			<p class="meta">{formatDate(ev.date_debut)} · {ev.lieu}</p>

			<div class="billets">
				{#each billetsSoiree(ev) as b (b.id)}
					{@render carteBillet(b)}
				{:else}
					<p class="vide">Pas de billets en vente pour cette soirée.</p>
				{/each}
			</div>
		</section>
	{/each}

	{#if pass.length}
		<section class="soiree pass">
			<h2>Les deux soirs</h2>
			<p class="meta">{datesPass(pass[0])} · un seul billet pour tout le festival</p>
			<div class="billets">
				{#each pass as b (b.id)}
					{@render carteBillet(b)}
				{/each}
			</div>
		</section>
	{/if}

	<section class="carte recap">
		{#if lignes.length}
			<ul>
				{#each lignes as l (l.id)}
					<li>
						<span>{l.quantite} × {l.type} <small>— {libelleSoirees(l)}</small></span>
						<span>{formatPrix(Number(l.prix) * l.quantite)}</span>
					</li>
				{/each}
			</ul>
		{/if}

		<div class="champs">
			<label>
				Prénom
				<input type="text" bind:value={client.prenom} autocomplete="given-name" required />
				{#if erreursChamps.prenom}<span class="erreur">{erreursChamps.prenom}</span>{/if}
			</label>
			<label>
				Nom
				<input type="text" bind:value={client.nom} autocomplete="family-name" required />
				{#if erreursChamps.nom}<span class="erreur">{erreursChamps.nom}</span>{/if}
			</label>
		</div>
		<label>
			Email
			<input type="email" bind:value={client.email} autocomplete="email" required />
			{#if erreursChamps.email}<span class="erreur">{erreursChamps.email}</span>{/if}
		</label>

		<div class="total">
			<span>Total</span>
			<strong>{formatPrix(total)}</strong>
		</div>

		{#if erreursChamps.articles}<p class="erreur">{erreursChamps.articles}</p>{/if}
		{#if erreur && !Object.keys(erreursChamps).length}<p class="erreur" role="alert">{erreur}</p>{/if}

		<button class="btn-principal" type="submit" disabled={nbBillets === 0 || envoi}>
			{envoi ? 'Envoi…' : nbBillets ? `Commander ${nbBillets} billet${nbBillets > 1 ? 's' : ''}` : 'Commander'}
		</button>
	</section>
</form>

<style>
	.meta::first-letter {
		text-transform: uppercase;
	}
	.soiree {
		margin-bottom: 2.5rem;
	}
	.soiree > h2 {
		margin: 0;
		color: #fff;
	}
	.soiree.pass {
		padding-top: 2rem;
		border-top: 1px solid var(--bord);
	}
	.soiree.pass .carte {
		border-color: var(--neon);
		box-shadow: 0 0 12px rgba(176, 38, 255, 0.3);
	}
	.soiree.selection > h2,
	.soiree.pass > h2 {
		color: var(--neon-clair);
		text-shadow: 0 0 8px var(--neon);
	}
	.meta {
		color: #999;
		margin: 0.25rem 0 1rem;
	}
	.billets {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
		gap: 1.25rem;
	}
	.carte.epuise {
		opacity: 0.45;
	}
	.stock {
		color: #ffb35c !important;
		font-size: 0.9rem;
		margin: 0.75rem 0 0 !important;
	}
	.vide {
		color: #777;
	}

	.quantite {
		display: flex;
		align-items: center;
		gap: 1rem;
	}
	.quantite span {
		min-width: 2ch;
		text-align: center;
		font-size: 1.25rem;
		font-variant-numeric: tabular-nums;
	}
	.quantite button {
		width: 2.25rem;
		height: 2.25rem;
		border-radius: 50%;
		border: 1px solid var(--neon);
		background: transparent;
		color: var(--neon-clair);
		font-size: 1.25rem;
		cursor: pointer;
	}
	.quantite button:hover:not(:disabled) {
		background: var(--neon);
		color: #000;
	}
	.quantite button:disabled {
		border-color: var(--bord);
		color: #555;
		cursor: not-allowed;
	}

	.recap {
		display: grid;
		gap: 1rem;
	}
	.recap:hover {
		border-color: var(--bord);
		box-shadow: none;
	}
	.champs {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 1rem;
	}
	@media (max-width: 600px) {
		.champs {
			grid-template-columns: 1fr;
		}
	}
	ul {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	li {
		display: flex;
		justify-content: space-between;
		gap: 1rem;
		padding: 0.4rem 0;
	}
	small {
		color: #888;
	}
	.total {
		display: flex;
		justify-content: space-between;
		align-items: baseline;
		border-top: 1px solid var(--bord);
		padding-top: 1rem;
		font-size: 1.1rem;
	}
	.total strong {
		font-size: 1.75rem;
		color: var(--neon-clair);
		text-shadow: 0 0 10px var(--neon);
	}
</style>
