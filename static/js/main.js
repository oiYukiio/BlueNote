
document.addEventListener("DOMContentLoaded", () => {

    // ==================================
    // BLUENOTE — NAVIGATION
    // ==================================

    const navItems = document.querySelectorAll(".nav-item");

    navItems.forEach(item => {
        item.addEventListener("click", () => {

            navItems.forEach(nav => {
                nav.classList.remove("active");
            });

            item.classList.add("active");
        });
    });


    // ==================================
    // DELETE CONFIRMATION
    // ==================================

    const deleteForms = document.querySelectorAll(
        'form[action*="delete-task"], form[action*="delete-note"]'
    );

    deleteForms.forEach(form => {
        form.addEventListener("submit", event => {

            const confirmed = confirm(
                "Are you sure you want to delete this item?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });
    });


    // ==================================
    // INPUT ANIMATION
    // ==================================

    document.querySelectorAll("input, textarea").forEach(field => {

        field.addEventListener("focus", () => {
            field.style.transition = "border-color 0.2s";
        });

    });


    // ==================================
    // CARD ANIMATION
    // ==================================

    const cards = document.querySelectorAll(
        ".card, .task-card, .stat-card"
    );

    cards.forEach((card, index) => {

        card.style.animation =
            `pageAppear 0.4s ease ${index * 0.05}s both`;

    });


    // ==================================
    // BUTTON ANIMATION
    // ==================================

    document.querySelectorAll("button").forEach(button => {

        button.addEventListener("click", () => {

            button.classList.add("clicked");

            setTimeout(() => {
                button.classList.remove("clicked");
            }, 200);

        });

    });


    // ==================================
    // BLUENOTE — MOBILE NAVIGATION
    // ==================================

    const menuButton = document.getElementById("mobileMenuButton");
    const sidebar = document.getElementById("mobileSidebar");
    const overlay = document.getElementById("sidebarOverlay");

    if (menuButton && sidebar && overlay) {

        function openMenu() {

            sidebar.classList.add("mobile-open");
            overlay.classList.add("visible");

            menuButton.setAttribute("aria-expanded", "true");
            menuButton.setAttribute("aria-label", "Закрыть меню");

            menuButton.textContent = "✕";

            document.body.style.overflow = "hidden";

        }


        function closeMenu() {

            sidebar.classList.remove("mobile-open");
            overlay.classList.remove("visible");

            menuButton.setAttribute("aria-expanded", "false");
            menuButton.setAttribute("aria-label", "Открыть меню");

            menuButton.textContent = "☰";

            document.body.style.overflow = "";

        }


        menuButton.addEventListener("click", () => {

            if (sidebar.classList.contains("mobile-open")) {
                closeMenu();
            } else {
                openMenu();
            }

        });


        // Close when clicking overlay

        overlay.addEventListener("click", closeMenu);


        // Close after selecting navigation item

        sidebar.querySelectorAll(".nav-item").forEach(link => {

            link.addEventListener("click", closeMenu);

        });


        // Close with Escape

        document.addEventListener("keydown", event => {

            if (event.key === "Escape") {
                closeMenu();
            }

        });


        // Close when switching to desktop

        window.addEventListener("resize", () => {

            if (window.innerWidth > 768) {
                closeMenu();
            }

        });

    }

});



// Автоматическое обновление счётчика уведомлений
document.addEventListener("DOMContentLoaded", function () {
    const notificationLink = document.querySelector(
        'a[href*="/notifications/"]'
    );

    if (!notificationLink) return;

    async function updateNotificationCount() {
        try {
            const response = await fetch("/api/notifications/count/");

            if (!response.ok) return;

            const data = await response.json();

            let badge = notificationLink.querySelector(
                ".notification-badge"
            );

            if (data.count > 0) {
                if (!badge) {
                    badge = document.createElement("span");
                    badge.className = "notification-badge";
                    notificationLink.appendChild(badge);
                }

                badge.textContent = data.count;
            } else if (badge) {
                badge.remove();
            }
        } catch (error) {
            console.error("Ошибка обновления уведомлений:", error);
        }
    }

    updateNotificationCount();
    setInterval(updateNotificationCount, 30000);
});