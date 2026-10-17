/**
 * Aplica las preferencias guardadas (tema y barra lateral) antes de pintar la
 * página, para evitar un destello con el tema equivocado. Se carga de forma
 * síncrona en el <head>; layout.js las modifica cuando el usuario las cambia.
 */
(() => {
    const root = document.documentElement;
    root.classList.add("js");
    try {
        const tema = localStorage.getItem("ludovica-tema");
        if (tema === "claro" || tema === "oscuro") {
            root.dataset.theme = tema === "oscuro" ? "dark" : "light";
        }
        if (localStorage.getItem("ludovica-sidebar") === "oculta") {
            root.classList.add("sidebar-oculta");
        }
    } catch {
        /* Sin almacenamiento disponible: se usan el tema del sistema y la barra visible. */
    }
})();
