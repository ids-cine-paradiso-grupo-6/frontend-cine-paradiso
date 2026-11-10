// Menú hamburguesa: abre y cierra el menú (links + sucursal) en pantallas chicas
document.getElementById("btn-menu").addEventListener("click", () => {
    document.getElementById("menu").classList.toggle("abierto");
});
const popupLogin = document.getElementById("popup-login");

document.getElementById("btn-login").addEventListener("click", () => {
    popupLogin.showModal();
});

document.getElementById("btn-cerrar-login").addEventListener("click", () => {
    popupLogin.close();
});

document.getElementById("btn-cruz-login").addEventListener("click", () => {
    popupLogin.close();
});

// le pongo o saco la clase registro al popup y el css se encarga de mostrar cada panel
document.querySelectorAll(".ir-registro").forEach((boton) => {
    boton.addEventListener("click", () => popupLogin.classList.add("registro"));
});

document.querySelectorAll(".ir-login").forEach((boton) => {
    boton.addEventListener("click", () => popupLogin.classList.remove("registro", "recuperar"));
});

// olvide mi contraseña: muestro recuperar y escondo el mensaje verde por si quedo de antes
const mensajeRecuperar = document.getElementById("mensaje-recuperar");

document.querySelectorAll(".ir-recuperar").forEach((boton) => {
    boton.addEventListener("click", () => {
        popupLogin.classList.add("recuperar");
        mensajeRecuperar.hidden = true;
    });
});

// el submit solo salta si el mail es valido, asi que aca muestro el mensaje verde
document.getElementById("form-recuperar").addEventListener("submit", () => {
    mensajeRecuperar.hidden = false;
});

// cuando cierro el popup lo vuelvo al login asi no abre en recuperar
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
        // Sacar clase 'activo' de todos los tabs y contenidos
        document.querySelectorAll(".tab-home").forEach((t) => t.classList.remove("activo"));
        document.querySelectorAll(".contenido-tab").forEach((c) => c.classList.remove("activo"));

        // Activar el tab clickeado y su panel correspondiente
        tab.classList.add("activo");
        const targetId = tab.getAttribute("data-target");
        document.getElementById(targetId).classList.add("activo");
    });
});

// popup de info de la peli: los datos ya vienen en el html, aca solo lo abro y lo cierro
document.querySelectorAll("[data-popup]").forEach((boton) => {
    boton.addEventListener("click", () => document.getElementById(boton.dataset.popup).showModal());
});

document.querySelectorAll(".cerrar-popup").forEach((boton) => {
    boton.addEventListener("click", () => boton.closest("dialog").close());
});

// si clickean afuera del popup (en el fondo oscuro) lo cierro
document.querySelectorAll(".popup-pelicula").forEach((popup) => {
    popup.addEventListener("click", (e) => {
        if (e.target === popup) {
            popup.close();
        }
    });
});
document.querySelectorAll(".formulario").forEach((form) => {
    if (form.id !== "form-login") {
        form.addEventListener("submit", (e) => e.preventDefault());
    }
});

const formLogin = document.getElementById("form-login");

if (formLogin) {
    formLogin.addEventListener("submit", async (e) => {
        e.preventDefault();


    const email = document.getElementById("login-email").value;
    const password = document.getElementById("login-clave").value;

        try {
            const response = await fetch("http://127.0.0.1:5000/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ email: email, clave: password })
            });

            const data = await response.json();

            if (response.ok) {
                console.log("Login exitoso:", data);
                
                const token = data.usuario.token_sesion;
                localStorage.setItem("token_sesion", token);

                const nombre_usuario = data.usuario.nombre;
                localStorage.setItem("nombre_usuario", nombre_usuario);

                popupLogin.close();
                formLogin.reset();
                
                actualizarInterfazLogin(nombre_usuario);
            } else {
                alert(data.error || "Correo o contraseña incorrectos.");
            }
        } catch (error) {
            console.error("Error de red al intentar conectar con el backend:", error);
            alert("No se pudo conectar con el servidor. Inténtalo de nuevo más tarde.");
        }
    });
}

function actualizarInterfazLogin(nombre) {
    let boton_miperfil = document.querySelector(".boton-texto");
    boton_miperfil.innerHTML = "Mi perfil";
    let boton_logueado = document.getElementById("btn-login");
    boton_logueado.addEventListener("click", () => {
        window.location.href = "/perfil";
    })

}
   
document.addEventListener("DOMContentLoaded", () => {
    const tokenGuardado = localStorage.getItem("token_sesion");
    const nombreGuardado = localStorage.getItem("nombre_usuario");
    
    if (tokenGuardado && nombreGuardado) {
        actualizarInterfazLogin(nombreGuardado);
    }
});

const btnCerrarSesion = document.getElementById("btn-cerrar-sesion");

if (btnCerrarSesion) {
    btnCerrarSesion.addEventListener("click", async (e) => {
        e.preventDefault();

        const token = localStorage.getItem("token_sesion");

        try {
            const response = await fetch("http://127.0.0.1:5000/logout", {
                method : "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                }
            });
            localStorage.removeItem("token_sesion");
            localStorage.removeItem("nombre_usuario");
            window.location.href = "/";
        } catch (error) {
            console.error("Error al intentar cerrar sesión:", error);
            localStorage.removeItem("token_sesion");
            localStorage.removeItem("nombre_usuario");
            window.location.href = "/"; 
        }
        
        
    });
}