# ganancia.py con neta(pago, km, costo_km)->float: pago menos km*costo_km (gasolina y desgaste), redondeado a 2 decimales.

def neta(pago: float, km: float, costo_km: float) -> float:
    return round(pago - km * costo_km, 2)
