document.addEventListener("DOMContentLoaded", () => {
    const btnAbrir = document.getElementById("btn-abrir-imdb");
    const modalImdb = document.getElementById("modal-imdb");
    const btnCerrar = document.getElementById("btn-cerrar-modal");
    const btnAceptar = document.getElementById("btn-aceptar-imdb");
    const inputBuscar = document.getElementById("input-imdb-modal");
    const errorModal = document.getElementById("error-imdb-modal");

    function mostrarErrorModal(mensaje) {
        if (!errorModal) return;
        errorModal.textContent = mensaje;
        errorModal.style.display = mensaje ? "block" : "none";
    }
    
    // Abrir modal al hacer clic en "Código IMDb"
    if (btnAbrir && modalImdb) {
        btnAbrir.addEventListener("click", (e) => {
            e.preventDefault();
            mostrarErrorModal("");
            modalImdb.style.display = "flex";
            if (inputBuscar) inputBuscar.focus();
        });
    }

    if (btnCerrar && modalImdb) {
        btnCerrar.addEventListener("click", () => {
            modalImdb.style.display = "none";
        });
    }

    if (inputBuscar) {
        inputBuscar.addEventListener("keydown", (e) => {
            if (e.key === "Enter") {
                e.preventDefault();
                if (btnAceptar) btnAceptar.click();
            }
        });
    }

    if (btnAceptar) {
        btnAceptar.addEventListener("click", async () => {
            const busqueda = (inputBuscar?.value || "").trim();
            if (!busqueda) {
                mostrarErrorModal("Ingresá un titulo o un código de IMDb.");
                return;
            }

            mostrarErrorModal("");
            btnAceptar.disabled = true;
            btnAceptar.textContent = "Importando...";

            try {
                const resp = await fetch("/admin/peliculas/importar", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ busqueda }),
                });
                const data = await resp.json();

                if (!resp.ok) {
                    mostrarErrorModal(data.error || "No se pudo importar la película.");
                    return;
                }
                window.location.href = "/admin/peliculas";
            } catch (err) {
                mostrarErrorModal("Error de conexión al intentar importar.");
            } finally {
                btnAceptar.disabled = false;
                btnAceptar.textContent = "Importar";
            }
        });
    }
});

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