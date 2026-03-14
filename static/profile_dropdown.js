document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.getElementById("profile-toggle");
    const menu = document.getElementById("profile-menu");
    if (!toggle || !menu) return;

    toggle.addEventListener("click", (e) => {
        e.stopPropagation();
        menu.classList.toggle("open");
    });

    document.addEventListener("click", () => {
        menu.classList.remove("open");
    });
});

