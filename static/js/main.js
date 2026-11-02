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
    boton.addEventListener("click", () => popupLogin.classList.remove("registro"));
});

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
