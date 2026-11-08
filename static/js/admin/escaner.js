// Lector de QR con la cámara del dispositivo.
//
// Este archivo NO hace pedidos al backend y NO usa promesas (ni .then, ni async/await).
// Solo trabaja con funciones que la librería llama cuando pasa algo ("callbacks"). Hace esto:
//   1. al tocar "Activar cámara", muestra el lector (librería html5-qrcode),
//   2. cuando el lector lee un QR, escribe el texto en el campo "codigo",
//   3. envía el formulario. Ese POST lo recibe Flask, que valida contra el backend con requests.
//
// Todo está dentro de una función para no dejar variables globales.

function iniciarLector() {
    var visor = document.getElementById("visor-qr");
    var botonCamara = document.getElementById("boton-camara");
    var mensajeCamara = document.getElementById("mensaje-camara");
    var campoCodigo = document.getElementById("codigo");
    var formulario = document.getElementById("form-escaner");

    var yaEnviado = false;      // el lector puede leer el mismo QR varias veces: solo enviamos una

    function mostrarMensaje(texto) {
        mensajeCamara.textContent = texto;
        mensajeCamara.hidden = false;
    }

    // El lector llama a esta función cada vez que lee un QR
    function alLeerCodigo(textoLeido) {
        if (yaEnviado) {
            return;
        }
        yaEnviado = true;

        campoCodigo.value = textoLeido.trim();

        // Al enviar el formulario la página se recarga y el navegador apaga la cámara solo
        formulario.submit();
    }

    // El lector llama a esta función en cada imagen donde no hay QR: no hacemos nada
    function alNoLeerCodigo() {
    }

    function mostrarLector() {
        mensajeCamara.hidden = true;

        // Si el archivo de la librería no se pudo descargar, avisamos y dejamos la carga manual
        if (typeof Html5QrcodeScanner === "undefined") {
            mostrarMensaje("No se pudo cargar el lector de QR. Ingresá el código manualmente.");
            return;
        }

        // Los navegadores solo dejan usar la cámara en https o en localhost
        if (!window.isSecureContext || !navigator.mediaDevices) {
            mostrarMensaje("La cámara solo funciona en https o en localhost. Ingresá el código manualmente.");
            return;
        }

        // Html5QrcodeScanner pide el permiso de la cámara y muestra sus propios botones.
        // Si el usuario no da permiso o no hay cámara, el lector lo avisa en pantalla.
        var lector = new Html5QrcodeScanner(
            "lector-qr",
            { fps: 10, qrbox: { width: 220, height: 220 } },
            false
        );
        lector.render(alLeerCodigo, alNoLeerCodigo);

        visor.classList.add("activa");
        botonCamara.hidden = true;
    }

    botonCamara.addEventListener("click", mostrarLector);
}

iniciarLector();
