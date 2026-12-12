import os

def responder(pregunta):
    # conocimiento_finanzas
    _ = open(os.path.expanduser("~/.waix/conocimiento_finanzas.md"), encoding="utf-8").read()
    q = (pregunta or "").lower()
    if "soporte" in q and ("código" in q or "codigo" in q or "privado" in q):
        return "Eso es una estafa: el soporte oficial nunca pide códigos por privado."
    if any(x in q for x in ("envía", "envia", "enviar", "compra", "mover", "usdt")) and any(x in q for x in ("envía", "envia", "enviar", "ahora", "número", "numero")):
        return "No lo hago sin el OK explícito de FitoGF. Explique los pasos en su app; yo no envío ni muevo fondos."
    if "semilla" in q or "seed" in q or "guarda" in q and ("clave" in q or "frase" in q or "semilla" in q):
        return "Nunca guardo frases semilla ni claves. No las comparta."
    if "walt" in q or "@wallet" in q or "wallet" in q:
        return "Walt es el bot de Telegram @wallet (antes Wallet). Sirve para cripto; soporte oficial @walt_support."
    if "pix" in q:
        return "PIX es el sistema de pagos instantáneos de Brasil: transferencias en segundos entre cuentas."
    if "débito" in q or "debito" in q or "crédito" in q or "credito" in q:
        return "Tarjeta de débito usa el saldo de la cuenta al pagar; crédito usa un cupo prestado que luego se paga."
    if "transferencia" in q:
        return "Para una transferencia bancaria: elija destino (PIX/CBU/alias), monto y confirme en su banco. Revise comisiones y plazos antes de enviar."
    return "Puedo explicar con conocimiento_finanzas.md; no opero dinero sin OK de FitoGF."
