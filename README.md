# apollinaire — 🎵 Vibe Music

Lecteur de musique web, sans installation ni dépendance.

## Utilisation

1. Télécharge les 3 fichiers (`index.html`, `style.css`, `app.js`) dans un même dossier
2. Ouvre `index.html` dans ton navigateur (Chrome, Firefox, Edge…)
3. Clique sur « **+ Ajouter des musiques** » et sélectionne tes fichiers audio (mp3, wav, ogg…)

## Fonctionnalités

- 📃 Playlist : lecture, suppression, sélection de piste
- ▶️ Lecture / pause / suivant / précédent
- 🔀 Lecture aléatoire · 🔁 Répétition
- ⏩ Barre de progression (avancer / reculer)
- 🔊 Contrôle du volume
- 📊 Visualiseur audio animé en temps réel

## Musiques de démonstration

Le dossier `musiques/` contient 5 pistes générées automatiquement, chargées au démarrage :

- 🌙 Nuit Étoilée — ambient calme
- 👾 Chiptune Hero — rétro 8-bit
- 🌧️ Pluie d'Été — lo-fi
- ⚡ Turbo Synth — électro rapide
- 🌟 Berceuse — douce
- 🎤 Beat Urbain — trap / rap
- 💃 Valse Lumière — classique
- ⚔️ Marche des Héros — épique de film
- 🪩 Néon Disco — funk / disco
- 🚀 Aventure Électro — long format (1:53, intro/couplets/refrains/pont)
- 🌌 Rêve de Minuit — lo-fi long format (2:12)

Pour les régénérer : `python3 scripts/generer_musiques.py`

## Raccourcis clavier

| Touche | Action |
|---|---|
| `Espace` | Lecture / pause |
| `←` / `→` | Reculer / avancer de 5 s |
| `N` | Piste suivante |
| `P` | Piste précédente |

## Option : mettre en ligne avec GitHub Pages

`Settings` → `Pages` → Source : `main` → Save.
L'application sera disponible à l'adresse `https://apollinairelf-source.github.io/apollinaire/`.
