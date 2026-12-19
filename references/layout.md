# Placement et routage

Lire d'abord `emc.md`. Une consigne d'ici cède devant la datasheet, un calcul ou une mesure ; en cas de désaccord entre sources, voir `sources.md`.

## Placement, dans cet ordre
1. Contour, trous, connecteurs (sur un seul bord si possible), boutons, antenne, hauteurs.
2. Convertisseurs : boucle de commutation la plus petite possible.
3. Puces, puis découplage selon la géométrie de l'alimentation (tableau de `emc.md`).
4. Quartz près du MCU, loin des bords et des signaux rapides.
5. Analogique sensible loin des convertisseurs.
6. Points de test : chaque rail, masse, reset, programmation.

Contrôler l'image avant de router : un mauvais placement ne se rattrape pas au routage.

## Routage, dans cet ordre
1. Boucles de puissance. 2. Paires différentielles, horloges, RF. 3. Analogique. 4. Alimentations. 5. Reste, autorouteur possible. 6. Plans de masse.

- Garder un plan de masse continu sous les signaux ; ne jamais faire traverser une fente à un signal rapide.
- Empilage : aucun n'est le meilleur partout. Le choisir d'après les signaux, les rails et l'impédance, et écrire pourquoi.
  Deux points ne se négocient pas : chaque couche de signaux touche un plan, et en est proche [OT 16.4.2].
- 4 couches, point de départ : signal / masse / alimentation / signal, avec signaux à 0,25 mm ou moins de leur plan et gros isolant au centre. Variante solide : deux plans de masse au centre, alimentation en pistes larges sur les faces [OT 16.4.2.2].
- Ces empilages écartent alimentation et masse : appliquer la ligne « plans espacés » du tableau de découplage.
- 6 couches : ne pas laisser une couche de signaux sans plan voisin. Empilage symétrique et nombre pair de couches [OT 16.4.2].
- Un plan d'alimentation découpé en plusieurs rails est une référence coupée : interdire aux signaux rapides voisins de traverser.
- Un changement de plan de référence demande un via de masse voisin.
- Largeurs : `trace_width.py` donne une estimation ; vérifier aussi la chute de tension et le nombre de vias.
- Freerouting : seulement après verrouillage des pistes critiques, puis relecture et DRC.

## Fabrication
- **Figer l'empilage** et garder celui réellement fabriqué : en changer chez un nouveau fabricant peut suffire à faire échouer une carte qui marchait [LR 41]. Remplir `templates/fabrication.md`.
- Mêmes noms de couches dans les Gerbers et la note [LR 47].
Avant de router, KiCad fermé : `fab.py make` puis `fab.py apply`. Choisir la classe la plus large qui convient et garder une marge. Prévoir repères d'alignement, polarité et broche 1 visibles.
