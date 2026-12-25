# SPDX-License-Identifier: AGPL-3.0-or-later
"""La corrección de la probabilidad de lluvia de los días 3 a 7 (ADR 0122).

El ensemble de ECMWF anuncia más lluvia de la que cae en Montflorit: del 23-10
al 22-12-2026 daba de media un 35 % y llovió el 21 % de los días. La
probabilidad se corrige con una logística que solo desplaza (a + logit p, la
misma para todos los días vista), ajustada una vez al día con lo observado
(desplacament) y aplicada solo si, con avance temporal, se equivoca menos que
el ensemble con la regla de siempre (remostreig.seguretat, ADR 0105 y 0106).

- Lo previsto: cada semana publicada (registre/setmana-AAAA-MM.jsonl, una por
  hora). Se aprende siempre de la probabilidad del modelo sin corregir
  (probabilitat_model); si no, la corrección se corregiría a sí misma.
- Los días 3 a 7 de la página son los de 2 a 6 días vista: hoy y mañana los
  pone la página con su propia previsión (casa.js, diesSetmana).
- Lo que pasó: dia_mullat, con la lluvia de Montflorit (ADR 0070).
- Las unas 24 previsiones de un mismo día a los mismos días vista no son casos
  independientes: cada día y antelación pesa uno.

La comprobación completa, calibracio/setmana_pluja.py, usa estas funciones.
"""
import datetime as dt
import glob
import json
import os

import numpy as np

import aprenentatge as A
import config as C
import historial as HI
import hora as H
import remostreig as R

VISTA = range(2, 7)             # los días 3 a 7 de la página
MEMBRES = 51
MIN_MULLATS = 5                 # días lluviosos ya vistos, como mínimo, para ajustar


def dia_mullat(dia, casa, meteocat, veines, dia_sencer=False):
    """True si llovió ese día, False si no, None si no se sabe."""
    hores = [fins for _, fins in HI.hores_del_dia(dia)]
    mm = [A.observada(casa, meteocat, veines, h) for h in hores]
    if any(x is not None and x >= C.UMBRAL_MM for x in mm):
        return True
    if all(x is not None for x in mm):
        return False
    if not dia_sencer:
        return None

    def total(reg):
        return sum(A._num((reg.get(h) or {}).get("pluja_mm")) or 0 for h in hores)
    mullen = [k for k, reg in veines.items() if C.VEINES[k].get("plou") and total(reg) >= A._llindar(k, C.UMBRAL_MM)]
    return total(casa) >= C.UMBRAL_MM or len(mullen) >= C.VEINES_PLUJA_MIN


def previstes(registre=A.REGISTRE):
    """{(dia, dies vista): [probabilitats del model]}: la de sense corregir
    (probabilitat_model) i, en el que es va publicar sense correcció, la publicada."""
    res = {}
    for ruta in sorted(glob.glob(os.path.join(registre, "setmana-*.jsonl"))):
        with open(ruta, encoding="utf-8") as f:
            for linia in map(json.loads, f):
                emes = H.dia_local(linia["t"])
                for d in linia["dies"]:
                    dia = dt.date.fromisoformat(d["dia"])
                    k = (dia - emes).days
                    p = d.get("probabilitat_model", d.get("probabilitat"))
                    if k in VISTA and p is not None:
                        res.setdefault((dia, k), []).append(p)
    return res


def logit(p):
    """El de la proporción de variantes, sin el infinito del 0 y del 100 %."""
    q = (np.asarray(p, dtype=float) * MEMBRES + 0.5) / (MEMBRES + 1)
    return np.log(q / (1 - q))


def ajusta(x, y, pes, pendent=True, iteracions=60, l2=1.0):
    """(a, b) de la logística a + b·x con pesos; b tira hacia 1 (sin calibrar)
    y a hacia 0, para que pocos días no la desvíen. Sin pendent, b = 1."""
    a, b = 0.0, 1.0
    for _ in range(iteracions):
        p = 1 / (1 + np.exp(-(a + b * x)))
        r, v = pes * (p - y), pes * p * (1 - p)
        g = np.array([r.sum() + l2 * a, (r * x).sum() + l2 * (b - 1)])
        h = np.array([[v.sum() + l2, (v * x).sum()], [(v * x).sum(), (v * x * x).sum() + l2]])
        if not pendent:
            pas = np.array([g[0] / h[0, 0], 0.0])
        else:
            pas = np.linalg.solve(h, g)
        a, b = a - pas[0], b - pas[1]
        if abs(pas).max() < 1e-8:
            break
    return a, b


def casos(prev, obs):
    """(dia, vista, p, y) de cada día y antelación con lo que pasó: el día
    (ordinal), los días vista, la probabilidad media del modelo y si llovió."""
    claus = sorted((d, k) for d, k in prev if obs.get(d) is not None)
    return (np.array([d.toordinal() for d, _ in claus]), np.array([k for _, k in claus]),
            np.array([np.mean(prev[c]) for c in claus]), np.array([float(obs[d]) for d, _ in claus]))


def avanc(dia, vista, p, y, pendent=False, min_mullats=MIN_MULLATS):
    """La probabilidad corregida de cada caso con lo que ya se sabía al hacer
    la previsión, los días observados anteriores a ella (avance temporal, ADR
    0106); nan mientras no había min_mullats días de lluvia."""
    x, nou = logit(p), np.full(len(y), np.nan)
    for i in range(len(y)):
        ent = dia < dia[i] - vista[i]
        if len(set(dia[ent & (y > 0)])) >= min_mullats:
            a, b = ajusta(x[ent], y[ent], np.ones(ent.sum()), pendent)
            nou[i] = 1 / (1 + np.exp(-(a + b * x[i])))
    return nou


def desplacament_de(prev, obs):
    """El desplazamiento que se aplica con esos casos, o None si no hay
    bastante lluvia vista o si corregir no gana al modelo solo."""
    dia, vista, p, y = casos(prev, obs)
    if len(set(dia[y > 0])) < MIN_MULLATS:
        return None
    nou = avanc(dia, vista, p, y)
    m = ~np.isnan(nou)
    if not m.any() or not R.guanya(R.seguretat((nou[m] - y[m]) ** 2, (p[m] - y[m]) ** 2, dia[m])):
        return None
    return round(float(ajusta(logit(p), y, np.ones(len(y)), pendent=False)[0]), 3)


def desplacament(avui):
    """El de hoy, con el registro: lo observado hasta ayer."""
    casa, meteocat, veines = A._llegeix("estacio-casa.csv"), A._meteocat(), A._veines()
    prev = previstes()
    return desplacament_de(prev, {d: dia_mullat(d, casa, meteocat, veines) for d in {d for d, _ in prev} if d < avui})


def corregeix(p, a):
    """La probabilidad del modelo con el desplazamiento."""
    return round(float(1 / (1 + np.exp(-(a + logit(p))))), 2)
