# Mise en service et mesures

Sources : [JG] Johnson et Graham, [OT] Ott ; voir `sources.md`. Écrire ce plan **avant** le routage : il décide des points de test.

Les étapes sans référence sont une procédure prudente propre à ce skill. L'agent guide ; l'utilisateur fait les mesures. Secteur ou forte énergie : professionnel qualifié.

## Première mise sous tension
1. Carte nue ou sans alimentation : inspection, polarités, résistance de chaque rail à la masse.
2. Alimentation de laboratoire à courant limité, d'après le bilan de `docs/brief.md`. Puce coûteuse ou fragile : valider d'abord les rails, si la carte permet de les isoler.
3. Chaque rail : tension, ondulation, ordre de démarrage, courant. Comparer au bilan ; arrêter si l'écart n'est pas expliqué.
4. Horloge et reset, puis programmation, puis un bloc à la fois.
5. Noter valeur attendue, valeur mesurée, instrument et conditions.

## Mesurer sans se tromper
- **Le fil de masse de la sonde fausse la mesure.** Avec 7,5 cm de fil et une sonde de 10 pF, la sonde ajoute environ 2,8 ns de montée et du rebond. Utiliser un ressort de masse ou un contact direct [JG 3.2].
- Prévoir une petite plage de masse nue près des signaux et rails à observer [JG 3.5].
- Contrôle à vide : pointe et masse de sonde sur le **même** point de masse. Ce qui reste affiché vient de la mesure [JG 3.6].
- Les temps de montée se combinent en somme des carrés : signal, sonde et oscilloscope [JG 3.1].
- Défaut intermittent : ralentir l'horloge pour séparer rebonds et diaphonie [JG 3.8].
- « Ça marche » ne suffit pas : faire varier tension, température et fréquence **dans les limites de la datasheet** pour connaître la marge [JG 3.10]. Quelques prototypes ne couvrent pas la dispersion des composants [LR 45].

## Pré-contrôle CEM sur l'établi [OT 18]
1. Courant de mode commun sur **chaque câble**, avec une pince. Repère d'Ott pour un produit de classe B FCC : moins de 5 µA pour un câble d'au moins 1 m (15 µA en classe A).
2. Recommencer tous les câbles après chaque correction : réduire l'un peut augmenter l'autre.
3. Produit éteint : ce qui reste vient de l'extérieur (radio FM, etc.).
4. Sonde magnétique en champ proche pour localiser la source.

C'est un tri, pas une preuve de conformité. Limites et normes actuelles : à vérifier pour le marché visé ; les valeurs du livre datent de 2009.

## Après
Reporter les écarts dans `library/`, et ne passer une fiche ou un bloc à `tested` qu'avec ces mesures.
