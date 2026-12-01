# SecureVault — Coffre-fort documentaire sécurisé sur Azure

Projet d'équipe du cours de sécurité cloud ST2GID (EFREI Paris, 2025/2026).

## Le produit

Dans beaucoup d'organisations, les documents sensibles (contrats, fiches RH, factures) circulent par e-mail ou par des partages mal protégés, sans contrôle d'accès fin ni traçabilité. SecureVault les centralise dans un espace chiffré. Chaque accès y est authentifié, autorisé selon le rôle et journalisé.

**Utilisateurs** : employé (ses documents), manager (documents de son équipe), administrateur (comptes, rôles, journaux d'audit).

**Fonctions** : authentification Entra ID avec MFA, dépôt dans un stockage privé chiffré, téléchargement par liens SAS à durée limitée, RBAC, journalisation des actions sensibles.

## Architecture Azure

| Domaine | Services | Rôle sécurité |
|---|---|---|
| Application | App Service (frontend), Container App (API FastAPI) | Séparation frontend / API, conteneur à permissions minimales |
| Données | Azure SQL, Blob Storage | Métadonnées et journaux d'un côté, fichiers de l'autre |
| Identité | Entra ID, Azure RBAC, Managed Identity | MFA, moindre privilège, aucun secret stocké pour l'accès aux services |
| Secrets | Key Vault | Aucun mot de passe ni clé dans le code |
| Réseau | VNet, NSG, Private Endpoints, Front Door + WAF | SQL et Blob privés, WAF et limitation de débit sur l'exposition publique |
| Supervision | Azure Monitor, Application Insights, Defender for Cloud | Détection et traçabilité |
| Gouvernance | Azure Policy, tags | Conformité et inventaire |

## Démarche : un MVP volontairement vulnérable

Le MVP part d'une sécurité faible (pas d'authentification, CORS ouvert, journaux en mémoire, endpoint d'audit public, pas de RBAC, secrets en variables d'environnement). Chaque faiblesse est marquée `# FAIBLESSE Sx` dans le code et suivie dans [`BACKLOG_SECURITE.md`](BACKLOG_SECURITE.md), avec sa catégorie STRIDE, sa priorité et la correction prévue. Les itérations suivantes corrigent ces points, ce qui donne une lecture avant / après de la sécurisation.

> ⚠️ Ce code est pédagogique. Ne pas le déployer tel quel en production.

## Contenu du dépôt

```
api/
├── main.py            API FastAPI (faiblesses marquées # FAIBLESSE Sx)
├── requirements.txt
├── Dockerfile         Image Python slim, utilisateur non-root
└── .env.example       Variables attendues, sans aucune valeur réelle
frontend/
└── index.html         Interface web : dépôt, liste, suppression
docs/
└── DEPLOIEMENT.md     Déploiement Azure pas à pas (az CLI)
BACKLOG_SECURITE.md    Faiblesses connues → STRIDE → corrections
```

## Lancer en local

```bash
cd api
cp .env.example .env    # renseigner les valeurs
docker build -t securevault-api .
docker run --env-file .env -p 8000:8000 securevault-api
```

Puis ouvrir `frontend/index.html` dans un navigateur. La documentation interactive de l'API est disponible sur `http://localhost:8000/docs`.

## Compétences mobilisées

Azure · Entra ID · RBAC · Key Vault · Private Endpoints · WAF · Defender for Cloud · STRIDE · DICP · FastAPI · Docker
