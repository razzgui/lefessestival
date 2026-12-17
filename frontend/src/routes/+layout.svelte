<script>
	import favicon from '#lib/assets/favicon.svg';
	import { page } from '$app/state';

	let { children } = $props();

	const liens = [
		{ href: '/', label: 'Accueil' },
		{ href: '/programme', label: 'Programme' },
		{ href: '/billetterie', label: 'Billetterie' }
	];

	const actif = (href) => (href === '/' ? page.url.pathname === '/' : page.url.pathname.startsWith(href));
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
	<title>Le Fessestival</title>
</svelte:head>

<header>
	<a class="logo" href="/">Le Fessestival</a>
	<nav aria-label="Navigation principale">
		{#each liens as lien}
			<a href={lien.href} aria-current={actif(lien.href) ? 'page' : undefined}>{lien.label}</a>
		{/each}
	</nav>
</header>

<main>
	{@render children()}
</main>

<footer>© Le Fessestival</footer>

<style>
	/* ---- Thème commun : noir + violet néon ---- */
	:global(:root) {
		--neon: #b026ff;
		--neon-clair: #d68cff;
		--fond-carte: #0d0d0d;
		--bord: #2a1a3a;
		--texte-doux: #aaa;
	}
	:global(body) {
		margin: 0;
		background: #000;
		color: #eee;
		font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
	}
	:global(a) {
		color: var(--neon-clair);
	}

	/* Titre de page */
	:global(h1) {
		margin: 0;
		text-align: center;
		font-size: 3rem;
		text-transform: uppercase;
		letter-spacing: 0.15em;
		color: var(--neon-clair);
		text-shadow: 0 0 8px var(--neon), 0 0 24px var(--neon);
	}
	:global(.sous-titre) {
		text-align: center;
		color: #999;
		margin: 0.5rem 0 2.5rem;
	}

	/* Cartes */
	:global(.carte) {
		background: var(--fond-carte);
		border: 1px solid var(--bord);
		border-radius: 12px;
		padding: 1.5rem;
		transition: border-color 0.2s, box-shadow 0.2s;
	}
	:global(.carte.actif),
	:global(.carte:hover) {
		border-color: var(--neon);
		box-shadow: 0 0 16px rgba(176, 38, 255, 0.45);
	}
	:global(.carte h2) {
		margin: 0 0 0.5rem;
		font-size: 1.25rem;
		color: #fff;
	}
	:global(.carte p) {
		color: var(--texte-doux);
		margin: 0 0 1rem;
	}
	:global(.prix) {
		font-size: 1.75rem;
		font-weight: 700;
		color: var(--neon-clair) !important;
	}

	/* Bouton principal */
	:global(.btn-principal) {
		display: inline-block;
		background: var(--neon);
		color: #fff;
		border: none;
		border-radius: 8px;
		padding: 0.9rem 1.5rem;
		font-size: 1rem;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.1em;
		text-align: center;
		text-decoration: none;
		cursor: pointer;
		box-shadow: 0 0 16px var(--neon);
		transition: transform 0.1s, box-shadow 0.2s;
	}
	:global(.btn-principal:hover:not(:disabled)) {
		box-shadow: 0 0 28px var(--neon);
		transform: translateY(-1px);
	}
	:global(.btn-principal:disabled) {
		background: var(--bord);
		color: #777;
		box-shadow: none;
		cursor: not-allowed;
	}

	/* Formulaires */
	:global(label) {
		display: grid;
		gap: 0.35rem;
		color: #bbb;
		font-size: 0.9rem;
	}
	:global(input) {
		background: #000;
		border: 1px solid #3a2a4a;
		border-radius: 8px;
		padding: 0.7rem 0.8rem;
		color: #fff;
		font-size: 1rem;
	}
	:global(input:focus) {
		outline: none;
		border-color: var(--neon);
		box-shadow: 0 0 8px rgba(176, 38, 255, 0.5);
	}
	:global(.erreur) {
		color: #ff6b8a;
		font-size: 0.9rem;
	}

	/* ---- Menu ---- */
	header {
		display: flex;
		align-items: center;
		justify-content: space-between;
		flex-wrap: wrap;
		gap: 1rem;
		padding: 1rem 2rem;
		border-bottom: 1px solid var(--bord);
	}
	.logo {
		color: var(--neon-clair);
		font-weight: 800;
		font-size: 1.3rem;
		text-transform: uppercase;
		letter-spacing: 0.1em;
		text-decoration: none;
		text-shadow: 0 0 8px var(--neon);
	}
	nav {
		display: flex;
		gap: 1.5rem;
	}
	nav a {
		color: #bbb;
		text-decoration: none;
		padding: 0.25rem 0;
		border-bottom: 2px solid transparent;
	}
	nav a:hover,
	nav a[aria-current='page'] {
		color: #fff;
		border-bottom-color: var(--neon);
	}
	main {
		max-width: 960px;
		margin: 0 auto;
		padding: 3rem 1.25rem;
		min-height: 70vh;
	}
	footer {
		text-align: center;
		padding: 2rem;
		color: #666;
		border-top: 1px solid var(--bord);
	}
</style>
