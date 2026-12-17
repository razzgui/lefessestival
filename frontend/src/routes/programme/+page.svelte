<script>
	import { formatDate, formatHeure } from '#lib/api.js';
	import PhotoArtiste from '#lib/PhotoArtiste.svelte';

	let { data } = $props();

	const credits = $derived(
		data.evenements.flatMap((ev) => ev.artistes).filter((a) => a.photo && a.credit_photo)
	);
</script>

<svelte:head><title>Programme — Le Fessestival</title></svelte:head>

<h1>Programme</h1>
<p class="sous-titre">Le Fessestival</p>

{#if data.erreur}
	<p class="erreur" role="alert">{data.erreur}</p>
{/if}

{#each data.evenements as ev (ev.id)}
	<section class="soiree">
		<h2>{ev.nom}</h2>
		<p class="meta">{formatDate(ev.date_debut)} · {ev.lieu}</p>
		{#if ev.description}<p class="desc">{ev.description}</p>{/if}

		<div class="artistes">
			{#each ev.artistes as a (a.id)}
				<article class="carte">
					<div class="photo">
						<PhotoArtiste artiste={a} taille={220} rond={false} />
					</div>
					<time datetime={a.heure_passage}>{formatHeure(a.heure_passage)}</time>
					<h3>{a.nom}</h3>
					{#if a.style}<p>{a.style}</p>{/if}
				</article>
			{:else}
				<p class="desc">Programmation bientôt annoncée.</p>
			{/each}
		</div>

		<a class="btn-principal" href="/billetterie?evenement={ev.id}">Billets pour cette soirée</a>
	</section>
{/each}

{#if credits.length}
	<p class="credits">
		Crédits photos :
		{#each credits as a, i}
			{a.nom} — {a.credit_photo}{i < credits.length - 1 ? ' · ' : ''}
		{/each}
	</p>
{/if}

<style>
	.meta::first-letter {
		text-transform: uppercase;
	}
	.soiree {
		margin-bottom: 3rem;
	}
	.soiree > h2 {
		margin: 0;
		color: #fff;
	}
	.meta {
		color: #999;
		margin: 0.25rem 0 0.5rem;
	}
	.desc {
		color: var(--texte-doux);
	}
	.artistes {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
		gap: 1.25rem;
		margin: 1.25rem 0 1.5rem;
	}
	.carte {
		padding: 1rem;
		text-align: center;
	}
	.photo {
		display: flex;
		justify-content: center;
		margin-bottom: 0.9rem;
	}
	/* la photo prend toute la largeur de la carte */
	.photo :global(img),
	.photo :global(.initiales) {
		width: 100%;
		height: 240px;
	}
	time {
		display: block;
		color: var(--neon-clair);
		font-weight: 700;
		font-variant-numeric: tabular-nums;
		text-shadow: 0 0 6px var(--neon);
	}
	h3 {
		margin: 0.3rem 0;
		font-size: 1.3rem;
		color: #fff;
		text-transform: uppercase;
		letter-spacing: 0.05em;
	}
	.carte p {
		margin: 0;
	}
	.credits {
		font-size: 0.75rem;
		color: #666;
		text-align: center;
	}
</style>
