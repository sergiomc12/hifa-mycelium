# Demo de Hifa

Una demo de línea de comandos que responde preguntas de operaciones **solo con las fuentes de `datos/`**, citando de dónde salió cada dato, y un evaluador que corre las 12 preguntas de [docs/preguntas_de_prueba.md](../docs/preguntas_de_prueba.md).

> Los datos son ficticios. La demo no envía nada a nadie: responde y propone borradores.

## Qué hace

- Carga los chats, el correo, las tablas y el procedimiento de `datos/`.
- Las tablas CSV se presentan al modelo como una línea por fila con el nombre de cada columna.
- **Los permisos se aplican en el código, no en el prompt.** Si pregunta el rol `ventas`, las fuentes de costos de proveedores se quitan del contexto antes de llamar al modelo; el modelo no puede filtrar lo que no ve.
- Reglas del sistema: citar la fuente, señalar contradicciones y preferir la más reciente, decir "No lo encuentro en tus fuentes" cuando falta el dato y marcar los cálculos como "cálculo propio".

## Archivos

| Archivo | Para qué |
|---|---|
| `hifa_demo.py` | Carga fuentes, aplica permisos, arma el prompt y llama al modelo (API compatible con OpenAI) |
| `servidor_local.py` | Servidor local compatible con esa API, para correr un modelo de Hugging Face en la propia GPU, sin internet ni créditos |
| `evaluar.py` | Corre las preguntas de `preguntas.json` y escribe `resultados.md` |
| `preguntas.json` | Las 12 preguntas con su criterio (expresiones regulares) |
| `test_demo.py`, `test_servidor_local.py` | Pruebas sin red ni modelo |
| `resultados.md` | Resultado de la última corrida, con las respuestas completas |

## Cómo correrla

### Opción A: modelo local (gratis, necesita GPU)

```bash
python -m venv --system-site-packages .venv          # reutiliza el torch con CUDA que ya tengas
.venv/Scripts/python -m pip install -r demo/requirements-local.txt

# Terminal 1: servidor local (la primera vez carga el modelo desde la caché de Hugging Face)
.venv/Scripts/python demo/servidor_local.py --modelo Qwen/Qwen3.5-9B --puerto 8809 --pensar

# Terminal 2: una pregunta, o las 12
HIFA_API_KEY=local .venv/Scripts/python demo/hifa_demo.py "¿Qué pedidos pueden llegar tarde esta semana?" --url-base http://127.0.0.1:8809/v1 --modelo Qwen/Qwen3.5-9B
HIFA_API_KEY=local HIFA_TIMEOUT_SEG=900 .venv/Scripts/python demo/evaluar.py --url-base http://127.0.0.1:8809/v1 --modelo Qwen/Qwen3.5-9B
```

### Opción B: una API compatible con OpenAI

Define `HIFA_API_KEY` (o `HF_TOKEN` para Hugging Face), y pasa `--url-base` y `--modelo`. Por defecto usa el router de Hugging Face.

```bash
HIFA_API_KEY=<tu clave> python demo/hifa_demo.py "¿Cuánto nos cuesta la harina?" --rol ventas
```

Las claves se leen de variables de entorno o de un `.env` en la raíz del repo, que está en `.gitignore`.

## Pruebas

```bash
python -m unittest discover -s demo -v
```

## Límites

- El criterio de `evaluar.py` es automático (expresiones regulares). Detecta regresiones, pero no sustituye leer las respuestas: `resultados.md` las incluye completas.
- Un modelo pequeño comete errores de lectura y de cálculo. El resultado depende del modelo y se reporta tal cual en `resultados.md`.
- Con una sola empresa de ejemplo y 12 preguntas no se puede afirmar nada sobre otros casos.
