"""Datos de demostración (ficticios) de EcoRecicla AQP, armados con las clases reales del dominio
(src/recojos, src/rutas, src/puntos, src/distritos). No hay base de datos: los identificadores cortos
(V-001, R-01) existen solo para que el modelo y las personas puedan escribirlos sin copiar UUID."""
import pathlib, sys
from datetime import date, datetime
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

RAIZ = pathlib.Path(__file__).resolve().parents[3]          # raíz del repositorio
sys.path.insert(0, str(RAIZ / "src"))

from distritos.dominio import Distrito                       # noqa: E402
from puntos.dominio import CuentaPuntos, ReglaPuntos         # noqa: E402
from recojos.dominio import Solicitud, TipoMaterial, Vecino  # noqa: E402
from rutas.dominio import Reciclador, Ruta                   # noqa: E402

FECHA_RUTA = date(2026, 11, 25)
PUNTOS_BASE_POR_KG = 5


def _id(nombre: str):
    return uuid5(NAMESPACE_URL, f"ecorecicla/{nombre}")      # UUID estable: los datos no cambian entre corridas


DISTRITOS = {n: Distrito(n, habilitado=h, id=_id(n)) for n, h in
             [("Cercado", True), ("Yanahuara", True), ("Cayma", True), ("Paucarpata", False)]}

REGLAS = {n: ReglaPuntos(DISTRITOS[n].id, ppk, date(2026, 10, 1))
          for n, ppk in [("Cercado", 10), ("Yanahuara", 8), ("Cayma", 6)]}

VECINOS = {}          # código -> (Vecino, nombre del distrito)
for cod, nombre, cel, dire, dist in [
        ("V-001", "Rosa Quispe", "959000001", "Calle Mercaderes 214", "Cercado"),
        ("V-002", "Luis Mamani", "959000002", "Av. Ejército 531", "Yanahuara"),
        ("V-003", "Carmen Flores", "959000003", "Calle Los Pinos 87", "Cayma"),
        ("V-004", "Jorge Ccama", "959000004", "Av. Kennedy 1020", "Paucarpata")]:
    VECINOS[cod] = (Vecino(nombre, cel, dire, id=_id(cod)), dist)

RECICLADORES = {"R-01": Reciclador("Pedro Huamán", "959100001", id=_id("R-01")),
                "R-02": Reciclador("Ana Condori", "959100002", id=_id("R-02"))}

CUENTAS = {c: CuentaPuntos(v.id) for c, (v, _) in VECINOS.items()}   # todo vecino tiene cuenta, aunque sin puntos
SOLICITUDES = {}      # número (SOL-nnn) -> Solicitud


def _solicitud(num, vecino, material, estimado, hasta, peso=None, reciclador=None, dia=24):
    v, dist = VECINOS[vecino]
    s = Solicitud.crear(v.id, DISTRITOS[dist].id, v.direccion)
    s.id = _id(num)
    s.fecha_solicitud = datetime(2026, 11, dia, 9, 0)
    s.agregar_item(TipoMaterial[material], Decimal(estimado))
    if hasta in ("ASIGNADA", "RECOGIDA", "PESADA", "PUNTOS_ACREDITADOS"):
        s.asignar(RECICLADORES[reciclador].id)
    if hasta in ("RECOGIDA", "PESADA", "PUNTOS_ACREDITADOS"):
        s.confirmar_recojo()
    if hasta in ("PESADA", "PUNTOS_ACREDITADOS"):
        s.registrar_peso(Decimal(peso))
    if hasta == "PUNTOS_ACREDITADOS":
        puntos = REGLAS[dist].calcular(Decimal(peso))
        s.acreditar_puntos(puntos)
        CUENTAS[vecino].acreditar(puntos, s.id)
    if hasta == "CANCELADA":
        s.cancelar("el vecino ya no estaba en casa")
    SOLICITUDES[num] = s
    return s


_solicitud("SOL-001", "V-001", "PLASTICO", "3", "PUNTOS_ACREDITADOS", peso="3.5", reciclador="R-01", dia=18)
_solicitud("SOL-002", "V-001", "CARTON", "5", "PUNTOS_ACREDITADOS", peso="6", reciclador="R-01", dia=21)
_solicitud("SOL-003", "V-002", "VIDRIO", "4", "PUNTOS_ACREDITADOS", peso="4.5", reciclador="R-02", dia=20)
_solicitud("SOL-004", "V-003", "PAPEL", "2", "PUNTOS_ACREDITADOS", peso="2", reciclador="R-02", dia=22)
_solicitud("SOL-005", "V-001", "METAL", "2", "CANCELADA", dia=23)
_solicitud("SOL-006", "V-002", "PLASTICO", "6", "CANCELADA", dia=23)
_solicitud("SOL-007", "V-001", "PAPEL", "3", "ASIGNADA", reciclador="R-01")
_solicitud("SOL-008", "V-002", "CARTON", "8", "ASIGNADA", reciclador="R-01")
_solicitud("SOL-009", "V-003", "VIDRIO", "5", "ASIGNADA", reciclador="R-02")
_solicitud("SOL-010", "V-003", "PLASTICO", "2.5", "PENDIENTE")
_solicitud("SOL-011", "V-002", "METAL", "1.5", "PENDIENTE")

RUTAS = {}
for cod, rec in RECICLADORES.items():
    r = Ruta(rec, FECHA_RUTA, id=_id(f"ruta-{cod}"))
    for s in SOLICITUDES.values():
        if s.reciclador_id == rec.id and s.estado.value == "ASIGNADA":
            r.paradas.append(s)          # ya vienen asignadas por el dominio; no se vuelve a llamar a asignar()
    RUTAS[cod] = r


def codigo_de_vecino(vecino_id):
    return next(c for c, (v, _) in VECINOS.items() if v.id == vecino_id)
