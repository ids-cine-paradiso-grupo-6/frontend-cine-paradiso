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
