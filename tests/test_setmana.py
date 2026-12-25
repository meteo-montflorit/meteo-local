# SPDX-License-Identifier: AGPL-3.0-or-later
"""La previsión de la semana (ADR 0122): la corrección con la estación y los días."""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import historial as HI  # noqa: E402
import setmana as S  # noqa: E402
import pluja_setmana as SP  # noqa: E402

AVUI = dt.date(2026, 10, 23)


def hores(dies, valor):
    """Una serie por horas de Open-Meteo: los días dados, valor(dia, hora)."""
    temps, vals = [], []
    for d in dies:
        for h in range(24):
            temps.append(f"{d}T{h:02d}:00")
            vals.append(valor(d, h))
    return temps, vals


class Correccio(unittest.TestCase):
    def test_l_error_mitja_de_cada_antelacio(self):
        # La estación marca 2 °C más de máxima y 1 menos de mínima que ECMWF a 3 días vista.
        dies = [(AVUI - dt.timedelta(days=i)).isoformat() for i in range(1, 31)]
        temps, prev = hores(dies, lambda d, h: 20.0 if h == 15 else 10.0)
        mesurada = {f"{d}T{h:02d}:00": (22.0 if h == 15 else 9.0) for d in dies for h in range(24)}
        anteriors = {"time": temps, "temperature_2m_previous_day3": prev}
        self.assertEqual(S.correccio(AVUI, mesurada, anteriors), {3: [2.0, -1.0]})

    def test_sense_prou_dies_no_corregeix(self):
        dies = [(AVUI - dt.timedelta(days=i)).isoformat() for i in range(1, S.MIN_DIES)]
        temps, prev = hores(dies, lambda d, h: 15.0)
        mesurada = {f"{d}T{h:02d}:00": 16.0 for d in dies for h in range(24)}
        self.assertEqual(S.correccio(AVUI, mesurada, {"time": temps, "temperature_2m_previous_day2": prev}), {})

    def test_els_dies_amb_poques_hores_mesurades_no_compten(self):
        mesurada = {f"2026-10-20T{h:02d}:00": 15.0 for h in range(S.MIN_HORES - 1)}
        self.assertEqual(S.dies_mesurats(mesurada), {})


class Dies(unittest.TestCase):
    def test_la_setmana(self):
        dies = [(AVUI + dt.timedelta(days=i)).isoformat() for i in range(S.DIES)]
        temps, t = hores(dies, lambda d, h: 20.0 if h == 15 else 12.0)
        _, n = hores(dies, lambda d, h: 80 if 7 <= h < 21 else 0)
        _, c = hores(dies, lambda d, h: 95 if d == dies[3] and h == 18 else 3)
        model = {"time": temps, "temperature_2m": t, "cloud_cover": n, "weather_code": c}
        # Quatre membres: el dia 2, en dos plou 1 mm; en els altres, gens.
        ens = {"time": temps}
        for m in range(4):
            ens[f"precipitation_member{m:02d}"] = hores(dies, lambda d, h, m=m: 1.0 if d == dies[2] and h == 12 and m < 2 else 0.0)[1]
        res = S.dies(AVUI, model, ens, {1: [1.0, -1.0], 2: [0.5, -0.5]})
        self.assertEqual([d["dia"] for d in res], dies)
        # Avui, amb la correcció d'un dia vista; el tercer dia, sense correcció per a aquesta antelació.
        self.assertEqual((res[0]["max"], res[0]["min"], res[0]["corregit"]), (21.0, 11.0, True))
        self.assertEqual((res[2]["max"], res[2]["min"]), (20.5, 11.5))
        self.assertEqual((res[3]["max"], res[3]["corregit"]), (20.0, False))
        self.assertEqual(res[1]["nuvols"], 80)
        self.assertEqual((res[2]["probabilitat"], res[2]["pluja_mm"]), (0.5, 0.5))
        # Si plou, la dels membres que plouen: 1 mm, no la mitjana de 0,5.
        self.assertEqual((res[2]["pluja_si_plou"], res[2]["pluja_fins"]), (1.0, 1.0))
        self.assertEqual(res[1]["probabilitat"], 0.0)
        self.assertNotIn("pluja_si_plou", res[1])
        self.assertEqual(res[3]["codi"], 95)

    def test_si_plou_la_mediana_i_fins_on_pot_arribar(self):
        dies = [(AVUI + dt.timedelta(days=i)).isoformat() for i in range(S.DIES)]
        temps, t = hores(dies, lambda d, h: 15.0)
        model = {"time": temps, "temperature_2m": t}
        # Deu membres: set secs i, el dia 1, tres amb 1, 2 i 9 mm.
        ens = {"time": temps}
        for m, mm in enumerate([0, 0, 0, 0, 0, 0, 0, 1.0, 2.0, 9.0]):
            ens[f"precipitation_member{m:02d}"] = hores(dies, lambda d, h, mm=mm: mm if d == dies[1] and h == 12 else 0.0)[1]
        d = S.dies(AVUI, model, ens, {})[1]
        self.assertEqual((d["probabilitat"], d["pluja_mm"], d["pluja_si_plou"]), (0.3, 1.2, 2.0))
        self.assertEqual(d["pluja_fins"], 7.6)          # el percentil 90 dels que plouen

    def test_la_part_alta(self):
        # ADR 0123: la mateixa compta amb la diferència de la part alta de cada hora i la mateixa correcció.
        dies = [AVUI.isoformat()]
        temps, t = hores(dies, lambda d, h: 20.0 if h == 15 else 10.0)
        taula = {h: 2.0 for h in range(24)}
        res = S.dies(AVUI, {"time": temps, "temperature_2m": t}, {"time": []}, {1: [1.0, -1.0]}, taula)
        self.assertEqual((res[0]["max_alta"], res[0]["min_alta"]), (23.0, 11.0))
        self.assertEqual((res[0]["max"], res[0]["min"]), (21.0, 9.0))

    def test_els_dies_incomplets_no_surten(self):
        dies = [AVUI.isoformat()]
        temps, t = hores(dies, lambda d, h: 15.0)
        model = {"time": temps[:12], "temperature_2m": t[:12]}
        self.assertEqual(S.dies(AVUI, model, {"time": []}, {}), [])

    def test_sense_ensemble_no_hi_ha_pluja(self):
        dies = [AVUI.isoformat()]
        temps, t = hores(dies, lambda d, h: 15.0)
        res = S.dies(AVUI, {"time": temps, "temperature_2m": t}, {"time": []}, {})
        self.assertNotIn("probabilitat", res[0])


class PlujaMesurada(unittest.TestCase):
    """pluja_setmana.py: si un dia va ploure i la correcció de la probabilitat."""

    def dia(self, casa=None, veines=None):
        hores = [fins for _, fins in HI.hores_del_dia(AVUI)]
        registre = {h: {"pluja_mm": 0.0} for h in hores}
        mesures = [{**registre, **{hores[i]: {"pluja_mm": mm} for i, mm in (m or {}).items()}}
                   for m in (casa, *(veines or [None, None]))]
        return [SP.dia_mullat(AVUI, mesures[0], [], {"ICERDA18": mesures[1], "ICERDA28": mesures[2]}, sencer)
                for sencer in (False, True)]

    def test_plou_sec_i_no_se_sap(self):
        self.assertEqual(self.dia(), [False, False])
        self.assertEqual(self.dia(casa={5: 0.3}), [True, True])
        # Una veïna sola: no se sap; amb el total del dia, sec.
        self.assertEqual(self.dia(veines=[{5: 0.3}, None]), [None, False])
        # Dues veïnes a hores diferents: per hores no se sap; amb el total del dia, plou.
        self.assertEqual(self.dia(veines=[{5: 0.3}, {9: 0.3}]), [None, True])

    def test_la_correccio_baixa_el_que_es_diu_de_mes(self):
        import numpy as np
        # Diu 50 % i plou un dia de cada quatre.
        y = np.array([1.0, 0, 0, 0] * 50)
        a, b = SP.ajusta(SP.logit(np.full(200, 0.5)), y, np.ones(200), pendent=False)
        self.assertEqual(b, 1.0)
        self.assertAlmostEqual(1 / (1 + np.exp(-a)), 0.25, delta=0.01)

    def registre(self, plou):
        """90 dies: el model diu 80 % cada tres dies i 0 % els altres; plou(i) diu si va ploure."""
        dies = [AVUI - dt.timedelta(days=i) for i in range(90, 0, -1)]
        return ({(d, k): [0.8 if i % 3 == 0 else 0.0] for i, d in enumerate(dies) for k in SP.VISTA},
                {d: plou(i) for i, d in enumerate(dies)})

    def test_nomes_corregeix_si_guanya(self):
        # Diu 80 % i plou un cop de cada tres: es rebaixa.
        # Quatre dies de pluja: encara no n'hi ha prou.
        self.assertIsNone(SP.desplacament_de(*self.registre(lambda i: i % 24 == 0)))
        a = SP.desplacament_de(*self.registre(lambda i: i % 9 == 0))
        self.assertLess(a, -1)
        self.assertLess(SP.corregeix(0.8, a), 0.7)
        # Diu 80 % i plou gairebé sempre: no guanya i no es toca.
        self.assertIsNone(SP.desplacament_de(*self.registre(lambda i: i % 3 == 0 and i % 5 != 0)))

    def test_s_apren_de_la_del_model_no_de_la_corregida(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as carpeta:
            with open(os.path.join(carpeta, "setmana-2026-10.jsonl"), "w", encoding="utf-8") as f:
                f.write(json.dumps({"t": "2026-10-23T08:00Z", "dies": [
                    {"dia": "2026-10-24", "probabilitat": 0.9},
                    {"dia": "2026-10-25", "probabilitat": 0.4},
                    {"dia": "2026-10-26", "probabilitat": 0.14, "probabilitat_model": 0.3}]}) + "\n")
            self.assertEqual(SP.previstes(carpeta), {(dt.date(2026, 10, 25), 2): [0.4], (dt.date(2026, 10, 26), 3): [0.3]})

    def test_la_correccio_dels_dies_3_a_7(self):
        setmana = [{"dia": (AVUI + dt.timedelta(days=i)).isoformat(), "probabilitat": 0.5, "pluja_si_plou": 2.0}
                   for i in range(S.DIES)]
        S.corregeix_pluja(setmana, AVUI, -0.96)
        self.assertEqual([d["probabilitat"] for d in setmana], [0.5, 0.5] + [0.28] * 5)
        self.assertEqual([d.get("probabilitat_model") for d in setmana], [None, None] + [0.5] * 5)
        self.assertEqual({d["pluja_si_plou"] for d in setmana}, {2.0})


if __name__ == "__main__":
    unittest.main()
