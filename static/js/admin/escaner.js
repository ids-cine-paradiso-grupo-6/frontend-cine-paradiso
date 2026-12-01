// Lector de QR con la cámara del dispositivo.
//
// Este archivo NO hace pedidos al backend y NO usa promesas (ni .then, ni async/await).
// Solo trabaja con funciones que la librería llama cuando pasa algo ("callbacks"). Hace esto:
//   1. al tocar "Activar cámara", muestra el lector (librería html5-qrcode),
//   2. cuando el lector lee un QR, escribe el texto en el campo "codigo",
//   3. envía el formulario. Ese POST lo recibe Flask, que valida contra el backend con requests.
//
// Todo está dentro de una función para no dejar variables globales.

function iniciar_lector() {
    var visor = document.getElementById("visor-qr");
    var boton_camara = document.getElementById("boton-camara");
    var mensaje_camara = document.getElementById("mensaje-camara");
    var campo_codigo = document.getElementById("codigo");
    var formulario = document.getElementById("form-escaner");

    var ya_enviado = false;      // el lector puede leer el mismo QR varias veces: solo enviamos una

    function mostrar_mensaje(texto) {
        mensaje_camara.textContent = texto;
        mensaje_camara.hidden = false;
    }

    // El lector llama a esta función cada vez que lee un QR
    function al_leer_codigo(texto_leido) {
        if (ya_enviado) {
            return;
        }
        ya_enviado = true;

        campo_codigo.value = texto_leido.trim();

        // Al enviar el formulario la página se recarga y el navegador apaga la cámara solo
        formulario.submit();
    }

    // El lector llama a esta función en cada imagen donde no hay QR: no hacemos nada
    function al_no_leer_codigo() {
    }

    function mostrar_lector() {
        mensaje_camara.hidden = true;

        // Si el archivo de la librería no se pudo descargar, avisamos y dejamos la carga manual
        if (typeof Html5QrcodeScanner === "undefined") {
            mostrar_mensaje("No se pudo cargar el lector de QR. Ingresá el código manualmente.");
            return;
        }

        // Los navegadores solo dejan usar la cámara en https o en localhost
        if (!window.isSecureContext || !navigator.mediaDevices) {
            mostrar_mensaje("La cámara solo funciona en https o en localhost. Ingresá el código manualmente.");
            return;
        }

        // Html5QrcodeScanner pide el permiso de la cámara y muestra sus propios botones.
        // Si el usuario no da permiso o no hay cámara, el lector lo avisa en pantalla.
        var lector = new Html5QrcodeScanner(
            "lector-qr",
            { fps: 10, qrbox: { width: 220, height: 220 } },
            false
        );
        lector.render(al_leer_codigo, al_no_leer_codigo);

        visor.classList.add("activa");
        boton_camara.hidden = true;
    }

    boton_camara.addEventListener("click", mostrar_lector);
}

iniciar_lector();
