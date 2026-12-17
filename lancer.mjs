// Lanceur du projet (Windows, macOS, Linux), sans dépendance.
//   node lancer.mjs setup  → installe tout et prépare la base (à faire une fois)
//   node lancer.mjs        → lance Django + SvelteKit et ouvre http://localhost:5173
// (ou via npm : `npm run setup` puis `npm run dev`)

import { spawn, spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const racine = path.dirname(fileURLToPath(import.meta.url));
const backend = path.join(racine, 'backend');
const frontend = path.join(racine, 'frontend');
const windows = process.platform === 'win32';

// Utilise le venv du backend s'il existe, sinon le Python du système
const pythonVenv = windows
	? path.join(backend, 'venv', 'Scripts', 'python.exe')
	: path.join(backend, 'venv', 'bin', 'python');
const python = existsSync(pythonVenv) ? pythonVenv : windows ? 'python' : 'python3';
const npm = windows ? 'npm.cmd' : 'npm';

// npm est un script .cmd sous Windows : il faut passer par le shell. Python non (le chemin du
// projet contient des espaces, le shell le couperait).
const avecShell = (commande) => windows && commande === npm;
// Avec le shell, on passe une seule chaîne de commande (les arguments npm n'ont pas d'espaces)
const preparer = (commande, args) => (avecShell(commande) ? [`${commande} ${args.join(' ')}`, []] : [commande, args]);

function executer(commande, args, cwd) {
	console.log(`\n> ${path.basename(cwd)}: ${path.basename(commande)} ${args.join(' ')}`);
	const r = spawnSync(...preparer(commande, args), { cwd, stdio: 'inherit', shell: avecShell(commande) });
	if (r.status !== 0) {
		console.error(`\nÉchec de : ${commande} ${args.join(' ')}`);
		process.exit(r.status ?? 1);
	}
}

function setup() {
	executer(python, ['-m', 'pip', 'install', '-r', 'requirements.txt'], backend);
	executer(python, ['manage.py', 'migrate'], backend);
	executer(python, ['manage.py', 'seed'], backend);
	executer(python, ['manage.py', 'creer_admin'], backend);
	executer(npm, ['install'], frontend);
	console.log('\nInstallation terminée. Lance maintenant : npm run dev');
}

async function attendreDjango() {
	for (let i = 0; i < 60; i++) {
		try {
			await fetch('http://127.0.0.1:8000/api/csrf/');
			return true;
		} catch {
			await new Promise((r) => setTimeout(r, 500));
		}
	}
	return false;
}

async function dev() {
	if (!existsSync(path.join(frontend, 'node_modules'))) {
		console.log('Première utilisation : installation…');
		setup();
	}
	// Dépendances Python manquantes (ex. nouveau paquet dans requirements.txt) → on les installe
	if (spawnSync(python, ['-c', 'import django, PIL'], { stdio: 'ignore' }).status !== 0) {
		executer(python, ['-m', 'pip', 'install', '-r', 'requirements.txt'], backend);
	}
	// Applique les nouvelles migrations éventuelles
	executer(python, ['manage.py', 'migrate', '--noinput'], backend);

	const processus = [];
	const lancer = (commande, args, cwd) => {
		const p = spawn(...preparer(commande, args), { cwd, stdio: 'inherit', shell: avecShell(commande) });
		processus.push(p);
		p.on('exit', (code) => {
			if (!arret) {
				console.error(`\n${path.basename(cwd)} s'est arrêté (code ${code}). Arrêt du reste.`);
				arreter();
			}
		});
		return p;
	};

	let arret = false;
	const arreter = () => {
		if (arret) return;
		arret = true;
		for (const p of processus) {
			if (p.exitCode !== null) continue;
			// Sous Windows, il faut tuer tout l'arbre de processus (shell + serveur)
			if (windows) spawnSync('taskkill', ['/pid', String(p.pid), '/T', '/F'], { stdio: 'ignore' });
			else p.kill('SIGINT');
		}
		process.exit(0);
	};
	process.on('SIGINT', arreter);
	process.on('SIGTERM', arreter);

	console.log('Démarrage de Django (back)…');
	lancer(python, ['manage.py', 'runserver', '127.0.0.1:8000'], backend);

	if (!(await attendreDjango())) {
		console.error('Django ne répond pas sur le port 8000.');
		arreter();
	}

	console.log('\nDémarrage du site (front)…');
	console.log('  Site  : http://localhost:5173');
	console.log('  Admin : http://localhost:5173/admin\n');
	lancer(npm, ['run', 'dev'], frontend);
}

if (process.argv[2] === 'setup') setup();
else dev();
