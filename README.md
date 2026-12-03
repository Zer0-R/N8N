# n8n — workflows versionnés

Instantané du 2 décembre 2026 : 34 workflows, 23 actifs sur le serveur source. Cet export Git est une copie de travail nettoyée, pas une sauvegarde complète de n8n.

## Protection des données

- Tous les workflows exportés sont **inactifs** pour éviter des déclenchements ou publications lors d'un import.
- Les références aux credentials sont retirées. `manifest.json` indique les types à réassocier par nœud, sans leurs identifiants ni noms privés.
- Les données épinglées, données statiques, propriétaires, historique d'exécution et identifiants techniques de webhooks ne sont pas exportés.
- Les valeurs sensibles détectées sont remplacées par `CONFIGURE_PRIVATELY`. Les identifiants de workflows restent pour documenter les appels entre workflows.
- Les URLs, chemins, messages et règles métier nécessaires aux workflows peuvent révéler leur fonctionnement. Ce dépôt n'est pas un export anonymisé de toute la logique métier.

## Utilisation et restauration

1. Importer d'abord dans une instance n8n isolée de même version, sans réseau ni déclencheur actif.
2. Créer/restaurer les credentials dans n8n, puis les réassocier aux nœuds indiqués dans le manifeste.
3. Remplacer les marqueurs `CONFIGURE_PRIVATELY`, vérifier les chemins, les appels entre workflows et recréer les webhooks.
4. Effectuer des tests sans publication ni paiement ; activer uniquement les workflows souhaités après validation. Les workflows Coran désactivés ne doivent pas être réactivés par défaut.

Ne pas importer automatiquement dans l'instance de production. Une restauration fidèle des credentials et des états nécessite la sauvegarde privée chiffrée, la base et sa clé de chiffrement, jamais stockées ici.

## Mises à jour

Cet instantané ne modifie aucun workflow actif. Réexporter et nettoyer après une modification validée. Aucun nouveau cron de push ou de sauvegarde n'est installé par cette livraison.

## Hors Git

Base SQLite, `.env`, configuration privée n8n, clé de chiffrement, exports de credentials, archives et fichiers utilisateurs restent hors dépôt.

Un outil local reproductible est fourni : `python3 scripts/export_sanitized.py /chemin/prive/export.json /chemin/du/depot`, puis `python3 scripts/validate.py`. Relire le diff avant commit/push et croiser avec les secrets connus de l'environnement. Les détecteurs de motifs ne garantissent pas la détection de tous les secrets ou données personnelles. Le fichier d'entrée privé doit rester hors du dépôt. Cet outil ne supprime pas automatiquement les fichiers d'un workflow retiré de la source ; leur retrait doit être explicite après revue.

Mise à jour ciblée du 3 décembre 2026 : annotation native des clips Muzrappel et messages de stockage dans les deux workflows d’alerte. Les autres exports restent ceux de l’instantané initial. Le garde-fou disque est côté service média ; son correctif source est enregistré dans le commit `b527245` du projet serveur. Aucun workflow ne doit être activé automatiquement lors de la restauration.
