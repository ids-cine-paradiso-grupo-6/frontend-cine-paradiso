// Menú hamburguesa: abre y cierra el menú (links + sucursal) en pantallas chicas
document.getElementById("btn-menu").addEventListener("click", () => {
    document.getElementById("menu").classList.toggle("abierto");
});
const popupLogin = document.getElementById("popup-login");

document.getElementById("btn-login").addEventListener("click", () => {
    popupLogin.showModal(); 
});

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

// olvide mi contraseña: muestro recuperar y escondo el mensaje verde por si quedo de antes
const mensajeRecuperar = document.getElementById("mensaje-recuperar");

document.querySelectorAll(".ir-recuperar").forEach((boton) => {
    boton.addEventListener("click", () => {
        popupLogin.classList.add("recuperar");
        mensajeRecuperar.hidden = true;
    });
});

// el submit solo salta si el mail es valido, asi que aca muestro el mensaje verde
document.getElementById("form-recuperar").addEventListener("submit", () => {
    mensajeRecuperar.hidden = false;
});

// cuando cierro el popup lo vuelvo al login asi no abre en recuperar
popupLogin.addEventListener("close", () => popupLogin.classList.remove("recuperar"));

document.querySelectorAll(".ver-clave").forEach((boton) => {
    boton.addEventListener("click", () => {
        const input = boton.parentElement.querySelector("input");
        input.type = input.type === "password" ? "text" : "password";
    });
});

// por ahora no hay back, asi que freno el submit de los forms para que no se recargue la pagina
document.querySelectorAll(".formulario").forEach((form) => {
    form.addEventListener("submit", (e) => e.preventDefault());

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