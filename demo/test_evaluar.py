"""Pruebas del evaluador: selección de casos, informe, no pisar informes buenos y volver a puntuar.

Ejecutar:  python -m unittest discover -s demo -v
"""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import evaluar
import hifa_demo as demo


def resultado(id_=1, respondio=True, pasa=True, respuesta="P-1041 P-1042 excel", fallos=()):
    return evaluar.Resultado(id_, "¿Pregunta?", "operaciones", respuesta, respondio, pasa, tuple(fallos))


class ElegirCasosTest(unittest.TestCase):
    casos = [{"id": 1}, {"id": 2}, {"id": 3}]

    def test_sin_filtro_devuelve_todos(self):
        self.assertEqual(evaluar.elegir_casos(self.casos, None), self.casos)

    def test_acepta_ids_con_espacios_y_comas_sobrantes(self):
        self.assertEqual([c["id"] for c in evaluar.elegir_casos(self.casos, "1,,3 ")], [1, 3])

    def test_rechaza_texto_o_ids_inexistentes(self):
        for malo in ("x", "99"):
            with self.subTest(malo=malo):
                with self.assertRaises(ValueError):
                    evaluar.elegir_casos(self.casos, malo)


class CorrerCasoTest(unittest.TestCase):
    caso = {"id": 1, "pregunta": "¿Q?", "rol": "operaciones", "debe_coincidir": ["abc"]}

    def test_un_error_del_modelo_queda_como_sin_respuesta(self):
        with mock.patch.object(demo, "preguntar", side_effect=demo.ErrorModelo("caído")):
            r = evaluar.correr_caso(self.caso, clave="x", fuentes=(), modelo="m", url_base="u")
        self.assertFalse(r.respondio)
        self.assertFalse(r.pasa)
        self.assertIn("caído", r.respuesta)

    def test_una_respuesta_correcta_pasa(self):
        with mock.patch.object(demo, "preguntar", return_value="aquí está ABC"):
            r = evaluar.correr_caso(self.caso, clave="x", fuentes=(), modelo="m", url_base="u")
        self.assertTrue(r.respondio and r.pasa)


class InformeTest(unittest.TestCase):
    def test_escapa_las_barras_de_la_tabla_y_muestra_el_total(self):
        texto = evaluar.informe([resultado(pasa=False, fallos=("falta /a|b/",))], "modelo-x", "razonamiento")
        self.assertIn("falta /a\\|b/", texto)
        self.assertIn("**0 de 1**", texto)
        self.assertIn("(razonamiento)", texto)


class GuardarTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.carpeta = Path(self.tmp.name)
        for nombre, ruta in (("SALIDA_COMPLETA", self.carpeta / "completa.md"), ("SALIDA_PARCIAL", self.carpeta / "parcial.md")):
            parche = mock.patch.object(evaluar, nombre, ruta)
            parche.start()
            self.addCleanup(parche.stop)

    def test_todo_pasa_escribe_md_y_json_y_devuelve_cero(self):
        codigo = evaluar.guardar([resultado()], None, False, "m", "")
        self.assertEqual(codigo, evaluar.SALIDA_OK)
        self.assertTrue((self.carpeta / "completa.md").exists())
        self.assertEqual(json.loads((self.carpeta / "completa.json").read_text(encoding="utf-8"))["modelo"], "m")

    def test_un_criterio_que_falla_devuelve_dos(self):
        self.assertEqual(evaluar.guardar([resultado(pasa=False)], None, False, "m", ""), evaluar.SALIDA_CRITERIO)

    def test_si_nadie_respondio_no_pisa_el_informe_anterior(self):
        previo = self.carpeta / "completa.md"
        previo.write_text("informe bueno", encoding="utf-8")
        codigo = evaluar.guardar([resultado(respondio=False, pasa=False)], None, False, "m", "")
        self.assertEqual(codigo, evaluar.SALIDA_INFRA)
        self.assertEqual(previo.read_text(encoding="utf-8"), "informe bueno")

    def test_respuesta_parcial_se_guarda_pero_devuelve_infraestructura(self):
        codigo = evaluar.guardar([resultado(), resultado(2, respondio=False, pasa=False)], None, False, "m", "")
        self.assertEqual(codigo, evaluar.SALIDA_INFRA)
        self.assertTrue((self.carpeta / "completa.md").exists())

    def test_con_solo_escribe_en_el_archivo_parcial(self):
        evaluar.guardar([resultado()], None, True, "m", "")
        self.assertTrue((self.carpeta / "parcial.md").exists())
        self.assertFalse((self.carpeta / "completa.md").exists())

    def test_sin_resultados_es_error_de_uso(self):
        self.assertEqual(evaluar.guardar([], None, False, "m", ""), evaluar.SALIDA_USO)


class RescorearTest(unittest.TestCase):
    def test_vuelve_a_puntuar_con_los_criterios_actuales_sin_llamar_al_modelo(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "r.json"
            ruta.write_text(
                json.dumps({"resultados": [{
                    "id": 1, "pregunta": "?", "rol": "operaciones", "respuesta": "Aquí está ABC",
                    "respondio": True, "pasa": False, "fallos": ["falta /x/"],
                }, {
                    "id": 2, "pregunta": "?", "rol": "operaciones", "respuesta": "(sin respuesta: caído)",
                    "respondio": False, "pasa": False, "fallos": ["sin respuesta"],
                }]}),
                encoding="utf-8",
            )
            casos = [
                {"id": 1, "pregunta": "?", "rol": "operaciones", "debe_coincidir": ["abc"]},
                {"id": 2, "pregunta": "?", "rol": "operaciones", "debe_coincidir": ["abc"]},
            ]
            with mock.patch.object(demo, "preguntar", side_effect=AssertionError("no debe llamar al modelo")):
                nuevos = evaluar.rescorear(ruta, casos)
        self.assertTrue(nuevos[0].pasa)
        self.assertFalse(nuevos[1].respondio)


if __name__ == "__main__":
    unittest.main()
