// Wait until the page is fully loaded.
document.addEventListener("DOMContentLoaded", function () {

    // THEME TOGGLE
    const themeToggle = document.getElementById("theme-toggle");
    const themeIcon = document.querySelector(".theme-toggle-icon");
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

    // Load the saved theme or use the device preference.
    const savedTheme = localStorage.getItem("story-blog-theme");

    if (savedTheme) {
        root.setAttribute("data-theme", savedTheme);
    } else {
        const preferredTheme = window.matchMedia("(prefers-color-scheme: dark)").matches
            ? "dark"
            : "light";

        root.setAttribute("data-theme", preferredTheme);
    }

    updateThemeButton(root.getAttribute("data-theme"));

    // Switch themes when the button is clicked.
    if (themeToggle) {
        themeToggle.addEventListener("click", function () {
            const currentTheme = root.getAttribute("data-theme");
            const newTheme = currentTheme === "dark" ? "light" : "dark";

            root.setAttribute("data-theme", newTheme);
            localStorage.setItem("story-blog-theme", newTheme);

            updateThemeButton(newTheme);
        });
    }


    // SCROLL ANIMATIONS
    const revealElements = document.querySelectorAll(
        ".story-card, .hero-section, .section-heading, .stories-page-heading, .about-content, .about-image-wrapper"
    );

    // Show elements when they enter the screen.
    if ("IntersectionObserver" in window) {
        const revealObserver = new IntersectionObserver(function (entries, observer) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add("is-visible");
                    observer.unobserve(entry.target);
                }
            });
        }, {
            threshold: 0.1
        });

        revealElements.forEach(function (element) {
            element.classList.add("reveal");
            revealObserver.observe(element);
        });
    } else {
        revealElements.forEach(function (element) {
            element.classList.add("is-visible");
        });
    }


    // BACK TO TOP
    const backToTopButton = document.getElementById("back-to-top");

    if (backToTopButton) {

        // Show the button after scrolling down.
        function toggleBackToTop() {
            if (window.scrollY > 400) {
                backToTopButton.classList.add("visible");
            } else {
                backToTopButton.classList.remove("visible");
            }
        }

        window.addEventListener("scroll", toggleBackToTop);

        // Return to the top when the button is clicked.
        backToTopButton.addEventListener("click", function () {
            window.scrollTo({
                top: 0,
                behavior: "smooth"
            });
        });

        toggleBackToTop();
    }


    // READING PROGRESS
    const readingProgressBar = document.getElementById("reading-progress-bar");
    const storyContent = document.querySelector(".single-story-content");

    if (readingProgressBar && storyContent) {

        // Calculate how much of the story the reader has scrolled through.
        function updateReadingProgress() {
            const contentTop = storyContent.getBoundingClientRect().top + window.scrollY;
            const contentHeight = storyContent.offsetHeight;
            const scrollPosition = window.scrollY - contentTop + window.innerHeight;

            const progress = contentHeight > 0
                ? Math.min(Math.max((scrollPosition / contentHeight) * 100, 0), 100)
                : 0;

            readingProgressBar.style.width = progress + "%";
        }

        window.addEventListener("scroll", updateReadingProgress);
        window.addEventListener("resize", updateReadingProgress);

        updateReadingProgress();
    }

});
