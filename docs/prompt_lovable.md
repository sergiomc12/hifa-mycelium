# Prompt para construir el prototipo en Lovable

Copien el bloque de abajo en Lovable. Si descargan el kit de marca de Mycelium (`mycelium-ai.co/press`), súbanlo y pidan que lo use en lugar de los colores de ejemplo.

Consejo: pidan primero las 5 pantallas con datos fijos (sin base de datos). La coherencia de las cifras importa más que la interactividad. Después de generar, revisen que los números coincidan con `datos/`.

---

```
Construye un prototipo navegable en español, de escritorio (1440 px), llamado "Hifa". Es el onboarding de un producto llamado Mycelium, una memoria de la empresa que lee WhatsApp, Drive y correo. El usuario es Diego Salazar, jefe de operaciones de Andina Alimentos, una distribuidora de café y harinas con 28 personas. Todos los datos son ficticios; muestra en el pie de cada pantalla: "Datos de ejemplo".

Estilo: sobrio y cálido. Fondo carbón oscuro (#15150F), tarjetas en un tono más claro, verde oliva (#566847) para acciones, crema (#F6F1EA) para texto principal, acento verde azulado (#5EEAD4) para fuentes y conexiones. Titulares en una serif elegante y texto en una sans legible. Tarjetas con bordes redondeados y sombras suaves. Nada de gradientes llamativos.

Navegación: una barra lateral con "Entrevista", "Mapa", "Primer día", "Bandeja" y "Permisos", y un indicador de progreso de 5 pasos. Todas las pantallas deben ser navegables con botones "Continuar" y "Atrás".

PANTALLA 1 · Entrevista (estilo chat, una pregunta a la vez)
Muestra las 5 preguntas con la respuesta de Diego ya escrita, y un campo para escribir o un botón de micrófono. Barra de progreso "Pregunta 2 de 5".
1. ¿Quién eres y cómo es una semana normal? → "Llevo las operaciones de Andina hace tres años. Lunes reviso pedidos, martes y jueves despachamos, miércoles hablo con proveedores y los viernes cierro la semana con Laura."
2. ¿Qué te quita el sueño esta semana? → "El café de Casa Verde: se dañó la tostadora de la cooperativa y no sé si llego al martes. Y el camión de Casimiro."
3. ¿Qué te preguntan siempre a ti? → "A qué hora recibe cada cliente, quién firma, cuánto queda de inventario. Wilson me escribe todos los días por lo mismo."
4. ¿Qué se frena si no estás? → "Los despachos de urgencia, porque solo yo autorizo la camioneta. Y los avisos a clientes: nadie más sabe qué prometí."
5. ¿Dónde guardas lo que necesitas para trabajar? → "El Excel de pedidos en Drive, los chats de WhatsApp con proveedores, un documento de procedimientos que ya está viejo y mucho en mi celular."
Después de cada respuesta, Hifa reformula en una línea ("Entiendo que...").

PANTALLA 2 · Mapa de fuentes y vacíos
A la izquierda, iconos de fuentes conectadas: WhatsApp, Drive, Correo. A la derecha, una tabla con columnas Tema / Dónde vive hoy / ¿Documentado? / Riesgo si Diego no está. Filas:
- Horarios de recepción por cliente | Chat con Wilson, documento v3, cabeza de Diego | Parcial: el documento contradice al chat | ALTO (rojo)
- Quién autoriza la camioneta propia | Cabeza de Diego | No | ALTO (rojo)
- Precio de flete acordado con Fletes Norte | De palabra y en el celular de Diego | No | ALTO (rojo)
- Estado real de cada pedido | Excel v4 y chats de proveedores | Parcial | MEDIO (ámbar)
- Qué se prometió a cada cliente | Correos de Laura y Excel | Parcial | MEDIO (ámbar)
- Teléfonos de emergencia de proveedores | Celular de Diego | No | MEDIO (ámbar)
Debajo, una tarjeta: "Captura sugerida: 3 notas de voz de 5 minutos" con botón "Grabar la primera".

PANTALLA 3 · Primer día: "Lo que ya sé de tu área"
Saludo "Buenos días, Diego. Lunes 23 de noviembre." Tres tarjetas, cada una con título, una línea, la fuente en verde azulado y un botón "Ver":
1. "Dos pedidos en riesgo esta semana" — P-1041 Hotel Casa Verde y P-1042 Restaurante Brasa. Fuente: chat Sierra Alta, chat Fletes Norte, Excel v4.
2. "Harinera La Ceiba sube la harina 8 % desde el 1 de diciembre" — El presupuesto de finanzas aún usa $2.450 por kilo. Fuente: chat con Rosa Medina, 20 nov.
3. "El procedimiento de despacho está desactualizado" — Dice martes a viernes, 7 a 10 a. m.; el chat de Wilson dice martes y jueves, 6 a 8 a. m. Fuente: procedimiento v3, chat con Wilson.
Arriba a la derecha, un aviso: "Plazo para avisar a Casa Verde: hoy, 4:00 p. m."

PANTALLA 4 · Bandeja: caso "Entregas en riesgo" (la pantalla principal del pitch)
Panel izquierdo con los dos pedidos. Panel derecho con el detalle del P-1041:
- Texto: "P-1041 · Hotel Casa Verde · 30 kg de café de origen · prometido martes 24. La cooperativa lo despacha el jueves 26 (chat del 22 nov, 7:52 p. m.). El Excel dice 'Confirmado' desde el 18 nov. Casa Verde solo recibe martes y jueves de 6 a 8 a. m."
- Opción propuesta: "Entregar 12 kg desde bodega el martes con la camioneta (inventario del 20 nov) y 18 kg el martes 1 de diciembre. Requiere tu autorización."
- Borrador del mensaje a Paula Ríos: "Hola Paula, buen día. La cooperativa tuvo un daño en su tostadora y el lote completo nos llega el jueves en la tarde. Para no dejarlos sin café, el martes les llevamos 12 kg entre las 6 y las 8 de la mañana y los 18 kg restantes el martes 1 de diciembre. ¿Te funciona? Gracias por la paciencia. Diego."
- Sección "De dónde salió" con tres fuentes con icono.
- Botones: "Descartar", "Corregir" y "Enviar" (verde). Al pulsar Enviar, mostrar "Enviado. Registrado en tu historial".
Segundo pedido (P-1042, Restaurante Brasa) con su propio borrador: 120 kg el miércoles con la camioneta y 80 kg el jueves.

PANTALLA 5 · Permisos y casos 2 y 3
Matriz "Qué comparte operaciones con cada área":
- Finanzas: ve costos de proveedores, aumentos de precio y entregas. No ve chats personales.
- Ventas: ve estado de entregas y fechas. No ve costos ni márgenes.
- Legal: ve contratos de proveedores, solo bajo pedido.
- Fundadora: ve resumen semanal y riesgos.
Debajo, dos tarjetas de ejemplo:
- Caso proveedor: "Harinera La Ceiba +8 %: el costo sube $1.176.000 al mes; el margen de la harina baja de 20,97 % a 14,65 % (cálculo sobre datos de ejemplo)". Botón "Compartir con Finanzas".
- Caso persona nueva: una pregunta "¿A qué hora recibe Hotel Casa Verde?" con respuesta "Martes y jueves, de 6 a 8 a. m. Dos fuentes no coinciden: procedimiento v3 y chat de Wilson" y un segundo mensaje "No encuentro el teléfono de bodega de Casa Verde en tus fuentes."

Reglas: usa exactamente estas cifras en todas las pantallas. Que los botones "Continuar" y "Atrás" recorran las 5 pantallas en orden. No agregues funciones ni datos que no estén aquí.
```

## Qué revisar después de generar

- [ ] Las cifras coinciden con `datos/` (30 kg, 12 kg, 120 kg, 8 %, $1.176.000, 20,97 % y 14,65 %).
- [ ] Cada hallazgo muestra su fuente.
- [ ] El botón Enviar muestra confirmación y no manda nada real.
- [ ] En el pie dice "Datos de ejemplo".
- [ ] El enlace del prototipo abre sin iniciar sesión (ese enlace va en "Demo (URL)").
