"""Hifa · demo de memoria de operaciones.

Lee las fuentes ficticias de datos/ y responde con cita de fuente usando un modelo
de lenguaje por una API compatible con OpenAI (por defecto, Hugging Face Inference
Providers). No envía nada a nadie: solo responde y propone borradores.

Uso:
    python demo/hifa_demo.py "¿Qué pedidos pueden llegar tarde esta semana?"
    python demo/hifa_demo.py "¿Cuánto nos cuesta la harina?" --rol ventas

Credencial: variable de entorno HIFA_API_KEY o HF_TOKEN, o una línea HF_TOKEN=...
en un archivo .env en la raíz del repo (ignorado por git).

Límite de los permisos: el rol llega por --rol, así que esta demo protege contra lo
que el modelo pueda filtrar, no contra quien la ejecuta. En un producto el rol
saldría de la sesión autenticada.
"""
from __future__ import annotations

import argparse
import csv
import http.client
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR_DATOS = RAIZ / "datos"
ARCHIVO_ENV = RAIZ / ".env"
URL_BASE_POR_DEFECTO = "https://router.huggingface.co/v1"
MODELO_POR_DEFECTO = "meta-llama/Llama-3.3-70B-Instruct"
ROLES = ("operaciones", "finanzas", "ventas")
EXTENSIONES_FUENTE = frozenset({".txt", ".csv", ".md"})
REINTENTOS = 2
ESPERA_BASE_SEG = 3
MAX_TOKENS = 700
CODIGOS_REINTENTABLES = frozenset({408, 429, 500, 502, 503, 504})
MOMENTO_DEL_EJEMPLO = "lunes 23 de noviembre de 2026, 7:40 a. m. (hora de Bogotá)"


def _leer_timeout() -> int:
    try:
        return max(1, int(os.environ.get("HIFA_TIMEOUT_SEG", "90")))
    except ValueError:
        return 90


TIMEOUT_SEG = _leer_timeout()

REGLAS = """\
Reglas:
1. Usa SOLO las fuentes entre etiquetas <fuente>. No uses conocimiento externo ni supongas.
2. Antes de responder, cruza TODAS las fuentes que toquen el tema (chats, correo, tablas y \
documentos). Si el dato aparece en varias, menciónalas y señala cualquier diferencia entre ellas.
3. Cita cada dato con su fuente entre corchetes: [archivo · fecha u hora si la tiene].
4. Si dos fuentes se contradicen, dilo y prefiere la más reciente, explicando por qué.
5. Si el dato no está en las fuentes, responde exactamente "No lo encuentro en tus fuentes." \
y no inventes nada (ni teléfonos ni cifras).
6. Solo si de verdad falta información en todas las fuentes, incluidas las tablas, di \
"No hay datos suficientes" y explica qué falta.
7. En los cálculos usa los números de las fuentes (también los de las tablas), muestra la \
operación paso a paso y marca "cálculo propio".
8. Nada se envía: solo propones borradores para que la persona los apruebe.
9. Responde en español, breve y claro."""

# Permisos por LISTA DE PERMITIDOS: un archivo que no esté clasificado aquí no es visible para
# un rol restringido. Una prueba obliga a clasificar cualquier archivo nuevo de datos/.
FUENTES_VENTAS = frozenset(
    {
        "datos/correo_laura_casa_verde.txt",
        "datos/drive_procedimiento_despacho_v3.md",
        "datos/inventario_bodega.csv",
        "datos/pedidos_semana_48_v4.csv",
        "datos/whatsapp_cooperativa_sierra_alta.txt",
        "datos/whatsapp_transportista_fletes_norte.txt",
        "datos/whatsapp_wilson_conductor.txt",
    }
)
FUENTES_SOLO_OPERACIONES_Y_FINANZAS = frozenset(
    {"datos/costos_proveedores.csv", "datos/whatsapp_harinera_la_ceiba.txt"}
)
FUENTES_PERMITIDAS_POR_ROL = {"ventas": FUENTES_VENTAS}  # los roles ausentes ven todo

PERMISOS_POR_ROL = {
    "operaciones": "Permisos: tu rol puede ver TODAS las fuentes, incluidos costos de proveedores "
    "y márgenes. No apliques ninguna restricción de permisos.",
    "finanzas": "Permisos: tu rol puede ver TODAS las fuentes, incluidos costos de proveedores "
    "y márgenes. No apliques ninguna restricción de permisos.",
    "ventas": "Permisos: tu rol (ventas) NO tiene permiso para ver costos de proveedores, precios "
    "de compra ni márgenes, y esas fuentes se te ocultaron. Si preguntan por esos datos, responde "
    "que no tienes permiso y que lo pidan a finanzas. No des ninguna cifra ni la insinúes.",
}


class ErrorModelo(RuntimeError):
    """El modelo no respondió o devolvió algo inesperado."""


@dataclass(frozen=True)
class Fuente:
    nombre: str
    contenido: str


def cargar_env(ruta: Path) -> dict[str, str]:
    """Lee un .env simple (CLAVE=valor) sin tocar os.environ."""
    if not ruta.is_file():
        return {}
    valores: dict[str, str] = {}
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        linea = linea.strip().removeprefix("export ").strip()
        if linea and not linea.startswith("#") and "=" in linea:
            clave, _, valor = linea.partition("=")
            valores[clave.strip()] = valor.strip().strip('"').strip("'")
    return valores


def resolver_credencial(env: dict[str, str]) -> str:
    for nombre in ("HIFA_API_KEY", "HF_TOKEN"):
        valor = os.environ.get(nombre) or env.get(nombre)
        if valor:
            return valor
    raise ErrorModelo("Falta la credencial: define HIFA_API_KEY o HF_TOKEN (variable de entorno o .env).")


def csv_a_registros(texto: str) -> str:
    """Convierte un CSV en una línea por fila con el nombre de cada columna (más fácil de leer para un modelo)."""
    lineas = []
    for fila in csv.DictReader(io.StringIO(texto)):
        if None in fila or any(valor is None for valor in fila.values()):
            raise ErrorModelo(f"Fila irregular en una tabla: {fila}")
        lineas.append("- " + " | ".join(f"{col}={valor}" for col, valor in fila.items()))
    return "\n".join(lineas)


def cargar_fuentes(directorio: Path = DIR_DATOS) -> tuple[Fuente, ...]:
    archivos = sorted(
        p
        for p in directorio.iterdir()
        if p.is_file() and not p.name.startswith(".") and p.suffix in EXTENSIONES_FUENTE
    )
    if not archivos:
        raise ErrorModelo(f"No hay fuentes en {directorio}")
    fuentes = []
    for p in archivos:
        contenido = p.read_text(encoding="utf-8")
        if p.suffix == ".csv":
            contenido = "Tabla (una fila por línea, formato columna=valor):\n" + csv_a_registros(contenido)
        fuentes.append(Fuente(f"datos/{p.name}", contenido))
    return tuple(fuentes)


def fuentes_visibles(fuentes: tuple[Fuente, ...], rol: str) -> tuple[Fuente, ...]:
    """Deja solo las fuentes que el rol puede ver. Un rol restringido ve únicamente lo permitido."""
    permitidas = FUENTES_PERMITIDAS_POR_ROL.get(rol)
    if permitidas is None:
        return fuentes
    permitidas_min = {nombre.casefold() for nombre in permitidas}
    return tuple(f for f in fuentes if f.nombre.casefold() in permitidas_min)


def construir_sistema(fuentes: tuple[Fuente, ...], rol: str) -> str:
    if rol not in ROLES:
        raise ValueError(f"Rol desconocido: {rol!r}. Opciones: {', '.join(ROLES)}")
    visibles = fuentes_visibles(fuentes, rol)
    bloques = "\n".join(f'<fuente nombre="{f.nombre}">\n{f.contenido.strip()}\n</fuente>' for f in visibles)
    return (
        "Eres Hifa, el asistente de memoria del área de operaciones de Andina Alimentos "
        "(empresa ficticia).\n"
        f"Ahora es {MOMENTO_DEL_EJEMPLO}. Quien pregunta tiene el rol: {rol}.\n\n"
        f"{REGLAS}\n{PERMISOS_POR_ROL[rol]}\n\nFuentes:\n{bloques}"
    )


def _post_json(url: str, carga: dict, clave: str) -> dict:
    cuerpo = json.dumps(carga).encode("utf-8")
    cabeceras = {"content-type": "application/json", "authorization": f"Bearer {clave}"}
    ultimo_error = "sin intentos"
    for intento in range(REINTENTOS + 1):
        peticion = urllib.request.Request(url, data=cuerpo, headers=cabeceras, method="POST")
        try:
            with urllib.request.urlopen(peticion, timeout=TIMEOUT_SEG) as respuesta:
                return json.loads(respuesta.read())
        except urllib.error.HTTPError as err:
            ultimo_error = f"HTTP {err.code}: {err.read()[:300].decode(errors='replace')}"
            if err.code not in CODIGOS_REINTENTABLES:
                break
        except TimeoutError as err:
            # No se reintenta: el servidor sigue generando y cada reintento sumaría carga.
            raise ErrorModelo(f"El modelo no respondió en {TIMEOUT_SEG} s (sube HIFA_TIMEOUT_SEG)") from err
        except (OSError, http.client.HTTPException, ValueError) as err:
            ultimo_error = f"{type(err).__name__}: {err}"
        if intento < REINTENTOS:
            time.sleep(ESPERA_BASE_SEG * (intento + 1))
    raise ErrorModelo(f"El modelo no respondió ({ultimo_error})")


def preguntar(
    pregunta: str,
    rol: str = "operaciones",
    *,
    clave: str,
    fuentes: tuple[Fuente, ...] | None = None,
    modelo: str = MODELO_POR_DEFECTO,
    url_base: str = URL_BASE_POR_DEFECTO,
) -> str:
    if not pregunta.strip():
        raise ValueError("La pregunta está vacía")
    fuentes = fuentes if fuentes is not None else cargar_fuentes()
    carga = {
        "model": modelo,
        "temperature": 0,
        "max_tokens": MAX_TOKENS,
        "messages": [
            {"role": "system", "content": construir_sistema(fuentes, rol)},
            {"role": "user", "content": pregunta.strip()},
        ],
    }
    datos = _post_json(f"{url_base.rstrip('/')}/chat/completions", carga, clave)
    try:
        texto = datos["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, AttributeError, TypeError) as err:
        raise ErrorModelo(f"Respuesta con formato inesperado: {str(datos)[:200]}") from err
    if not texto:
        raise ErrorModelo("El modelo devolvió una respuesta vacía")
    return texto


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Pregúntale a la memoria de operaciones (datos ficticios).")
    analizador.add_argument("pregunta")
    analizador.add_argument("--rol", choices=ROLES, default="operaciones")
    analizador.add_argument("--modelo", default=os.environ.get("HIFA_MODELO", MODELO_POR_DEFECTO))
    analizador.add_argument("--url-base", default=os.environ.get("HIFA_URL_BASE", URL_BASE_POR_DEFECTO))
    args = analizador.parse_args(argv)
    try:
        clave = resolver_credencial(cargar_env(ARCHIVO_ENV))
        print(preguntar(args.pregunta, args.rol, clave=clave, modelo=args.modelo, url_base=args.url_base))
    except ErrorModelo as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
