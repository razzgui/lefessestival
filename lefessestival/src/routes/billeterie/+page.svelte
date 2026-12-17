<script>
	const billets = [
		{ id: 'jour', nom: 'Pass 1 jour', description: 'Accès au festival pour une journée', prix: 45 },
		{ id: 'weekend', nom: 'Pass week-end', description: 'Accès aux 3 jours du festival', prix: 110 },
		{ id: 'vip', nom: 'Pass VIP', description: '3 jours + espace VIP + bar dédié', prix: 220 }
	];

	let quantites = $state(Object.fromEntries(billets.map((b) => [b.id, 0])));
	let nom = $state('');
	let email = $state('');
	let confirme = $state(false);

	let total = $derived(billets.reduce((s, b) => s + b.prix * quantites[b.id], 0));
	let nbBillets = $derived(Object.values(quantites).reduce((s, q) => s + q, 0));

	function changer(id, delta) {
		quantites[id] = Math.max(0, Math.min(10, quantites[id] + delta));
	}

	function commander(e) {
		e.preventDefault();
		if (nbBillets === 0) return;
		confirme = true;
	}

	function recommencer() {
		for (const b of billets) quantites[b.id] = 0;
		nom = '';
		email = '';
		confirme = false;
	}
</script>

<svelte:head>
	<title>Billeterie — Le Fessestival</title>
</svelte:head>

<main>
	<h1>Billeterie</h1>
	<p class="sous-titre">Le Fessestival</p>

	{#if confirme}
		<section class="carte confirmation">
			<h2>Merci {nom} !</h2>
			<p>Ta commande de <strong>{nbBillets} billet{nbBillets > 1 ? 's' : ''}</strong> pour un total de <strong>{total} €</strong> est enregistrée.</p>
			<p>Un récapitulatif sera envoyé à <strong>{email}</strong>.</p>
			<button class="btn-principal" onclick={recommencer}>Nouvelle commande</button>
		</section>
	{:else}
		<form onsubmit={commander}>
			<div class="billets">
				{#each billets as b (b.id)}
					<article class="carte" class:actif={quantites[b.id] > 0}>
						<h2>{b.nom}</h2>
						<p>{b.description}</p>
						<p class="prix">{b.prix} €</p>
						<div class="quantite">
							<button type="button" onclick={() => changer(b.id, -1)} aria-label="Retirer un {b.nom}">−</button>
							<span>{quantites[b.id]}</span>
							<button type="button" onclick={() => changer(b.id, 1)} aria-label="Ajouter un {b.nom}">+</button>
						</div>
					</article>
				{/each}
			</div>

			<section class="carte recap">
				<label>
					Nom
					<input type="text" bind:value={nom} required />
				</label>
				<label>
					Email
					<input type="email" bind:value={email} required />
				</label>
				<div class="total">
					<span>Total</span>
					<strong>{total} €</strong>
				</div>
				<button class="btn-principal" type="submit" disabled={nbBillets === 0}>
					Commander
				</button>
			</section>
		</form>
	{/if}
</main>

<style>
	:global(body) {
		margin: 0;
		background: #000;
		color: #eee;
		font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
	}

	main {
		--neon: #b026ff;
		--neon-clair: #d68cff;
		max-width: 960px;
		margin: 0 auto;
		padding: 3rem 1.25rem;
	}

	h1 {
		margin: 0;
		text-align: center;
		font-size: 3rem;
		text-transform: uppercase;
		letter-spacing: 0.15em;
		color: var(--neon-clair);
		text-shadow: 0 0 8px var(--neon), 0 0 24px var(--neon);
	}

	.sous-titre {
		text-align: center;
		color: #999;
		margin: 0.5rem 0 2.5rem;
	}

	.billets {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
		gap: 1.25rem;
		margin-bottom: 1.5rem;
	}

	.carte {
		background: #0d0d0d;
		border: 1px solid #2a1a3a;
		border-radius: 12px;
		padding: 1.5rem;
		transition: border-color 0.2s, box-shadow 0.2s;
	}

	.carte.actif,
	.carte:hover {
		border-color: var(--neon);
		box-shadow: 0 0 16px rgba(176, 38, 255, 0.45);
	}

	.carte h2 {
		margin: 0 0 0.5rem;
		font-size: 1.25rem;
		color: #fff;
	}

	.carte p {
		color: #aaa;
		margin: 0 0 1rem;
	}

	.prix {
		font-size: 1.75rem;
		font-weight: 700;
		color: var(--neon-clair) !important;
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

	.quantite button:hover {
		background: var(--neon);
		color: #000;
	}

	.recap {
		display: grid;
		gap: 1rem;
	}

	label {
		display: grid;
		gap: 0.35rem;
		color: #bbb;
		font-size: 0.9rem;
	}

	input {
		background: #000;
		border: 1px solid #3a2a4a;
		border-radius: 8px;
		padding: 0.7rem 0.8rem;
		color: #fff;
		font-size: 1rem;
	}

	input:focus {
		outline: none;
		border-color: var(--neon);
		box-shadow: 0 0 8px rgba(176, 38, 255, 0.5);
	}

	.total {
		display: flex;
		justify-content: space-between;
		align-items: baseline;
		border-top: 1px solid #2a1a3a;
		padding-top: 1rem;
		font-size: 1.1rem;
	}

	.total strong {
		font-size: 1.75rem;
		color: var(--neon-clair);
		text-shadow: 0 0 10px var(--neon);
	}

	.btn-principal {
		background: var(--neon);
		color: #fff;
		border: none;
		border-radius: 8px;
		padding: 0.9rem;
		font-size: 1rem;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.1em;
		cursor: pointer;
		box-shadow: 0 0 16px var(--neon);
		transition: transform 0.1s, box-shadow 0.2s;
	}

	.btn-principal:hover:not(:disabled) {
		box-shadow: 0 0 28px var(--neon);
		transform: translateY(-1px);
	}

	.btn-principal:disabled {
		background: #2a1a3a;
		color: #777;
		box-shadow: none;
		cursor: not-allowed;
	}

	.confirmation {
		text-align: center;
		border-color: var(--neon);
		box-shadow: 0 0 24px rgba(176, 38, 255, 0.5);
	}

	.confirmation h2 {
		color: var(--neon-clair);
		font-size: 1.75rem;
	}
</style>
