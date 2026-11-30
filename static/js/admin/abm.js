document.addEventListener("DOMContentLoaded", () => {
    const btnAbrir = document.getElementById("btn-abrir-imdb");
    const modalImdb = document.getElementById("modal-imdb");
    const btnCerrar = document.getElementById("btn-cerrar-modal");
    const inputBuscar = document.getElementById("input-imdb-modal");

    if (btnAbrir && modalImdb) {
        btnAbrir.addEventListener("click", (e) => {
            e.preventDefault();
            modalImdb.style.display = "flex";
            if (inputBuscar) inputBuscar.focus();
        });
    }

    if (btnCerrar && modalImdb) {
        btnCerrar.addEventListener("click", () => {
            modalImdb.style.display = "none";
        });
    }
});

function iniciar_confirmaciones() {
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

iniciar_confirmaciones();