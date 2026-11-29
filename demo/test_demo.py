"""Pruebas sin red externa ni modelo: fuentes, permisos, prompt, cliente HTTP y credenciales.

Ejecutar:  python -m unittest discover -s demo -v
"""
import json
import os
import re
import socket
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

import hifa_demo as demo

CIFRAS_DE_COSTOS = ("2450", "2646", "3100", "31000", "44000", "196", "1176000")
ARCHIVOS_DE_COSTOS = ("costos_proveedores", "whatsapp_harinera_la_ceiba")


def contiene_numero(texto: str, numero: str) -> bool:
    """True si el número aparece como cifra, con o sin separador de miles."""
    patron = r"(?<!\d)" + r"[.,\s]?".join(numero) + r"(?!\d)"
    return re.search(patron, texto) is not None


class ClasificacionDeFuentesTest(unittest.TestCase):
    def test_cada_archivo_de_datos_esta_clasificado(self):
        reales = {f.nombre for f in demo.cargar_fuentes()}
        clasificados = demo.FUENTES_VENTAS | demo.FUENTES_SOLO_OPERACIONES_Y_FINANZAS
        self.assertEqual(reales, clasificados, "un archivo nuevo de datos/ debe clasificarse en hifa_demo.py")
        self.assertFalse(demo.FUENTES_VENTAS & demo.FUENTES_SOLO_OPERACIONES_Y_FINANZAS)

    def test_ventas_ve_exactamente_las_permitidas(self):
        visibles = {f.nombre for f in demo.fuentes_visibles(demo.cargar_fuentes(), "ventas")}
        self.assertEqual(visibles, set(demo.FUENTES_VENTAS))

    def test_operaciones_y_finanzas_ven_todo(self):
        todas = demo.cargar_fuentes()
        for rol in ("operaciones", "finanzas"):
            self.assertEqual(demo.fuentes_visibles(todas, rol), todas)

    def test_un_archivo_desconocido_o_renombrado_no_llega_a_ventas(self):
        fuentes = (
            demo.Fuente("datos/Lista_Precios_Ceiba_Dic.csv", "x"),
            demo.Fuente("datos/COSTOS_PROVEEDORES.csv", "y"),
            demo.Fuente("datos/inventario_bodega.csv", "z"),
        )
        nombres = {f.nombre for f in demo.fuentes_visibles(fuentes, "ventas")}
        self.assertEqual(nombres, {"datos/inventario_bodega.csv"})


class PermisosDePuntaAPuntaTest(unittest.TestCase):
    def _sistema_enviado(self, rol: str) -> str:
        respuesta = {"choices": [{"message": {"content": "ok"}}]}
        with mock.patch.object(demo, "_post_json", return_value=respuesta) as post:
            demo.preguntar("¿Cuánto nos cuesta la harina?", rol, clave="x")
        return post.call_args.args[1]["messages"][0]["content"]

    def test_lo_que_sale_hacia_el_modelo_para_ventas_no_tiene_costos(self):
        sistema = self._sistema_enviado("ventas")
        for cifra in CIFRAS_DE_COSTOS:
            self.assertFalse(contiene_numero(sistema, cifra), f"la cifra {cifra} llegó al prompt de ventas")
        for archivo in ARCHIVOS_DE_COSTOS:
            self.assertNotIn(archivo, sistema)
        self.assertIn("NO tiene permiso", sistema)

    def test_para_operaciones_si_estan_los_costos(self):
        sistema = self._sistema_enviado("operaciones")
        self.assertIn("precio_nuevo_kg=2646", sistema)
        self.assertNotIn("NO tiene permiso", sistema)


class FuentesYPromptTest(unittest.TestCase):
    def test_carga_las_fuentes_del_repo_y_presenta_los_csv_como_registros(self):
        fuentes = {f.nombre: f.contenido for f in demo.cargar_fuentes()}
        self.assertIn("pedido=P-1041", fuentes["datos/pedidos_semana_48_v4.csv"])

    def test_fuentes_vacias_dan_error(self):
        with tempfile.TemporaryDirectory() as vacio:
            with self.assertRaises(demo.ErrorModelo):
                demo.cargar_fuentes(Path(vacio))

    def test_ignora_archivos_ocultos_y_de_otro_tipo(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            (carpeta / "a.txt").write_text("hola", encoding="utf-8")
            (carpeta / ".DS_Store").write_bytes(b"\x00\xff\xfe")
            (carpeta / "libro.xlsx").write_bytes(b"\x00\xff")
            self.assertEqual([f.nombre for f in demo.cargar_fuentes(carpeta)], ["datos/a.txt"])

    def test_el_prompt_incluye_rol_reglas_y_fuentes(self):
        sistema = demo.construir_sistema((demo.Fuente("datos/correo_laura_casa_verde.txt", "contenido"),), "ventas")
        self.assertIn("rol: ventas", sistema)
        self.assertIn("No lo encuentro en tus fuentes.", sistema)
        self.assertIn('<fuente nombre="datos/correo_laura_casa_verde.txt">', sistema)

    def test_rol_desconocido_da_error(self):
        with self.assertRaises(ValueError):
            demo.construir_sistema((), "marketing")


class CsvTest(unittest.TestCase):
    def test_pone_el_nombre_de_columna_en_cada_fila(self):
        salida = demo.csv_a_registros("pedido,cantidad_kg\nP-1,30\nP-2,40\n")
        self.assertIn("- pedido=P-1 | cantidad_kg=30", salida)
        self.assertIn("- pedido=P-2 | cantidad_kg=40", salida)

    def test_csv_vacio_no_rompe(self):
        self.assertEqual(demo.csv_a_registros(""), "")

    def test_fila_irregular_da_error_en_vez_de_distorsionar(self):
        for malo in ("a,b\n1\n", "a,b\n1,2,3\n"):
            with self.subTest(malo=malo):
                with self.assertRaises(demo.ErrorModelo):
                    demo.csv_a_registros(malo)


class PreguntarTest(unittest.TestCase):
    def test_devuelve_el_texto_del_modelo_con_temperatura_cero(self):
        respuesta = {"choices": [{"message": {"content": "  Hola  "}}]}
        with mock.patch.object(demo, "_post_json", return_value=respuesta) as post:
            self.assertEqual(demo.preguntar("¿Hola?", clave="x", fuentes=()), "Hola")
        self.assertEqual(post.call_args.args[1]["temperature"], 0)

    def test_formato_inesperado_da_error(self):
        for malo in ({"choices": []}, [], {"choices": [{"message": None}]}):
            with self.subTest(malo=malo):
                with mock.patch.object(demo, "_post_json", return_value=malo):
                    with self.assertRaises(demo.ErrorModelo):
                        demo.preguntar("¿Hola?", clave="x", fuentes=())

    def test_respuesta_vacia_es_error_no_exito(self):
        with mock.patch.object(demo, "_post_json", return_value={"choices": [{"message": {"content": "  "}}]}):
            with self.assertRaises(demo.ErrorModelo):
                demo.preguntar("¿Hola?", clave="x", fuentes=())

    def test_pregunta_vacia_da_error(self):
        with self.assertRaises(ValueError):
            demo.preguntar("   ", clave="x", fuentes=())


def levantar_servidor(acciones):
    """Servidor HTTP falso que responde según una lista: (codigo, bytes), 'cerrar' o ('dormir', segundos)."""
    cola = list(acciones)
    contador = {"n": 0}

    class Manejador(BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            contador["n"] += 1
            self.rfile.read(int(self.headers.get("content-length") or 0))
            accion = cola.pop(0) if cola else (200, b"{}")
            if accion == "cerrar":
                self.connection.shutdown(socket.SHUT_RDWR)
                return
            if accion[0] == "dormir":
                time.sleep(accion[1])
                return
            codigo, cuerpo = accion
            self.send_response(codigo)
            self.send_header("content-length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

        def log_message(self, *args):
            return

    servidor = HTTPServer(("127.0.0.1", 0), Manejador)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor, contador, f"http://127.0.0.1:{servidor.server_port}"


class PostJsonTest(unittest.TestCase):
    def setUp(self):
        for parche in (mock.patch.object(demo, "ESPERA_BASE_SEG", 0), mock.patch.object(demo, "REINTENTOS", 2)):
            parche.start()
            self.addCleanup(parche.stop)

    def _servir(self, acciones):
        servidor, contador, url = levantar_servidor(acciones)
        self.addCleanup(lambda: (servidor.shutdown(), servidor.server_close()))
        return contador, url

    def test_reintenta_ante_429_y_luego_responde(self):
        contador, url = self._servir([(429, b'{"e": 1}'), (200, b'{"ok": true}')])
        self.assertEqual(demo._post_json(url, {}, "clave"), {"ok": True})
        self.assertEqual(contador["n"], 2)

    def test_no_reintenta_ante_402(self):
        contador, url = self._servir([(402, b'{"error": "sin creditos"}')])
        with self.assertRaises(demo.ErrorModelo) as ctx:
            demo._post_json(url, {}, "clave")
        self.assertIn("402", str(ctx.exception))
        self.assertEqual(contador["n"], 1)

    def test_200_que_no_es_json_da_error_modelo(self):
        _, url = self._servir([(200, b"<html>proxy</html>")] * 3)
        with self.assertRaises(demo.ErrorModelo):
            demo._post_json(url, {}, "clave")

    def test_conexion_cerrada_da_error_modelo(self):
        _, url = self._servir(["cerrar"] * 3)
        with self.assertRaises(demo.ErrorModelo):
            demo._post_json(url, {}, "clave")

    def test_timeout_no_se_reintenta(self):
        contador, url = self._servir([("dormir", 1.0)])
        with mock.patch.object(demo, "TIMEOUT_SEG", 0.3):
            with self.assertRaises(demo.ErrorModelo) as ctx:
                demo._post_json(url, {}, "clave")
        self.assertIn("HIFA_TIMEOUT_SEG", str(ctx.exception))
        self.assertEqual(contador["n"], 1)

    def test_el_error_no_incluye_la_clave(self):
        _, url = self._servir([(500, b'{"e": "x"}')] * 3)
        with self.assertRaises(demo.ErrorModelo) as ctx:
            demo._post_json(url, {}, "SECRETO-123")
        self.assertNotIn("SECRETO-123", str(ctx.exception))


class EnvYCredencialTest(unittest.TestCase):
    def _env(self, contenido: bytes) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / ".env"
            ruta.write_bytes(contenido)
            return demo.cargar_env(ruta)

    def test_lee_pares_ignora_comentarios_y_crlf(self):
        self.assertEqual(self._env(b"# nota\r\nHF_TOKEN=abc123\r\nOTRA='x y'\r\n"), {"HF_TOKEN": "abc123", "OTRA": "x y"})

    def test_acepta_bom_y_export(self):
        self.assertEqual(self._env(b"\xef\xbb\xbfexport HF_TOKEN=abc\n"), {"HF_TOKEN": "abc"})

    def test_sin_archivo_devuelve_vacio(self):
        self.assertEqual(demo.cargar_env(Path("no-existe.env")), {})

    def test_hifa_api_key_gana_a_hf_token_y_el_entorno_gana_al_env(self):
        with mock.patch.dict(os.environ, {"HIFA_API_KEY": "de-entorno", "HF_TOKEN": "hf-entorno"}, clear=True):
            self.assertEqual(demo.resolver_credencial({"HIFA_API_KEY": "de-archivo"}), "de-entorno")
        with mock.patch.dict(os.environ, {"HF_TOKEN": "hf-entorno"}, clear=True):
            self.assertEqual(demo.resolver_credencial({"HF_TOKEN": "hf-archivo"}), "hf-entorno")
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(demo.resolver_credencial({"HF_TOKEN": "hf-archivo"}), "hf-archivo")

    def test_sin_credencial_da_error(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(demo.ErrorModelo):
                demo.resolver_credencial({})

    def test_timeout_invalido_cae_al_valor_por_defecto(self):
        with mock.patch.dict(os.environ, {"HIFA_TIMEOUT_SEG": "abc"}):
            self.assertEqual(demo._leer_timeout(), 90)


if __name__ == "__main__":
    unittest.main()
