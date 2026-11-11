document.addEventListener("DOMContentLoaded", function () {
    const formPago = document.getElementById("form-pago");

    // Campos a validar
    const CAMPOS = [
        "nombre", "apellido", "email",
        "tarjeta", "titular", "dni", "vencimiento", "codigo"
    ];

    // Devuelve true si el texto tiene solo numeros
    function soloDigitos(texto) {
        if (texto.length === 0) {
            return false;
        }
        for (const caracter of texto) {
            if (caracter < "0" || caracter > "9") {
                return false;
            }
        }
        return true;
    }

    // Revisa un campo y devuelve el mensaje de error
    function validarCampo(id) {
        const input = document.getElementById(id);
        const valor = input.value.trim();
        let mensaje = "";

        switch (id) {
            case "nombre":
            case "apellido":
            case "titular": {
                if (valor.length < 3) {
                    mensaje = "El campo no puede tener menos de 3 caracteres";
                }
                break;
            }
            case "email": {
                if (!valor.includes("@") || !valor.includes(".")) {
                    mensaje = "Ingresá un email válido";
                }
                break;
            }
            case "tarjeta": {
                // Se aceptan espacios entre grupos de numeros
                const numero = valor.replaceAll(" ", "");
                if (!soloDigitos(numero) || numero.length < 13 || numero.length > 19) {
                    mensaje = "Ingresá un número de tarjeta válido (13 a 19 dígitos)";
                }
                break;
            }
            case "dni": {
                if (!soloDigitos(valor) || valor.length < 7 || valor.length > 8) {
                    mensaje = "El DNI debe tener 7 u 8 números";
                }
                break;
            }
            case "vencimiento": {
                const partes = valor.split("/");
                const formatoOk = partes.length === 2 && partes[0].length === 2 && partes[1].length === 2
                    && soloDigitos(partes[0]) && soloDigitos(partes[1]);

                if (!formatoOk) {
                    mensaje = "Ingresá el vencimiento con formato MM/AA";
                } else {
                    const mes = Number(partes[0]);
                    const anio = Number(partes[1]);
                    const hoy = new Date();
                    const mesActual = hoy.getMonth() + 1;
                    const anioActual = hoy.getFullYear() - 2000;

                    if (mes < 1 || mes > 12) {
                        mensaje = "El mes debe estar entre 01 y 12";
                    } else if (anio < anioActual || (anio === anioActual && mes < mesActual)) {
                        mensaje = "La tarjeta está vencida";
                    }
                }
                break;
            }
            case "codigo": {
                if (!soloDigitos(valor) || valor.length < 3 || valor.length > 4) {
                    mensaje = "El código debe tener 3 o 4 números";
                }
                break;
            }
        }

        return mensaje;
    }

    // Muestra (o borra) el mensaje de error debajo del campo
    function mostrarError(id, mensaje) {
        const input = document.getElementById(id);
        const spanError = document.getElementById(`error-${id}`);

        spanError.innerText = mensaje;

        if (mensaje === "") {
            input.parentElement.classList.remove("campo-invalido");
        } else {
            input.parentElement.classList.add("campo-invalido");
        }
    }

    // Validar cada campo cuando el usuario sale de el
    for (const id of CAMPOS) {
        const input = document.getElementById(id);

        input.addEventListener("blur", function () {
            mostrarError(id, validarCampo(id));
        });
    }

    // Validar todo al enviar el formulario
    formPago.addEventListener("submit", function (event) {
        let primerInvalido = null;

        for (const id of CAMPOS) {
            const mensaje = validarCampo(id);
            mostrarError(id, mensaje);

            if (mensaje !== "" && primerInvalido === null) {
                primerInvalido = id;
            }
        }

        // Si hay algun error no se envia y se lleva al usuario al primer error
        if (primerInvalido !== null) {
            event.preventDefault();
            document.getElementById(primerInvalido).focus();
        }
    });
});