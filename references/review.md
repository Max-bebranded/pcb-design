# Relecture avant fabrication

Répondre **oui / non / sans objet** avec une preuve (page, image, mesure). « Non vérifié » compte comme non.

## Schéma
- [ ] Brochage de chaque puce et connecteur comparé à la datasheet
- [ ] Toutes les broches d'alimentation, masse et pastille thermique reliées
- [ ] Découplage, tirages, reset et modes de démarrage conformes
- [ ] Niveaux logiques compatibles, TX/RX croisés
- [ ] Limites absolues respectées dans le pire cas
- [ ] Errata lus
- [ ] Programmation et débogage accessibles
- [ ] Reset, interruptions et commandes protégés ; chien de garde prévu (`robustness.md`)
- [ ] Charges inductives : chemin du courant à la coupure
- [ ] Règles « de métier » utilisées : chacune a une raison ou un calcul pour **cette** carte

## Carte
- [ ] Empreintes et dimensions contrôlées ; impression à l'échelle 1:1 si doute
- [ ] Connecteurs dans le bon sens, boîtier mécanique compatible
- [ ] Boucles de commutation courtes ; découplage conforme à `emc.md`
- [ ] Aucun circuit rapide entre deux connecteurs
- [ ] Pistes d'entrée/sortie loin des signaux bruyants
- [ ] Plan de retour jamais fendu, ni coupé par une rangée de vias
- [ ] Pistes rapides vérifiées avec `line_check.py` ; paires symétriques, écarts compensés segment par segment
- [ ] Signaux critiques listés, loin des bords et des connecteurs
- [ ] Plan dégagé broche par broche sous les connecteurs ; aucun îlot de cuivre flottant
- [ ] Aucun signal rapide ne traverse une coupure du plan d'alimentation
- [ ] Zone d'antenne respectée
- [ ] Largeurs, vias et dissipation suffisants
- [ ] Points de test conformes au plan de `bring-up.md`, avec masse à côté
- [ ] Repères d'alignement présents
- [ ] Polarités, broche 1 et textes lisibles

## Dossier
- [ ] ERC, DRC et parité sans erreur ; avertissements examinés
- [ ] Règles du fabricant appliquées (`fab.py check`) et notes de sa fiche lues
- [ ] Petites broches : trou fini qui ne risque pas d'être réduit comme un via
- [ ] `fabrication.md` rempli, empilage figé, mêmes noms que les Gerbers
- [ ] Test électrique demandé avec la netlist
- [ ] Gerbers et perçages ouverts dans un visualiseur
- [ ] BOM : références complètes, stock et cycle de vie revérifiés
- [ ] Rotations vérifiées dans l'aperçu de l'assembleur
- [ ] Risques restants écrits
