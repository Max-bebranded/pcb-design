# KiCad 10 : points à connaître

Source : https://docs.kicad.org/10.0/en/getting_started_in_kicad/getting_started_in_kicad.html
Ligne de commande : https://docs.kicad.org/10.0/en/cli/cli.html — l'aide de la version installée fait foi.

- **Garder le projet entier** : classes de pistes et règles sont dans le `.kicad_pro`. Une carte ouverte seule perd des informations.
- **Fermer KiCad** avant qu'un script modifie un fichier du projet, sinon l'un écrase l'autre.
- **Même nom = même net** : deux étiquettes ou symboles d'alimentation identiques sont reliés, même sans fil visible.
- **« Input Power pin not driven »** : ajouter `PWR_FLAG` seulement après avoir vérifié que le rail est réellement alimenté. Ne pas exclure l'erreur.
- **Schéma modifié** → « Update PCB from Schematic » (F8) : rien n'est automatique. Le contrôle de parité détecte l'oubli.
- **Contraintes ≠ classes de pistes** : les contraintes sont le plancher du fabricant ; les classes portent les valeurs voulues (puissance, 50 Ω…).
- **Contour** : une seule forme fermée sur `Edge.Cuts`, sans recoupement.
- **Couches vues du dessus** : le dessous apparaît en miroir.
- **Zones de cuivre non remplies automatiquement.** `verify.py` les remplit pour le DRC et `export.py` pour les Gerbers, sans enregistrer la carte. Avant un export manuel : touche B, puis enregistrer.
- **Gerbers** : cuivre, `Edge.Cuts`, masque, sérigraphie, pâte si pochoir, plus les perçages.
- L'ERC trouve des erreurs de connexion ; il ne dit pas si le circuit fonctionnera.
