// Wait until the page is fully loaded.
document.addEventListener("DOMContentLoaded", function() {

    // ADMIN THEME TOGGLE
    const themeToggle = document.getElementById("admin-theme-toggle");
    const themeIcon = document.querySelector(".admin-theme-icon");
    const root = document.documentElement;

    function updateThemeButton(theme) {
        if (!themeToggle || !themeIcon) return;

        if (theme === "dark") {
            themeIcon.textContent = "☀";
            themeToggle.setAttribute("aria-label", "Switch to light mode");
            themeToggle.setAttribute("title", "Switch to light mode");
        } else {
            themeIcon.textContent = "☾";
            themeToggle.setAttribute("aria-label", "Switch to dark mode");
            themeToggle.setAttribute("title", "Switch to dark mode");
        }
    }

    // Load the saved theme or use light mode by default.
    const savedTheme = localStorage.getItem("story-admin-theme");

    if (savedTheme) {
        root.setAttribute("data-admin-theme", savedTheme);
    } else {
        root.setAttribute("data-admin-theme", "light");
    }

    updateThemeButton(root.getAttribute("data-admin-theme"));

    // Switch themes when the button is clicked.
    if (themeToggle) {
        themeToggle.addEventListener("click", function() {
            const currentTheme = root.getAttribute("data-admin-theme");
            const newTheme = currentTheme === "dark" ? "light" : "dark";

            root.setAttribute("data-admin-theme", newTheme);
            localStorage.setItem("story-admin-theme", newTheme);

            updateThemeButton(newTheme);
        });
    }


    // MOBILE ADMIN SIDEBAR
    const sidebar = document.querySelector(".admin-sidebar");
    const topbarLeft = document.querySelector(".admin-topbar-left");
    const brand = sidebar?.querySelector(".admin-brand");

    if (sidebar && topbarLeft && brand) {
        sidebar.id = "admin-sidebar";

        // Create the sidebar header and move the logo into it.
        const sidebarHeader = document.createElement("div");
        sidebarHeader.className = "admin-sidebar-header";

        brand.parentNode.insertBefore(sidebarHeader, brand);
        sidebarHeader.appendChild(brand);

        // Create the button used to close the sidebar.
        const closeButton = document.createElement("button");
        closeButton.type = "button";
        closeButton.className = "admin-sidebar-close";
        closeButton.innerHTML = "&times;";
        closeButton.setAttribute("aria-label", "Close navigation menu");

        sidebarHeader.appendChild(closeButton);

        // Create the hamburger menu button.
        const menuToggle = document.createElement("button");
        menuToggle.type = "button";
        menuToggle.className = "admin-menu-toggle";
        menuToggle.setAttribute("aria-label", "Open navigation menu");
        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute("aria-controls", "admin-sidebar");

        menuToggle.innerHTML = `
            <span></span>
            <span></span>
            <span></span>
        `;

        topbarLeft.insertBefore(menuToggle, topbarLeft.firstChild);

        // Create the overlay behind the open sidebar.
        const overlay = document.createElement("div");
        overlay.className = "admin-sidebar-overlay";
        overlay.setAttribute("aria-hidden", "true");

        document.body.appendChild(overlay);

        // Open the sidebar and show the overlay.
        function openSidebar() {
            sidebar.classList.add("is-open");
            overlay.classList.add("is-visible");
            menuToggle.classList.add("is-active");
            document.body.classList.add("admin-menu-open");

            menuToggle.setAttribute("aria-expanded", "true");
            menuToggle.setAttribute("aria-label", "Close navigation menu");
        }

        // Close the sidebar and hide the overlay.
        function closeSidebar() {
            sidebar.classList.remove("is-open");
            overlay.classList.remove("is-visible");
            menuToggle.classList.remove("is-active");
            document.body.classList.remove("admin-menu-open");

            menuToggle.setAttribute("aria-expanded", "false");
            menuToggle.setAttribute("aria-label", "Open navigation menu");
        }

        // Open or close the sidebar when the hamburger is clicked.
        menuToggle.addEventListener("click", function() {
            if (sidebar.classList.contains("is-open")) {
                closeSidebar();
            } else {
                openSidebar();
            }
        });

        // Close the sidebar when the close button is clicked.
        closeButton.addEventListener("click", closeSidebar);

        // Close the sidebar when the overlay is clicked.
        overlay.addEventListener("click", closeSidebar);

        // Close the sidebar after selecting a navigation link.
        sidebar.querySelectorAll("a").forEach(function(link) {
            link.addEventListener("click", closeSidebar);
        });

        // Close the sidebar when the Escape key is pressed.
        document.addEventListener("keydown", function(event) {
            if (event.key === "Escape") {
                closeSidebar();
            }
        });

        // Close the sidebar when switching back to desktop size.
        window.matchMedia("(min-width: 768px)").addEventListener("change", function(event) {
            if (event.matches) {
                closeSidebar();
            }
        });
    }

});
