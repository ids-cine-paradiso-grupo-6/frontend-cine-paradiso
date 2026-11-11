// Menú hamburguesa: abre y cierra el menú (links + sucursal) en pantallas chicas
document.getElementById("btn-menu").addEventListener("click", () => {
    document.getElementById("menu").classList.toggle("abierto");
});
const popupLogin = document.getElementById("popup-login");

// si ya hay sesion el boton es un link al perfil y no existe btn-login
const btnLogin = document.getElementById("btn-login");
if (btnLogin) {
    btnLogin.addEventListener("click", () => popupLogin.showModal());
}

// si flask me devolvio al popup (clave mal, registro ok, etc) lo abro solo
if (popupLogin.dataset.abrir) {
    popupLogin.showModal();
}

document.getElementById("btn-cerrar-login").addEventListener("click", () => {
    popupLogin.close();
});

document.getElementById("btn-cruz-login").addEventListener("click", () => {
    popupLogin.close();
});

// le pongo o saco la clase registro al popup y el css se encarga de mostrar cada panel
document.querySelectorAll(".ir-registro").forEach((boton) => {
    boton.addEventListener("click", () => popupLogin.classList.add("registro"));
});

document.querySelectorAll(".ir-login").forEach((boton) => {
    boton.addEventListener("click", () => popupLogin.classList.remove("registro", "recuperar"));
});

// olvide mi contraseña: muestro el panel de recuperar
document.querySelectorAll(".ir-recuperar").forEach((boton) => {
    boton.addEventListener("click", () => popupLogin.classList.add("recuperar"));
});

// cuando cierro el popup lo vuelvo al login asi no abre en recuperar
popupLogin.addEventListener("close", () => popupLogin.classList.remove("recuperar"));

document.querySelectorAll(".ver-clave").forEach((boton) => {
    boton.addEventListener("click", () => {
        const input = boton.parentElement.querySelector("input");
        input.type = input.type === "password" ? "text" : "password";
    });
});

// alternar tabs en la home (Cartelera / Próximos)
document.querySelectorAll(".tab-home").forEach((tab) => {
    tab.addEventListener("click", () => {
        // Sacar clase 'activo' de todos los tabs y contenidos
        document.querySelectorAll(".tab-home").forEach((t) => t.classList.remove("activo"));
        document.querySelectorAll(".contenido-tab").forEach((c) => c.classList.remove("activo"));

        // Activar el tab clickeado y su panel correspondiente
        tab.classList.add("activo");
        const targetId = tab.getAttribute("data-target");
        document.getElementById(targetId).classList.add("activo");
    });
});

// popup de info de la peli: los datos ya vienen en el html, aca solo lo abro y lo cierro
document.querySelectorAll("[data-popup]").forEach((boton) => {
    boton.addEventListener("click", () => document.getElementById(boton.dataset.popup).showModal());
});

document.querySelectorAll(".cerrar-popup").forEach((boton) => {
    boton.addEventListener("click", () => boton.closest("dialog").close());
});

// si clickean afuera del popup (en el fondo oscuro) lo cierro
document.querySelectorAll(".popup-pelicula").forEach((popup) => {
    popup.addEventListener("click", (e) => {
        if (e.target === popup) {
            popup.close();
        }
    });
});
