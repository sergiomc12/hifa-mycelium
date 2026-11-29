"""Servidor local compatible con la API de chat de OpenAI.

Permite correr la demo sin internet y sin créditos: carga un modelo con
transformers (por defecto uno ya descargado en la caché de Hugging Face) y expone
POST /v1/chat/completions. Solo escucha en 127.0.0.1 y atiende una petición a la vez
(hay una sola GPU).

Uso (desde la raíz del repo, con el entorno que tenga transformers y torch):
    python demo/servidor_local.py --modelo Qwen/Qwen3.5-9B --puerto 8809 --pensar
    HIFA_API_KEY=local python demo/evaluar.py \\
        --modelo Qwen/Qwen3.5-9B --url-base http://127.0.0.1:8809/v1
"""
from __future__ import annotations

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

MODELO_POR_DEFECTO = "Qwen/Qwen2.5-7B-Instruct"
PUERTO_POR_DEFECTO = 8808
RUTA_CHAT = "/v1/chat/completions"
MAX_CUERPO_BYTES = 1_000_000
MAX_TOKENS_ENTRADA = 16_000
TOKENS_SALIDA_MIN = 1
TOKENS_SALIDA_MAX = 2048
TOKENS_SALIDA_POR_DEFECTO = 512
TOKENS_PENSANDO_POR_DEFECTO = 3000
TIMEOUT_CONEXION_SEG = 30


class EntradaDemasiadoLarga(ValueError):
    """El prompt supera el máximo de tokens de entrada."""


def validar_peticion(cuerpo: object) -> tuple[list[dict], int]:
    """Devuelve (mensajes, max_tokens) o lanza ValueError/TypeError/OverflowError si no sirve."""
    if not isinstance(cuerpo, dict):
        raise ValueError("el cuerpo debe ser un objeto JSON")
    mensajes = cuerpo.get("messages")
    if not isinstance(mensajes, list) or not mensajes:
        raise ValueError("messages debe ser una lista no vacía")
    for m in mensajes:
        if not isinstance(m, dict) or not isinstance(m.get("role"), str) or not isinstance(m.get("content"), str):
            raise ValueError("cada mensaje necesita role y content de texto")
    pedido = int(cuerpo.get("max_tokens") or TOKENS_SALIDA_POR_DEFECTO)
    return mensajes, max(TOKENS_SALIDA_MIN, min(pedido, TOKENS_SALIDA_MAX))


def quitar_razonamiento(texto: str, pensando: bool = False) -> str:
    """Deja solo la respuesta final de un modelo que razona antes de contestar.

    Si el razonamiento quedó sin cerrar (se acabaron los tokens), no hay respuesta que mostrar.
    Con pensando=True la plantilla ya abrió <think> en el prompt, así que una salida sin
    etiqueta de cierre es razonamiento cortado, no una respuesta.
    """
    if "</think>" in texto:
        return texto.rsplit("</think>", 1)[1].strip()
    if "<think>" in texto or pensando:
        return ""
    return texto


def construir_respuesta(texto: str, modelo: str, tokens_entrada: int, tokens_salida: int, finish_reason: str = "stop") -> dict:
    return {
        "id": "hifa-local",
        "object": "chat.completion",
        "model": modelo,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": texto}, "finish_reason": finish_reason}],
        "usage": {
            "prompt_tokens": tokens_entrada,
            "completion_tokens": tokens_salida,
            "total_tokens": tokens_entrada + tokens_salida,
        },
    }


class Generador:
    """Envuelve un modelo de transformers. Se importa torch aquí para no exigirlo al resto del módulo."""

    def __init__(self, modelo: str, pensar: bool = False, tokens_pensando: int = TOKENS_PENSANDO_POR_DEFECTO) -> None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        self._pensar = pensar
        self._tokens_pensando = tokens_pensando
        self._tokenizador = AutoTokenizer.from_pretrained(modelo)
        self._modelo = AutoModelForCausalLM.from_pretrained(modelo, dtype=torch.bfloat16, device_map="cuda")
        self._modelo.eval()

    def generar(self, mensajes: list[dict], max_tokens: int) -> tuple[str, int, int, bool]:
        """Devuelve (texto, tokens_entrada, tokens_salida, cortado_por_limite)."""
        prompt = self._tokenizador.apply_chat_template(
            mensajes, tokenize=False, add_generation_prompt=True, enable_thinking=self._pensar
        )
        presupuesto = max(max_tokens, self._tokens_pensando) if self._pensar else max_tokens
        entradas = self._tokenizador(prompt, return_tensors="pt").to(self._modelo.device)
        n_entrada = entradas["input_ids"].shape[1]
        if n_entrada > MAX_TOKENS_ENTRADA:
            raise EntradaDemasiadoLarga(f"{n_entrada} tokens de entrada (máximo {MAX_TOKENS_ENTRADA})")
        with self._torch.no_grad():
            salida = self._modelo.generate(**entradas, max_new_tokens=presupuesto, do_sample=False)
        nuevos = salida[0, n_entrada:]
        # skip_special_tokens=False para no perder las etiquetas <think> antes de quitarlas.
        crudo = self._tokenizador.decode(nuevos, skip_special_tokens=False)
        texto = quitar_razonamiento(crudo, self._pensar)
        for especial in self._tokenizador.all_special_tokens:
            texto = texto.replace(especial, "")
        n_salida = int(nuevos.shape[0])
        return texto.strip(), n_entrada, n_salida, n_salida >= presupuesto


class ServidorExclusivo(HTTPServer):
    # En Windows SO_REUSEADDR deja que otro proceso abra el mismo puerto sin error.
    allow_reuse_address = False


def crear_manejador(generador, nombre_modelo: str):
    class Manejador(BaseHTTPRequestHandler):
        timeout = TIMEOUT_CONEXION_SEG  # una conexión inactiva no bloquea el único hilo para siempre

        def _responder(self, codigo: int, datos: dict) -> None:
            cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf-8")
            self.send_response(codigo)
            self.send_header("content-type", "application/json; charset=utf-8")
            self.send_header("content-length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

        def _leer_cuerpo(self) -> object:
            """Devuelve el JSON del cuerpo o lanza ValueError/TypeError/OverflowError."""
            largo = int(self.headers.get("content-length") or 0)
            if not 0 < largo <= MAX_CUERPO_BYTES:
                raise ValueError("cuerpo vacío o demasiado grande")
            return json.loads(self.rfile.read(largo))

        def do_POST(self) -> None:  # noqa: N802 (nombre fijado por http.server)
            if self.path != RUTA_CHAT:
                return self._responder(404, {"error": "ruta no encontrada"})
            if not self.headers.get("content-type", "").lower().startswith("application/json"):
                return self._responder(415, {"error": "se requiere content-type: application/json"})
            try:
                cuerpo = self._leer_cuerpo()
                mensajes, max_tokens = validar_peticion(cuerpo)
            except (ValueError, TypeError, OverflowError) as err:
                return self._responder(400, {"error": f"petición inválida: {err}"})
            pedido = cuerpo.get("model")
            if pedido and pedido != nombre_modelo:
                return self._responder(404, {"error": f"modelo no cargado: este servidor tiene {nombre_modelo}"})
            try:
                texto, n_in, n_out, cortado = generador.generar(mensajes, max_tokens)
            except EntradaDemasiadoLarga as err:
                return self._responder(413, {"error": str(err)})
            except Exception as err:  # noqa: BLE001  (cualquier fallo del modelo debe llegar como JSON, no como conexión cortada)
                print(f"error al generar: {type(err).__name__}: {err}", file=sys.stderr, flush=True)
                return self._responder(500, {"error": "error interno al generar"})
            self._responder(200, construir_respuesta(texto, nombre_modelo, n_in, n_out, "length" if cortado else "stop"))

        def log_message(self, formato, *args) -> None:  # silencia el log por petición
            return

    return Manejador


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Servidor local de chat para la demo de Hifa.")
    analizador.add_argument("--modelo", default=MODELO_POR_DEFECTO)
    analizador.add_argument("--puerto", type=int, default=PUERTO_POR_DEFECTO)
    analizador.add_argument("--pensar", action="store_true", help="activa el modo de razonamiento del modelo")
    analizador.add_argument("--tokens-pensando", type=int, default=TOKENS_PENSANDO_POR_DEFECTO)
    args = analizador.parse_args(argv)

    print(f"Cargando {args.modelo} (razonamiento: {'sí' if args.pensar else 'no'}) ...", flush=True)
    generador = Generador(args.modelo, args.pensar, args.tokens_pensando)
    servidor = ServidorExclusivo(("127.0.0.1", args.puerto), crear_manejador(generador, args.modelo))
    print(f"LISTO en http://127.0.0.1:{args.puerto}/v1", flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("Servidor detenido.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
