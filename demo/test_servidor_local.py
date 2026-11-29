"""Pruebas sin modelo ni red externa del servidor local.

Ejecutar:  python -m unittest discover -s demo -v
"""
import http.client
import json
import threading
import unittest
from http.server import HTTPServer

import servidor_local as srv


class ValidarPeticionTest(unittest.TestCase):
    def test_acepta_una_peticion_valida(self):
        mensajes, max_tokens = srv.validar_peticion({"messages": [{"role": "user", "content": "hola"}], "max_tokens": 100})
        self.assertEqual(mensajes[0]["content"], "hola")
        self.assertEqual(max_tokens, 100)

    def test_limita_max_tokens_y_usa_valor_por_defecto(self):
        base = {"messages": [{"role": "user", "content": "x"}]}
        self.assertEqual(srv.validar_peticion({**base, "max_tokens": 10**6})[1], srv.TOKENS_SALIDA_MAX)
        self.assertEqual(srv.validar_peticion(base)[1], srv.TOKENS_SALIDA_POR_DEFECTO)

    def test_rechaza_peticiones_mal_formadas(self):
        base = {"messages": [{"role": "user", "content": "x"}]}
        malos = [[], None, "texto", {}, {"messages": []}, {"messages": ["hola"]}, {"messages": [{"role": "user"}]}]
        for malo in malos:
            with self.subTest(malo=malo):
                with self.assertRaises(ValueError):
                    srv.validar_peticion(malo)
        with self.assertRaises(ValueError):
            srv.validar_peticion({**base, "max_tokens": "muchos"})
        with self.assertRaises(OverflowError):
            srv.validar_peticion({**base, "max_tokens": float("inf")})


class QuitarRazonamientoTest(unittest.TestCase):
    def test_quita_el_bloque_think_completo(self):
        self.assertEqual(srv.quitar_razonamiento("<think>pienso...</think>\n\nRespuesta"), "Respuesta")

    def test_quita_lo_anterior_al_cierre_cuando_la_plantilla_abre_think(self):
        self.assertEqual(srv.quitar_razonamiento("pienso sin etiqueta de apertura\n</think>\nRespuesta"), "Respuesta")

    def test_sin_etiquetas_devuelve_el_texto_igual(self):
        self.assertEqual(srv.quitar_razonamiento("Respuesta directa"), "Respuesta directa")

    def test_razonamiento_sin_cerrar_devuelve_vacio(self):
        self.assertEqual(srv.quitar_razonamiento("<think>me quedé sin tokens"), "")

    def test_en_modo_pensando_sin_cierre_no_se_confunde_con_una_respuesta(self):
        # La plantilla abre <think> en el prompt: si se agotan los tokens, la salida no trae ninguna etiqueta.
        self.assertEqual(srv.quitar_razonamiento("The user is asking about orders. I need to analyze", pensando=True), "")

    def test_en_modo_pensando_con_cierre_devuelve_solo_la_respuesta(self):
        self.assertEqual(srv.quitar_razonamiento("pienso\n</think>\nRespuesta", pensando=True), "Respuesta")

    def test_sin_modo_pensando_un_texto_sin_etiquetas_es_la_respuesta(self):
        self.assertEqual(srv.quitar_razonamiento("Respuesta directa", pensando=False), "Respuesta directa")


class ConstruirRespuestaTest(unittest.TestCase):
    def test_formato_compatible_con_openai(self):
        r = srv.construir_respuesta("Hola", "modelo-x", 10, 5)
        self.assertEqual(r["choices"][0]["message"], {"role": "assistant", "content": "Hola"})
        self.assertEqual(r["choices"][0]["finish_reason"], "stop")
        self.assertEqual(r["usage"]["total_tokens"], 15)

    def test_finish_reason_length_cuando_se_corta(self):
        self.assertEqual(srv.construir_respuesta("x", "m", 1, 1, "length")["choices"][0]["finish_reason"], "length")


class FalsoGenerador:
    def __init__(self):
        self.error = None
        self.cortado = False

    def generar(self, mensajes, max_tokens):
        if self.error:
            raise self.error
        return "respuesta falsa", 3, 2, self.cortado


class ServidorHttpTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generador = FalsoGenerador()
        cls.servidor = srv.ServidorExclusivo(("127.0.0.1", 0), srv.crear_manejador(cls.generador, "falso"))
        cls.puerto = cls.servidor.server_port
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def setUp(self):
        self.generador.error = None
        self.generador.cortado = False

    def _post(self, ruta, cuerpo, cabeceras=None):
        cabeceras = {"content-type": "application/json", **(cabeceras or {})}
        conexion = http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=5)
        try:
            conexion.request("POST", ruta, body=cuerpo, headers=cabeceras)
            respuesta = conexion.getresponse()
            return respuesta.status, json.loads(respuesta.read())
        finally:
            conexion.close()

    def _valido(self, **extra):
        return json.dumps({"messages": [{"role": "user", "content": "hola"}], **extra}).encode()

    def test_responde_con_el_texto_del_generador(self):
        codigo, datos = self._post(srv.RUTA_CHAT, self._valido())
        self.assertEqual(codigo, 200)
        self.assertEqual(datos["choices"][0]["message"]["content"], "respuesta falsa")

    def test_finish_reason_length_si_el_generador_corto(self):
        self.generador.cortado = True
        _, datos = self._post(srv.RUTA_CHAT, self._valido())
        self.assertEqual(datos["choices"][0]["finish_reason"], "length")

    def test_peticiones_mal_formadas_dan_400_con_json(self):
        for cuerpo in (b"no es json", b"[]", b"null", b'{"messages": [{"role": "user", "content": "x"}], "max_tokens": Infinity}'):
            with self.subTest(cuerpo=cuerpo):
                codigo, datos = self._post(srv.RUTA_CHAT, cuerpo)
                self.assertEqual(codigo, 400)
                self.assertIn("error", datos)

    def test_content_length_no_numerico_da_400(self):
        conexion = http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=5)
        try:
            conexion.putrequest("POST", srv.RUTA_CHAT)
            conexion.putheader("content-type", "application/json")
            conexion.putheader("content-length", "abc")
            conexion.endheaders()
            self.assertEqual(conexion.getresponse().status, 400)
        finally:
            conexion.close()

    def test_sin_content_type_json_da_415(self):
        codigo, _ = self._post(srv.RUTA_CHAT, self._valido(), {"content-type": "text/plain"})
        self.assertEqual(codigo, 415)

    def test_modelo_distinto_al_cargado_da_404(self):
        codigo, datos = self._post(srv.RUTA_CHAT, self._valido(model="otro-modelo"))
        self.assertEqual(codigo, 404)
        self.assertIn("falso", datos["error"])

    def test_modelo_igual_al_cargado_funciona(self):
        self.assertEqual(self._post(srv.RUTA_CHAT, self._valido(model="falso"))[0], 200)

    def test_un_fallo_del_modelo_da_500_con_json_no_conexion_cortada(self):
        self.generador.error = RuntimeError("CUDA out of memory")
        codigo, datos = self._post(srv.RUTA_CHAT, self._valido())
        self.assertEqual(codigo, 500)
        self.assertNotIn("CUDA", datos["error"])

    def test_entrada_demasiado_larga_da_413(self):
        self.generador.error = srv.EntradaDemasiadoLarga("20000 tokens")
        self.assertEqual(self._post(srv.RUTA_CHAT, self._valido())[0], 413)

    def test_ruta_desconocida_da_404(self):
        self.assertEqual(self._post("/otra", b"{}")[0], 404)

    def test_el_servidor_no_permite_reusar_el_puerto(self):
        self.assertFalse(srv.ServidorExclusivo.allow_reuse_address)
        self.assertIsInstance(self.servidor, HTTPServer)


if __name__ == "__main__":
    unittest.main()
