# Analogique mixte, ESD, charges et logiciel embarqué

Sources : [OT] Ott, [JG] Johnson et Graham ; détails dans `sources.md`. À lire dès l'architecture si la carte a un convertisseur A/N ou N/A, un câble externe, un bouton, un relais, un moteur ou un usage sans surveillance.

## Analogique et numérique sur une carte [OT 17]
- Un seul plan de masse, des zones analogique et numérique, et chaque piste numérique reste dans sa zone **sur toutes les couches**.
- Le convertisseur est placé à cheval sur la limite. Le traiter comme un composant analogique.
- `AGND` et `DGND` nomment une connexion **interne** à la puce, pas un plan à créer. Par défaut, les deux vont au même plan côté analogique ; la datasheet et la carte d'évaluation priment.
- Le condensateur de découplage numérique revient directement à la broche `DGND`, pas au plan par un chemin séparé.
- Haute résolution (au-delà de 18 bits) : sujet de niveau 3. Horloge d'échantillonnage à faible gigue, calculée d'après la fréquence du signal et la résolution.

## ESD : trois lignes de défense [OT 15]
1. **Empêcher l'entrée.** Protection au connecteur, reliée au châssis s'il existe, par un chemin presque nul. Boîtier plastique : prévoir où le courant s'écoulera.
2. **Durcir.** Reset, interruptions et entrées de commande : petit filtre près de la broche. Point de départ : 50 à 100 Ω et 100 à 1000 pF, à vérifier avec la durée minimale du signal et le front exigé.
3. **Se rétablir.** Le logiciel détecte l'erreur et revient à un état connu.

Une protection ESD ne tient pas forcément une onde de choc (foudre, secteur), qui porte bien plus d'énergie : prévoir un étage distinct si l'usage l'exige.

## Logiciel embarqué, à prévoir au schéma [OT 15.10]
- Chien de garde actif, interruptions inutilisées dirigées vers un traitement d'erreur.
- Entrées relues ou filtrées, plages contrôlées ; données sauvegardées avec somme de contrôle.
- Sorties dans un état sûr pendant reset, démarrage et programmation : tirages matériels si nécessaire.

## Relais, moteurs, lampes [OT 7]
- Charge inductive : toujours un chemin pour le courant à la coupure. Une diode simple ralentit le relâchement ; diode + résistance ou Zener, ou réseau RC, si la vitesse compte.
- Lampes, moteurs et condensateurs : dimensionner l'interrupteur pour l'appel de courant, pas seulement le régime établi.

## Connecteurs et câbles
- Répartir des masses parmi les signaux rapides ; un seul contact de masse en bout de connecteur ne suffit pas [JG 9.1, 9.2].
- Sous un connecteur, dégager le plan broche par broche. Un grand trou annule le bénéfice des masses multiples [JG 9.5, OT 16.3.5].
- Blindage relié au châssis sur tout son tour ; éviter la queue de cochon [OT 16.2].
- Filtrer les sorties numériques au connecteur si le front peut être ralenti [JG 9.6].
- Branchement sous tension : appel de courant des condensateurs et ordre de contact masse, alimentation, signaux [JG 8.3, 9.9].
