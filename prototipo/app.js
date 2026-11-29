/* Hifa · prototipo navegable. Sin dependencias ni compilación: se abre con cualquier servidor estático.
   Todo el texto sale de DATOS (datos.js) y se inserta con textContent, nunca como HTML. */
(() => {
  "use strict";

  const RUTAS = [
    { id: "entrevista", titulo: "Entrevista", paso: "01" },
    { id: "mapa", titulo: "Mapa", paso: "02" },
    { id: "primer-dia", titulo: "Primer día", paso: "03" },
    { id: "bandeja", titulo: "Bandeja", paso: "04" },
    { id: "permisos", titulo: "Permisos", paso: "05" },
  ];
  const RUTA_INICIAL = RUTAS[0].id;
  const SEGUNDOS_GRABACION = 3;
  const MS_AVISO = 3200;

  const estado = {
    reveladas: 1,
    recienRevelada: false,
    capturadas: [],
    grabando: null,
    seleccion: DATOS.pedidos[0].id,
    resolucion: {},
    editando: {},
    borrador: {},
    compartido: false,
    notaPedida: false,
    foco: null,
    registro: [],
  };
  let temporizador = null;
  let temporizadorAviso = null;

  /* ---------- Utilidades ---------- */
  function h(etiqueta, atributos = {}, ...hijos) {
    const nodo = document.createElement(etiqueta);
    for (const [clave, valor] of Object.entries(atributos)) {
      if (valor === false || valor == null) continue;
      if (clave === "clase") nodo.className = valor;
      else if (clave === "texto") nodo.textContent = valor;
      else if (clave.startsWith("on")) nodo.addEventListener(clave.slice(2), valor);
      else nodo.setAttribute(clave, valor === true ? "" : String(valor));
    }
    for (const hijo of hijos.flat()) {
      if (hijo == null || hijo === false) continue;
      nodo.append(hijo);
    }
    return nodo;
  }

  const minuscula = (texto) => texto.charAt(0).toLowerCase() + texto.slice(1);
  const insignia = (texto, nivel) => h("span", { clase: `insignia ${nivel}`, texto });
  // El espacio de ancho cero tras cada guion bajo permite partir nombres de archivo largos sin cortar palabras.
  const chip = (texto) => h("span", { clase: "chip", texto: texto.replace(/_/g, "_​") });

  function horaSimulada(indice) {
    const total = DATOS.horaInicial.h * 60 + DATOS.horaInicial.m + indice + 1;
    const hora24 = Math.floor(total / 60);
    const minutos = String(total % 60).padStart(2, "0");
    const hora12 = ((hora24 + 11) % 12) + 1;
    return `${hora12}:${minutos} ${hora24 < 12 ? "a. m." : "p. m."}`;
  }

  function anotar(texto) {
    estado.registro.push({ hora: horaSimulada(estado.registro.length), texto });
  }

  function avisar(texto) {
    const caja = document.getElementById("aviso");
    caja.textContent = texto;
    caja.classList.add("visible");
    clearTimeout(temporizadorAviso);
    temporizadorAviso = setTimeout(() => caja.classList.remove("visible"), MS_AVISO);
  }

  function ir(id, foco = null) {
    estado.foco = foco;
    if (location.hash === `#/${id}`) renderizar({ nueva: true });
    else location.hash = `#/${id}`;
  }

  function navegacion(idActual) {
    const indice = RUTAS.findIndex((r) => r.id === idActual);
    const anterior = RUTAS[indice - 1];
    const siguiente = RUTAS[indice + 1];
    return h("div", { clase: "acciones" },
      anterior && h("button", { clase: "boton", type: "button", texto: `← ${anterior.titulo}`, onclick: () => ir(anterior.id) }),
      siguiente && h("button", { clase: "boton primario derecha", type: "button", texto: `${siguiente.titulo} →`, onclick: () => ir(siguiente.id) }),
    );
  }

  function cabecera(paso, titulo, bajada, extra) {
    return h("div", { clase: "cabecera" },
      h("div", {},
        h("p", { clase: "kicker", texto: `Paso ${paso}` }),
        h("h1", { clase: "titulo", texto: titulo }),
        bajada && h("p", { clase: "bajada", texto: bajada }),
      ),
      extra,
    );
  }

  /* ---------- 01 · Entrevista ---------- */
  function turnoEntrevista(item, indice, esNuevo) {
    return h("li", { clase: `tarjeta turno${esNuevo ? " nuevo" : ""}` },
      h("p", { clase: "quien", texto: `HIFA · ${indice + 1}` }),
      h("p", { clase: "pregunta", texto: item.pregunta }),
      h("p", { clase: "respuesta", texto: item.respuesta }),
      h("p", { clase: "entiendo", texto: `Entiendo que ${minuscula(item.entiende)}` }),
    );
  }

  function progresoEntrevista(total) {
    const relleno = h("i");
    relleno.style.width = `${(estado.reveladas / total) * 100}%`;
    return h("div", {
      clase: "progreso", role: "progressbar", "aria-label": "Progreso de la entrevista",
      "aria-valuemin": 1, "aria-valuemax": total, "aria-valuenow": estado.reveladas,
    }, h("span", { texto: `Pregunta ${estado.reveladas} de ${total}` }), h("span", { clase: "barra-progreso" }, relleno));
  }

  function pantallaEntrevista() {
    const items = DATOS.entrevista;
    const total = items.length;
    const nueva = estado.recienRevelada;
    estado.recienRevelada = false;
    const hilo = h("ol", { clase: "hilo" },
      items.slice(0, estado.reveladas).map((q, i) => turnoEntrevista(q, i, nueva && i === estado.reveladas - 1)));
    const hayMas = estado.reveladas < total;
    const acciones = h("div", { clase: "acciones" },
      hayMas && h("button", {
        clase: "boton primario", type: "button", "data-foco": "siguiente", texto: `Siguiente pregunta (${estado.reveladas + 1} de ${total}) →`,
        onclick: () => { estado.reveladas += 1; estado.recienRevelada = true; renderizar(); },
      }),
      hayMas && h("button", { clase: "boton", type: "button", "data-foco": "mostrar-todas", texto: "Mostrar las 5", onclick: () => { estado.reveladas = total; renderizar(); } }),
      !hayMas && h("button", { clase: "boton primario", type: "button", texto: "Ver el mapa de fuentes →", onclick: () => ir("mapa") }),
    );
    return h("section", { "aria-labelledby": "t-entrevista" },
      cabecera("1 · Entrevista", "Una conversación, no una lista de conexiones.",
        `${DATOS.persona.nombre} · ${DATOS.persona.rol}. Una pregunta a la vez.`, progresoEntrevista(total)),
      hilo,
      h("div", { clase: "entrada", "aria-hidden": "true" }, h("span", { texto: "Responde por voz o escribe aquí…" })),
      acciones,
    );
  }

  /* ---------- 02 · Mapa ---------- */
  function listaFuentes() {
    return h("ul", { clase: "fuentes-lista", "aria-label": "Fuentes conectadas" },
      DATOS.fuentes.map((f) => h("li", { clase: f.estado === "vacio" ? "vacio" : "" },
        h("p", { clase: "nombre" }, h("span", { clase: "punto" }), f.nombre),
        h("p", { clase: "detalle", texto: f.detalle }),
      )));
  }

  function tablaMapa() {
    const fila = (m) => h("tr", {},
      h("td", { texto: m.tema }), h("td", { texto: m.donde }), h("td", { texto: m.doc }),
      h("td", {}, insignia(m.riesgo, m.riesgo)));
    return h("div", { clase: "tabla-envoltura" },
      h("table", {},
        h("caption", { texto: "El riesgo mide qué pasa si Diego no está." }),
        h("thead", {}, h("tr", {}, ["Tema", "Dónde vive hoy", "¿Documentado?", "Riesgo"].map((t) => h("th", { scope: "col", texto: t })))),
        h("tbody", {}, DATOS.mapa.map(fila)),
      ));
  }

  function iniciarGrabacion(indice) {
    estado.grabando = indice;
    renderizar();
    let segundos = 0;
    const reloj = document.getElementById("reloj");
    temporizador = setInterval(() => {
      segundos += 1;
      if (reloj) reloj.textContent = `Grabando 0:0${segundos}`;
      if (segundos >= SEGUNDOS_GRABACION) {
        clearInterval(temporizador);
        estado.capturadas.push(indice);
        estado.grabando = null;
        anotar(`Nota de voz capturada: ${DATOS.capturas[indice]} (simulada)`);
        avisar("Nota guardada con fuente y fecha");
        if (location.hash === "#/mapa") renderizar();
      }
    }, 1000);
  }

  function itemCaptura(tema, indice) {
    const hecha = estado.capturadas.includes(indice);
    const turno = indice === estado.capturadas.length && estado.grabando === null;
    const grabando = estado.grabando === indice;
    let derecha;
    if (hecha) derecha = h("span", { clase: "estado", texto: "Guardada con fuente y fecha" });
    else if (grabando) derecha = h("span", { clase: "grabando", id: "reloj", texto: "Grabando 0:00" });
    else derecha = h("button", { clase: "boton suave", type: "button", "data-foco": `grabar-${indice}`, disabled: !turno, texto: turno ? "Grabar (simulado)" : "Después", onclick: () => iniciarGrabacion(indice) });
    return h("li", { clase: hecha ? "hecha" : "" }, h("span", { texto: tema }), derecha);
  }

  function pantallaMapa() {
    return h("section", { "aria-labelledby": "t-mapa" },
      cabecera("2 · Mapa", "Dónde vive la información, y qué solo sabe Diego.",
        "Hifa cruza sus respuestas con las fuentes conectadas y marca los vacíos de conocimiento."),
      h("div", { clase: "rejilla-mapa" }, listaFuentes(), tablaMapa()),
      h("div", { clase: "tarjeta captura" },
        h("h3", { texto: "Captura sugerida: 3 notas de voz de 5 minutos" }),
        h("p", { clase: "nota", texto: "En orden de riesgo. En este prototipo la grabación es simulada: no usa el micrófono." }),
        h("ol", {}, DATOS.capturas.map(itemCaptura)),
      ),
      navegacion("mapa"),
    );
  }

  /* ---------- 03 · Primer día ---------- */
  function tarjetaHallazgo(hallazgo, indice) {
    return h("article", { clase: "tarjeta hallazgo" },
      h("p", { clase: "num", texto: String(indice + 1).padStart(2, "0") }),
      h("h3", { texto: hallazgo.titulo }),
      h("p", { texto: hallazgo.linea }),
      h("div", { clase: "chips" }, hallazgo.fuentes.map(chip)),
      h("button", {
        clase: "boton primario", type: "button", texto: "Ver",
        "aria-label": `Ver: ${hallazgo.titulo}`,
        onclick: () => ir(hallazgo.destino, indice === 1 ? "costo" : indice === 2 ? "nuevo" : null),
      }),
    );
  }

  function pantallaPrimerDia() {
    return h("section", { "aria-labelledby": "t-primer" },
      cabecera("3 · Primer día", `Buenos días, ${DATOS.persona.nombre.split(" ")[0]}.`,
        `${DATOS.fecha}. En vez de un panel vacío, esto es lo que ya sé de tu área.`,
        h("p", { clase: "plazo" }, "Plazo para avisar a Casa Verde: hoy, 4:00 p. m.")),
      h("div", { clase: "hallazgos" }, DATOS.hallazgos.map(tarjetaHallazgo)),
      navegacion("primer-dia"),
    );
  }

  /* ---------- 04 · Bandeja ---------- */
  const pedidoActual = () => DATOS.pedidos.find((p) => p.id === estado.seleccion);

  function estadoPedido(id) {
    const r = estado.resolucion[id];
    if (r === "enviado") return insignia("Enviado", "bien");
    if (r === "descartado") return insignia("Descartado", "");
    return insignia("Espera tu sí", "medio");
  }

  function listaPedidos() {
    return h("ul", { clase: "lista-pedidos", "aria-label": "Pedidos en riesgo" },
      DATOS.pedidos.map((p) => h("li", {},
        h("button", {
          type: "button", "aria-pressed": String(p.id === estado.seleccion), "data-foco": `pedido-${p.id}`,
          onclick: () => { estado.seleccion = p.id; renderizar(); },
        },
          h("span", { clase: "id", texto: p.id }),
          h("span", { clase: "cliente", texto: p.cliente }),
          h("span", { clase: "resumen", texto: p.resumen }),
          estadoPedido(p.id),
        ))));
  }

  function resolver(pedido, accion) {
    estado.resolucion[pedido.id] = accion;
    estado.editando[pedido.id] = false;
    if (accion === "enviado") {
      anotar(`Diego autorizó la camioneta propia para ${pedido.cliente}`);
      anotar(`Aviso a ${pedido.para} aprobado y enviado (simulado)`);
      avisar("Enviado. Registrado en tu historial");
    } else {
      anotar(`Aviso a ${pedido.para} descartado por Diego`);
      avisar("Descartado. Queda en el historial");
    }
    estado.foco = "resuelto";
    renderizar();
  }

  function cuerpoBorrador(pedido) {
    const texto = estado.borrador[pedido.id] ?? pedido.borrador;
    if (!estado.editando[pedido.id]) return h("div", { clase: "correo-cuerpo", texto });
    const caja = h("textarea", { clase: "correo-cuerpo", "aria-label": "Editar el borrador" });
    caja.value = texto;
    caja.addEventListener("input", () => { estado.borrador[pedido.id] = caja.value; });
    return caja;
  }

  function accionesPedido(pedido) {
    const resuelto = estado.resolucion[pedido.id];
    if (resuelto) {
      return h("p", { clase: `resuelto${resuelto === "descartado" ? " descartado" : ""}`, id: "resuelto", tabindex: "-1",
        texto: resuelto === "enviado" ? "Enviado. Registrado en tu historial." : "Descartado. Queda en el historial." });
    }
    const editando = estado.editando[pedido.id];
    return h("div", { clase: "acciones" },
      h("button", { clase: "boton", type: "button", "data-foco": "descartar", texto: "Descartar", onclick: () => resolver(pedido, "descartado") }),
      h("button", {
        clase: "boton suave", type: "button", "data-foco": "corregir", texto: editando ? "Guardar corrección" : "Corregir",
        onclick: () => {
          if (editando) { anotar(`Diego corrigió el borrador de ${pedido.id}`); avisar("Corrección guardada"); }
          estado.editando[pedido.id] = !editando;
          renderizar();
        },
      }),
      h("button", { clase: "boton primario derecha", type: "button", "data-foco": "enviar", disabled: editando, texto: "Enviar", onclick: () => resolver(pedido, "enviado") }),
    );
  }

  function detallePedido(p) {
    return h("article", { clase: "tarjeta detalle" },
      h("h2", { texto: `${p.id} · ${p.cliente}` }),
      h("p", { clase: "meta", texto: p.resumen }),
      h("p", { clase: "plazo separado", texto: `Plazo para avisar: ${p.plazo}` }),
      h("div", { clase: "bloque" }, h("h3", { texto: "Qué encontré" }), h("p", { texto: p.cuerpo })),
      h("div", { clase: "bloque" }, h("h3", { texto: "Opción propuesta" }),
        h("div", { clase: "opcion" }, h("p", { texto: p.opcion }), h("small", { texto: p.requiere }))),
      h("div", { clase: "bloque" }, h("h3", { texto: "Borrador en tu voz" }),
        h("div", { clase: "correo" },
          h("div", { clase: "correo-cabecera" }, "Para: ", h("strong", { texto: p.para })),
          cuerpoBorrador(p))),
      h("div", { clase: "bloque" }, h("h3", { texto: "De dónde salió" }),
        h("ul", { clase: "origen" }, p.fuentes.map((f) => h("li", {}, chip(f.archivo), f.detalle)))),
      accionesPedido(p),
    );
  }

  function pantallaBandeja() {
    return h("section", { "aria-labelledby": "t-bandeja" },
      cabecera("4 · Bandeja", "Entregas en riesgo. Nada sale sin tu sí.",
        "Hifa cruzó el Excel, los chats, el inventario y el procedimiento. Tú apruebas, corriges o descartas."),
      h("div", { clase: "rejilla-bandeja" }, listaPedidos(), detallePedido(pedidoActual())),
      navegacion("bandeja"),
    );
  }

  /* ---------- 05 · Permisos y casos 2 y 3 ---------- */
  function tablaPermisos() {
    const fila = (p) => h("tr", {}, h("td", {}, h("strong", { texto: p.area }), h("br"), h("span", { clase: "nota", texto: p.agente })),
      h("td", { texto: p.ve }), h("td", { texto: p.noVe }));
    return h("div", { clase: "tabla-envoltura" },
      h("table", {},
        h("caption", { texto: "Qué comparte operaciones con cada área. Cada acceso queda en el registro." }),
        h("thead", {}, h("tr", {}, ["Área", "Ve", "No ve"].map((t) => h("th", { scope: "col", texto: t })))),
        h("tbody", {}, DATOS.permisos.map(fila))));
  }

  function tarjetaCosto() {
    const c = DATOS.costo;
    return h("article", { clase: "tarjeta", id: "costo", tabindex: "-1" },
      h("p", { clase: "kicker", texto: "Caso 2 · proveedor" }),
      h("h3", { texto: c.titulo }),
      h("dl", { clase: "cifras" }, c.lineas.map(([k, v]) => h("div", {}, h("dt", { texto: k }), h("dd", { texto: v })))),
      h("p", { clase: "nota", texto: c.nota }),
      h("div", { clase: "chips" }, chip(c.fuente)),
      estado.compartido
        ? h("p", { clase: "resuelto", texto: "Compartido con Finanzas. Registrado." })
        : h("div", { clase: "acciones" }, h("button", {
          clase: "boton primario", type: "button", "data-foco": "compartir", texto: "Compartir con Finanzas",
          onclick: () => { estado.compartido = true; anotar("Costo de proveedor compartido con Finanzas (Reishi)"); avisar("Compartido con Finanzas. Registrado"); renderizar(); },
        })),
    );
  }

  function tarjetaNuevo() {
    const n = DATOS.nuevo;
    return h("article", { clase: "tarjeta", id: "nuevo", tabindex: "-1" },
      h("p", { clase: "kicker", texto: "Caso 3 · persona nueva" }),
      h("h3", { texto: "Pregunta en bodega" }),
      h("div", { clase: "chat" },
        h("p", { clase: "burbuja usuario-b", texto: n.pregunta }),
        h("p", { clase: "burbuja hifa-b" }, n.respuesta, h("span", { clase: "aviso-conflicto", texto: n.conflicto })),
        h("p", { clase: "burbuja hifa-b falta", texto: n.faltante })),
      estado.notaPedida
        ? h("p", { clase: "resuelto", texto: "Solicitud enviada a Diego. Registrada." })
        : h("div", { clase: "acciones" }, h("button", {
          clase: "boton suave", type: "button", "data-foco": "pedir-nota", texto: "Pedirle a Diego una nota de voz",
          onclick: () => { estado.notaPedida = true; anotar("Solicitud a Diego: nota de voz de 5 minutos con el teléfono de bodega"); avisar("Solicitud registrada"); renderizar(); },
        })),
    );
  }

  function tarjetaRegistro() {
    const vacio = estado.registro.length === 0;
    return h("article", { clase: "tarjeta registro" },
      h("h3", { texto: "Registro de lo que hizo Hifa y de lo que aprobaste" }),
      vacio
        ? h("p", { clase: "vacio-registro", texto: "Aún no hay acciones. Aprueba un aviso en la Bandeja o comparte el costo con Finanzas." })
        : h("ol", {}, estado.registro.map((r) => h("li", {}, h("span", { clase: "hora", texto: r.hora }), h("span", { texto: r.texto })))),
    );
  }

  function pantallaPermisos() {
    return h("section", { "aria-labelledby": "t-permisos" },
      cabecera("5 · Permisos", "Lo que aprende un área lo sabe la otra, con permisos claros.",
        "Antes de compartir, Diego decide qué ve cada área."),
      tablaPermisos(),
      h("div", { clase: "rejilla-doble" }, tarjetaCosto(), tarjetaNuevo()),
      tarjetaRegistro(),
      navegacion("permisos"),
    );
  }

  /* ---------- Enrutado ---------- */
  const PANTALLAS = {
    entrevista: pantallaEntrevista,
    mapa: pantallaMapa,
    "primer-dia": pantallaPrimerDia,
    bandeja: pantallaBandeja,
    permisos: pantallaPermisos,
  };

  function rutaActual() {
    const id = location.hash.replace(/^#\//, "");
    return PANTALLAS[id] ? id : RUTA_INICIAL;
  }

  function dibujarNav(idActual) {
    const nav = document.getElementById("nav");
    nav.replaceChildren(...RUTAS.map((r) => h("a", {
      href: `#/${r.id}`, "aria-current": r.id === idActual ? "page" : false,
    }, h("span", { clase: "paso", texto: r.paso }), r.titulo)));
  }

  /* nueva: cambio de pantalla (vuelve arriba y enfoca el contenido). inicial: primera carga (no roba el foco).
     Sin opciones es una actualización de estado: conserva el scroll y devuelve el foco al mismo control. */
  function renderizar({ nueva = false, inicial = false } = {}) {
    clearInterval(temporizador);
    const id = rutaActual();
    if (id !== "mapa") estado.grabando = null;
    const principal = document.getElementById("contenido");
    const enfocado = document.activeElement?.getAttribute?.("data-foco") ?? null;
    principal.replaceChildren(PANTALLAS[id]());
    principal.querySelector("h1")?.setAttribute("id", `t-${id === "primer-dia" ? "primer" : id}`);
    dibujarNav(id);
    document.title = `${RUTAS.find((r) => r.id === id).titulo} · Hifa`;
    const destino = estado.foco ? document.getElementById(estado.foco) : null;
    if (destino) {
      destino.scrollIntoView({ block: "center" });
      destino.focus({ preventScroll: true });
      estado.foco = null;
    } else if (nueva && !inicial) {
      window.scrollTo(0, 0);
      principal.focus({ preventScroll: true });
    } else if (enfocado) {
      principal.querySelector(`[data-foco="${CSS.escape(enfocado)}"]`)?.focus({ preventScroll: true });
    }
  }

  window.addEventListener("hashchange", () => renderizar({ nueva: true }));
  renderizar({ nueva: true, inicial: true });
})();
