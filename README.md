# lefessestival
site pour soiree/festival

## Structure

```
lefessestival/
├── backend/     API Django (événements, artistes, billets, commandes) + admin
├── frontend/    Site SvelteKit (Accueil, Programme, Billetterie)
└── lancer.mjs   Lance les deux d'un coup
```

## Lancer le projet

Il faut **Python 3** et **Node.js** installés.

La première fois, à la racine du projet :

```bash
npm run setup
```

Ça installe les dépendances Python et npm, crée la base, la remplit avec la programmation et crée le compte admin.

Ensuite, à chaque fois :

```bash
npm run dev
```

Le navigateur s'ouvre sur le site. Tout est sur **une seule adresse** :

| Adresse | Quoi |
| --- | --- |
| http://localhost:5173 | Le site |
| http://localhost:5173/admin | L'admin Django (`admin` / `admin`) |

`Ctrl + C` arrête tout.

> Comment ça marche : `npm run dev` démarre Django (port 8000) puis le site SvelteKit (port 5173).
> Le serveur du site transmet `/admin`, `/api`, `/media` et `/static` à Django (voir `frontend/vite.config.js`).

### Lancer à la main (si besoin)

```bash
cd backend && python manage.py runserver     # terminal 1
cd frontend && npm run dev                   # terminal 2
```

## Commandes utiles (dans `backend/`)

| Commande | Rôle |
| --- | --- |
| `python manage.py seed` | Remplit la base avec la programmation (`--reset` pour repartir à zéro) |
| `python manage.py creer_admin` | Crée le compte `admin` / `admin` |
| `python manage.py test festival` | Lance les tests |

## API

| Méthode | URL | Rôle |
| --- | --- | --- |
| GET | `/api/evenements/` | Soirées avec leurs artistes et billets |
| GET | `/api/billets/` | Billets en vente |
| GET | `/api/csrf/` | Pose le cookie CSRF (nécessaire avant un POST) |
| POST | `/api/commandes/` | Acheter : `{nom, prenom, email, articles: [{billet_id, quantite}]}` |
| GET | `/api/commandes/<reference>/` | Détail d'une commande |

## Crédits photos

Photos des artistes : Wikimedia Commons (licences CC BY-SA 4.0 / CC0), auteurs cités sur la page Programme.
