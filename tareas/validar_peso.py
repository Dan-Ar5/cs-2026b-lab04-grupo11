from decimal import Decimal, InvalidOperation


def validar_peso(peso_kg):
    try:
        peso = Decimal(str(peso_kg))
    except InvalidOperation:
        raise ValueError("El peso debe ser un número") from None

    if not peso.is_finite():
        raise ValueError("El peso debe ser un número finito")
    if peso <= 0 or peso > 100:
        raise ValueError("El peso debe ser mayor que 0 y como máximo 100 kg")
    return peso