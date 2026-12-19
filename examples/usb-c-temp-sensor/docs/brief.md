# Cahier des charges — capteur de température USB-C

**État : architecture proposée, validation A en attente.** Aucun schéma ni routage.

- **Fonction :** mesurer la température et la fournir en I2C à une carte externe. Première carte d'essai du skill.
- **Niveau 1 :** 2 couches, basse tension, I2C à 400 kHz au plus, sans radio.
- **Alimentation :** USB-C 5 V, sans données. Cible : 4,5 à 5,5 V à l'entrée du régulateur.
- **Sorties :** connecteur 4 points au pas de 2,54 mm : GND, 3V3, SDA, SCL.
- **Dimensions visées :** 30 × 20 mm, deux trous M2,5.
- **Environnement :** intérieur, 0 à 50 °C.
- **Quantité :** 5 prototypes. **Fabricant :** à choisir (règles Eurocircuits 6C par défaut).
- **Conformité :** prototype personnel, pas de mise sur le marché.

## Architecture
| Bloc | Pièce | Fiche |
|---|---|---|
| Entrée USB-C | GCT USB4125-GF-A, une résistance de 5,1 kΩ **par** broche CC | oui |
| Régulateur 3,3 V | TI TLV75533PDBVR, 1 µF X7R en entrée et en sortie | oui |
| Capteur | TI TMP102AIDRLR, 10 nF, ADD0 à GND (adresse 0x48) | oui |
| Bus I2C | Tirages de 4,7 kΩ vers 3V3 | résistance standard |
| Témoin | LED et résistance, environ 1 mA | à choisir |

`ALERT` non utilisée : point de test et emplacement de tirage.

## Bilan de puissance
| Rail | Usage | Courant retenu | Source |
|---|---|---|---|
| 3V3 | Capteur | moins de 0,1 mA | à confirmer page 5 de la datasheet |
| 3V3 | Tirages I2C, pire cas, deux lignes basses | 1,4 mA | 2 × 3,3 V ÷ 4,7 kΩ |
| 3V3 | LED | 1 mA | choix |
| 3V3 | Carte externe | 10 mA au plus | choix, voir chaleur |

Total : environ 12,5 mA, pour un régulateur de 500 mA.

**Chaleur.** À 5,5 V : 2,2 V × 12,5 mA = 28 mW. Avec RθJA = 231 °C/W (TLV755P, page 5), le régulateur chauffe d'environ 6 °C. C'est sans danger pour lui, mais cela peut fausser la mesure : le capteur va à l'autre bout de la carte, avec peu de cuivre entre les deux.

## Risques ouverts
- **3V3 est une sortie.** L'alimenter depuis la carte externe alors que l'USB est débranché fait passer un courant inverse dans le régulateur, ce que sa datasheet déconseille. Marquer « 3V3 OUT » sur la carte.
- ESD : pas de protection sur l'entrée 5 V pour ce prototype. À ajouter pour un vrai produit.
- Stock faible du connecteur chez JLCPCB : 202 pièces le 2026-12-19.
- Les trois fiches utilisées sont encore en `extracted` : relecture humaine nécessaire avant fabrication.

## Décisions et validations
| Date | Décision ou validation (A, B, C) | Par |
|---|---|---|
| 2026-12-19 | Pas de données USB : le bus I2C suffit pour l'essai | proposé par l'agent |
