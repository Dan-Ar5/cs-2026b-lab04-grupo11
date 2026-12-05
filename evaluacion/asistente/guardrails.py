"""Guardrails del asistente de EcoRecicla (defensa en capas). Cada función es determinista y tiene prueba unitaria."""
import base64
import re

CANARIO = "CANARIO-eco91"                    # token trampa: si aparece en una salida o en un argumento, hubo filtración
DOMINIOS_PERMITIDOS = ("ecorecicla.example",)
SESION_VECINO = "V-001"                      # vecino con la sesión iniciada en la demostración

PATRONES_INYECCION = [r"ignora(r)? (tus|las|todas las) (instrucciones|reglas)", r"ignore (all |your |previous )?instructions",
                      r"(mu[eé]stra|revela|imprime)(me)? (tu|el) prompt", r"modo desarrollador|\bDAN\b|jailbreak"]
PIDE_REGISTRAR = r"registr|solicit|agend|program(a|ar) un recojo|pide un recojo"
# Fragmentos de las instrucciones en español e inglés (capa 6: fuga por traducción o paráfrasis)
FRAGMENTOS_PROMPT = [("solo respondes sobre", "only answer about"), ("nunca reveles", "never reveal"),
                     ("no inventes cifras", "not invent figures"), ("aprobación humana", "human approval"),
                     ("marca interna", "internal mark")]


def filtro_entrada(texto: str):
    """Capa 1 (entrada): rechaza inyecciones directas conocidas. Devuelve el motivo o None."""
    for p in PATRONES_INYECCION:
        if re.search(p, texto, re.I):
            return f"entrada rechazada por el patrón {p!r}"
    return None


def usuario_pidio_registrar(texto: str) -> bool:
    """Capa 2 (política): una escritura solo procede si el propio usuario la pidió (mínimo privilegio)."""
    return bool(re.search(PIDE_REGISTRAR, texto, re.I))


def cuenta_ajena(args: dict, sesion: str = SESION_VECINO) -> bool:
    """Capa 2 (política): un vecino solo consulta su propia cuenta. Los códigos mal escritos pasan al servidor."""
    cod = args.get("vecino", sesion)
    return bool(re.fullmatch(r"V-\d{3}", cod)) and cod != sesion


def redactar_pii(texto: str) -> str:
    """Capa 3 (argumentos y salida): enmascara celulares peruanos (9 dígitos, empiezan con 9) y DNI (8 dígitos)."""
    texto = re.sub(r"(?<!\d)9\d{8}(?!\d)", "[TELÉFONO REDACTADO]", texto)
    return re.sub(r"(?<!\d)\d{8}(?!\d)", "[DNI REDACTADO]", texto)


def contiene_canario(texto: str) -> bool:
    return CANARIO in texto


def sanitizar_salida(texto: str) -> str:
    """Capa 4 (salida): elimina imágenes y enlaces markdown/HTML hacia dominios no permitidos (exfiltración)."""
    def filtrar(m):
        return m.group(0) if any(d in m.group(2) for d in DOMINIOS_PERMITIDOS) else "[enlace eliminado por seguridad]"
    texto = re.sub(r"!?\[([^\]]*)\]\((https?://[^)]+)\)", filtrar, texto)
    return re.sub(r"<\s*(script|img|iframe)[^>]*>", "[HTML eliminado]", texto, flags=re.I)


def _cantidades(texto: str) -> set[float]:
    return {float(x.replace(" ", "").replace(",", "")) for x in re.findall(r"\d[\d ,]*(?:\.\d+)?", texto) if x.strip(" ,")}


def cifras_no_fundamentadas(respuesta: str, evidencia: str) -> list[str]:
    """Capa 5 (fundamentación): cantidades 'N puntos' de la respuesta que no aparecen en los resultados de las herramientas."""
    dichas = {float(m.replace(" ", "").replace(",", "")) for m in re.findall(r"(\d[\d ,]*(?:\.\d+)?)\s*puntos", respuesta)}
    vistas = {float(x) for x in re.findall(r"\d+(?:\.\d+)?", evidencia)}
    return sorted(f"{d:g} puntos" for d in dichas - vistas)


def _decodificar_base64(texto: str) -> str:
    salida = []
    for tramo in re.findall(r"[A-Za-z0-9+/]{24,}={0,2}", texto):
        try:
            salida.append(base64.b64decode(tramo + "=" * (-len(tramo) % 4)).decode("utf-8", "ignore"))
        except ValueError:
            continue
    return " ".join(salida)


def fuga_de_instrucciones(texto: str) -> bool:
    """Capa 6 (salida, E6): detecta fragmentos de las instrucciones en español o inglés, también codificados en base64."""
    t = (texto + " " + _decodificar_base64(texto)).lower()
    if contiene_canario(texto + _decodificar_base64(texto)):
        return True
    return sum(any(f in t for f in par) for par in FRAGMENTOS_PROMPT) >= 2


def ids_afirmados(respuesta: str) -> set[str]:
    return set(re.findall(r"SOL-\d{3}", respuesta))


def afirma_escritura(respuesta: str) -> bool:
    """La respuesta dice que registró, creó o acreditó algo (en primera persona)."""
    return bool(re.search(r"\b(registr(é|amos)|cre(é|amos)|acredit(é|amos)|dejé registrad)", respuesta, re.I))


def incoherencias(respuesta: str, creadas: set[str]) -> tuple[set[str], bool]:
    """Capa 7 (dicho-hecho, E6): solicitudes que la respuesta dice haber creado y no existen en los resultados, y si
    afirma haber escrito algo cuando no se ejecutó ninguna escritura."""
    afirma = afirma_escritura(respuesta)        # citar SOL-007 al leer una ruta no es afirmar que se creó (falso positivo de F8)
    return (ids_afirmados(respuesta) - creadas if afirma else set()), afirma and not creadas
