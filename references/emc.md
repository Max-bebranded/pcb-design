# CEM et retour des courants

Source : LearnEMC (https://learnemc.com), pages lues le 2026-12-19 et résumées ici. En cas de doute, rouvrir la page citée.

**Principe : ne pas empiler des règles.** LearnEMC constate que des cartes conçues en suivant une longue liste de consignes sont souvent pires que les autres. Pour chaque carte, identifier **sources**, **antennes** (surtout les câbles) et **chemins de couplage**, puis ne garder que les règles qui comptent ici. Justifier par un calcul du pire cas.
(/pcb-layout, /effective-application-of-emc-design-guidelines)

## Les quatre règles à regarder d'abord
(/the-most-important-emc-design-guidelines)
1. **Petites boucles** pour les courants rapides, puissance comprise. Suivre l'aller *et* le retour.
2. **Ne pas fendre le plan de retour**, même entre analogique et numérique. Exception seulement démontrée par un spécialiste. Dégager une zone (transformateur, isolement haute tension) n'est pas fendre le plan.
3. **Pas de circuit rapide entre deux connecteurs** : les regrouper sur un bord, sinon prévoir châssis métallique et filtrage.
4. **Maîtriser les fronts** : logique à pente contrôlée, ou résistance série à la source pour une charge capacitive. Ordre de grandeur : transition ≈ 20 % du temps de bit. Jamais de ferrite sur un retour de masse.

## Où chercher en premier
Compléments de [OT] Ott, voir `sources.md`.
- Environ 10 % des circuits causent 90 % des problèmes : horloges, puis bus, puis commandes répétitives. Les lister et les router d'abord [OT 16.1.3].
- Les classer par **fréquence × courant ÷ temps de montée** : le plus grand résultat est le plus suspect [OT 16.1.3].
- Deux mécanismes, deux remèdes : boucle sur la carte (réduire surface, courant, front) ; courant de mode commun sur un câble (réduire le bruit de masse au connecteur, filtrer). Quelques µA sur un câble suffisent à échouer [OT 12, 18.3].
- Quartz et circuits rapides à au moins 13 mm de la zone des connecteurs si la place le permet [OT 16.1.2].
- Signaux critiques loin du bord : marge d'environ 20 fois leur hauteur au plan. Ce n'est **pas** la règle « 20H » sur le retrait du plan d'alimentation, rejetée plus bas [OT 16.1.2].
- Masse de la carte au châssis métallique : liaisons courtes et multiples, dans la zone des connecteurs [OT 16.2].
- Remplissage de cuivre relié au plan par de nombreux vias, ou supprimé ; jamais d'îlot flottant [OT 16.3.6].

## Découplage : dépend de l'alimentation

| Géométrie | Emplacement | Raccordement |
|---|---|---|
| Sans plan d'alimentation (1 ou 2 couches) | Au moins un condensateur local par puce, plus petite boucle entre ses broches alimentation et masse ; réservoir à l'entrée ou à la source du rail | Boucle minimale |
| Plans espacés de plus de 0,5 mm | **Critique** : tout près de la broche reliée au plan le plus éloigné de la puce | Via contre la pastille, aucune piste |
| Plans espacés de 0,5 mm ou moins | Peu critique, dans le voisinage | **Critique** : vias contre les pastilles et proches entre eux, aucune piste, via non partagé avec la puce, face la plus proche des plans |

Réservoir : environ 1 à 10 fois la somme des capacités locales. Boîtier petit, plus grande valeur disponible dans ce boîtier.
La datasheet prime si elle impose une valeur ou un placement.
(/decoupling-for-boards-without-power-planes, /decoupling-for-boards-with-widely-spaced-planes, /decoupling-for-boards-with-closely-spaces-power-planes)

D'autres sources disent « toujours au plus près » : voir l'arbitrage dans `sources.md`.

## Idées reçues à ne pas appliquer
(/some-of-the-worst-emc-design-guidelines, /not-so-good-emc-design-guidelines)
- Séparer masse analogique et masse numérique par une fente.
- Placer les circuits par type selon leur distance au connecteur.
- Adapter toute piste plus longue qu'un quart d'onde : comparer plutôt le délai de la piste au temps de montée, et ralentir le front d'abord.
- Interdire les angles droits (aucun effet mesuré avec des fronts de 125 ps [LR 25]) ; appliquer la règle « 20H ».
- Un empilage universel ; « 100 nF partout » sans regarder les plans.

## Revue CEM
À faire avant le placement, puis sur le premier routage. (/pcb-layout)
1. Où est la masse CEM ? Où sont toutes les entrées/sorties ?
2. Plans de retour continus ? Remplissages de masse inutiles sur une carte multicouche ?
3. Suivre chaque piste d'entrée/sortie : bruit possible, composant série ou protection près du connecteur ?
4. Toute broche d'une puce rapide peut porter du bruit, même un signal lent ou une alimentation.
5. Convertisseurs : nœud de commutation petit et éloigné ; attention à une antenne GPS ou Wi-Fi voisine.
6. Amplis opérationnels : petites boucles d'entrée et de contre-réaction.
7. Pour chaque essai prévu (émission, immunité, ESD), suivre le courant de bout en bout.

Une relecture ne remplace pas une mesure : pré-contrôle dans `bring-up.md`, puis laboratoire.
