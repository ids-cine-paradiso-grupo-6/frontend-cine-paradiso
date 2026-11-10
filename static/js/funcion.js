document.addEventListener("DOMContentLoaded", function () {
    const formCompra = document.querySelector(".compra");
    const butacasCheckboxes = document.querySelectorAll(".butaca-input");
    const contenedorResumenButacas = document.getElementById("resumen-butacas");
    const spanCantidad = document.getElementById("resumen-cantidad");
    const spanSubtotal = document.getElementById("resumen-subtotal");
    const spanTotal = document.getElementById("resumen-total");
    const inputPrecio = document.getElementById("precio-unitario");
    const PRECIO_UNITARIO = inputPrecio ? parseInt(inputPrecio.value, 10) : 7500;
    const MAX_BUTACAS = 6;

    // Función para formatear números con separador de miles (ej: 15.000)
    function formatearPrecio(valor) {
        return valor.toLocaleString("es-AR");
    }

    // Actualiza la lista de butacas, cantidades y precios en el panel de resumen
    function actualizarResumen() {
        // Obtener todos los checkboxes de butacas que estén seleccionados
        const butacasSeleccionadas = [];
        for (const checkbox of butacasCheckboxes) {
            if (checkbox.checked) {
                butacasSeleccionadas.push(checkbox);
            }
        }

        const cantidad = butacasSeleccionadas.length;

        // Actualizar el contador de entradas en el resumen
        if (spanCantidad) {
            spanCantidad.innerText = cantidad;
        }

        // Calcular subtotal y total
        const totalCalculado = cantidad * PRECIO_UNITARIO;
        const totalFormateado = formatearPrecio(totalCalculado);

        if (spanSubtotal) {
            spanSubtotal.innerText = `$${totalFormateado}`;
        }
        if (spanTotal) {
            spanTotal.innerText = `$${totalFormateado}`;
        }

        // Actualizar la lista de etiquetas de butacas seleccionadas
        if (contenedorResumenButacas) {
            // Limpiar las butacas seleccionadas previamente
            contenedorResumenButacas.innerHTML = "";

            if (cantidad === 0) {
                const liVacio = document.createElement("li");
                liVacio.className = "nro-posicion-vacio";
                liVacio.innerText = "Ninguna seleccionada";
                contenedorResumenButacas.appendChild(liVacio);
            } else {
                for (const checkbox of butacasSeleccionadas) {
                    const codigo = checkbox.value;
                    const li = document.createElement("li");
                    li.className = "nro-posicion";
                    li.innerText = codigo;
                    li.title = "Hacé click para quitar esta butaca";

                    // Al hacer click en la etiqueta del resumen, se deselecciona la butaca
                    li.addEventListener("click", function () {
                        checkbox.checked = false;
                        checkbox.parentElement.classList.remove("butaca-seleccionada");
                        actualizarResumen();
                    });

                    contenedorResumenButacas.appendChild(li);
                }
            }
        }
    }

    // Asignar escuchadores de eventos a cada butaca disponible
    for (const checkbox of butacasCheckboxes) {
        if (checkbox.checked) {
            checkbox.parentElement.classList.add("butaca-seleccionada");
        }

        checkbox.addEventListener("change", function () {
            // Validar límite máximo de butacas seleccionables
            const cantidadActual = document.querySelectorAll(".butaca-input:checked").length;
            if (checkbox.checked && cantidadActual > MAX_BUTACAS) {
                checkbox.checked = false;
                alert(`Podés seleccionar un máximo de ${MAX_BUTACAS} butacas por compra.`);
                return;
            }

            if (checkbox.checked) {
                checkbox.parentElement.classList.add("butaca-seleccionada");
            } else {
                checkbox.parentElement.classList.remove("butaca-seleccionada");
            }

            actualizarResumen();
        });
    }

    // Validación del formulario al momento de enviar
    if (formCompra) {
        formCompra.addEventListener("submit", function (event) {
            const cantidadSeleccionadas = document.querySelectorAll(".butaca-input:checked").length;
            if (cantidadSeleccionadas === 0) {
                event.preventDefault();
                alert("Por favor, seleccioná al menos una butaca para continuar.");
            }
        });
    }

    // Sincronizar resumen al cargar la página
    actualizarResumen();
});
