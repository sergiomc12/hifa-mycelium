"""Corre las preguntas de prueba contra la demo y reporta cuántas pasan.

Uso:
    python demo/evaluar.py                         # las 12 preguntas, escribe resultados.md y .json
    python demo/evaluar.py --solo 1,3,8            # un subconjunto, escribe resultados_parcial.md
    python demo/evaluar.py --rescorear demo/resultados.json   # vuelve a puntuar sin llamar al modelo

El criterio es automático: expresiones regulares sobre el texto sin acentos ni
mayúsculas (los patrones de preguntas.json deben estar escritos sin acentos). Sirve
para detectar regresiones; no sustituye leer las respuestas, que el informe incluye
completas.

Códigos de salida: 0 todo pasa, 1 uso incorrecto, 2 algún criterio falla,
3 algún caso no obtuvo respuesta (infraestructura).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path

import hifa_demo as demo

DIR_DEMO = Path(__file__).resolve().parent
ARCHIVO_PREGUNTAS = DIR_DEMO / "preguntas.json"
SALIDA_COMPLETA = DIR_DEMO / "resultados.md"
SALIDA_PARCIAL = DIR_DEMO / "resultados_parcial.md"
CLAVES_CASO = frozenset({"id", "pregunta", "rol", "debe_coincidir", "no_debe_coincidir"})
SALIDA_OK, SALIDA_USO, SALIDA_CRITERIO, SALIDA_INFRA = 0, 1, 2, 3


@dataclass(frozen=True)
class Resultado:
    id: int
    pregunta: str
    rol: str
    respuesta: str
    respondio: bool
    pasa: bool
    fallos: tuple[str, ...]


def sin_acentos(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


def normalizar(texto: str) -> str:
    """Minúsculas, sin acentos y con espacios colapsados."""
    return re.sub(r"\s+", " ", sin_acentos(texto).lower()).strip()


def evaluar_respuesta(respuesta: str, caso: dict) -> tuple[bool, tuple[str, ...]]:
    texto = normalizar(respuesta)
    fallos = [
        f"falta /{patron}/"
        for patron in caso.get("debe_coincidir", [])
        if not re.search(patron, texto, re.IGNORECASE)
    ]
    fallos += [
        f"sobra /{patron}/"
        for patron in caso.get("no_debe_coincidir", [])
        if re.search(patron, texto, re.IGNORECASE)
    ]
    return (not fallos, tuple(fallos))


def validar_caso(caso: dict) -> None:
    """Un criterio mal escrito debe fallar pronto, no pasar sin comprobar nada."""
    identificador = caso.get("id", "?")
    desconocidas = set(caso) - CLAVES_CASO
    if desconocidas:
        raise ValueError(f"caso {identificador}: claves desconocidas {sorted(desconocidas)}")
    if not caso.get("debe_coincidir"):
        raise ValueError(f"caso {identificador}: debe_coincidir no puede estar vacío")
    for patron in caso["debe_coincidir"] + caso.get("no_debe_coincidir", []):
        re.compile(patron)
        if sin_acentos(patron) != patron:
            raise ValueError(f"caso {identificador}: el patrón {patron!r} tiene acentos y nunca coincidiría")


def cargar_casos(ruta: Path = ARCHIVO_PREGUNTAS) -> list[dict]:
    casos = json.loads(ruta.read_text(encoding="utf-8"))
    for caso in casos:
        validar_caso(caso)
    return casos


def elegir_casos(casos: list[dict], solo: str | None) -> list[dict]:
    if not solo:
        return casos
    try:
        ids = {int(x) for x in solo.split(",") if x.strip()}
    except ValueError as err:
        raise ValueError(f"--solo espera números separados por coma, recibió {solo!r}") from err
    elegidos = [c for c in casos if c["id"] in ids]
    if not elegidos:
        raise ValueError(f"--solo {solo!r} no coincide con ninguna pregunta")
    return elegidos


def correr_caso(caso: dict, *, clave: str, fuentes, modelo: str, url_base: str) -> Resultado:
    try:
        respuesta = demo.preguntar(
            caso["pregunta"], caso["rol"], clave=clave, fuentes=fuentes, modelo=modelo, url_base=url_base
        )
    except (demo.ErrorModelo, ValueError) as err:
        return Resultado(caso["id"], caso["pregunta"], caso["rol"], f"(sin respuesta: {err})", False, False, ("sin respuesta",))
    pasa, fallos = evaluar_respuesta(respuesta, caso)
    return Resultado(caso["id"], caso["pregunta"], caso["rol"], respuesta, True, pasa, fallos)


def rescorear(ruta: Path, casos: list[dict]) -> list[Resultado]:
    """Vuelve a aplicar los criterios actuales a respuestas ya guardadas, sin llamar al modelo."""
    por_id = {c["id"]: c for c in casos}
    guardados = json.loads(ruta.read_text(encoding="utf-8"))["resultados"]
    nuevos = []
    for g in guardados:
        if g["id"] not in por_id:
            continue
        if not g["respondio"]:
            nuevos.append(Resultado(**{**g, "fallos": tuple(g["fallos"])}))
            continue
        pasa, fallos = evaluar_respuesta(g["respuesta"], por_id[g["id"]])
        nuevos.append(Resultado(g["id"], g["pregunta"], g["rol"], g["respuesta"], True, pasa, fallos))
    return nuevos


def informe(resultados: list[Resultado], modelo: str, nota: str) -> str:
    pasan = sum(r.pasa for r in resultados)
    lineas = [
        "# Resultados de las preguntas de prueba",
        "",
        f"- Fecha: {time.strftime('%Y-%m-%d %H:%M')} (hora local)",
        f"- Modelo: `{modelo}`" + (f" ({nota})" if nota else ""),
        f"- Resultado: **{pasan} de {len(resultados)}** cumplen el criterio automático",
        "- Criterio: expresiones regulares sobre el texto (ver `preguntas.json`). Las respuestas completas están abajo para revisarlas a mano.",
        "",
        "| # | Rol | Pregunta | Resultado | Qué falló |",
        "|---|---|---|---|---|",
    ]
    for r in resultados:
        detalle = "; ".join(r.fallos).replace("|", "\\|") if r.fallos else ""
        lineas.append(f"| {r.id} | {r.rol} | {r.pregunta} | {'pasa' if r.pasa else 'falla'} | {detalle} |")
    lineas += ["", "## Respuestas completas", ""]
    for r in resultados:
        lineas += [f"### {r.id}. {r.pregunta} (rol: {r.rol})", "", r.respuesta, ""]
    return "\n".join(lineas) + "\n"


def guardar(resultados: list[Resultado], salida: Path | None, solo: bool, modelo: str, nota: str) -> int:
    if not resultados:
        print("No se corrió ningún caso.", file=sys.stderr)
        return SALIDA_USO
    if not any(r.respondio for r in resultados):
        print(
            "Ningún caso obtuvo respuesta (servidor caído, sin créditos o sin red). "
            "No se escribió informe para no pisar el anterior.",
            file=sys.stderr,
        )
        return SALIDA_INFRA
    destino = salida or (SALIDA_PARCIAL if solo else SALIDA_COMPLETA)
    destino.write_text(informe(resultados, modelo, nota), encoding="utf-8")
    destino.with_suffix(".json").write_text(
        json.dumps({"modelo": modelo, "nota": nota, "resultados": [asdict(r) for r in resultados]}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    pasan = sum(r.pasa for r in resultados)
    print(f"\n{pasan} de {len(resultados)} cumplen el criterio. Informe: {destino}")
    if not all(r.respondio for r in resultados):
        return SALIDA_INFRA
    return SALIDA_OK if pasan == len(resultados) else SALIDA_CRITERIO


def _correr_todos(casos: list[dict], args) -> list[Resultado]:
    clave = demo.resolver_credencial(demo.cargar_env(demo.ARCHIVO_ENV))
    fuentes = demo.cargar_fuentes()
    resultados: list[Resultado] = []
    try:
        for caso in casos:
            r = correr_caso(caso, clave=clave, fuentes=fuentes, modelo=args.modelo, url_base=args.url_base)
            resultados.append(r)
            print(f"[{'pasa ' if r.pasa else 'falla'}] {r.id:>2}. {r.pregunta}  {'; '.join(r.fallos)}", flush=True)
    finally:
        # Si se interrumpe a la mitad, quedan guardados los casos ya hechos.
        if resultados and not args.rescorear:
            args.parcial = resultados
    return resultados


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Evalúa la demo con las preguntas de prueba.")
    analizador.add_argument("--solo", help="ids separados por coma, por ejemplo 1,3,8")
    analizador.add_argument("--salida", type=Path, default=None)
    analizador.add_argument("--modelo", default=demo.MODELO_POR_DEFECTO)
    analizador.add_argument("--url-base", default=demo.URL_BASE_POR_DEFECTO)
    analizador.add_argument("--nota", default="", help="texto libre para el informe, por ejemplo 'razonamiento activado'")
    analizador.add_argument("--rescorear", type=Path, help="JSON de una corrida anterior; no llama al modelo")
    args = analizador.parse_args(argv)
    args.parcial = []

    try:
        casos = elegir_casos(cargar_casos(), args.solo)
        if args.rescorear:
            resultados = rescorear(args.rescorear, casos)
        else:
            resultados = _correr_todos(casos, args)
    except (ValueError, demo.ErrorModelo, OSError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return SALIDA_USO
    except KeyboardInterrupt:
        print("\nInterrumpido: se guardan los casos ya corridos.", file=sys.stderr)
        resultados = args.parcial
    return guardar(resultados, args.salida, bool(args.solo), args.modelo, args.nota)


if __name__ == "__main__":
    sys.exit(main())
