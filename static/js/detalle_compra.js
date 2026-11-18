document.addEventListener("DOMContentLoaded", function () {
    const botonCancelar = document.getElementById("boton-cancelar");
    if (!botonCancelar) {
        return;
    }

    botonCancelar.addEventListener("click", async function (evento) {
        const id = evento.currentTarget.dataset.id;
        if (!confirm("¿Seguro que querés cancelar la compra?")) {
            return;
        }

        const respuesta = await fetch(`/mis-compras/${id}/cancelar`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ estado: "cancelada" })
        });

        const data = await respuesta.json();
        if (respuesta.ok) {
            window.location.reload();
        } else {
            alert(data.error || "No se pudo cancelar");
        }
    });
});