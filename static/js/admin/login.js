// Muestra u oculta la contraseña cuando se toca el ojo.
// No hace ningún pedido al backend: solo cambia el tipo del campo (password <-> text).
//
// Todo está dentro de una función para no dejar variables globales.

function iniciar_boton_ver_clave() {
    var campo_clave = document.getElementById("clave");
    var boton = document.getElementById("boton-ver-clave");
    var icono_ojo = document.getElementById("icono-ojo");

    boton.addEventListener("click", function () {
        var esta_oculta = campo_clave.type === "password";

        if (esta_oculta) {
            campo_clave.type = "text";
            icono_ojo.src = boton.getAttribute("data-icono-ocultar");   // ojo tachado
            boton.setAttribute("aria-label", "Ocultar contraseña");
        } else {
            campo_clave.type = "password";
            icono_ojo.src = boton.getAttribute("data-icono-ver");       // ojo abierto
            boton.setAttribute("aria-label", "Mostrar contraseña");
        }
    });
}

iniciar_boton_ver_clave();