/**
 * Comportamiento del layout base: menú lateral en móviles, menú de cuenta
 * y cierre de mensajes flash. Sin JavaScript el layout sigue siendo usable.
 */
(() => {
    const mobileQuery = window.matchMedia("(max-width: 767px)");
    const toggle = document.querySelector("[data-nav-toggle]");
    const sidebar = document.getElementById("sidebar");
    const backdrop = document.querySelector("[data-nav-backdrop]");
    const appMain = document.querySelector("[data-app-main]");
    const account = document.querySelector("[data-account-menu]");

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
        toggle.addEventListener("click", () => setNavOpen(!isNavOpen()));
        backdrop.addEventListener("click", () => setNavOpen(false));
        mobileQuery.addEventListener("change", () => {
            if (!mobileQuery.matches && isNavOpen()) {
                setNavOpen(false);
            }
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
        } else if (toggle && isNavOpen()) {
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
