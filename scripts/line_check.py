"""Une piste est-elle électriquement longue ? Compare son délai au temps de montée du signal.
Seuils : Tr/6 (équivaut à lambda/12 avec Fm = 0.5/Tr, guide Sierra Circuits, 1.2 ; Johnson, 1.3)
et Tr/2 (LearnEMC, Ott)."""
import argparse

SPEED = {"microstrip": 175, "stripline": 150}  # mm/ns, FR4 (guide Sierra Circuits, 1.2)


def classify(length_mm, rise_ns, kind="stripline"):
    if length_mm <= 0 or rise_ns <= 0:
        raise ValueError("longueur et temps de montée doivent être positifs")
    ratio = length_mm / SPEED[kind] / rise_ns
    if ratio < 1 / 6:
        return "courte"
    return "à étudier" if ratio <= 1 / 2 else "longue"


ADVICE = {
    "courte": "pas de traitement de ligne nécessaire ; le chemin de retour compte toujours.",
    "à étudier": "soigner le plan de référence, envisager de ralentir le front (résistance série), simuler si critique.",
    "longue": "impédance contrôlée ; ralentir le front si possible, sinon adaptation.",
}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("length_mm", type=float)
    p.add_argument("rise_ns", type=float, help="temps de montée réel (datasheet ou mesure), pas la période d'horloge")
    p.add_argument("--kind", choices=SPEED, default="stripline", help="stripline par prudence")
    a = p.parse_args()
    result, v = classify(a.length_mm, a.rise_ns, a.kind), SPEED[a.kind]
    print(f"Piste {result} : {ADVICE[result]}")
    print(f"Seuils pour {a.rise_ns} ns : {v * a.rise_ns / 6:.0f} mm et {v * a.rise_ns / 2:.0f} mm (estimation FR4)")
