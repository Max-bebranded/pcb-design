# Sources et arbitrage

## Ordre de priorité
1. Datasheet, errata et carte d'évaluation du composant exact
2. Règles du fabricant de la carte et norme de l'interface
3. Calcul, simulation ou mesure sur cette carte
4. Les sources générales ci-dessous

## Sources lues
| Réf. | Document | Utile pour | Limites |
|---|---|---|---|
| LE | LearnEMC, learnemc.com, lu le 2026-12-19 | CEM, retour, découplage selon les plans | Approche par analyse, peu de valeurs prêtes à l'emploi |
| TI | Texas Instruments SCAA082A, rév. août 2017 | Retour, vias, horloges | Base de 2006 ; tableaux d'empilage tirés d'un article de 2006 |
| AD | Analog Devices MT-101, 2009 | Découplage analogique, choix des condensateurs, résonances | Technologies de condensateurs de 2009 |
| SC | Sierra Circuits, High-Speed PCB Design Guide, 2020 | Paires, longueurs, impédance, liste de contrôle | Document d'un fabricant ; ses capacités ne sont pas celles d'Eurocircuits |
| EC | Eurocircuits, classification du 2024-05-07 | Règles de fabrication | Tableau relevé sur une image |
| KI | Documentation KiCad 10 | Logiciel | L'aide de la version installée prime |
| OT | Henry Ott, *Electromagnetic Compatibility Engineering*, Wiley, 2009 | CEM, masses, ESD, analogique mixte, pré-contrôle | Réglementation et prix de 2009 |
| BO | Eric Bogatin, *Signal and Power Integrity – Simplified*, 2e éd., 2010 | Ordres de grandeur, réseau d'alimentation | Valeurs en pouces, pour FR4 courant |
| JG | Howard Johnson, Martin Graham, *High-Speed Digital Design* | Mesure, terminaisons, connecteurs | Années 1990 : boîtiers et familles logiques dépassés |
| LR | Lee Ritchey, *Right the First Time*, vol. 1, 2003 | Essais sur cartes, empilage, dossier de fabrication | Matériaux et capacités d'usine de l'époque |

Le nombre après le sigle est le chapitre ou la section ; A et B sont les annexes de Bogatin.

**Étendue de lecture des livres** : OT, résumés de tous les chapitres et sections pratiques ; BO, annexes A et B et synthèse du chapitre 13 ; JG, encadrés de synthèse, lus par reconnaissance de texte sur un scan ; LR, chapitres 25, 34, 41, 43, 45, 47 et 48, en partie. Figures et démonstrations non examinées. Pour un choix critique, rouvrir le livre. Ici : idées reformulées, aucun extrait.

TI et SC ont été lus surtout dans leurs parties pratiques, pas en entier ; les figures n'ont pas été examinées.

## Désaccords connus
| Sujet | Positions | Choix par défaut |
|---|---|---|
| Place du découplage | AD et TI : toujours au plus près. LE : selon les plans | Au plus près **sans plan d'alimentation ou avec plans écartés** (> 0,5 mm) et pour l'analogique rapide. Plans serrés : la liaison courte aux plans passe avant la distance |
| Valeurs du découplage | TI : plusieurs valeurs en parallèle. LE : plus grande valeur du plus petit boîtier. OT : une seule valeur en général. BO : même valeur possible, sinon choix par simulation | Datasheet. Sinon une même valeur répétée ; mélange seulement si l'impédance est simulée (antirésonances) |
| Angles à 90° | TI et SC : à éviter. LE, BO : sans effet en général. LR : rien de mesurable à 125 ps | Tracer à 45° par habitude, sans en faire un défaut. À soigner en Gbit/s |
| Masse analogique séparée | TI et SC : possible, mais plan unique préféré. LE : presque jamais. OT : un seul plan, sauf certains convertisseurs de haute résolution | Un seul plan, séparation par le placement. Si la datasheet demande deux masses, étudier la carte d'évaluation |
| Couplage des paires | TI : aussi serré que possible. LE : l'équilibre compte plus. BO : impédance constante et symétrie, couplage serré si pratique | Géométrie calculée pour l'impédance, symétrie avant tout |
| Empilage 4 couches | TI : tableau de notes. LE : aucun empilage universel. OT : signaux collés aux plans. LR : commencer par la capacité entre plans | Sur 4 couches, signaux collés aux plans (OT). Capacité entre plans à partir du moment où le nombre de couches permet les deux. Décider par carte et écrire pourquoi |
| Piste « longue » | SC, JG : 1/6 du temps de montée. BO : 20 %. LE, OT : 1/2 | `line_check.py` : courte sous 1/6, longue au-delà de 1/2, jugement entre les deux |
| Prototype ou simulation | LR : tout simuler avant | Simuler ce qui est critique et modélisable ; les autres blocs se valident par réemploi et mesure |
| Ferrite | AD : utile en série sur une alimentation. LE : jamais sur un retour de masse | Compatible. Vérifier saturation et résonance avec les condensateurs |

Nouveau désaccord : l'ajouter ici avec le choix retenu, plutôt que de mélanger les règles.
