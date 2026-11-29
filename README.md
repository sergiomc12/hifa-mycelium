# Hifa

**El onboarding de Mycelium que descubre lo que solo vive en la cabeza de una persona.**

Reto Mycelium · No code: "Comienza con tu segundo cerebro" · Hackathon 30X, noviembre de 2026 · Equipo Software Factory

> Todos los datos de este repositorio son ficticios. Andina Alimentos, sus clientes, proveedores y personas son inventados para el prototipo. No hay datos de ninguna empresa real.

## Enlaces

| | |
|---|---|
| Prototipo navegable (datos de ejemplo) | https://hifa.racinghorse.net |
| Pitch en video (2:15, voz sintética) | https://hifa.racinghorse.net/pitch/ |
| Código, datos y documentos | este repositorio |

## El problema

En una empresa pequeña, lo más valioso no está en un sistema. Está en el WhatsApp del jefe de operaciones, en un Excel con cuatro versiones, en un procedimiento que quedó viejo y en la memoria de una sola persona. Si esa persona no está, los despachos se frenan y nadie sabe qué se prometió.

Las herramientas de memoria suelen empezar por una pregunta de configuración ("¿qué quieres conectar?"). Quien las usa por primera vez ve un panel vacío y no entiende todavía para qué sirve.

## La propuesta

Hifa es el onboarding de Mycelium para el área de **operaciones**. Empieza por una conversación de cinco preguntas, arma un mapa de dónde vive la información y de **qué solo sabe la persona**, y le muestra desde el primer día tres hallazgos con su fuente.

**Persona:** Diego Salazar, jefe de operaciones de Andina Alimentos, una distribuidora de café y harinas con 28 personas. Ya aparece en el ejemplo de Mycelium, junto con Laura (fundadora), Martín (finanzas) y Sofía (ventas).

## Recorrido

```mermaid
flowchart LR
  A[Diego entra por primera vez] --> B[Entrevista de 5 preguntas]
  B --> C[Mapa de fuentes y vacíos de conocimiento]
  C --> D[Primer día: 3 hallazgos con fuente]
  D --> E{¿Diego aprueba?}
  E -- Enviar --> F[Se envía el aviso]
  E -- Corregir --> D
  E -- Descartar --> G[Se descarta]
  F --> H[Queda en el registro]
  G --> H
```

1. **Entrevista (5 preguntas):** quién es, qué le quita el sueño esta semana, qué le preguntan siempre, qué se frena si no está y dónde guarda lo que necesita. Detalle en [docs/entrevista_y_mapa.md](docs/entrevista_y_mapa.md).
2. **Mapa de fuentes y vacíos:** una tabla con el tema, dónde vive hoy, si está documentado y el riesgo si Diego no está. Detecta seis temas y marca tres como críticos.
3. **Primer día:** tres hallazgos con su fuente, en lugar de un panel vacío.
4. **Permisos:** Diego decide qué ve finanzas, qué ve ventas y qué ve legal. Cada acceso queda registrado.

## Los tres casos de uso más valiosos

| # | Pregunta | Qué hace Hifa | Lo que demuestra |
|---|---|---|---|
| 1 | "¿Qué pedidos pueden llegar tarde esta semana y a quién aviso?" | Cruza chats, Excel e inventario; detecta que el Excel dice "Confirmado" cuando el chat dice jueves; redacta los avisos y espera el sí de Diego | Cruza fuentes y actúa antes del plazo |
| 2 | "¿Qué proveedor subió precios y cuánto afecta el margen?" | Lee el aviso del proveedor, calcula el impacto y lo comparte con finanzas con permisos | Lo que aprende un área lo sabe la otra |
| 3 | "Soy nuevo en bodega: ¿cómo se despacha a Hotel Casa Verde?" | Responde con fuente, señala dos fuentes que se contradicen y dice "no lo encuentro" cuando falta el dato | No inventa |

Detalle completo, con las respuestas y los borradores: [docs/casos_de_uso.md](docs/casos_de_uso.md).

## Cómo encaja en Mycelium

Hifa no propone una arquitectura nueva; se apoya en lo que Mycelium ya muestra:

| Necesidad | Pieza de Mycelium |
|---|---|
| Leer las fuentes | Conectores a WhatsApp, Drive y correo |
| Responder sobre operaciones | Bolete, el honguito de operaciones |
| Compartir con finanzas | Reishi, el honguito de finanzas |
| Permisos y registro | Capa de permisos y registro de lo que hace cada agente |
| Coordinar el día | Celia, la jefa de gabinete |
| Aprobación | La regla de que nada sale sin el sí de la persona |

La aportación de Hifa es el **diseño del primer día**: la entrevista, el mapa de vacíos de conocimiento y la captura en voz de lo que no está escrito en ninguna parte.

## Arquitectura

El sitio del prototipo (`prototipo/`) es estático y de datos fijos. La **demo con un modelo de lenguaje** (`demo/`) es la que implementa este flujo: lee las fuentes de `datos/`, aplica los permisos en el código, responde citando la fuente y dice "no lo encuentro" cuando falta el dato.

```mermaid
flowchart TB
  subgraph Fuentes[Fuentes de ejemplo en datos/]
    W[Chats de WhatsApp]
    X[Excel de pedidos, inventario y costos]
    D[Procedimiento de despacho]
    M[Correo]
  end
  Fuentes --> I[Lectura y cruce de fuentes]
  I --> K[Memoria de operaciones]
  K --> R[Respuesta con fuente]
  K --> B[Borrador de aviso]
  R --> Q[Bandeja con aprobación]
  B --> Q
  Q --> L[Registro de accesos y envíos]
  K --> P{Permisos por área}
  P --> F[Finanzas]
  P --> V[Ventas]
```

Reglas de diseño:

- **Toda respuesta cita su fuente y su fecha.** Si dos fuentes se contradicen, lo dice y prefiere la más reciente.
- **Si no está en las fuentes, dice "no lo encuentro".** No inventa.
- **Nada sale sin el sí de la persona.** Hifa prepara; la persona aprueba.
- **Los permisos se deciden antes de compartir** y cada acceso queda en un registro.

## Qué hay en este repositorio

```
prototipo/  Sitio navegable de las 5 pantallas (HTML, CSS y JS sin dependencias) y sus pruebas de recorrido
demo/       Demo con un modelo de lenguaje, evaluador de las 12 preguntas, servidor local y sus pruebas
datos/      Datos ficticios coherentes entre sí: chats, correo, Excel, inventario, costos y procedimiento
docs/       Entrevista y mapa, casos de uso, preguntas de prueba, guion del pitch y prompt de Lovable
```

| Archivo | Contenido |
|---|---|
| [prototipo/](prototipo/) | El prototipo. `pruebas/` hace clic en todo y cruza las cifras con `datos/` (11 pruebas) |
| [demo/LEEME.md](demo/LEEME.md) | Cómo correr la demo y el evaluador, con un modelo local o una API |
| [demo/resultados.md](demo/resultados.md) | Resultado de las 12 preguntas, con todas las respuestas completas |
| [docs/entrevista_y_mapa.md](docs/entrevista_y_mapa.md) | Las 5 preguntas, el mapa de vacíos y la matriz de permisos |
| [docs/casos_de_uso.md](docs/casos_de_uso.md) | Los tres casos con respuestas, fuentes y borradores |
| [docs/preguntas_de_prueba.md](docs/preguntas_de_prueba.md) | Las 12 preguntas con su respuesta esperada |
| [docs/pitch_guion_3min.md](docs/pitch_guion_3min.md) | Guion original del pitch |
| [docs/prompt_lovable.md](docs/prompt_lovable.md) | Prompt con el que se hizo un primer prototipo en Lovable |

## Qué es real y qué es simulado

**Hecho y verificable**

- **Prototipo navegable de 5 pantallas**, en vivo y con datos fijos: https://hifa.racinghorse.net. Un primer borrador se generó con Lovable (se acabaron los créditos); el sitio final se completó a mano.
- **Demo con un modelo de lenguaje real** sobre los datos de `datos/`: Qwen3.5-9B, un modelo abierto que corre local en una sola GPU, con razonamiento y temperatura 0. Los permisos de ventas se aplican en el código: al rol `ventas` no le llegan las fuentes de costos.
- **12 preguntas de prueba:** **9 de 12 cumplen el criterio automático**. Resultado y respuestas completas en [demo/resultados.md](demo/resultados.md).
- **Pitch en video** de 2:15 con voz **sintética**: https://hifa.racinghorse.net/pitch/

**Lectura a mano de las 12 respuestas.** El criterio automático no basta, y esto es lo que vimos al leerlas:

- 6 están limpias: 3, 5, 6, 7, 10 y 12.
- 3 pasan el criterio pero con errores: la 2 cita una fecha inventada, la 4 inventa una "discrepancia" entre 120 kg y 900 kg (son cosas distintas), y la 9 mezcla dos reglas del plazo.
- 3 fallan: la 1 acierta los dos pedidos pero añade uno que no está en riesgo y no nombra al Excel; la 8 y la 11 salieron **vacías** porque el modelo no termina de razonar ni con 12.000 tokens.

Cómo se calificó, y lo que ajustamos: los criterios son expresiones regulares (`demo/preguntas.json`) y se validan con una respuesta buena y una mala por pregunta. Una revisión independiente del código encontró que varios criterios aprobaban respuestas incorrectas y rechazaban correctas; se corrigieron. Después relajamos dos criterios que exigían más de lo que la pregunta pedía: la 5 ya no exige el "8 %" y la 12 ya no exige proponer el reparto 120 + 80.

**No está hecho:** conexión a cuentas reales de WhatsApp, Drive o correo; datos de una empresa real; entrevista a una persona real de operaciones; medición de ahorro de tiempo.

## Supuestos y límites

- Los precios, cantidades, nombres y fechas son inventados. El cálculo del caso 2 (margen de 20,97 % a 14,65 % y $1.176.000 al mes) es propio y se basa en `datos/costos_proveedores.csv`.
- Cualquier ahorro de tiempo es una hipótesis hasta validarla con una persona de operaciones.
- Hifa se probó con un solo caso de empresa. Otras áreas (ventas, finanzas, legal) tendrían sus propios vacíos de conocimiento.

## Equipo

Software Factory.
