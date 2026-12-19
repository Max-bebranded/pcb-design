# Signaux rapides et radio

Sources : [TI] SCAA082A « High-Speed Layout Guidelines », 2017 ; [SC] Sierra Circuits « High-Speed PCB Design Guide », 2020 ; [LE] LearnEMC ; livres [OT] Ott, [BO] Bogatin, [JG] Johnson et Graham, [LR] Ritchey. Détails et limites : `sources.md`.

## Est-ce un signal rapide ?
C'est le **temps de montée** qui compte, pas la fréquence d'horloge. Lancer `line_check.py <mm> <ns>`. Sous environ 1/6 du temps de montée, la piste est courte [SC 1.2, JG 1.3]. Au-delà de la moitié, l'adaptation est à étudier, après avoir d'abord ralenti le front [LE] : les rebonds apparaissent quand l'aller-retour dépasse le temps de montée [JG 4.3].

Choisir la famille logique **la plus lente qui convient** [BO A, JG 2.3]. Le temps de montée d'une datasheet est souvent donné sur une charge capacitive ; sur une vraie ligne, le front peut être plus rapide. Préférer le modèle IBIS [LR 48].

## Impédance
- La cible vient de la datasheet ou de la norme : USB 2.0 90 Ω et Ethernet 100 Ω en différentiel, RF courante 50 Ω.
- Calculer avec l'empilage réel du fabricant, aucune largeur universelle. Tolérance courante : ±10 % [SC 3.4].
- Créer une classe de nets par impédance, l'annoter au schéma et dans la note de fabrication [SC 3.5.1].

## Chemin de retour
- Plan de référence continu sous toute la piste. Contourner une fente ; un condensateur de liaison n'est qu'un dernier recours [SC 3.5.5].
- Changement de couche : via de masse à côté du via de signal, et aux deux extrémités de la liaison [TI 2.5, SC 7.3.1.7].
- Vias trop serrés = fente dans le plan. Les décaler pour laisser passer le cuivre [TI 2.5, SC 7.3.1.2].
- Éviter le bord de carte et des plans.

## Paires différentielles
- Symétrie d'abord : même couche, même nombre de vias, écart constant, rien entre les deux pistes [SC 3.5.3].
- Condensateurs série symétriques, petits boîtiers (0402 conseillé) [SC 7.3.1.5].
- Compenser un écart de longueur **près de son origine**, et dans chaque segment entre vias : le DRC ne regarde souvent que le total [SC 3.5.4].
- La tolérance vient de l'interface, pas d'une règle générale.
- ESD près du connecteur, dans l'axe, sans dérivation.

## Diaphonie, horloges, vias
- Écart de 2 à 3 largeurs entre pistes comme point de départ ; croiser à 90° sur deux couches voisines [TI 2.5].
- Pas de dérivations. Horloges en étoile depuis un distributeur, longueurs égales si le décalage compte [TI 2.6].
- Terminaison série contre l'émetteur, parallèle contre le récepteur [SC 7.2.3].
- Série : liaison point à point, valeur = impédance de ligne − impédance de sortie de la puce. Ne pas chaîner de récepteurs le long de la ligne [JG 6.2]. Bus à plusieurs points : adapter les deux bouts [BO A].
- Horloge de 20 MHz ou plus : prévoir l'emplacement d'une résistance série, 33 Ω comme première valeur [OT 16.1.4].
- Dérivation : délai inférieur à 20 % du temps de montée [BO A].
- Piste de garde : d'abord écarter les pistes. Un plan continu apporte déjà l'essentiel [JG 5.6, BO B].
- Le moignon d'un via traversant ne gêne qu'aux très hauts débits : perçage arrière, via borgne ou changement de couche [TI 2.5].

## Radio
- Respecter exactement la zone sans cuivre du module, antenne en bord de carte. Préférer un module certifié.
- Un module certifié ne dispense pas de la conformité du produit fini (CE/RED, FCC).
- Antenne ou adaptation sur mesure, DDR, PCIe, HDMI : niveau 3, guide du fabricant, simulation et revue par un ingénieur.
