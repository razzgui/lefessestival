<script>
	import { formatPrix } from '#lib/api.js';

	let { data } = $props();
	const c = $derived(data.commande);
</script>

<svelte:head><title>Commande confirmée — Le Fessestival</title></svelte:head>

<h1>Billetterie</h1>
<p class="sous-titre">Le Fessestival</p>

<section class="carte confirmation">
	<h2>Merci {c.prenom} !</h2>
	<p>
		Ta commande au nom de <strong>{c.prenom} {c.nom}</strong> ({c.email}) est enregistrée.
	</p>
	<p class="ref">Référence <code>{c.reference.slice(0, 8).toUpperCase()}</code></p>

	<ul>
		{#each c.lignes as l}
			<li>
				<span>{l.quantite} × {l.billet} <small>— {l.evenement}</small></span>
				<span>{formatPrix(l.sous_total)}</span>
			</li>
		{/each}
	</ul>

	<div class="total">
		<span>Total</span>
		<strong>{formatPrix(c.total)}</strong>
	</div>

	<a class="btn-principal" href="/billetterie">Nouvelle commande</a>
</section>

<style>
	.confirmation {
		text-align: center;
		border-color: var(--neon);
		box-shadow: 0 0 24px rgba(176, 38, 255, 0.5);
	}
	.confirmation h2 {
		color: var(--neon-clair);
		font-size: 1.75rem;
	}
	code {
		font-size: 1.2rem;
		color: #fff;
		background: #1a1024;
		border: 1px solid var(--bord);
		padding: 0.2rem 0.6rem;
		border-radius: 6px;
		letter-spacing: 0.1em;
	}
	ul {
		list-style: none;
		padding: 0;
		margin: 1.5rem auto;
		max-width: 480px;
		text-align: left;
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
		max-width: 480px;
		margin: 0 auto 1.5rem;
		border-top: 1px solid var(--bord);
		padding-top: 1rem;
	}
	.total strong {
		font-size: 1.75rem;
		color: var(--neon-clair);
		text-shadow: 0 0 10px var(--neon);
	}
</style>
