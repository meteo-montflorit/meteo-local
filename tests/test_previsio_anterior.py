# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pruebas de la previsión de reserva de la página de casa (sin red)."""
import datetime as dt
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import casa  # noqa: E402
import hora as H  # noqa: E402
import prevision as P  # noqa: E402


def local(t):
    """Una clau (UTC) en hora de Madrid sense zona, per comparar."""
    return H.local(t).strftime("%Y-%m-%dT%H:%M")


def guarda(datos):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump(datos, f)
    f.close()
    return f.name


def fila(fins, p=0.1):
    return {"hora": "", "fins": fins, "temperatura": 18.0, "pluja_mm": 0.0, "probabilitat": p,
            "plou_ara": False, "segons_estacio": False, "avisos": []}


class PrevisioAnterior(unittest.TestCase):
    def setUp(self):
        self.ahora = P.AHORA
        P.AHORA = dt.datetime(2026, 10, 5, 19, 37).astimezone()

    def tearDown(self):
        P.AHORA = self.ahora

    def test_horas_que_quedan_y_lluvia_de_ahora(self):
        antes = {"generat": "2026-10-05T19:27+02:00",
                 "hores": [fila("2026-10-05T19:00"), fila("2026-10-05T20:00"), fila("2026-10-05T21:00")]}
        r = casa.previsio_anterior(guarda(antes), [], {"plou": True})
        # La previsió publicada (sense zona, d'abans de la 3.201.0) passa a claus en UTC.
        self.assertEqual([f["fins"] for f in r["hores"]], ["2026-10-05T18:00Z", "2026-10-05T19:00Z"])
        self.assertEqual(r["previsio_de"], "2026-10-05T19:27+02:00")
        # Llueve ahora: la primera hora lo dice, aunque la previsión no lo viera.
        self.assertTrue(r["hores"][0]["plou_ara"])
        self.assertEqual(r["hores"][0]["probabilitat"], 1.0)
        self.assertFalse(r["hores"][1]["plou_ara"])

    def test_se_encadena_y_caduca(self):
        # Una reserva de otra reserva conserva la hora de la previsión buena.
        antes = {"generat": "2026-10-05T19:27+02:00", "previsio_de": "2026-10-05T14:00+02:00",
                 "hores": [fila("2026-10-05T20:00")]}
        self.assertEqual(casa.previsio_anterior(guarda(antes), [])["previsio_de"],
                         "2026-10-05T14:00+02:00")
        antes["previsio_de"] = "2026-10-05T13:00+02:00"      # más de 6 horas
        self.assertIsNone(casa.previsio_anterior(guarda(antes), []))
        self.assertIsNone(casa.previsio_anterior(None, []))
        self.assertIsNone(casa.previsio_anterior("/no/existeix.json", []))

    def test_nuvols_de_ara_sense_models(self):
        # Sin modelos, las nubes bajas observadas no quitan las de encima que
        # daba la previsión anterior (ADR 0088).
        files = [dict(fila("2026-10-05T20:00"), nuvols=89), dict(fila("2026-10-05T21:00"), nuvols=60)]
        antes = {"generat": "2026-10-05T19:27+02:00", "hores": files}
        r = casa.previsio_anterior(guarda(antes), [], nuvols_ara=19)
        self.assertEqual([f["nuvols"] for f in r["hores"]], [89, 60])
        r = casa.previsio_anterior(guarda(antes), [], nuvols_ara=100)
        self.assertEqual([f["nuvols"] for f in r["hores"]], [100, 60])

    def test_sol_de_ara_sense_models(self):
        # Si acaba de medirse sol, tampoco la previsión anterior da «cobert».
        files = [dict(fila("2026-10-05T12:00"), nuvols=89), dict(fila("2026-10-05T13:00"), nuvols=60)]
        antes = {"generat": "2026-10-05T11:27+02:00", "hores": files}
        P.AHORA = dt.datetime(2026, 10, 5, 11, 37).astimezone()
        r = casa.previsio_anterior(guarda(antes), [], nuvols_ara=0, sol_ara=0.95)
        self.assertEqual([f["nuvols"] for f in r["hores"]], [44, 60])


class TemperaturaDelTram(unittest.TestCase):
    def test_mitjana_del_principi_i_del_final(self):
        # La temperatura és la d'un instant: el tram de 18 a 19, la mitjana de
        # les 18 i les 19 (abans, la de les 19).
        import config as C
        desde = dt.datetime(2026, 10, 7, 18, 3).astimezone()
        h = {"time": [P.clau_hora(f"2026-10-07T{x:02d}:00") for x in range(24)],
             "temperature_2m_meteofrance_seamless": [float(x) for x in range(24)]}
        for m in C.MODELOS_FINOS:
            h[f"precipitation_{m}"] = [0.0] * 24
        files = casa.previsio(desde, h, {}, [])
        self.assertEqual([(local(f["hora"])[11:16], f["temperatura"]) for f in files[:2]],
                         [("18:00", 18.5), ("19:00", 19.5)])

    def test_el_radar_nomes_marca_l_hora_amb_un_20_per_cent(self):
        # Revisor, 18-10-2026: «†» en la fila 16-17 per 0,2 mm amb un 5 %, i el requadre
        # del radar deia que no venia pluja (ho diu per sota del 20 %).
        import config as C
        import nowcast as N
        desde = dt.datetime(2026, 10, 18, 15, 3).astimezone()
        h = {"time": [P.clau_hora(f"2026-10-18T{x:02d}:00") for x in range(24)],
             "temperature_2m_meteofrance_seamless": [17.0] * 24}
        for m in C.MODELOS_FINOS:
            h[f"precipitation_{m}"] = [0.0] * 24
        def nc(prob):
            return {"hora": desde.isoformat(), "llocs": {"casa": [
                {"min": m, "mm_h": 0.5, "prob": prob} for m in range(0, 120, N.PAS_MIN)]}}
        feble = casa.previsio(desde, h, {}, [], nc=nc(0.05))[1]
        self.assertFalse(feble["segons_radar"])
        self.assertEqual(feble["pluja_mm"], 0.0)
        clar = casa.previsio(desde, h, {}, [], nc=nc(0.3))[1]
        self.assertTrue(clar["segons_radar"])
        self.assertEqual(clar["probabilitat"], 0.3)

    def test_acaba_el_tram_del_dia(self):
        # Juanjo, 09-10-2026: la previsió arriba a 24 hores com a mínim i fins
        # a les 21 h de demà, i acaba sempre amb un tram (matí, tarda o nit).
        import config as C
        t0 = dt.datetime(2026, 10, 9, 0)
        temps = [P.clau_hora((t0 + dt.timedelta(hours=x)).strftime("%Y-%m-%dT%H:%M")) for x in range(72)]
        h = {"time": temps, "temperature_2m_meteofrance_seamless": [15.0] * 72}
        for m in C.MODELOS_FINOS:
            h[f"precipitation_{m}"] = [0.0] * 72
        # La primera fila és l'hora en curs: a les 16.03, la de 16 a 17.
        for minut, fi, n in ((dt.datetime(2026, 10, 9, 16, 3), "2026-10-10T21:00", 29),
                             (dt.datetime(2026, 10, 9, 20, 3), "2026-10-10T21:00", 25),
                             (dt.datetime(2026, 10, 9, 21, 3), "2026-10-10T21:00", 24),
                             # La nit dura 10 hores: 9 hores més.
                             (dt.datetime(2026, 10, 9, 22, 3), "2026-10-11T07:00", 33),
                             # Al matí, demà sencer: fins a les 21 h, el màxim.
                             (dt.datetime(2026, 10, 9, 7, 3), "2026-10-10T21:00", 38),
                             (dt.datetime(2026, 10, 9, 11, 3), "2026-10-10T21:00", 34),
                             # De matinada, «demà» és el dia següent del calendari, sencer
                             # (ADR 0074): abans arribava només a les 7 h.
                             (dt.datetime(2026, 10, 9, 0, 30), "2026-10-10T21:00", 45),
                             (dt.datetime(2026, 10, 9, 5, 30), "2026-10-10T21:00", 40)):
            files = casa.previsio(minut.astimezone(), h, {}, [])
            self.assertEqual((local(files[-1]["fins"]), len(files)), (fi, n))


class SantCugatAlPreveure(unittest.TestCase):
    def test_la_pluja_de_sant_cugat_arriba_al_model(self):
        # Auditoría del 09-10-2026: la variante con Sant Cugat se entrenaba con
        # ese dato, pero al prever no llegaba y las primeras horas usaban el
        # modelo del archivo sin decirlo.
        import config as C
        desde = dt.datetime(2026, 10, 9, 10, 3).astimezone()
        h = {"time": [f"2026-10-09T{x:02d}:00" for x in range(24)],
             "temperature_2m_meteofrance_seamless": [15.0] * 24}
        for m in C.MODELOS_FINOS:
            h[f"precipitation_{m}"] = [0.0] * 24
        riera = {"mm_1h": 3.0}
        self.assertEqual(casa.al_prever(desde, h, None, riera)["pluja_1h_xv"], 3.0)
        self.assertIsNone(casa.al_prever(desde, h, None)["pluja_1h_xv"])
        # Un modelo propio que necesita Sant Cugat: con el dato lo usa (la
        # sigmoide de 2, 0,88); sin él, cae al archivo.
        model = {"pluja": {"origen": "local", "rasgos": ["constant", "sant_cugat"], "w": [2.0, 0.0]}}
        amb = casa.previsio(desde, h, {}, [], model, riera=riera)
        sense = casa.previsio(desde, h, {}, [], model)
        self.assertAlmostEqual(amb[0]["probabilitat"], 0.88, places=2)
        self.assertNotAlmostEqual(sense[0]["probabilitat"], 0.88, places=2)
        # El registro no repite el dato en cada hora: ya va en «sant_cugat», una vez por línea.
        fila = casa.filas_registro(desde, h, {}, amb[:1], riera=riera)[0]
        self.assertNotIn("pluja_1h_xv", fila)


class AvisosDeAbans(unittest.TestCase):
    def test_els_que_encara_no_han_acabat(self):
        # 18-11-2026 a les 21 h: sense l'AEMET, el groc de vent de 0 a 7 h
        # seguia a «Perill» i no sortia a la portada (revisor).
        vent = {"zona": "Prelitoral de Barcelona", "tipo": "vent", "nivel": "groc",
                "inicio": "2026-11-19T00:00:00+01:00", "fin": "2026-11-19T06:59:59+01:00"}
        vell = dict(vent, tipo="pluja", fin="2026-11-18T20:59:59+01:00")
        ruta = guarda({"avisos": [vell, vent]})
        casa._ANTERIOR.pop(ruta, None)
        ahora = dt.datetime.fromisoformat("2026-11-18T21:04:00+01:00")
        self.assertEqual(casa.avisos_de_abans(ruta, ahora), [vent])
        ruta2 = guarda({"avisos": None})
        self.assertIsNone(casa.avisos_de_abans(ruta2, ahora))
        os.unlink(ruta)
        os.unlink(ruta2)

    def test_smp_i_plans_de_la_passada_anterior(self):
        # Sense lectura de Meteocat, la portada manté els avisos que no han
        # acabat (21-11-2026: «Avisos actius (1)» davant de tres fitxes de «Perill»).
        av = {"meteor": "Vent", "tipus": "previsio", "llindar": "Ratxa màxima > 72 km/h (20 m/s)", "perill": 3,
              "emissio": "2026-11-21T08:17+01:00", "dies": {"2026-11-22": [[7, 13]]}}
        vell = {"meteor": "Vent", "tipus": "previsio", "llindar": "x", "perill": 1, "emissio": "2026-11-20T08:17+01:00",
                "dies": {"2026-11-20": [[7, 13]]}}
        ruta = guarda({"smp": {"hora": "2026-11-21T02:30+01:00", "avisos": [av, vell], "linies": [],
                               "fenomens": [], "fenomens_catalunya": ["vent"], "falla_pagina": "x"}})
        casa._ANTERIOR.pop(ruta, None)
        ahora = dt.datetime.fromisoformat("2026-11-21T02:40:00+01:00")
        r = casa.smp_de_abans(ruta, ahora)
        self.assertEqual([a["dies"] for a in r["avisos"]], [{"2026-11-22": [(7, 13)]}])
        self.assertEqual([f["nivell"] for f in r["fenomens"]], ["alt"])
        self.assertTrue(r["linies"])
        self.assertNotIn("falla_pagina", r)
        # Passat el seu final, ja no hi és.
        self.assertIsNone(casa.smp_de_abans(ruta, dt.datetime.fromisoformat("2026-11-22T14:00:00+01:00")))
        ruta2 = guarda({"smp": None})
        self.assertIsNone(casa.smp_de_abans(ruta2, ahora))
        os.unlink(ruta)
        os.unlink(ruta2)


if __name__ == "__main__":
    unittest.main()
