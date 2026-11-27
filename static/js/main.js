// Menú hamburguesa: abre y cierra el menú (links + sucursal) en pantallas chicas
document.getElementById("btn-menu").addEventListener("click", () => {
    document.getElementById("menu").classList.toggle("abierto");
});

const popupLogin = document.getElementById("popup-login");
const btnLogin = document.getElementById("btn-login");
if (btnLogin) {
    btnLogin.addEventListener("click", () => popupLogin.showModal());
}

const params = new URLSearchParams(window.location.search);
if (params.get("login") === "1") {
    if (params.get("panel") === "registro") {
        popupLogin.classList.add("registro");
    } else if (params.get("panel") === "recuperar") {
        popupLogin.classList.add("recuperar");
    }
    popupLogin.showModal();
}

document.getElementById("btn-cerrar-login").addEventListener("click", () => popupLogin.close());
document.getElementById("btn-cruz-login").addEventListener("click", () => popupLogin.close());

document.querySelectorAll(".ir-registro").forEach((boton) => {
    boton.addEventListener("click", () => popupLogin.classList.add("registro"));
});

document.querySelectorAll(".ir-login").forEach((boton) => {
    boton.addEventListener("click", () => popupLogin.classList.remove("registro", "recuperar"));
});

const mensajeRecuperar = document.getElementById("mensaje-recuperar");
document.querySelectorAll(".ir-recuperar").forEach((boton) => {
    boton.addEventListener("click", () => {
        popupLogin.classList.add("recuperar");
        if (mensajeRecuperar) {
            mensajeRecuperar.hidden = true;
        }
    });
});

popupLogin.addEventListener("close", () => popupLogin.classList.remove("recuperar"));

document.querySelectorAll(".ver-clave").forEach((boton) => {
    boton.addEventListener("click", () => {
        const input = boton.parentElement.querySelector("input");
        input.type = input.type === "password" ? "text" : "password";
    });
});

// alternar tabs en la home (Cartelera / Próximos)
document.querySelectorAll(".tab-home").forEach((tab) => {
    tab.addEventListener("click", () => {
        document.querySelectorAll(".tab-home").forEach((t) => t.classList.remove("activo"));
        document.querySelectorAll(".contenido-tab").forEach((c) => c.classList.remove("activo"));

        tab.classList.add("activo");
        const targetId = tab.getAttribute("data-target");
        document.getElementById(targetId).classList.add("activo");
    });
});

document.querySelectorAll("[data-popup]").forEach((boton) => {
    boton.addEventListener("click", () => document.getElementById(boton.dataset.popup).showModal());
});

document.querySelectorAll(".cerrar-popup").forEach((boton) => {
    boton.addEventListener("click", () => boton.closest("dialog").close());
});

document.querySelectorAll(".popup-pelicula").forEach((popup) => {
    popup.addEventListener("click", (evento) => {
        if (evento.target === popup) {
            popup.close();
        }
    });
});

const popupTrailer = document.getElementById("popup-trailer");
if (popupTrailer) {
    const iframeTrailer = document.getElementById("iframe-trailer");
    const tituloTrailer = document.getElementById("titulo-trailer");
    const sinTrailerBox = document.getElementById("sin-trailer-box");
    const linkYoutubeFallback = document.getElementById("link-youtube-fallback");

    const cerrarModalTrailer = () => {
        iframeTrailer.src = "";
        popupTrailer.close();
    };

    document.querySelectorAll(".play-trailer-btn").forEach((boton) => {
        boton.addEventListener("click", (evento) => {
            evento.stopPropagation();
            const titulo = boton.dataset.trailerTitulo || "Tráiler";
            const embedUrl = boton.dataset.trailerEmbed || "";

            tituloTrailer.textContent = `Tráiler · ${titulo}`;

            if (embedUrl) {
                iframeTrailer.src = `${embedUrl}?autoplay=1`;
                iframeTrailer.hidden = false;
                sinTrailerBox.hidden = true;
            } else {
                iframeTrailer.src = "";
                iframeTrailer.hidden = true;
                linkYoutubeFallback.href = `https://www.youtube.com/results?search_query=${encodeURIComponent(titulo + " trailer oficial")}`;
                sinTrailerBox.hidden = false;
            }

            popupTrailer.showModal();
        });
    });

    document.getElementById("btn-cerrar-trailer").addEventListener("click", cerrarModalTrailer);

    popupTrailer.addEventListener("click", (evento) => {
        if (evento.target === popupTrailer) {
            cerrarModalTrailer();
        }
    });

    popupTrailer.addEventListener("cancel", (evento) => {
        evento.preventDefault();
        cerrarModalTrailer();
    });
}
