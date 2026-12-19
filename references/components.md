# Composants et documentation

## Trouver
1. `library/parts/` et `library/blocks/`, ou l'outil MCP `search_parts`. Annoncer le statut de la fiche
2. JLCPCB/LCSC si la carte y est assemblée
3. Mouser, DigiKey ; Nexar pour comparer les distributeurs

Préférer : production active, stock chez deux distributeurs, boîtier soudable, carte d'évaluation publiée.

Liens, catalogues et outils : `resources.md`. Préférer les catalogues déjà branchés à une nouvelle recherche.

## Documenter
Pièce sans fiche : suivre le skill `pcb-component` (`skills/pcb-component/SKILL.md`).
`check_part.py` compare numéros et noms de broches. Il ne contrôle ni les dimensions ni le sens de numérotation : le faire à l'œil.

## Statuts
`extracted` → `reviewed` (seconde lecture par **une autre personne** ; l'agent ne se valide pas lui-même) → `tested` (carte fabriquée et mesurée).
Minimum `reviewed` pour fabriquer.

## Symboles et empreintes, par confiance
Bloc testé > bibliothèque KiCad > fabricant, SnapMagic, Ultra Librarian > easyeda2kicad > création depuis les cotes.

## Droits
Les PDF restent locaux (`library/datasheets/`, ignoré par git). Seuls fiches et liens sont versionnés.
Documentation sous NDA ou incomplète : le signaler et proposer une autre pièce.
