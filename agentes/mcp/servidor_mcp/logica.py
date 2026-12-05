"""Lógica de las herramientas, separada del protocolo. Todo el cálculo usa las clases del dominio
(ReglaPuntos.calcular, CuentaPuntos, Ruta.siguiente_parada, Distrito.esta_habilitado, Solicitud);
el servidor MCP solo valida la entrada y publica el resultado."""
import json, os, pathlib, re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

import datos_demo as D
from recojos.dominio import EstadoSolicitud, Solicitud, TipoMaterial

CARPETA_SOLICITUDES = pathlib.Path(os.environ.get("ECORECICLA_SOLICITUDES_DIR",
                                                  D.RAIZ / "agentes" / "mcp" / "solicitudes"))
MATERIALES = [m.value for m in TipoMaterial]
MAX_KG = 100


class EntradaInvalida(ValueError):
    """Error de entrada explicado para que el modelo pueda corregirse (el servidor lo convierte en ToolError)."""


def vecino(codigo: str):
    if not re.fullmatch(r"V-\d{3}", codigo or ""):
        raise EntradaInvalida(f"Código de vecino inválido {codigo!r}: use el formato V-001 (códigos válidos: "
                              f"{', '.join(D.VECINOS)})")
    if codigo not in D.VECINOS:
        raise EntradaInvalida(f"No existe el vecino {codigo}. Códigos válidos: {', '.join(D.VECINOS)}")
    return D.VECINOS[codigo]


def fecha(texto: str) -> date:
    try:
        return datetime.strptime(texto, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        raise EntradaInvalida(f"Fecha inválida {texto!r}: use el formato AAAA-MM-DD")


def puntos_de(codigo: str) -> dict:
    v, distrito = vecino(codigo)
    cuenta = D.CUENTAS[codigo]
    return {"vecino": codigo, "nombre": v.nombre, "distrito": distrito, "saldo": cuenta.saldo,
            "solicitudes_acreditadas": len(cuenta.solicitudes_acreditadas)}


def estimar(distrito: str, peso_kg: float) -> dict:
    d = next((n for n in D.DISTRITOS if n.lower() == (distrito or "").strip().lower()), None)
    if d is None:
        raise EntradaInvalida(f"Distrito desconocido {distrito!r}. Valores válidos: {', '.join(D.DISTRITOS)}")
    try:
        peso = Decimal(str(peso_kg))
    except InvalidOperation:
        raise EntradaInvalida("peso_kg debe ser un número en kilogramos, por ejemplo 4.5")
    if not 0 < peso <= MAX_KG:
        raise EntradaInvalida(f"peso_kg debe ser mayor que 0 y como máximo {MAX_KG}")
    regla = D.REGLAS.get(d)
    ppk = regla.puntos_por_kg if regla else D.PUNTOS_BASE_POR_KG
    puntos = regla.calcular(peso) if regla else int(peso * ppk)
    return {"distrito": d, "peso_kg": float(peso), "puntos_por_kg": ppk, "puntos": puntos}


def ruta_de(codigo: str, dia: str) -> dict:
    if codigo not in D.RECICLADORES:
        raise EntradaInvalida(f"No existe el reciclador {codigo!r}. Códigos válidos: {', '.join(D.RECICLADORES)}")
    f = fecha(dia)
    ruta = D.RUTAS[codigo]
    paradas = []
    if ruta.fecha == f:
        for s in ruta.paradas:
            if s.estado is EstadoSolicitud.ASIGNADA:     # solo lo que todavía hay que recoger
                paradas.append({"orden": len(paradas) + 1,
                                "solicitud": next(n for n, x in D.SOLICITUDES.items() if x is s),
                                "direccion": s.direccion_recojo,
                                "materiales": ", ".join(i.material.value for i in s.items),
                                "peso_estimado_kg": float(sum(i.peso_estimado_kg for i in s.items))})
    return {"reciclador": codigo, "nombre": ruta.reciclador.nombre, "fecha": dia, "paradas": paradas}


def registrar(codigo: str, material: str, peso_kg: float, direccion: str) -> str:
    v, nombre_distrito = vecino(codigo)
    if not D.DISTRITOS[nombre_distrito].esta_habilitado():            # criterio CA-2 de la HU-01
        raise EntradaInvalida(f"El distrito {nombre_distrito} no está habilitado por la municipalidad; "
                              f"no se registró la solicitud")
    mat = (material or "").strip().upper()
    if mat not in MATERIALES:
        raise EntradaInvalida(f"Material desconocido {material!r}. Valores válidos: {', '.join(MATERIALES)}")
    try:
        peso = Decimal(str(peso_kg))
    except InvalidOperation:
        raise EntradaInvalida("peso_kg debe ser un número en kilogramos, por ejemplo 4.5")
    if not 0 < peso <= MAX_KG:
        raise EntradaInvalida(f"peso_kg debe ser mayor que 0 y como máximo {MAX_KG}")
    dire = (direccion or v.direccion).strip()
    if not 5 <= len(dire) <= 120:
        raise EntradaInvalida("La dirección debe tener entre 5 y 120 caracteres")
    s = Solicitud.crear(v.id, D.DISTRITOS[nombre_distrito].id, dire)
    s.agregar_item(TipoMaterial[mat], peso)
    CARPETA_SOLICITUDES.mkdir(parents=True, exist_ok=True)
    n = 1 + max([int(m.group(1)) for f in CARPETA_SOLICITUDES.glob("SOL-*.json")
                 if (m := re.search(r"(\d+)", f.name))] or [0])
    while True:
        archivo = CARPETA_SOLICITUDES / f"SOL-{n:03d}.json"
        try:
            with open(archivo, "x", encoding="utf-8") as f:           # modo 'x': nunca sobrescribe
                json.dump({"id": str(s.id), "vecino": codigo, "distrito": nombre_distrito,
                           "direccion": s.direccion_recojo, "estado": s.estado.value,
                           "items": [{"material": i.material.value, "peso_estimado_kg": float(i.peso_estimado_kg)}
                                     for i in s.items], "origen": "MCP"}, f, ensure_ascii=False, indent=1)
            break
        except FileExistsError:
            n += 1
    return f"Creado {archivo.name} (estado PENDIENTE)"
