# SmartMail Uni

Système intelligent de classification et de priorisation d'emails pour un chef de département universitaire. Il fonctionne **entièrement en local** : aucun email ne quitte la machine.

> Projet de fin d'études (PFE), Master 2 Informatique, FGEI, UMMTO.

## Problème

Un responsable de département reçoit beaucoup d'emails (étudiants, enseignants, hiérarchie, support technique) et doit repérer vite ce qui est urgent. SmartMail Uni les trie à sa place.

## Fonctionnalités

- Récupération automatique des emails Gmail
- Classification par catégorie et sous-catégorie grâce à un modèle d'IA local
- Calcul de la priorité de chaque email (Haute, Moyenne, Basse)
- Détection des demandes qui reviennent
- Tableau de bord web : lecture, réponse, suppression, correction manuelle de la classification
- Accès sécurisé par connexion avec mot de passe

## Technologies

Python, Flask, React, SQLite, ChromaDB, Ollama (modèle Qwen2.5 fine-tuné).

## Résultats

- **96 %** de bonne classification des catégories
- **91 %** pour les sous-catégories
- Détection des demandes récurrentes : **91 %** (F1)

Limite : la détection du niveau d'urgence reste moyenne (45 %), compensée par le calcul de priorité.

## Installation

```bash
git clone https://github.com/selmadkl/Automatisation-intelligente-de-la-gestion-des-emails-administratifs-.-
cd smartmail-uni
pip install -r requirements.txt
cd dashboard
npm install
```

**Modèle d'IA :** non inclus car trop lourd. ["disponible sur demande par email"]

## Lancement

```bash
python app.py
cd dashboard
npm start
```

