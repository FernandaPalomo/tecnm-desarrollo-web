"use strict";

// SPA sin frameworks: HTML + CSS + JavaScript vanilla con fetch.
// El token vive en sessionStorage: se borra al cerrar la pestaña, pero un XSS
// podría leerlo. Por eso todo dato del servidor se pinta con textContent
// (nunca con innerHTML) y la API sanitiza entradas (Hito 3).

const API = "/api";
const CLAVE_TOKEN = "token";
const CLAVE_USUARIO = "usuario";
const moneda = new Intl.NumberFormat("es-MX", { style: "currency", currency: "MXN" });
const $ = (selector) => document.querySelector(selector);
const estado = { categorias: [], categoria: null };

const token = () => sessionStorage.getItem(CLAVE_TOKEN);

/* ---------- Cliente de la API ---------- */

class ErrorApi extends Error {
  constructor(status, cuerpo) {
    super(cuerpo?.error?.mensaje || `Error ${status}`);
    this.status = status;
    this.codigo = cuerpo?.error?.codigo || "";
    this.detalles = cuerpo?.error?.detalles || [];
  }
}

async function api(ruta, { metodo = "GET", cuerpo, auth = true } = {}) {
  const headers = {};
  if (cuerpo !== undefined) headers["Content-Type"] = "application/json";
  if (auth && token()) headers["Authorization"] = `Bearer ${token()}`;
  const respuesta = await fetch(API + ruta, {
    method: metodo,
    headers,
    body: cuerpo !== undefined ? JSON.stringify(cuerpo) : undefined,
  });
  if (respuesta.status === 204) return null;
  let datos = null;
  try {
    datos = await respuesta.json();
  } catch {
    datos = null;
  }
  if (!respuesta.ok) throw new ErrorApi(respuesta.status, datos);
  return datos;
}

/* ---------- Avisos y errores ---------- */

function aviso(texto, tipo = "ok") {
  const nodo = $("#aviso");
  nodo.textContent = texto;
  nodo.className = tipo;
  nodo.hidden = false;
}

function limpiarAviso() {
  $("#aviso").hidden = true;
}

function mensajeDe(e) {
  switch (e.status) {
    case 401: return "Usuario o contraseña incorrectos (401).";
    case 403: return "No tienes permiso para ver o cambiar este recurso (403).";
    case 404: return "No se encontró lo que buscas (404).";
    case 409: return "Ese usuario ya existe. Elige otro nombre o inicia sesión (409).";
    case 422: {
      const detalles = e.detalles.map((d) => (d.campo ? `${d.campo}: ${d.mensaje}` : d.mensaje));
      return `Revisa los datos (422). ${detalles.join("; ")}`;
    }
    default: return `El servidor no pudo completar la acción (${e.status}). Intenta de nuevo.`;
  }
}

function manejar(e) {
  if (e instanceof ErrorApi && e.status === 401 && token()) {
    // Había sesión y el servidor ya no la acepta: token vencido o alterado.
    cerrarSesion("Tu sesión no es válida o ya venció (401). Inicia sesión de nuevo.");
    return;
  }
  aviso(e instanceof ErrorApi ? mensajeDe(e) : "No se pudo conectar con el servidor. Revisa tu conexión.", "error");
}

/* ---------- Utilidades de DOM ---------- */

function el(etiqueta, atributos = {}, ...hijos) {
  const nodo = document.createElement(etiqueta);
  for (const [clave, valor] of Object.entries(atributos)) {
    if (clave === "class") nodo.className = valor;
    else if (clave.startsWith("on")) nodo.addEventListener(clave.slice(2), valor);
    else nodo.setAttribute(clave, valor);
  }
  nodo.append(...hijos); // los strings se insertan como texto, no como HTML
  return nodo;
}

function confirmar(texto) {
  const dialogo = $("#dialogo");
  $("#dialogo-texto").textContent = texto;
  dialogo.returnValue = "";
  dialogo.showModal();
  return new Promise((resolver) =>
    dialogo.addEventListener("close", () => resolver(dialogo.returnValue === "si"), { once: true })
  );
}

const hoy = () => new Date().toLocaleDateString("sv-SE"); // AAAA-MM-DD en hora local

/* ---------- Sesión ---------- */

function mostrarVista(nombre) {
  $("#vista-login").hidden = nombre !== "login";
  $("#vista-app").hidden = nombre !== "app";
  $("#sesion").hidden = nombre !== "app";
}

function cerrarSesion(mensaje) {
  sessionStorage.removeItem(CLAVE_TOKEN);
  sessionStorage.removeItem(CLAVE_USUARIO);
  estado.categorias = [];
  estado.categoria = null;
  $("#panel-gastos").hidden = true;
  mostrarVista("login");
  if (mensaje) aviso(mensaje, "error");
  else limpiarAviso();
}

async function entrar() {
  $("#usuario-actual").textContent = sessionStorage.getItem(CLAVE_USUARIO) || "";
  mostrarVista("app");
  await cargarCategorias();
}

/* ---------- Categorías ---------- */

async function cargarCategorias() {
  const datos = await api("/categorias");
  estado.categorias = datos.categorias;
  pintarCategorias();
}

function pintarCategorias() {
  const lista = $("#lista-categorias");
  lista.replaceChildren();
  if (estado.categorias.length === 0) {
    lista.append(el("li", { class: "vacio" }, "Aún no tienes categorías. Crea la primera abajo."));
    return;
  }
  for (const categoria of estado.categorias) {
    const activa = estado.categoria?.id === categoria.id;
    lista.append(
      el("li", {},
        el("button", {
          type: "button",
          class: "categoria",
          "aria-current": String(activa),
          onclick: () => seleccionar(categoria),
        },
        el("span", {}, categoria.nombre),
        el("span", { class: "monto" }, moneda.format(categoria.total))))
    );
  }
}

async function seleccionar(categoria) {
  limpiarAviso();
  estado.categoria = categoria;
  pintarCategorias();
  try {
    await cargarGastos();
  } catch (e) {
    manejar(e);
  }
}

/* ---------- Gastos ---------- */

async function cargarGastos() {
  const categoria = estado.categoria;
  if (!categoria) return;
  const mes = $("#filtro-mes").value;
  const consulta = mes ? `?mes=${encodeURIComponent(mes)}` : "";
  const datos = await api(`/categorias/${categoria.id}/gastos${consulta}`);
  pintarGastos(datos);
}

function pintarGastos(datos) {
  $("#panel-gastos").hidden = false;
  $("#t-gastos").textContent = `Gastos de ${estado.categoria.nombre}`;
  $("#total-gastos").textContent = moneda.format(datos.total);
  const lista = $("#lista-gastos");
  lista.replaceChildren();
  if (datos.gastos.length === 0) {
    lista.append(el("li", { class: "vacio" }, "Sin gastos en este periodo. Registra uno abajo."));
    return;
  }
  for (const gasto of datos.gastos) {
    lista.append(
      el("li", { class: "gasto" },
        el("span", { class: "fecha" }, gasto.fecha),
        el("span", {}, gasto.descripcion || "Sin descripción"),
        el("span", { class: "monto" }, moneda.format(gasto.monto)),
        el("button", { type: "button", class: "secundario", onclick: () => eliminarGasto(gasto) }, "Eliminar"))
    );
  }
}

async function eliminarGasto(gasto) {
  limpiarAviso();
  const confirmado = await confirmar(`¿Eliminar el gasto de ${moneda.format(gasto.monto)} del ${gasto.fecha}?`);
  if (!confirmado) return;
  try {
    await api(`/gastos/${gasto.id}`, { metodo: "DELETE" });
    await Promise.all([cargarGastos(), cargarCategorias()]); // sin recargar la página
    aviso("Gasto eliminado.", "ok");
  } catch (e) {
    manejar(e);
  }
}

/* ---------- Eventos ---------- */

$("#form-login").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  limpiarAviso();
  const datos = { usuario: $("#login-usuario").value, password: $("#login-password").value };
  const accion = evento.submitter?.value ?? "entrar";
  try {
    if (accion === "registro") {
      await api("/registro", { metodo: "POST", cuerpo: datos, auth: false });
      aviso("Cuenta creada. Ahora puedes entrar.", "ok");
      return;
    }
    const respuesta = await api("/token", { metodo: "POST", cuerpo: datos, auth: false });
    sessionStorage.setItem(CLAVE_TOKEN, respuesta.access_token);
    sessionStorage.setItem(CLAVE_USUARIO, datos.usuario.trim());
    $("#form-login").reset();
    await entrar();
  } catch (e) {
    manejar(e);
  }
});

$("#btn-salir").addEventListener("click", () => cerrarSesion());

$("#form-categoria").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  limpiarAviso();
  try {
    const creada = await api("/categorias", { metodo: "POST", cuerpo: { nombre: $("#categoria-nombre").value } });
    $("#form-categoria").reset();
    await cargarCategorias();
    await seleccionar(estado.categorias.find((c) => c.id === creada.id) ?? creada);
    aviso("Categoría creada.", "ok");
  } catch (e) {
    manejar(e);
  }
});

$("#form-abrir").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  limpiarAviso();
  const id = Number($("#abrir-id").value);
  if (!Number.isInteger(id) || id < 1) {
    aviso("Escribe el número de una categoría (por ejemplo, 1).", "error");
    return;
  }
  estado.categoria = estado.categorias.find((c) => c.id === id) ?? { id, nombre: `Categoría ${id}` };
  pintarCategorias();
  try {
    await cargarGastos();
  } catch (e) {
    estado.categoria = null;
    $("#panel-gastos").hidden = true;
    pintarCategorias();
    manejar(e);
  }
});

$("#form-gasto").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  limpiarAviso();
  const cuerpo = {
    monto: Number($("#gasto-monto").value),
    fecha: $("#gasto-fecha").value,
    descripcion: $("#gasto-descripcion").value,
  };
  try {
    await api(`/categorias/${estado.categoria.id}/gastos`, { metodo: "POST", cuerpo });
    $("#gasto-monto").value = "";
    $("#gasto-descripcion").value = "";
    await Promise.all([cargarGastos(), cargarCategorias()]);
    aviso("Gasto guardado.", "ok");
  } catch (e) {
    manejar(e);
  }
});

$("#btn-actualizar").addEventListener("click", async () => {
  limpiarAviso();
  try {
    await Promise.all([cargarGastos(), cargarCategorias()]);
  } catch (e) {
    manejar(e);
  }
});

$("#filtro-mes").addEventListener("change", async () => {
  try {
    await cargarGastos();
  } catch (e) {
    manejar(e);
  }
});

/* ---------- Arranque ---------- */

$("#gasto-fecha").value = hoy();
$("#gasto-fecha").max = hoy();

if (token()) {
  entrar().catch(manejar);
} else {
  mostrarVista("login");
}
