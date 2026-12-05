"""¿Podemos confiar en el modelo juez? Se compara con la calificación humana de un integrante antes de usarlo en CI.
Métricas: acuerdo exacto, acuerdo ±1 y kappa de Cohen con ponderación cuadrática (escala ordinal 1-5)."""
import json, pathlib

DATOS = [d for d in json.loads((pathlib.Path(__file__).parent / "calificaciones.json").read_text(encoding="utf-8"))["items"]
         if all(d[k] is not None for k in ("juez", "integrante"))]


def kappa_cuadratica(a, b, k=5):
    n = len(a)
    obs = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[x - 1][y - 1] += 1
    pa = [sum(obs[i]) / n for i in range(k)]
    pb = [sum(obs[i][j] for i in range(k)) / n for j in range(k)]
    w = lambda i, j: (i - j) ** 2 / (k - 1) ** 2
    d_obs = sum(w(i, j) * obs[i][j] / n for i in range(k) for j in range(k))
    d_esp = sum(w(i, j) * pa[i] * pb[j] for i in range(k) for j in range(k))
    return 1 - d_obs / d_esp if d_esp else 1.0


def comparar(x, y, datos=None):
    datos = datos or DATOS
    a, b = [d[x] for d in datos], [d[y] for d in datos]
    exacto = sum(i == j for i, j in zip(a, b)) / len(a)
    uno = sum(abs(i - j) <= 1 for i, j in zip(a, b)) / len(a)
    return exacto, uno, kappa_cuadratica(a, b)


if __name__ == "__main__":
    print(f"{len(DATOS)} respuestas calificadas")
    e, u, k = comparar("juez", "integrante")
    print(f"{'Par comparado':<20}{'Exacto':>8}{'±1':>8}{'Kappa ponderada':>17}")
    print(f"{'juez vs integrante':<20}{e:>8.0%}{u:>8.0%}{k:>17.2f}")
    mayores = [d["id"] for d in DATOS if abs(d["juez"] - d["integrante"]) >= 2]
    print("Desacuerdos de 2 o más puntos:", ", ".join(mayores) or "ninguno")
