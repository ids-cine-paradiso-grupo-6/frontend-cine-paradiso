// Pide confirmación antes de enviar los formularios que tienen data-confirmar
// (por ejemplo el botón "Eliminar"). No hace ningún pedido al backend:
// solo muestra un cuadro de confirmación del navegador.
//
// Todo está dentro de una función para no dejar variables globales.

function iniciarConfirmaciones() {
    var formularios = document.querySelectorAll("form[data-confirmar]");

    formularios.forEach(function (formulario) {
        formulario.addEventListener("submit", function (evento) {
            var mensaje = formulario.dataset.confirmar;

            // Si el usuario aprieta "Cancelar", no se envía el formulario.
            if (!confirm(mensaje)) {
                evento.preventDefault();
            }
        });
    });
}

iniciarConfirmaciones();