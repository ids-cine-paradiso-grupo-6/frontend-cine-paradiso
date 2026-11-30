// Dibuja los gráficos del dashboard con la librería ApexCharts.
//
// Este archivo NO hace pedidos al backend. Los datos ya vienen en la página:
// Flask los escribe dentro de <script id="datos-dashboard" type="application/json">
// y acá solo se leen y se dibujan.
//
// Todo está dentro de una función para no dejar variables globales.

function iniciar_graficos() {
    var datos = JSON.parse(document.getElementById("datos-dashboard").textContent);

    // Si la librería no se pudo descargar, avisamos en lugar de dejar los cuadros vacíos
    if (typeof ApexCharts === "undefined") {
        ["grafico-ventas", "grafico-generos", "grafico-franjas"].forEach(function (id) {
            document.getElementById(id).textContent = "No se pudo cargar la librería de gráficos.";
        });
        return;
    }

    // Dibuja un gráfico con lo que tienen en común todos (fondo oscuro, sin barra de herramientas)
    function dibujar(id_elemento, opciones) {
        opciones.chart.background = "transparent";
        opciones.chart.toolbar = { show: false };
        opciones.theme = { mode: "dark" };
        opciones.noData = { text: "Sin datos en el período" };
        opciones.dataLabels = { enabled: false };

        new ApexCharts(document.getElementById(id_elemento), opciones).render();
    }

    // Barras: ventas ($) de cada día
    dibujar("grafico-ventas", {
        chart: { type: "bar", height: 260 },
        series: [{ name: "Ventas", data: datos.ventas_por_dia.valores }],
        xaxis: { categories: datos.ventas_por_dia.etiquetas },
        yaxis: { show: false },
        grid: { show: false },
        colors: ["#5b5b63"],
        plotOptions: { bar: { borderRadius: 2, columnWidth: "60%" } },
        tooltip: {
            y: { formatter: function (valor) { return "$" + valor.toLocaleString("es-AR"); } }
        }
    });

    // Dona: entradas vendidas por género (la leyenda con porcentajes está en el HTML)
    dibujar("grafico-generos", {
        chart: { type: "donut", height: 240 },
        series: datos.generos.valores,
        labels: datos.generos.etiquetas,
        colors: datos.generos.colores,
        legend: { show: false },
        stroke: { width: 0 },
        plotOptions: { pie: { donut: { size: "72%" } } }
    });

    // Barras: entradas vendidas por franja horaria
    dibujar("grafico-franjas", {
        chart: { type: "bar", height: 240 },
        series: [{ name: "Entradas", data: datos.franjas.valores }],
        xaxis: { categories: datos.franjas.etiquetas },
        yaxis: { show: false },
        grid: { show: false },
        colors: ["#d7a94b"],
        plotOptions: { bar: { borderRadius: 2, columnWidth: "45%" } },
        tooltip: {
            y: { formatter: function (valor) { return valor + " entradas"; } }
        }
    });
}

iniciar_graficos();