"""Largeur de piste minimale, estimation IPC-2221 : I = k * dT^0.44 * A^0.725 (A en mil²)."""
import argparse


def width_mm(current, dt=10, oz=1, inner=False):
    if min(current, dt, oz) <= 0:
        raise ValueError("courant, échauffement et épaisseur doivent être positifs")
    area = (current / ((0.024 if inner else 0.048) * dt ** 0.44)) ** (1 / 0.725)
    return area / (1.378 * oz) * 0.0254


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("current", type=float, help="ampères")
    p.add_argument("--dt", type=float, default=10, help="échauffement en °C")
    p.add_argument("--oz", type=float, default=1, help="cuivre en oz")
    p.add_argument("--inner", action="store_true")
    a = p.parse_args()
    print(f"{width_mm(a.current, a.dt, a.oz, a.inner):.2f} mm (estimation, sans marge)")
