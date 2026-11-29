# Entrevista de onboarding y mapa de conocimiento

> Datos ficticios. Persona: Diego Salazar, jefe de operaciones de Andina Alimentos. Fecha del recorrido: lunes 23 de noviembre de 2026, 7:40 a. m.

## Paso 1. La entrevista (5 preguntas, por voz o texto)

Hifa pregunta una cosa a la vez, en lenguaje de persona, y reformula la respuesta antes de seguir ("Entiendo que...").

| # | Pregunta | Respuesta de Diego (ejemplo) | Para qué sirve |
|---|---|---|---|
| 1 | ¿Quién eres y cómo es una semana normal? | "Llevo las operaciones de Andina hace tres años. Lunes reviso pedidos, martes y jueves despachamos, miércoles hablo con proveedores y los viernes cierro la semana con Laura." | Rol, ritmo semanal y a quién rinde cuentas. |
| 2 | ¿Qué te quita el sueño esta semana? | "El café de Casa Verde: se dañó la tostadora de la cooperativa y no sé si llego al martes. Y el camión de Casimiro." | Prioridad inmediata: es lo primero que Hifa vigila. |
| 3 | ¿Qué te preguntan siempre a ti? | "A qué hora recibe cada cliente, quién firma, cuánto queda de inventario. Wilson me escribe todos los días por lo mismo." | Preguntas repetidas: candidatas a casos de uso. |
| 4 | ¿Qué se frena si no estás? | "Los despachos de urgencia, porque solo yo autorizo la camioneta. Y los avisos a clientes: nadie más sabe qué prometí." | Riesgo de persona clave. |
| 5 | ¿Dónde guardas lo que necesitas para trabajar? | "El Excel de pedidos en Drive, los chats de WhatsApp con proveedores, un documento de procedimientos que ya está viejo y mucho en mi celular: teléfonos de emergencia y el precio de flete que acordé de palabra con Casimiro." | Mapa de fuentes y de lo que no está en ninguna. |

## Paso 2. El mapa de fuentes y vacíos

Hifa cruza las respuestas con las fuentes conectadas (WhatsApp, Drive, correo) y arma esta tabla. La columna **Riesgo** mide qué pasa si Diego no está.

| Tema | Dónde vive hoy | ¿Está documentado? | Riesgo |
|---|---|---|---|
| Horarios de recepción por cliente | Chat con Wilson (12 nov), documento v3 (desactualizado), cabeza de Diego | Parcial: el documento contradice al chat | **Alto** |
| Quién autoriza la camioneta propia | Cabeza de Diego | No | **Alto** |
| Precio de flete acordado con Fletes Norte | De palabra y en el celular de Diego | No | **Alto** |
| Estado real de cada pedido | Excel v4 (último cambio el 18 nov), chats de proveedores | Parcial: el Excel quedó atrás de los chats | Medio |
| Qué se prometió a cada cliente | Correos de Laura, Excel | Parcial | Medio |
| Teléfonos de emergencia de proveedores | Celular de Diego | No | Medio |

**Propuesta de captura:** Hifa ofrece tres notas de voz de 5 minutos, en orden de riesgo (horarios, camioneta, flete), y las convierte en memoria con fuente y fecha. Diego decide si las graba ahora o más tarde.

## Paso 3. El primer día: "Lo que ya sé de tu área"

En vez de un panel vacío, Diego ve tres hallazgos, cada uno con su fuente y un botón **Ver**:

1. **Dos pedidos en riesgo esta semana.** P-1041 (Hotel Casa Verde) y P-1042 (Restaurante Brasa). Detalle en el caso de uso 1.
2. **Harinera La Ceiba sube la harina 8 % desde el 1 de diciembre.** El presupuesto de finanzas todavía usa $2.450 por kilo. Detalle en el caso de uso 2.
3. **El procedimiento de despacho (v3) está desactualizado.** Dice que Casa Verde recibe de martes a viernes de 7 a 10 a. m.; el chat con Wilson del 12 nov dice martes y jueves de 6 a 8 a. m. Detalle en el caso de uso 3.

## Paso 4. Permisos entre áreas

Antes de compartir, Diego decide qué ve cada área. Una capa de permisos y registro deja constancia de cada acceso.

| De operaciones hacia... | Qué ve | Qué no ve |
|---|---|---|
| Finanzas (Reishi, Martín) | Costos de proveedores, aumentos de precio, pedidos y entregas | Chats personales de Diego |
| Ventas (Truffle, Sofía) | Estado de entregas y fechas prometidas | Costos y márgenes de proveedores |
| Legal (Muscaria) | Contratos de proveedores, solo bajo pedido | Todo lo demás |
| Fundadora (Laura, vía Celia) | Resumen semanal y riesgos | Detalle de chats, salvo que Diego lo comparta |

Cada acceso queda en un registro que Diego puede revisar.
