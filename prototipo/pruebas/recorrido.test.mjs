// Pruebas del prototipo: ejecutan datos.js y app.js en un DOM simulado (jsdom) y hacen clic en todo.
// Ejecutar:  cd prototipo/pruebas && npm install && npm test
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import vm from "node:vm";
import assert from "node:assert/strict";
import { fileURLToPath } from "node:url";
import { JSDOM } from "jsdom";

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const leer = (...partes) => fs.readFileSync(path.join(RAIZ, ...partes), "utf8");
const HTML = leer("index.html");
const DATOS_JS = leer("datos.js");
const APP_JS = leer("app.js");
const esperar = (ms = 25) => new Promise((resolver) => setTimeout(resolver, ms));

async function abrir(hash = "#/entrevista") {
  const dom = new JSDOM(HTML, { url: `http://localhost/index.html${hash}`, runScripts: "outside-only", pretendToBeVisual: true });
  const { window } = dom;
  window.scrollTo = () => {};
  window.Element.prototype.scrollIntoView = () => {};
  window.CSS = { escape: (texto) => texto };
  window.setInterval = (funcion) => setInterval(funcion, 5); // la grabación simulada dura 3 ticks
  window.clearInterval = (id) => clearInterval(id);
  const contexto = dom.getInternalVMContext();
  new vm.Script(DATOS_JS).runInContext(contexto);
  new vm.Script(APP_JS).runInContext(contexto);
  return window;
}

const texto = (w) => w.document.getElementById("contenido").textContent;
const boton = (w, fragmento) => [...w.document.querySelectorAll("button")].find((b) => b.textContent.includes(fragmento));
const clic = async (w, fragmento) => {
  const b = boton(w, fragmento);
  assert.ok(b, `no hay botón con «${fragmento}»`);
  b.click();
  await esperar();
};
const ir = async (w, ruta) => { w.location.hash = `#/${ruta}`; await esperar(); };

test("la pantalla inicial es la entrevista y el menú marca la pantalla actual", async () => {
  const w = await abrir("");
  assert.match(w.document.querySelector("h1").textContent, /conversación/);
  const enlaces = [...w.document.querySelectorAll("#nav a")];
  assert.equal(enlaces.length, 5);
  assert.equal(enlaces.filter((a) => a.getAttribute("aria-current") === "page").length, 1);
  assert.equal(enlaces[0].getAttribute("aria-current"), "page");
});

test("la entrevista revela una pregunta por clic hasta cinco y luego lleva al mapa", async () => {
  const w = await abrir();
  assert.equal(w.document.querySelectorAll(".hilo > li").length, 1);
  for (let esperado = 2; esperado <= 5; esperado++) {
    await clic(w, "Siguiente pregunta");
    assert.equal(w.document.querySelectorAll(".hilo > li").length, esperado);
  }
  assert.equal(w.document.querySelector("[role=progressbar]").getAttribute("aria-valuenow"), "5");
  assert.ok(!boton(w, "Siguiente pregunta"), "ya no debe haber más preguntas");
  await clic(w, "Ver el mapa");
  assert.equal(w.location.hash, "#/mapa");
});

test("el mapa muestra 6 temas, 3 de riesgo alto, y la grabación simulada se completa", async () => {
  const w = await abrir("#/mapa");
  assert.equal(w.document.querySelectorAll("tbody tr").length, 6);
  assert.equal(w.document.querySelectorAll(".insignia.alto").length, 3);
  assert.ok(boton(w, "Grabar (simulado)"));
  await clic(w, "Grabar (simulado)");
  assert.match(texto(w), /Grabando/);
  await esperar(120);
  assert.match(texto(w), /Guardada con fuente y fecha/);
  assert.ok(boton(w, "Grabar (simulado)"), "la siguiente captura queda disponible");
});

test("el primer día tiene tres hallazgos con fuente y el primero lleva a la bandeja", async () => {
  const w = await abrir("#/primer-dia");
  assert.equal(w.document.querySelectorAll(".hallazgo").length, 3);
  for (const tarjeta of w.document.querySelectorAll(".hallazgo")) assert.ok(tarjeta.querySelector(".chip"), "cada hallazgo cita una fuente");
  w.document.querySelector(".hallazgo button").click();
  await esperar();
  assert.equal(w.location.hash, "#/bandeja");
});

test("en la bandeja se puede enviar un aviso y descartar otro, y todo queda en el registro", async () => {
  const w = await abrir("#/bandeja");
  assert.match(texto(w), /P-1041 · Hotel Casa Verde/);
  await clic(w, "Enviar");
  assert.match(texto(w), /Enviado\. Registrado en tu historial/);
  assert.equal(w.document.getElementById("aviso").textContent, "Enviado. Registrado en tu historial");
  await clic(w, "P-1042");
  assert.match(texto(w), /P-1042 · Restaurante Brasa/);
  await clic(w, "Descartar");
  assert.match(texto(w), /Descartado\. Queda en el historial/);
  await ir(w, "permisos");
  const registro = [...w.document.querySelectorAll(".registro li")].map((li) => li.textContent);
  assert.equal(registro.length, 3);
  assert.match(registro[0], /^7:41 a\. m\..*autorizó la camioneta propia/);
  assert.match(registro[1], /enviado \(simulado\)/);
  assert.match(registro[2], /descartado/);
});

test("corregir abre un editor, guarda el cambio y bloquea Enviar mientras se edita", async () => {
  const w = await abrir("#/bandeja");
  await clic(w, "Corregir");
  const caja = w.document.querySelector("textarea");
  assert.ok(caja, "debe aparecer el editor");
  assert.equal(boton(w, "Enviar").disabled, true);
  caja.value = "Texto corregido por Diego.";
  caja.dispatchEvent(new w.Event("input", { bubbles: true }));
  await clic(w, "Guardar corrección");
  assert.match(texto(w), /Texto corregido por Diego\./);
  assert.equal(boton(w, "Enviar").disabled, false);
});

test("en permisos se comparte el costo y se pide la nota de voz, una sola vez cada uno", async () => {
  const w = await abrir("#/permisos");
  assert.match(texto(w), /Aún no hay acciones/);
  await clic(w, "Compartir con Finanzas");
  assert.match(texto(w), /Compartido con Finanzas\. Registrado\./);
  assert.ok(!boton(w, "Compartir con Finanzas"));
  await clic(w, "Pedirle a Diego una nota de voz");
  assert.match(texto(w), /Solicitud enviada a Diego/);
  assert.equal(w.document.querySelectorAll(".registro li").length, 2);
});

test("el estado se conserva al navegar entre pantallas", async () => {
  const w = await abrir("#/bandeja");
  await clic(w, "Enviar");
  await ir(w, "mapa");
  await ir(w, "bandeja");
  assert.match(texto(w), /Enviado\. Registrado en tu historial/);
});

test("una ruta desconocida cae en la entrevista", async () => {
  const w = await abrir("#/no-existe");
  assert.match(w.document.querySelector("h1").textContent, /conversación/);
});

test("las cifras del prototipo coinciden con los datos de ../datos", () => {
  const filas = leer("..", "datos", "costos_proveedores.csv").trim().split("\n").slice(1).map((l) => l.split(","));
  const [, , actual, nuevo, , volumen, venta] = filas.find((f) => f[1] === "harina panadera").map((v, i) => (i >= 2 && v ? Number(v) : v));
  assert.equal(Math.round(actual * 1.08), nuevo);
  assert.equal((nuevo - actual) * volumen, 1_176_000);
  const formato = (n) => n.toFixed(2).replace(".", ",");
  const margen = (precio) => ((venta - precio) / venta) * 100;
  assert.equal(formato(margen(actual)), "20,97");
  assert.equal(formato(margen(nuevo)), "14,65");

  const dom = new JSDOM("", { runScripts: "outside-only" });
  new vm.Script(DATOS_JS).runInContext(dom.getInternalVMContext());
  const todo = JSON.stringify(dom.window.eval("DATOS"));
  for (const cifra of ["$1.176.000", "20,97 %", "14,65 %", "$2.450", "$2.646", "12 kg", "120 kg", "80 kg", "18 kg"]) {
    assert.ok(todo.includes(cifra), `falta la cifra ${cifra} en datos.js`);
  }
});

test("el código no inserta HTML ni usa estilos o manejadores en línea", () => {
  assert.ok(!/innerHTML|outerHTML|insertAdjacentHTML|document\.write/.test(APP_JS), "usa solo textContent y nodos");
  assert.ok(!/\sstyle=|\sonclick=/.test(HTML), "el HTML no debe llevar style= ni onclick=");
  assert.ok(!/<script>[^<]/.test(HTML), "no debe haber scripts en línea");
});
