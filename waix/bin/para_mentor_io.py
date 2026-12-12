#!/usr/bin/env python3
"""Cuaderno de pistas para_mentor, partido por mes.

16/11 OK FitoGF («Ok, todo»): el archivo vivo es el del mes en curso; los meses
anteriores viven en ~/.waix/entrenamiento/para_mentor_meses/YYYY-MM.md.
Quien lee pistas debe usar leer() para no perder lo archivado.
Nunca borra nada. Quien escribe sigue haciendo append a para_mentor.md.
"""
import os, re, time

H = os.path.expanduser
REP = H("~/.waix/entrenamiento")
PM = os.path.join(REP, "para_mentor.md")
PM_MESES = os.path.join(REP, "para_mentor_meses")


def rutas():
    """para_mentor.md primero, luego los archivos mensuales en orden."""
    out = []
    if os.path.isfile(PM):
        out.append(PM)
    if os.path.isdir(PM_MESES):
        for n in sorted(os.listdir(PM_MESES)):
            # solo archivos de mes (YYYY-MM.md o YYYY-MM-previo.md), no el índice ni el leeme
            if re.fullmatch(r"\d{4}-\d{2}(?:-[A-Za-z0-9]+)?\.md", n):
                out.append(os.path.join(PM_MESES, n))
    return out


def leer():
    partes = []
    for r in rutas():
        try:
            partes.append(open(r, encoding="utf-8").read())
        except Exception:
            pass
    return "\n".join(partes)


def archivo_mes(anio, mes):
    os.makedirs(PM_MESES, exist_ok=True)
    return os.path.join(PM_MESES, f"{int(anio):04d}-{int(mes):02d}.md")
