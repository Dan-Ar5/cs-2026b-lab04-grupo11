"""Mide el costo de contexto del catálogo (≈ caracteres / 4 por herramienta, como estimación de tokens).
Uso: python agentes/mcp/cliente/medir_catalogo.py            (compara la v1 con el servidor final)"""
import asyncio, json, pathlib, sys
from mcp import Client, StdioServerParameters

RAIZ = pathlib.Path(__file__).resolve().parents[1]


async def catalogo(ruta):
    async with Client(StdioServerParameters(command=sys.executable, args=[str(ruta)])) as c:
        return [t.model_dump(mode="json", by_alias=True, exclude_none=True) for t in (await c.list_tools()).tools]


def tokens(tools):
    return {t["name"]: len(json.dumps(t, ensure_ascii=False)) // 4 for t in tools}


async def main():
    res = {}
    for nombre, ruta in [("v1", RAIZ / "diseno/baseline/ecorecicla_mcp_v1.py"), ("final", RAIZ / "servidor_mcp/ecorecicla_mcp.py")]:
        tk = tokens(await catalogo(ruta))
        res[nombre] = {"herramientas": len(tk), "tokens_total": sum(tk.values()), "por_herramienta": tk}
        print(f"{nombre}: {len(tk)} herramientas, ~{sum(tk.values())} tokens  {tk}")
    ahorro = 1 - res["final"]["tokens_total"] / res["v1"]["tokens_total"]
    res["reduccion_pct"] = round(100 * ahorro, 1)
    print(f"Reducción: {res['reduccion_pct']} %")
    (RAIZ / "trazas/catalogo_tokens.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

asyncio.run(main())
