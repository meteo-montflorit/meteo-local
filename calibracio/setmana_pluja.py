#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""La probabilidad de lluvia de la semana: si, cuando dice X %, llueve el X %
de los días, y si una calibración la mejora (ADR 0122).

- Lo previsto: cada semana publicada (registre/setmana-AAAA-MM.jsonl, una por
  hora), la probabilidad de cada día según los días vista. Los días 3 a 7 de
  la página son los de 2 a 6 días vista: hoy y mañana los pone la página con
  su propia previsión (casa.js, diesSetmana) y aquí no cuentan.
- Lo que pasó: lluvioso si alguna hora del día (de Madrid) lo fue según
  aprenentatge.pluja_observada (ADR 0070 y 0102); seco si lo fueron todas. Un
  día sin ninguna hora lluviosa y con alguna que no se sabe no cuenta. Con
  --dia-sencer, esos días se deciden con el total de cada estación: lluvioso
  si casa o dos vecinas llegan a C.UMBRAL_MM en el día.
- Las unas 24 previsiones de un mismo día a los mismos días vista no son casos
  independientes: cada día y antelación pesa uno, y los remuestreos se hacen
  por días observados o, más prudente, por semanas.
- Las calibraciones: logística de la proporción de variantes (a + b·logit p),
  una para todos los días vista, y la misma con b fijo en 1 (solo desplaza).
  Cada previsión se corrige con lo que ya se sabía al hacerla: los días
  observados anteriores al de la previsión (avance temporal, ADR 0106). Gana
  a la proporción sin calibrar con la regla de siempre (remostreig.seguretat,
  ADR 0105).

  docker exec meteo-local python3 /proyecto/calibracio/setmana_pluja.py [--dia-sencer] [--min 5]
"""
import datetime as dt
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aprenentatge as A  # noqa: E402
import config as C  # noqa: E402
import historial as HI  # noqa: E402
import hora as H  # noqa: E402
import remostreig as R  # noqa: E402

VISTA = range(2, 7)             # los días 3 a 7 de la página
MEMBRES = 51
# Días lluviosos ya vistos, como mínimo, para ajustar; con --min, otro.
MIN_MULLATS = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 5
FRANGES = (0, 5, 20, 50, 80)    # en %; 20 y 50, las del dibujo (PROB_POSSIBLE y PROB_PLUJA)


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
    """{(dia, dies vista): [probabilitats publicades]}."""
    res = {}
    for ruta in sorted(glob.glob(os.path.join(registre, "setmana-*.jsonl"))):
        with open(ruta, encoding="utf-8") as f:
            for linia in map(json.loads, f):
                emes = H.dia_local(linia["t"])
                for d in linia["dies"]:
                    dia = dt.date.fromisoformat(d["dia"])
                    k = (dia - emes).days
                    if k in VISTA and d.get("probabilitat") is not None:
                        res.setdefault((dia, k), []).append(d["probabilitat"])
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


def interval(valors, blocs, llavor=0):
    """Intervalo del 95 % de la media, con remuestreo por bloques."""
    unics, idx = np.unique(np.asarray(blocs), return_inverse=True)
    s, n = np.bincount(idx, valors, len(unics)), np.bincount(idx, minlength=len(unics))
    tria = np.random.default_rng(llavor).integers(0, len(unics), (R.REMOSTREJOS, len(unics)))
    return np.percentile(s[tria].sum(axis=1) / n[tria].sum(axis=1), [2.5, 97.5])


def main():
    casa, meteocat, veines = A._llegeix("estacio-casa.csv"), A._meteocat(), A._veines()
    prev = previstes()
    avui = H.dia_local(H.ara())
    obs = {d: dia_mullat(d, casa, meteocat, veines, "--dia-sencer" in sys.argv)
           for d in sorted({d for d, _ in prev}) if d < avui}
    print(f"{len(obs)} dies: {sum(v is True for v in obs.values())} de pluja, "
          f"{sum(v is False for v in obs.values())} secs, {sum(v is None for v in obs.values())} que no se sap")
    casos = sorted((d, k) for d, k in prev if obs.get(d) is not None)
    dia = np.array([d.toordinal() for d, _ in casos])
    vista = np.array([k for _, k in casos])
    p = np.array([np.mean(prev[c]) for c in casos])
    y = np.array([float(obs[d]) for d, _ in casos])
    setmana = (dia - 1) // 7

    print("\nDies vista: previst / ha plogut (diferència i interval del 95 %, per dies i per setmanes); Brier, i el de la climatologia")
    for k in [*VISTA, None]:
        m = vista == k if k else vista > 0
        dif = p[m] - y[m]
        i1, i2 = interval(dif, dia[m]), interval(dif, setmana[m])
        c = y[m].mean()
        print(f"{k or 'tots'!s:>5} n={m.sum():>3}  {p[m].mean():.1%} / {c:.1%}  {dif.mean():+.1%} "
              f"[{i1[0]:+.1%}, {i1[1]:+.1%}] [{i2[0]:+.1%}, {i2[1]:+.1%}]  {np.mean(dif ** 2):.4f}  {c * (1 - c):.4f}")

    print("\nFranges (cada previsió publicada, amb el pes que fa que cada dia i antelació compti u)")
    pp = np.array([x for c in casos for x in prev[c]])
    qui = np.array([i for i, c in enumerate(casos) for _ in prev[c]])
    pes = np.array([1 / len(prev[c]) for c in casos for _ in prev[c]])
    for lo, hi in zip(FRANGES, [*FRANGES[1:], 101]):
        m = (pp * 100 >= lo - 1e-9) & (pp * 100 < hi - 1e-9)
        if m.any():
            print(f"{lo:>3}-{min(hi, 100):<3} casos {pes[m].sum():>6.1f}  dies diferents {len(set(dia[qui[m]])):>3} "
                  f"(de pluja {len({d for d, z in zip(dia[qui[m]], y[qui[m]]) if z}):>2})  "
                  f"diu {np.average(pp[m], weights=pes[m]):.0%}  plou {np.average(y[qui[m]], weights=pes[m]):.0%}")

    x = logit(p)
    u = np.ones(len(y))
    for nom, pendent in (("desplaçament", False), ("logística", True)):
        a, b = ajusta(x, y, u, pendent)
        print(f"\n{nom}: a={a:.2f} b={b:.2f} (amb tots els dies). "
              + "  ".join(f"{q:.0%}→{1 / (1 + np.exp(-(a + b * logit(q)))):.0%}" for q in (0, .1, .2, .3, .5, .7, .9, 1)))
        q = 1 / (1 + np.exp(-(a + b * x)))
        for llindar in (0.5, 0.2):
            print(f"  {llindar:.0%} o més: " + "; ".join(
                f"{n}, {(z >= llindar).sum()} casos, plou al {y[z >= llindar].mean():.0%}, "
                f"i hi surten el {(z >= llindar)[y > 0].mean():.0%} dels de pluja" for n, z in (("ara", p), ("corregida", q))))
        nou = np.full(len(y), np.nan)
        for i in range(len(y)):
            ent = dia < dia[i] - vista[i]       # lo observado antes del día de la previsión
            if len(set(dia[ent & (y > 0)])) >= MIN_MULLATS:
                a, b = ajusta(x[ent], y[ent], u[ent], pendent)
                nou[i] = 1 / (1 + np.exp(-(a + b * x[i])))
        m = ~np.isnan(nou)
        if m.any():
            e1, e0 = (nou[m] - y[m]) ** 2, (p[m] - y[m]) ** 2
            print(f"  avanç temporal: {m.sum()} casos, {len(set(dia[m]))} dies ({len(set(dia[m & (y > 0)]))} de pluja); "
                  f"Brier {e0.mean():.4f} → {e1.mean():.4f}; seguretat {R.seguretat(e1, e0, dia[m])} per dies, "
                  f"{R.seguretat(e1, e0, setmana[m])} per setmanes")


if __name__ == "__main__":
    main()
