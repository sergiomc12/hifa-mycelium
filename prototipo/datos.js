/* Datos fijos del prototipo de Hifa. Todo es ficticio y sale de ../datos/ y de ../docs/casos_de_uso.md.
   Si cambias una cifra aquí, cámbiala también allí: deben coincidir. */
const DATOS = {
  persona: { nombre: "Diego Salazar", iniciales: "DS", rol: "Jefe de operaciones", empresa: "Andina Alimentos", gente: "28 personas" },
  fecha: "Lunes 23 de noviembre",
  horaInicial: { h: 7, m: 40 },

  entrevista: [
    {
      pregunta: "¿Quién eres y cómo es una semana normal?",
      respuesta: "Llevo las operaciones de Andina hace tres años. Lunes reviso pedidos, martes y jueves despachamos, miércoles hablo con proveedores y los viernes cierro la semana con Laura.",
      entiende: "Tu semana alterna pedidos (lunes), despachos (martes y jueves), proveedores (miércoles) y cierre con Laura (viernes).",
    },
    {
      pregunta: "¿Qué te quita el sueño esta semana?",
      respuesta: "El café de Casa Verde: se dañó la tostadora de la cooperativa y no sé si llego al martes. Y el camión de Casimiro.",
      entiende: "Lo urgente hoy es el café de Casa Verde y el camión de Casimiro. Es lo primero que voy a vigilar.",
    },
    {
      pregunta: "¿Qué te preguntan siempre a ti?",
      respuesta: "A qué hora recibe cada cliente, quién firma, cuánto queda de inventario. Wilson me escribe todos los días por lo mismo.",
      entiende: "Respondes una y otra vez horarios de recepción, quién firma y cuánto inventario queda.",
    },
    {
      pregunta: "¿Qué se frena si no estás?",
      respuesta: "Los despachos de urgencia, porque solo yo autorizo la camioneta. Y los avisos a clientes: nadie más sabe qué prometí.",
      entiende: "Sin ti se frenan los despachos de urgencia y los avisos a clientes. Eso es riesgo de persona clave.",
    },
    {
      pregunta: "¿Dónde guardas lo que necesitas para trabajar?",
      respuesta: "El Excel de pedidos en Drive, los chats de WhatsApp con proveedores, un documento de procedimientos que ya está viejo y mucho en mi celular.",
      entiende: "Tu información vive en un Excel, varios chats, un procedimiento viejo y tu celular. Voy a mapearla.",
    },
  ],

  fuentes: [
    { nombre: "WhatsApp", detalle: "4 chats de proveedores y conductor", estado: "conectada" },
    { nombre: "Drive", detalle: "Excel de pedidos y procedimiento", estado: "conectada" },
    { nombre: "Correo", detalle: "Correos de Laura a clientes", estado: "conectada" },
    { nombre: "Cabeza de Diego", detalle: "Lo que no está escrito en ninguna parte", estado: "vacio" },
  ],

  mapa: [
    { tema: "Horarios de recepción por cliente", donde: "Chat con Wilson, documento v3 y la cabeza de Diego", doc: "Parcial: el documento contradice al chat", riesgo: "alto" },
    { tema: "Quién autoriza la camioneta propia", donde: "La cabeza de Diego", doc: "No", riesgo: "alto" },
    { tema: "Precio de flete acordado con Fletes Norte", donde: "De palabra y en el celular de Diego", doc: "No", riesgo: "alto" },
    { tema: "Estado real de cada pedido", donde: "Excel v4 y chats de proveedores", doc: "Parcial", riesgo: "medio" },
    { tema: "Qué se prometió a cada cliente", donde: "Correos de Laura y Excel", doc: "Parcial", riesgo: "medio" },
    { tema: "Teléfonos de emergencia de proveedores", donde: "Celular de Diego", doc: "No", riesgo: "medio" },
  ],

  capturas: [
    "Horarios de recepción por cliente",
    "Quién autoriza la camioneta propia",
    "Precio de flete acordado con Fletes Norte",
  ],

  hallazgos: [
    {
      titulo: "Dos pedidos en riesgo esta semana",
      linea: "P-1041 (Hotel Casa Verde) y P-1042 (Restaurante Brasa).",
      fuentes: ["whatsapp_cooperativa_sierra_alta.txt", "whatsapp_transportista_fletes_norte.txt", "pedidos_semana_48_v4.csv"],
      destino: "bandeja",
    },
    {
      titulo: "Harinera La Ceiba sube la harina 8 % desde el 1 de diciembre",
      linea: "El presupuesto de finanzas todavía usa $2.450 por kilo.",
      fuentes: ["whatsapp_harinera_la_ceiba.txt", "costos_proveedores.csv"],
      destino: "permisos",
    },
    {
      titulo: "El procedimiento de despacho está desactualizado",
      linea: "Dice martes a viernes, 7 a 10 a. m.; el chat de Wilson dice martes y jueves, 6 a 8 a. m.",
      fuentes: ["drive_procedimiento_despacho_v3.md", "whatsapp_wilson_conductor.txt"],
      destino: "permisos",
    },
  ],

  pedidos: [
    {
      id: "P-1041",
      cliente: "Hotel Casa Verde",
      resumen: "30 kg de café de origen · prometido martes 24",
      plazo: "Hoy, 4:00 p. m.",
      cuerpo: "La cooperativa lo despacha el jueves 26 porque se dañó su tostadora (chat del 22 nov, 7:52 p. m.) y llega a tu bodega esa tarde. El Excel todavía dice «Confirmado» desde el 18 nov. Casa Verde solo recibe martes y jueves de 6 a 8 a. m., así que el jueves no alcanza.",
      opcion: "Entregar 12 kg desde bodega el martes con la camioneta (inventario del 20 nov) y 18 kg el martes 1 de diciembre.",
      requiere: "Necesita tu autorización: la camioneta solo sale con tu sí.",
      para: "Paula Ríos · Hotel Casa Verde",
      borrador: "Hola Paula, buen día. La cooperativa tuvo un daño en su tostadora y el lote completo nos llega el jueves en la tarde. Para no dejarlos sin café, el martes les llevamos 12 kg entre las 6 y las 8 de la mañana y los 18 kg restantes el martes 1 de diciembre. ¿Te funciona? Gracias por la paciencia. Diego.",
      fuentes: [
        { archivo: "whatsapp_cooperativa_sierra_alta.txt", detalle: "22 nov, 7:52 p. m. · despacho el jueves 26" },
        { archivo: "pedidos_semana_48_v4.csv", detalle: "«Confirmado» sin actualizar desde el 18 nov" },
        { archivo: "whatsapp_wilson_conductor.txt", detalle: "12 nov, 8:21 a. m. · recibe martes y jueves, 6 a 8 a. m." },
        { archivo: "inventario_bodega.csv", detalle: "12 kg de café tostado, conteo del 20 nov" },
      ],
    },
    {
      id: "P-1042",
      cliente: "Restaurante Brasa",
      resumen: "200 kg de harina · prometido miércoles 25",
      plazo: "Mañana, 4:00 p. m.",
      cuerpo: "El camión 2 de Fletes Norte está varado. Casimiro confirma mañana si sale el miércoles; si no, el jueves (chat de hoy, 6:54 a. m.). La camioneta propia carga 120 kg por viaje, así que 200 kg no caben en un solo viaje.",
      opcion: "Entregar 120 kg el miércoles con la camioneta y 80 kg el jueves si Casimiro confirma. Brasa recibe de 5 a 7 a. m.",
      requiere: "Necesita tu autorización: la camioneta solo sale con tu sí.",
      para: "Chef Mauricio · Restaurante Brasa",
      borrador: "Mauricio, buen día. Se nos varó un camión y la harina completa puede llegar tarde. El miércoles antes de las 7 te llevamos 120 kg con nuestra camioneta y los 80 restantes el jueves en la mañana. Te confirmo hoy en la tarde. Diego.",
      fuentes: [
        { archivo: "whatsapp_transportista_fletes_norte.txt", detalle: "23 nov, 6:54 a. m. · camión 2 varado" },
        { archivo: "drive_procedimiento_despacho_v3.md", detalle: "camioneta propia: 120 kg por viaje; Brasa recibe de 5 a 7 a. m." },
        { archivo: "pedidos_semana_48_v4.csv", detalle: "P-1042 · 200 kg · miércoles 25" },
      ],
    },
  ],

  permisos: [
    { area: "Finanzas", agente: "Reishi", ve: "Costos de proveedores, aumentos de precio, pedidos y entregas", noVe: "Chats personales de Diego" },
    { area: "Ventas", agente: "Truffle", ve: "Estado de entregas y fechas prometidas", noVe: "Costos y márgenes de proveedores" },
    { area: "Legal", agente: "Muscaria", ve: "Contratos de proveedores, solo bajo pedido", noVe: "Todo lo demás" },
    { area: "Fundadora", agente: "Celia", ve: "Resumen semanal y riesgos", noVe: "Detalle de chats, salvo que Diego lo comparta" },
  ],

  costo: {
    titulo: "Harinera La Ceiba +8 %",
    lineas: [
      ["Precio de compra", "$2.450 → $2.646 por kilo, desde el 1 de diciembre"],
      ["Costo mensual", "+$1.176.000 (6.000 kg × $196)"],
      ["Margen de la harina", "20,97 % → 14,65 % con venta a $3.100"],
    ],
    nota: "Cálculo propio sobre datos de ejemplo. Finanzas ve el costo; ventas solo ve que «los precios van a cambiar».",
    fuente: "whatsapp_harinera_la_ceiba.txt · 20 nov, 5:20 p. m. + costos_proveedores.csv",
  },

  nuevo: {
    pregunta: "Soy nuevo en bodega: ¿a qué hora recibe Hotel Casa Verde?",
    respuesta: "Martes y jueves, de 6 a 8 a. m., por la puerta de servicio, y pregunta por Paula Ríos, de compras.",
    conflicto: "Dos fuentes no coinciden. El procedimiento v3 (14 ago) dice martes a viernes, 7 a 10 a. m. El chat de Wilson (12 nov) dice martes y jueves, 6 a 8 a. m. Te recomiendo la más reciente, pero conviene confirmarla con Diego.",
    faltante: "No encuentro el teléfono de la persona de bodega de Hotel Casa Verde en tus fuentes.",
  },
};
