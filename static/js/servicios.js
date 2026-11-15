document.addEventListener("DOMContentLoaded", function () {
    const tabs = document.querySelectorAll(".tab");
    const cards = document.querySelectorAll(".producto-card");
    const resumenServiciosLista = document.getElementById("resumen-servicios");
    const resumenServiciosTotal = document.getElementById("resumen-servicios-total");
    const resumenTotal = document.getElementById("resumen-total");
    const formServicios = document.getElementById("form-servicios");
    const hiddenServicios = document.getElementById("servicios-json");

    // Precio base de las entradas
    const entradasTotalTexto = document.querySelector(".resumen-linea span:last-child");
    let entradasTotal = 0;
    if (entradasTotalTexto) {
        entradasTotal = parseInt(entradasTotalTexto.innerText.replace(/[$.]/g, ""), 10) || 0;
    }

    // Pestañas
    filtrarCategoria("combos");

    for (const tab of tabs) {
        tab.addEventListener("click", function () {
            // Quitar clase activa de todas las pestañas
            for (const t of tabs) {
                t.classList.remove("activa");
            }
            // Activar la pestaña clickeada
            tab.classList.add("activa");

            // Filtrar productos por la categoría del data-attribute
            const categoria = tab.getAttribute("data-categoria");
            filtrarCategoria(categoria);
        });
    }

    function filtrarCategoria(categoria) {
        for (const card of cards) {
            const tipo = card.getAttribute("data-categoria");
            if (tipo === categoria) {
                card.classList.remove("oculto");
            } else {
                card.classList.add("oculto");
            }
        }
    }

    // Controlar cantidad de servicios seleccionados
    for (const card of cards) {
        const btnMenos = card.querySelector(".cantidad-menos");
        const btnMas = card.querySelector(".cantidad-mas");
        const spanValor = card.querySelector(".cantidad-valor");

        btnMas.addEventListener("click", function () {
            let cantidad = parseInt(spanValor.innerText, 10);
            if (cantidad < 10) {
                cantidad = cantidad + 1;
                spanValor.innerText = cantidad;

                if (cantidad > 0) {
                    card.classList.add("seleccionado");
                }
                actualizarResumen();
            }
        });

        btnMenos.addEventListener("click", function () {
            let cantidad = parseInt(spanValor.innerText, 10);
            if (cantidad > 0) {
                cantidad = cantidad - 1;
                spanValor.innerText = cantidad;

                if (cantidad === 0) {
                    card.classList.remove("seleccionado");
                }
                actualizarResumen();
            }
        });
    }

    function formatearPrecio(valor) {
        return valor.toLocaleString("es-AR");
    }
    // Actualizar resumen

    function actualizarResumen() {
        // Limpiar lista de servicios en el resumen
        resumenServiciosLista.innerHTML = "";

        let totalServicios = 0;
        let hayServicios = false;

        for (const card of cards) {
            const cantidad = parseInt(card.querySelector(".cantidad-valor").innerText, 10);
            if (cantidad > 0) {
                hayServicios = true;
                const nombre = card.getAttribute("data-nombre");
                const precio = parseInt(card.getAttribute("data-precio"), 10);
                const subtotal = cantidad * precio;
                totalServicios = totalServicios + subtotal;

                // Agregar servicios seleccionados al resumen
                const li = document.createElement("li");
                li.className = "resumen-servicio-item";

                const spanNombre = document.createElement("span");
                spanNombre.innerText = `${cantidad} × ${nombre}`;

                const spanPrecio = document.createElement("span");
                spanPrecio.innerText = `$${formatearPrecio(subtotal)}`;

                li.appendChild(spanNombre);
                li.appendChild(spanPrecio);
                resumenServiciosLista.appendChild(li);
            }
        }

        // Si no hay servicios, mostrar texto vacío
        if (!hayServicios) {
            const liVacio = document.createElement("li");
            liVacio.className = "resumen-vacio";
            liVacio.innerText = "Ningún servicio seleccionado";
            resumenServiciosLista.appendChild(liVacio);
        }

        // Actualizar total de servicios
        if (resumenServiciosTotal) {
            resumenServiciosTotal.innerText = `$${formatearPrecio(totalServicios)}`;
        }

        // Actualizar total general (entradas + servicios)
        const totalGeneral = entradasTotal + totalServicios;
        if (resumenTotal) {
            resumenTotal.innerText = `$${formatearPrecio(totalGeneral)}`;
        }

        // Serializar servicios al hidden que viaja al backend
        if (hiddenServicios) {
            const servicios = [];
            for (const card of cards) {
                const cantidad = parseInt(card.querySelector(".cantidad-valor").innerText, 10);
                if (cantidad > 0) {
                    const id = parseInt(card.getAttribute("data-id"), 10);
                    if (id > 0) {
                        servicios.push({ id_servicio: id, cantidad: cantidad });
                    }
                }
            }
            hiddenServicios.value = JSON.stringify(servicios);
        }
    }

    // Sincronizar el hidden justo antes de enviar el form (por las dudas)
    if (formServicios) {
        formServicios.addEventListener("submit", function () {
            actualizarResumen();
        });
    }

    // Inicializar el hidden en el primer render
    actualizarResumen();
});