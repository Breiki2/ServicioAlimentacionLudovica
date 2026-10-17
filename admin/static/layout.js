/**
 * Comportamiento del layout base: menú lateral (panel en móviles, barra
 * ocultable desde tablet), menú de cuenta, selector de tema y cierre de
 * mensajes flash. Sin JavaScript el layout sigue siendo usable.
 */
(() => {
    /* Complemento exacto del corte CSS de 768px (sin hueco con anchos fraccionarios). */
    const mobileQuery = window.matchMedia("not all and (min-width: 768px)");
    const root = document.documentElement;
    const toggle = document.querySelector("[data-nav-toggle]");
    const sidebar = document.getElementById("sidebar");
    const backdrop = document.querySelector("[data-nav-backdrop]");
    const appMain = document.querySelector("[data-app-main]");
    const account = document.querySelector("[data-account-menu]");
    const themePicker = document.querySelector("[data-theme-picker]");

    /* Preferencias guardadas en el navegador; si no hay almacenamiento, no se recuerdan. */

    function leerPreferencia(clave) {
        try {
            return localStorage.getItem(clave);
        } catch {
            return null;
        }
    }

    function guardarPreferencia(clave, valor) {
        try {
            localStorage.setItem(clave, valor);
        } catch {
            /* Sin almacenamiento: la preferencia vale solo para esta página. */
        }
    }

    /* Barra lateral ocultable (tablet y escritorio) */

    function isSidebarHidden() {
        return root.classList.contains("sidebar-oculta");
    }

    function syncDesktopToggle() {
        const visible = !isSidebarHidden();
        toggle.setAttribute("aria-expanded", String(visible));
        toggle.setAttribute("aria-label", visible ? "Ocultar menú de navegación" : "Mostrar menú de navegación");
    }

    function setSidebarHidden(hidden) {
        root.classList.toggle("sidebar-oculta", hidden);
        guardarPreferencia("ludovica-sidebar", hidden ? "oculta" : "visible");
        syncDesktopToggle();
    }

    /* Menú lateral (móviles) */

    function isNavOpen() {
        return toggle.getAttribute("aria-expanded") === "true";
    }

    function setNavOpen(open, { restoreFocus = false } = {}) {
        toggle.setAttribute("aria-expanded", String(open));
        toggle.setAttribute("aria-label", open ? "Cerrar menú de navegación" : "Abrir menú de navegación");
        sidebar.classList.toggle("is-open", open);
        backdrop.hidden = !open;
        appMain.inert = open;

        if (open) {
            sidebar.querySelector("a")?.focus();
        } else if (restoreFocus) {
            toggle.focus();
        }
    }

    if (toggle && sidebar && backdrop && appMain) {
        toggle.hidden = false;
        if (!mobileQuery.matches) {
            syncDesktopToggle();
        }
        toggle.addEventListener("click", () => {
            if (mobileQuery.matches) {
                setNavOpen(!isNavOpen());
            } else {
                setSidebarHidden(!isSidebarHidden());
            }
        });
        backdrop.addEventListener("click", () => setNavOpen(false));
        mobileQuery.addEventListener("change", () => {
            if (mobileQuery.matches) {
                setNavOpen(false);
            } else {
                sidebar.classList.remove("is-open");
                backdrop.hidden = true;
                appMain.inert = false;
                syncDesktopToggle();
            }
        });
    }

    /* Selector de tema: claro, oscuro o el del sistema operativo. */

    if (themePicker) {
        const opciones = themePicker.querySelectorAll("[data-theme-option]");

        function aplicarTema(tema) {
            if (tema === "claro" || tema === "oscuro") {
                root.dataset.theme = tema === "oscuro" ? "dark" : "light";
            } else {
                delete root.dataset.theme;
            }
            opciones.forEach((opcion) => {
                opcion.setAttribute("aria-pressed", String(opcion.dataset.themeOption === tema));
            });
        }

        const guardado = leerPreferencia("ludovica-tema");
        aplicarTema(guardado === "claro" || guardado === "oscuro" ? guardado : "sistema");
        themePicker.hidden = false;
        opciones.forEach((opcion) => {
            opcion.addEventListener("click", () => {
                aplicarTema(opcion.dataset.themeOption);
                guardarPreferencia("ludovica-tema", opcion.dataset.themeOption);
            });
        });
    }

    /* Menú de cuenta: se cierra al hacer clic fuera. */

    if (account) {
        document.addEventListener("click", (event) => {
            if (account.open && !account.contains(event.target)) {
                account.open = false;
            }
        });
    }

    /* Escape cierra el menú que esté abierto y devuelve el foco a su disparador. */

    document.addEventListener("keydown", (event) => {
        if (event.key !== "Escape") {
            return;
        }
        if (account?.open) {
            account.open = false;
            account.querySelector("summary").focus();
        } else if (toggle && mobileQuery.matches && isNavOpen()) {
            setNavOpen(false, { restoreFocus: true });
        }
    });

    /* Mensajes flash descartables */

    document.querySelectorAll("[data-alert-dismiss]").forEach((button) => {
        button.hidden = false;
        button.addEventListener("click", () => {
            const alert = button.closest(".alert");
            const container = alert.parentElement;
            alert.remove();
            if (!container.querySelector(".alert")) {
                container.remove();
            }
            document.getElementById("main-content").focus();
        });
    });
})();
