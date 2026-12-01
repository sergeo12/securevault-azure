# Backlog sécurité — SecureVault (MVP)

Faiblesses identifiées sur le MVP, classées par priorité. Chaque faiblesse est reliée
à une catégorie STRIDE et à la checklist du cours. Elles sont marquées `# FAIBLESSE Sx`
dans `api/main.py`.

| ID | Faiblesse (MVP) | STRIDE | Checklist | Priorité | Correction prévue |
|----|-----------------|--------|-----------|----------|-------------------|
| S1 | Aucune authentification : tous les endpoints sont publics | Spoofing | Identité | Critique | Login Microsoft Entra ID + validation des tokens dans une dépendance FastAPI ; MFA pour les comptes privilégiés |
| S3 | Aucun contrôle de rôle (RBAC) : un employé voit/supprime tout | Elevation of privilege | Identité | Critique | RBAC applicatif (employé / manager / admin) + Azure RBAC pour l'accès aux ressources |
| S4 | Secrets (chaînes de connexion) lus en clair dans l'environnement | Information disclosure | Stockage/secrets | Critique | Migration vers Azure Key Vault + Managed Identity (zéro secret dans le code) |
| S8 | Journal d'audit exposé publiquement sur /audit | Information disclosure | SecOps | Haute | Endpoint réservé aux admins + envoi des logs vers Azure Monitor |
| S2 | CORS ouvert à tous les domaines (`*`) | Tampering | Réseau | Haute | Restreindre aux domaines du frontend uniquement |
| S5 | Logs en mémoire, non persistés ni centralisés | Repudiation | SecOps | Haute | Application Insights + Azure Monitor, alertes sur suppressions et échecs de connexion |
| S6 | Pas de validation type/taille des fichiers uploadés | Tampering | Calcul | Moyenne | Validation côté serveur (extensions autorisées, taille max), scan antimalware |
| S7 | Suppression de document accessible à tous | Elevation of privilege | Identité | Moyenne | Restreindre aux rôles autorisés (propriétaire, manager, admin) |
| S9 | Blob et SQL exposés (pas de Private Endpoint) | Information disclosure | Réseau | Haute | Private Endpoints + NSG restrictifs dans une VNet |
| S10 | Pas de WAF ni de rate limiting devant l'API | Denial of Service | Réseau | Moyenne | Front Door avec WAF + rate limiting |

## Ordre de correction
1. S1 + S3 + S4 (le socle Zero Trust : identité, rôles, secrets).
2. S9 + S2 + S10 (isolation réseau et exposition).
3. S5 + S8 (traçabilité et supervision).
4. S6 + S7 (durcissement applicatif).
