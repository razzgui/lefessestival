import adapter from '@sveltejs/adapter-auto';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	plugins: [
		sveltekit({
			compilerOptions: {
				// Force runes mode for the project, except for libraries. Can be removed in svelte 6.
				runes: ({ filename }) =>
					filename.split(/[/\\]/).includes('node_modules') ? undefined : true
			},

			// adapter-auto only supports some environments, see https://svelte.dev/docs/kit/adapter-auto for a list.
			// If your environment is not supported, or you settled on a specific environment, switch out the adapter.
			// See https://svelte.dev/docs/kit/adapters for more information about adapters.
			adapter: adapter()
		})
	],
	server: {
		port: 5173,
		strictPort: true,
		// Ouvre le navigateur sur le site au lancement
		open: '/',
		// Tout passe par la même adresse (http://localhost:5173) :
		//   /            → le site SvelteKit
		//   /admin       → l'admin Django
		//   /api, /media → l'API et les photos Django
		//   /static      → le CSS/JS de l'admin Django
		// Le navigateur reste sur la même origine : pas besoin de CORS, et le cookie CSRF fonctionne.
		proxy: {
			'/api': 'http://127.0.0.1:8000',
			'/media': 'http://127.0.0.1:8000',
			'/admin': 'http://127.0.0.1:8000',
			'/static': 'http://127.0.0.1:8000'
		}
	}
});
