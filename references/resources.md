# Ressources : où chercher quoi

Liens ouverts le 2026-12-19, sauf mention contraire. Un catalogue sert à **trouver** ; la datasheet du fabricant sert à **décider**.

## Ordre de recherche d'un composant
1. Nos fiches : outil MCP `open-parts` (`search_parts`, `get_part`)
2. Catalogue avec stock : outil MCP `pcbparts`
3. Datasheet et pages produit **chez le fabricant**
4. Pas de fiche pour la pièce retenue : skill `pcb-component`

## Catalogues, prix, stock
| Ressource | Pour | Accès |
|---|---|---|
| [pcbparts.dev](https://pcbparts.dev) | JLCPCB, Mouser, DigiKey ; remplacements, cycle de vie, cartes de référence | MCP `https://pcbparts.dev/mcp`, sans clé. Quota partagé pour Mouser et DigiKey |
| [jlcsearch](https://jlcsearch.tscircuit.com), [jlcparts](https://yaqwsx.github.io/jlcparts/) | Recherche JLCPCB par caractéristiques | Web |
| [JLCPCB Parts](https://jlcpcb.com/parts) | Ce que l'assembleur a vraiment | Web |
| [Mouser](https://api.mouser.com/api/docs/ui/index), [DigiKey](https://developer.digikey.com), [Nexar](https://nexar.com/api) | Prix, stock, cycle de vie | API, clé à créer. `search_parts.py` utilise Mouser |
| [Octopart](https://octopart.com) | Comparer les distributeurs | Web |

Outils `pcbparts` utiles : `jlc_search` (caractéristiques), `jlc_get_part` (détail), `jlc_find_alternatives`, `part_lifecycle`, `board_search` puis `board_get` (comment de vraies cartes câblent une puce), `cse_get_kicad` (empreinte tierce, à contrôler).
C'est un service tiers : ne pas lui envoyer d'information confidentielle sur le projet.

**Même référence, plusieurs fabricants.** Exemple réel : USBLC6-2SC6 est proposé par huit fabricants. Toujours fixer le couple fabricant + référence, et le code distributeur dans la BOM. Une pièce « compatible » est une autre pièce, avec sa propre datasheet.

## Datasheets
- Chez le fabricant seulement. Sites agrégateurs : version ancienne ou mauvais fabricant possibles.
- Chercher aussi : errata, guide de conception, schéma de la carte d'évaluation, notes d'application.
- Domaines officiels connus : `library/manufacturers.yaml`. TI : `https://www.ti.com/lit/ds/symlink/<famille>.pdf`.
- Espressif : [documents techniques](https://www.espressif.com/en/support/documents/technical-documents). USB-C : [spécification USB-IF](https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-24).

## Symboles, empreintes, modèles 3D
| Ressource | Remarque |
|---|---|
| [Bibliothèques KiCad](https://gitlab.com/kicad/libraries) | Premier choix. Règles de qualité : klc.kicad.org (refuse les outils automatiques, à ouvrir dans un navigateur) |
| [Antmicro](https://github.com/antmicro/hardware-components) | Pièces de cartes libres, Apache-2.0 |
| [JLCPCB KiCad Library](https://github.com/CDFER/JLCPCB-Kicad-Library) | Pièces de base de l'assembleur |
| [SnapMagic](https://www.snapeda.com), [Ultra Librarian](https://www.ultralibrarian.com) | Compte requis ; lire les conditions avant de redistribuer |
| [easyeda2kicad](https://github.com/uPesy/easyeda2kicad.py) | Conversion depuis EasyEDA, qualité variable |

Toute empreinte tierce se contrôle contre le plan coté de la datasheet, comme une empreinte maison.

## Concevoir et vérifier
- KiCad : `kicad.md`. CEM : `emc.md`. Fabricants de cartes : `library/fabs/`.
- [Freerouting](https://github.com/freerouting/freerouting) : autorouteur. [KiBot](https://github.com/INTI-CMNB/KiBot) : automatiser les exports.
- [WEBENCH](https://webench.ti.com) : alimentations TI, point de départ à recouper avec la datasheet.
- [KiCAD-MCP-Server](https://github.com/mixelpixx/KiCAD-MCP-Server) : piloter KiCad ouvert. Non testé ici.
