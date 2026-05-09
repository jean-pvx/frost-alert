# Alerte Gel — Watermael-Boitsfort

Envoie un email d'alerte si l'une des 5 prochaines journées prévoit une température minimale inférieure à 5 °C.

---

## Prérequis

- Python 3.8+
- Un compte Google avec l'API Gmail activée

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Obtenir `credentials.json` depuis Google Cloud Console

1. Rendez-vous sur [https://console.cloud.google.com/](https://console.cloud.google.com/) et créez un nouveau projet (ou sélectionnez un projet existant).
2. Dans le menu latéral, allez dans **API et services → Bibliothèque**.
3. Recherchez **Gmail API** et cliquez sur **Activer**.
4. Allez dans **API et services → Identifiants**.
5. Cliquez sur **Créer des identifiants → ID client OAuth 2.0**.
6. Choisissez **Application de bureau** comme type d'application.
7. Donnez un nom, puis cliquez sur **Créer**.
8. Téléchargez le fichier JSON généré et renommez-le `credentials.json`.
9. Placez `credentials.json` dans ce dossier.

> Si votre projet est en mode "test", ajoutez `your-email@example.com` comme utilisateur autorisé dans **Écran de consentement OAuth → Utilisateurs test**.

---

## Premier lancement (consentement OAuth)

Au premier lancement, un navigateur s'ouvre pour vous demander d'autoriser l'accès à votre compte Gmail. Une fois accordé, un fichier `token.json` est créé et réutilisé automatiquement pour les exécutions suivantes.

```bash
python main.py
```

---

## Lancement manuel

```bash
python main.py
```

- Si aucun jour n'est sous le seuil de 10 °C → aucun email, aucune sortie.
- Si au moins un jour est sous le seuil → un email est envoyé à `your-email@example.com`.

---

## Automatisation avec crontab

Pour exécuter le script chaque jour à 7h00, ouvrez votre crontab :

```bash
crontab -e
```

Ajoutez la ligne suivante (adaptez le chemin) :

```
0 7 * * * cd /chemin/vers/26.04.26_automatisation_alerte_gel_BF && /usr/bin/python3 main.py
```

Pour trouver le chemin exact de Python 3 sur votre machine :

```bash
which python3
```

---

## Structure du projet

```
26.04.26_automatisation_alerte_gel_BF/
├── main.py           # Script principal
├── requirements.txt  # Dépendances Python
├── .env              # Adresses email (non versionné)
├── .gitignore
├── credentials.json  # Identifiants OAuth Google (non versionné, à créer)
├── token.json        # Token OAuth généré automatiquement (non versionné)
└── README.md
```

---

## Variables d'environnement (`.env`)

| Variable         | Description              |
|------------------|--------------------------|
| `SENDER_EMAIL`   | Adresse Gmail expéditeur |
| `RECIPIENT_EMAIL`| Adresse Gmail destinataire |
