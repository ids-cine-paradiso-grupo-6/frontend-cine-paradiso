// Muestra u oculta la contraseña cuando se toca el ojo.
// No hace ningún pedido al backend: solo cambia el tipo del campo (password <-> text).
//
// Todo está dentro de una función para no dejar variables globales.

function iniciarBotonVerClave() {
    var campoClave = document.getElementById("clave");
    var boton = document.getElementById("boton-ver-clave");
    var iconoOjo = document.getElementById("icono-ojo");

    boton.addEventListener("click", function () {
        var estaOculta = campoClave.type === "password";

        if (estaOculta) {
            campoClave.type = "text";
            iconoOjo.src = boton.dataset.iconoOcultar;   // ojo tachado
            boton.setAttribute("aria-label", "Ocultar contraseña");
        } else {
            campoClave.type = "password";
            iconoOjo.src = boton.dataset.iconoVer;       // ojo abierto
            boton.setAttribute("aria-label", "Mostrar contraseña");
        }
    });
}

iniciarBotonVerClave();