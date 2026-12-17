<script>
	import { formatDate, formatHeure, formatPrix } from '#lib/api.js';
	import PhotoArtiste from '#lib/PhotoArtiste.svelte';

	let { data } = $props();

	const prixMin = (ev) => Math.min(...ev.billets.map((b) => Number(b.prix)));
	const complet = (ev) => ev.billets.every((b) => b.epuise);
	const premier = $derived(data.evenements[0]);
	const dernier = $derived(data.evenements.at(-1));
</script>

<svelte:head><title>Accueil — Le Fessestival</title></svelte:head>

<h1>Le Fessestival</h1>
<p class="sous-titre">Musique, food trucks et soirées en plein air</p>

<div class="cta">
	<a class="btn-principal" href="/billetterie">Acheter mes billets</a>
</div>

{#if data.erreur}
	<p class="erreur" role="alert">{data.erreur}</p>
{/if}

{#if premier}
	<section class="infos">
		<div><span>Dates</span><strong>{formatDate(premier.date_debut)}{#if dernier !== premier}&nbsp;→ {formatDate(dernier.date_debut)}{/if}</strong></div>
		<div><span>Lieu</span><strong>{premier.lieu}</strong></div>
		<div><span>Soirées</span><strong>{data.evenements.length}</strong></div>
		<div><span>Artistes</span><strong>{data.evenements.reduce((s, ev) => s + ev.artistes.length, 0)}</strong></div>
	</section>
{/if}

<div class="soirees">
	{#each data.evenements as ev (ev.id)}
		<article class="carte">
			<h2>{ev.nom}</h2>
			<p class="meta">{formatDate(ev.date_debut)} · {ev.lieu}</p>

			<ul>
				{#each ev.artistes as a (a.id)}
					<li>
						<PhotoArtiste artiste={a} taille={48} />
						<div class="artiste">
							<strong>{a.nom}</strong>
							{#if a.style}<small>{a.style}</small>{/if}
						</div>
						<time datetime={a.heure_passage}>{formatHeure(a.heure_passage)}</time>
					</li>
				{:else}
					<li class="vide">Programmation bientôt annoncée</li>
				{/each}
			</ul>

			{#if ev.billets.length}
				<p class="prix">Dès {formatPrix(prixMin(ev))}</p>
				{#if complet(ev)}
					<p class="complet">Complet</p>
				{:else}
					<a class="btn-principal" href="/billetterie?evenement={ev.id}">Réserver</a>
				{/if}
			{/if}
		</article>
	{:else}
		{#if !data.erreur}<p class="vide">Aucun événement pour le moment.</p>{/if}
	{/each}
</div>

<style>
	.meta::first-letter,
	.infos strong::first-letter {
		text-transform: uppercase;
	}
	.cta {
		text-align: center;
		margin-bottom: 3rem;
	}
	.infos {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
		gap: 1rem;
		margin-bottom: 2.5rem;
		padding: 1.25rem 0;
		border-top: 1px solid var(--bord);
		border-bottom: 1px solid var(--bord);
		text-align: center;
	}
	.infos span {
		display: block;
		color: #888;
		font-size: 0.8rem;
		text-transform: uppercase;
		letter-spacing: 0.1em;
		margin-bottom: 0.3rem;
	}
	.infos strong {
		display: block;
		color: #fff;
	}
	.soirees {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
		gap: 1.25rem;
	}
	.carte {
		display: flex;
		flex-direction: column;
	}
	.meta {
	}
	ul {
		list-style: none;
		padding: 0;
		margin: 0 0 1.5rem;
		flex: 1;
	}
	li {
		display: flex;
		gap: 0.9rem;
		align-items: center;
		padding: 0.6rem 0;
		border-top: 1px solid var(--bord);
	}
	.artiste {
		flex: 1;
		display: flex;
		flex-direction: column;
	}
	time {
		color: var(--neon-clair);
		font-weight: 700;
		font-variant-numeric: tabular-nums;
	}
	small,
	.vide {
		color: #888;
	}
	.complet {
		color: #ffb35c !important;
		font-weight: 700;
	}
</style>
