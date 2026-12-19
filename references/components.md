# Composants et documentation

## Trouver
1. `library/parts/` et `library/blocks/`, ou l'outil MCP `search_parts`. Annoncer le statut de la fiche
2. JLCPCB/LCSC si la carte y est assemblée
3. Mouser, DigiKey ; Nexar pour comparer les distributeurs

Préférer : production active, stock chez deux distributeurs, boîtier soudable, carte d'évaluation publiée.

## Documenter
1. Télécharger chez le fabricant : datasheet, errata, guide de conception, schéma de la carte d'évaluation.
2. `fetch_datasheet.py` produit le PDF et ses pages en image.
3. Lire les tableaux et brochages **en image** : l'extraction de texte mélange les colonnes.
4. Remplir `templates/part.yaml` et l'enregistrer dans `library/parts/<fabricant>/<référence>.yaml`. Chaque valeur porte sa page. Règles : `CONTRIBUTING.md`.
5. Relire le brochage et les limites une seconde fois, sans regarder la première extraction. Écart = question à l'utilisateur.
6. Lancer `check_part.py <fiche> --kicad` : comparaison avec les bibliothèques officielles de KiCad. Symbole maison : `--symbol` et `--footprint`.

Le script compare les **numéros** de broches avec l'empreinte, et les numéros et **noms** avec le symbole. Il ne contrôle ni les dimensions ni la numérotation vue de dessus ou de dessous : le faire à l'œil.

## Statuts
`extracted` → `reviewed` (seconde lecture par **une autre personne** ; l'agent ne se valide pas lui-même) → `tested` (carte fabriquée et mesurée).
Minimum `reviewed` pour fabriquer.

## Symboles et empreintes, par confiance
Bloc testé > bibliothèque KiCad > fabricant, SnapMagic, Ultra Librarian > easyeda2kicad > création depuis les cotes.

## Droits
Les PDF restent locaux (`library/datasheets/`, ignoré par git). Seuls fiches et liens sont versionnés.
Documentation sous NDA ou incomplète : le signaler et proposer une autre pièce.
