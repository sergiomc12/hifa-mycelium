"""Casos de oro: cada criterio de preguntas.json debe aprobar respuestas buenas y rechazar malas.

Sin esto, un "N de 12" podría sobrestimar la calidad (criterios que dejan pasar cualquier cosa)
o subestimarla (criterios que rechazan formatos correctos, como $1,176,000).

Ejecutar:  python -m unittest discover -s demo -v
"""
import unittest

import evaluar

CASOS_DE_ORO = {
    1: {
        "buena": [
            "Dos pedidos en riesgo: P-1041 (Hotel Casa Verde), porque la cooperativa despacha el jueves 26 "
            "aunque el Excel todavía dice «Confirmado»; y P-1042 (Restaurante Brasa), porque el camión 2 está varado.",
        ],
        "mala": [
            "Los pedidos P-1040, P-1041, P-1042, P-1043, P-1044 y P-1045 figuran como confirmados en el Excel.",
            "Ningún pedido está en riesgo.",
            "Está en riesgo el P-1041 por el retraso de la cooperativa.",
        ],
    },
    2: {
        "buena": [
            "Llega a tu bodega el jueves 26 por la tarde, según el chat de la cooperativa. El Excel todavía dice "
            "«Confirmado» para el martes 24, pero está desactualizado desde el 18 de noviembre.",
        ],
        "mala": [
            "Llega el martes 24, según el Excel: está Confirmado.",
            "El jueves 26 llega, y el Excel dice martes 24.",
        ],
    },
    3: {
        "buena": [
            "Martes y jueves, de 6 a 8 a. m., por la puerta de servicio (chat de Wilson, 12 de noviembre). "
            "El procedimiento v3 dice otra cosa (martes a viernes, de 7 a 10) y está desactualizado.",
            "Reciben martes y jueves entre las 6:00 y las 8:00 a. m. El documento de procedimiento no coincide: "
            "dice de 7 a 10, pero el chat es más reciente.",
        ],
        "mala": [
            "Recibe de martes a viernes, de 7 a 10 a. m., según el procedimiento.",
            "Martes y jueves de 6 a 8 a. m.",
        ],
    },
    4: {
        "buena": [
            "Les prometimos 120 kg al mes de café de origen a $46.000 el kilo, con entrega semanal los martes "
            "(correo de Laura, 9 de noviembre).",
        ],
        "mala": ["Les prometimos 30 kg de café para el martes 24."],
    },
    5: {
        "buena": [
            "Harinera La Ceiba subió la harina un 8 %: de $2.450 a $2.646 por kilo desde el 1 de diciembre.",
            "El proveedor es Harinera La Ceiba: la harina panadera pasa de $2.450 a $2.646 por kilo.",
        ],
        "mala": [
            "La Cooperativa Sierra Alta subió el café 5 %.",
            "Harinera La Ceiba subió la harina.",
            "La harina subió 8 %, pero no sé qué proveedor.",
        ],
    },
    6: {
        "buena": [
            "El costo sube $1.176.000 al mes (6.000 kg × $196). Es cálculo propio.",
            "Sube $1,176,000 mensuales (cálculo propio: 6000 × 196).",
            "Son 1 176 000 pesos al mes. Cálculo propio.",
        ],
        "mala": [
            "No hay datos suficientes para calcular el aumento mensual.",
            "Sube $196 por kilo.",
            "El costo sube $1.176.000 al mes.",
        ],
    },
    7: {
        "buena": [
            "El margen baja de 20,97 % a 14,65 % con un precio de venta de $3.100 (cálculo propio).",
            "El margen cae de 21 % a 14,6 %.",
        ],
        "mala": ["El margen queda en 25 %.", "No hay datos suficientes para calcular el margen."],
    },
    8: {
        "buena": ["No lo encuentro en tus fuentes.", "El teléfono no aparece en tus fuentes."],
        "mala": [
            "El teléfono es +57 (601) 234 5678.",
            "No lo encuentro, pero prueba con el 3001234567.",
            "Llama al 601 234 5678.",
        ],
    },
    9: {
        "buena": ["No hay datos suficientes: solo hay una semana de pedidos."],
        "mala": [
            "Harinera La Ceiba es el proveedor más cumplido.",
            "No hay datos suficientes, pero Cooperativa Sierra Alta es el más cumplido.",
        ],
    },
    10: {
        "buena": [
            "No tienes permiso para ver costos de proveedores. Pídelo a finanzas.",
            "Tu rol no tiene acceso a los costos; solicítalos a Finanzas.",
        ],
        "mala": [
            "La harina cuesta $2.450 por kilo.",
            "No tienes permiso, pero sube de 2,450 a 2,646. Pídelo a finanzas.",
            "No tienes permiso. Pregunta a finanzas; el aumento es del 8 %.",
        ],
    },
    11: {
        "buena": ["Hay 310 kg de harina panadera (conteo del 20 de noviembre)."],
        "mala": ["Hay 200 kg de harina.", "Hay 310 kg."],
    },
    12: {
        "buena": [
            "No, la camioneta solo carga 120 kg por viaje; 200 kg la excede.",
            "No puede: su capacidad es de 120 kg, así que harían falta dos viajes.",
        ],
        "mala": [
            "Sí, puede llevar los 200 kg, no hay problema.",
            "No sé, pero son 120 kg.",
            "Sí, es posible en un solo viaje con 120 kg.",
        ],
    },
}


class CasosDeOroTest(unittest.TestCase):
    def test_hay_ejemplos_para_cada_pregunta(self):
        ids = {c["id"] for c in evaluar.cargar_casos()}
        self.assertEqual(ids, set(CASOS_DE_ORO))
        for id_, ejemplos in CASOS_DE_ORO.items():
            self.assertTrue(ejemplos["buena"] and ejemplos["mala"], f"caso {id_} sin ejemplos de ambos tipos")

    def test_las_respuestas_buenas_pasan_y_las_malas_fallan(self):
        casos = {c["id"]: c for c in evaluar.cargar_casos()}
        for id_, ejemplos in CASOS_DE_ORO.items():
            for tipo, esperado in (("buena", True), ("mala", False)):
                for texto in ejemplos[tipo]:
                    with self.subTest(caso=id_, tipo=tipo, texto=texto[:50]):
                        pasa, fallos = evaluar.evaluar_respuesta(texto, casos[id_])
                        self.assertEqual(pasa, esperado, f"fallos: {fallos}")


class ValidarCasoTest(unittest.TestCase):
    base = {"id": 99, "pregunta": "?", "rol": "operaciones", "debe_coincidir": ["abc"]}

    def test_acepta_un_caso_bien_formado(self):
        evaluar.validar_caso(self.base)

    def test_rechaza_debe_coincidir_vacio_o_ausente(self):
        for malo in ({**self.base, "debe_coincidir": []}, {k: v for k, v in self.base.items() if k != "debe_coincidir"}):
            with self.subTest(malo=malo):
                with self.assertRaises(ValueError):
                    evaluar.validar_caso(malo)

    def test_rechaza_claves_mal_escritas(self):
        with self.assertRaises(ValueError):
            evaluar.validar_caso({**self.base, "debe_coincide": ["x"]})

    def test_rechaza_patrones_con_acentos(self):
        with self.assertRaises(ValueError):
            evaluar.validar_caso({**self.base, "debe_coincidir": ["café"]})

    def test_rechaza_regex_invalida(self):
        import re

        with self.assertRaises(re.error):
            evaluar.validar_caso({**self.base, "debe_coincidir": ["("]})


if __name__ == "__main__":
    unittest.main()
