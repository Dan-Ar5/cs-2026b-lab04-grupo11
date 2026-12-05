"""Gráficos del informe a partir de las trazas reales (trazas/*.json). Uso: python agentes/mcp/diagramas/charts.py"""
import json, pathlib, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np

R = pathlib.Path(__file__).resolve().parents[1]
NAVY, RED, BLUE, GREEN, GRAY = "#1A3A5C", "#C8310E", "#2E75B6", "#1E7B34", "#8C8C8C"
m = json.load(open(R / "trazas/metricas_mcp.json", encoding="utf-8"))
c = json.load(open(R / "trazas/catalogo_tokens.json", encoding="utf-8"))

fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.0), gridspec_kw={"width_ratios": [1, 1.1]})
ax = axs[0]
met = ["server/discover", "tools/list", "resources/read", "tools/call"]
vals = [np.mean(m["latencia_ms"][k]) for k in met]
n = [len(m["latencia_ms"][k]) for k in met]
ax.bar(range(4), vals, color=[GRAY, BLUE, BLUE, GREEN])
ax.set_yscale("log"); ax.set_ylim(0.5, 2500)
for i, (v, k) in enumerate(zip(vals, n)):
    ax.text(i, v * 1.2, f"{v:.1f} ms\n({k} llamada{'s' if k > 1 else ''})", ha="center", fontsize=9)
ax.set_xticks(range(4)); ax.set_xticklabels(met, fontsize=9)
ax.set_ylabel("Latencia media (ms, escala log)")
ax.set_title("Latencia por método JSON-RPC (stdio)", fontsize=11.5, weight="bold", color=NAVY)

ax = axs[1]
nombres = list(c["v1"]["por_herramienta"]) + [k for k in c["final"]["por_herramienta"] if k not in c["v1"]["por_herramienta"]]
y = np.arange(len(nombres)); h = 0.38
v1 = [c["v1"]["por_herramienta"].get(k, 0) for k in nombres]
fi = [c["final"]["por_herramienta"].get(k, 0) for k in nombres]
ax.barh(y - h / 2, v1, h, color=GRAY, label=f"v1: {c['v1']['herramientas']} herramientas, ~{c['v1']['tokens_total']} tokens")
ax.barh(y + h / 2, fi, h, color=RED, label=f"final: {c['final']['herramientas']} herramientas, ~{c['final']['tokens_total']} tokens")
ax.set_yticks(y); ax.set_yticklabels(nombres, fontsize=9); ax.invert_yaxis()
ax.set_xlabel("Tamaño de la definición (≈ caracteres / 4)", labelpad=4); ax.legend(fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=False)
ax.set_title(f"Costo de contexto del catálogo (−{c['reduccion_pct']} %)", fontsize=11.5, weight="bold", color=NAVY)
for a in axs:
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig(R / "diagramas/metricas_mcp.png", dpi=180, bbox_inches="tight")
