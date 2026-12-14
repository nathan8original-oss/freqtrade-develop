# NEURAL Workstation — première interface

## Déploiement Netlify
1. Ouvrir Netlify et choisir **Add new site → Import an existing project**.
2. Connecter GitHub puis sélectionner `nathan8original-oss/freqtrade-develop`.
3. Laisser Netlify lire `netlify.toml` à la racine. Le dossier publié est `dashboard`.
4. Lancer le déploiement.

Aucune variable secrète n'est nécessaire pour cette interface publique.

## Données affichées
- Flux publics Binance Spot via WebSocket : trades agrégés, carnet profondeur 20, book ticker et chandelles.
- Scanner indicatif BTC, ETH, SOL, BNB, XRP et DOGE.
- Delta agressif calculé sur les transactions observées pendant les 60 dernières secondes.
- Déséquilibre notionnel du carnet calculé sur les 20 niveaux reçus.

## Limites de cette première livraison
- Le tableau de bord est une interface de visualisation publique indépendante de l'API privée Freqtrade.
- Le carnet est Spot, pas le carnet Futures/Perpetual.
- Pas encore d'historique initial des chandelles, d'authentification Freqtrade, d'ordres, de signaux automatiques, de news ou de modèle neuronal.
- Les données du navigateur sont indicatives et peuvent être retardées, interrompues ou limitées.
- Le mode PAPER de Freqtrade reste inchangé : aucune clé de trading n'est ajoutée.
