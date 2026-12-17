<script>
	/** Photo d'un artiste ; sans photo (ou si elle ne charge pas), affiche ses initiales en néon. */
	let { artiste, taille = 56, rond = true } = $props();

	let echec = $state(false);
	const initiales = $derived(
		artiste.nom
			.split(/[\s'’-]+/)
			.filter(Boolean)
			.slice(0, 2)
			.map((m) => m[0].toUpperCase())
			.join('')
	);
</script>

{#if artiste.photo && !echec}
	<img
		src={artiste.photo}
		alt="Photo de {artiste.nom}"
		title={artiste.credit_photo ? `Photo : ${artiste.credit_photo}` : undefined}
		loading="lazy"
		class:rond
		style:--taille="{taille}px"
		onerror={() => (echec = true)}
	/>
{:else}
	<span class="initiales" class:rond style:--taille="{taille}px" role="img" aria-label="{artiste.nom} (pas de photo)">
		{initiales}
	</span>
{/if}

<style>
	img,
	.initiales {
		width: var(--taille);
		height: var(--taille);
		flex-shrink: 0;
		border-radius: 10px;
		border: 2px solid var(--neon);
		box-shadow: 0 0 10px rgba(176, 38, 255, 0.5);
	}
	img {
		object-fit: cover;
		object-position: center 20%;
		background: #111;
	}
	.initiales {
		display: inline-flex;
		align-items: center;
		justify-content: center;
		background: radial-gradient(circle at 30% 30%, #3a1260, #0d0d0d);
		color: var(--neon-clair);
		font-weight: 800;
		font-size: calc(var(--taille) * 0.35);
		letter-spacing: 0.05em;
		text-shadow: 0 0 8px var(--neon);
	}
	.rond {
		border-radius: 50%;
	}
</style>
