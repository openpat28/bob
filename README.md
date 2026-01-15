# Bob - Explorateur d'Archives

Application multi-plateforme (Windows & Linux) pour organiser et explorer vos archives de documents texte.

## 🌟 Fonctionnalités

- **Organisation hiérarchique** : Armoires → Étagères → Fichiers
- **Recherche puissante** : Multi-mots-clés avec surlignage dans le contenu
- **Chemin personnalisable** : Définissez où sont stockées vos archives
- **Thème sombre/clair** : Basculez selon vos préférences
- **Sauvegarde automatique** : Créez des backups ZIP de vos archives
- **Navigation au clavier** : F4 pour naviguer entre les occurrences de recherche

## 📥 Installation

### Option 1 : Télécharger l'exécutable

Rendez-vous dans [Releases](../../releases) et téléchargez :
- **Windows** : `Bob.exe`
- **Linux** : `bob` (rendre exécutable avec `chmod +x bob`)

### Option 2 : Exécuter depuis le code source

```bash
# Installer les dépendances
pip install PyQt5

# Lancer l'application
python bob.py
```

## 🚀 Utilisation

### Premier lancement

Au premier lancement, l'application crée automatiquement le dossier d'archives :
- **Windows** : `C:\Users\VotreNom\AppData\Roaming\Antixscribe\archives\`
- **Linux** : `~/.antixscribe/archives/`

### Changer le chemin des archives

1. Cliquez sur **📁 Chemin archives** dans la barre d'outils
2. Cliquez sur **Parcourir...** pour sélectionner un nouveau dossier
3. Choisissez si vous voulez déplacer les fichiers existants
4. Validez

### Organisation des fichiers

- **Clic droit** sur une armoire → Ajouter une étagère
- **Clic droit** sur un fichier → Ranger dans une armoire/étagère
- **Double-clic** sur une armoire/étagère → Renommer

### Recherche

1. Cliquez sur **🔍 Chercher**
2. Entrez un ou deux mots-clés
3. Les fichiers contenant tous les mots-clés sont affichés avec le nombre d'occurrences
4. Utilisez **F4** (ou **Shift+F4**) pour naviguer entre les occurrences

## 🛠️ Développement

### Structure du projet

```
bob/
├── bob.py                 # Code source principal
├── .github/
│   └── workflows/
│       └── build.yml      # Configuration GitHub Actions
├── README.md              # Ce fichier
└── icon.ico               # (Optionnel) Icône de l'application
```

### Compilation locale

#### Windows
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name="Bob" bob.py
```

#### Linux
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name="bob" bob.py
```

L'exécutable sera créé dans le dossier `dist/`.

### Build automatique avec GitHub Actions

À chaque push sur `main` ou lors de la création d'un tag `v*`, GitHub Actions compile automatiquement les versions Windows et Linux.

#### Pour créer une release :

```bash
git tag v1.0.0
git push origin v1.0.0
```

Les exécutables seront automatiquement attachés à la release GitHub.

## 📝 Formats supportés

- `.md` (Markdown)
- `.txt` (Texte brut)

## ⌨️ Raccourcis clavier

- **F4** : Occurrence suivante (en mode recherche)
- **Shift+F4** : Occurrence précédente (en mode recherche)

## 🎨 Thèmes

Cliquez sur **🌙 Thème** pour basculer entre le thème clair et sombre.

## 💾 Sauvegardes

Cliquez sur **📦 Sauvegarde** pour créer un fichier ZIP de toutes vos archives. Les sauvegardes sont stockées dans :
- **Windows** : `C:\Users\VotreNom\AppData\Roaming\Antixscribe\sauvegardes\`
- **Linux** : `~/.antixscribe/sauvegardes/`

## 🐛 Signaler un bug

Ouvrez une [issue](../../issues) avec :
- Votre système d'exploitation
- La version de Bob
- Une description détaillée du problème

## 📜 Licence

[Indiquez votre licence ici]

## 👤 Auteur

[Votre nom]
