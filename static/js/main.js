so(() => {
    const storageKey = "taskforge-theme";
    const body = document.body;

    let savedTheme = body.dataset.savedTheme || "light";
    try {
        savedTheme = localStorage.getItem(storageKey) || savedTheme;
    } catch {
        // Keep the server-provided theme if browser storage is unavailable.
    }

    if (savedTheme === "dark") {
        body.classList.add("dark-theme");
    }

    document.querySelectorAll(".theme-toggle").forEach((button) => {
        button.addEventListener("click", () => {
            body.classList.toggle("dark-theme");
            const theme = body.classList.contains("dark-theme") ? "dark" : "light";
            try {
                localStorage.setItem(storageKey, theme);
            } catch {
                // Theme switching still works for this page without storage.
            }
        });
    });

    document.querySelectorAll("[data-progress]").forEach((element) => {
        if (!element.matches("i, b")) return;
        const value = Number.parseFloat(element.dataset.progress);
        const percent = Number.isFinite(value) ? Math.max(0, Math.min(100, value)) : 0;
        element.style.width = `${percent}%`;
    });

    document.querySelectorAll("[data-progress-height]").forEach((element) => {
        const value = Number.parseFloat(element.dataset.progressHeight);
        const percent = Number.isFinite(value) ? Math.max(0, Math.min(100, value)) : 0;
        element.style.height = `${percent}%`;
    });

    document.querySelectorAll("[data-progress-ring]").forEach((element) => {
        const value = Number.parseFloat(element.dataset.progressRing);
        const percent = Number.isFinite(value) ? Math.max(0, Math.min(100, value)) : 0;
        element.style.setProperty("--progress", `${percent}%`);
    });

    document.querySelector(".settings-layout")?.addEventListener("submit", () => {
        const theme = document.querySelector('[name="theme"]')?.value;
        if (theme === "light" || theme === "dark") {
            try {
                localStorage.setItem(storageKey, theme);
            } catch {
                // The saved preference will still be applied on the next page load.
            }
        }
    });
})();
