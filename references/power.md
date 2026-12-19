# Alimentation et thermique

[AD] = MT-101, [SC] = Sierra Circuits, [OT] Ott, [BO] Bogatin, [JG] Johnson et Graham, [LR] Ritchey : voir `sources.md`.

- Bilan : pour chaque rail, courant typique, courant de pointe, source, marge. Viser au moins 30 % de marge.
- Courant d'une puce : ajouter au courant « typique » la commutation à la vraie fréquence et les charges pilotées [JG 2.2].
- Impédance cible d'un rail : ondulation admise ÷ variation de courant. Exemple : 3,3 V à ±5 % et 1 A de variation → 0,165 Ω. À calculer rail par rail pour les puces rapides [BO 13].
- LDO : pertes = (Vin − Vout) × I. Échauffement ≈ pertes × RθJA ; la valeur RθJA dépend du cuivre de la carte de test.
- Buck dès que les pertes du LDO deviennent gênantes. Suivre le placement de la datasheet.
- Condensateurs céramiques X5R/X7R : la capacité chute sous tension continue. Vérifier la courbe du fabricant.
- Résonance propre d'un condensateur : 1/(2π√(ESL·C)) ; au-delà il devient inductif. L'inductance dépend surtout du boîtier et du raccordement [AD].
- Ferrite ou inductance en série + condensateur = circuit résonant. Vérifier courant de saturation et amortissement ; simuler avec ngspice [AD].
- Tantale : jamais de tension inverse, risque d'incendie [AD]. Tantale à oxyde : le choisir pour au moins 2 fois la tension du rail [LR 34].
- Éviter le diélectrique Y5V : instable en température et en tension [LR 34].
- Électrolytique aluminium : mauvais à froid, vieillit. Vérifier durée de vie et ESR à la température minimale [JG 8.4, LR 34].
- Pastille thermique (QFN) : vias vers le plan, pâte à braser en plusieurs petites ouvertures [SC].
- LDO : vérifier la plage de capacité et d'ESR exigée pour la stabilité.
- Entrée exposée : protection contre inversion, surtension, surintensité et ESD selon l'usage.
- Filtre d'entrée d'un convertisseur : il peut rendre la régulation instable. Simuler l'ensemble, et soigner sa pose autant que son calcul [OT 13].
- Séquence de démarrage, reset et niveaux logiques entre rails : vérifier aussi carte éteinte (courants par les entrées).
- USB-C côté récepteur : une résistance Rd de 5,1 kΩ **par** broche CC, jamais une seule partagée.
- Batterie lithium : chargeur adapté à la chimie, protection, température, et comportement en charge avec système allumé.
