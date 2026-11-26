/* ==========================================
   internStudent — JavaScript
========================================== */

document.addEventListener("DOMContentLoaded", function () {

    // ======================================
    // 1. МОБИЛЬДІ МӘЗІР
    // ======================================

    const menuToggle = document.getElementById("menuToggle");
    const navLinks = document.getElementById("navLinks");

    if (menuToggle && navLinks) {

        menuToggle.setAttribute("aria-expanded", "false");

        function closeMenu() {
            navLinks.classList.remove("active");
            menuToggle.textContent = "☰";
            menuToggle.setAttribute("aria-expanded", "false");
        }

        menuToggle.addEventListener("click", function () {

            const isOpen = navLinks.classList.toggle("active");

            menuToggle.textContent = isOpen ? "✕" : "☰";

            menuToggle.setAttribute(
                "aria-expanded",
                String(isOpen)
            );

        });

        navLinks.querySelectorAll("a").forEach(function (link) {

            link.addEventListener("click", closeMenu);

        });

        document.addEventListener("click", function (event) {

            if (
                !navLinks.contains(event.target) &&
                !menuToggle.contains(event.target)
            ) {
                closeMenu();
            }

        });

        document.addEventListener("keydown", function (event) {

            if (event.key === "Escape") {
                closeMenu();
            }

        });

    }


    // ======================================
    // 2. БЕЛСЕНДІ МӘЗІРДІ АНЫҚТАУ
    // ======================================

    const currentPath = window.location.pathname;

    document.querySelectorAll(".nav-links a").forEach(function (link) {

        const linkPath = new URL(link.href).pathname;

        const internshipPage =
            ["/product", "/internships"].includes(currentPath) &&
            ["/product", "/internships"].includes(linkPath);

        if (linkPath === currentPath || internshipPage) {

            link.classList.add("active");
            link.setAttribute("aria-current", "page");

        }

    });


    // ======================================
    // 3. ХАБАРЛАМАЛАРДЫ АВТОМАТТЫ ЖАБУ
    // ======================================

    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {

        alert.setAttribute("role", "status");

        setTimeout(function () {

            alert.style.transition = "opacity 0.4s ease";
            alert.style.opacity = "0";

            setTimeout(function () {

                alert.remove();

            }, 400);

        }, 7000);

    });


    // ======================================
    // 4. ӨТІНІМ БЕРУДІ РАСТАУ
    // ======================================

    const applicationForms = document.querySelectorAll(
        'form[action*="/apply/"]'
    );

    applicationForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const confirmed = window.confirm(
                "Осы тағылымдамаға өтінім жібергіңіз келе ме?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // ======================================
    // 5. ҚҰПИЯСӨЗДІ КӨРСЕТУ / ЖАСЫРУ
    // ======================================

    const passwordInputs = document.querySelectorAll(
        'input[type="password"]'
    );

    passwordInputs.forEach(function (input) {

        const wrapper = document.createElement("div");

        wrapper.style.position = "relative";

        input.parentNode.insertBefore(wrapper, input);

        wrapper.appendChild(input);

        input.style.paddingRight = "100px";

        const button = document.createElement("button");

        button.type = "button";
        button.textContent = "Көрсету";

        button.setAttribute(
            "aria-label",
            "Құпиясөзді көрсету"
        );

        button.style.position = "absolute";
        button.style.right = "12px";
        button.style.top = "50%";
        button.style.transform = "translateY(-50%)";
        button.style.border = "none";
        button.style.background = "transparent";
        button.style.color = "#5145e5";
        button.style.fontSize = "12px";
        button.style.fontWeight = "600";

        wrapper.appendChild(button);

        button.addEventListener("click", function () {

            const isHidden = input.type === "password";

            input.type = isHidden ? "text" : "password";

            button.textContent = isHidden
                ? "Жасыру"
                : "Көрсету";

            button.setAttribute(
                "aria-label",
                isHidden
                    ? "Құпиясөзді жасыру"
                    : "Құпиясөзді көрсету"
            );

        });

    });


    // ======================================
    // 6. TAM, SAM, SOM МӘНДЕРІН ТЕКСЕРУ
    // ======================================

    const tamInput = document.querySelector('[name="tam"]');
    const samInput = document.querySelector('[name="sam"]');
    const somInput = document.querySelector('[name="som"]');

    if (tamInput && samInput && somInput) {

        const marketForm = tamInput.closest("form");

        function validateMarket() {

            const tam = Number(tamInput.value);
            const sam = Number(samInput.value);
            const som = Number(somInput.value);

            samInput.setCustomValidity("");
            somInput.setCustomValidity("");

            if (sam > tam) {

                samInput.setCustomValidity(
                    "SAM мәні TAM мәнінен үлкен болмауы керек."
                );

            }

            if (som > sam) {

                somInput.setCustomValidity(
                    "SOM мәні SAM мәнінен үлкен болмауы керек."
                );

            }

            return (
                Number.isInteger(tam) &&
                Number.isInteger(sam) &&
                Number.isInteger(som) &&
                tam >= sam &&
                sam >= som &&
                som >= 0
            );

        }

        [tamInput, samInput, somInput].forEach(function (input) {

            input.addEventListener("input", validateMarket);

        });

        if (marketForm) {

            marketForm.addEventListener("submit", function (event) {

                if (!validateMarket()) {

                    event.preventDefault();

                    marketForm.reportValidity();

                    window.alert(
                        "TAM ≥ SAM ≥ SOM ≥ 0 шарты орындалуы керек."
                    );

                }

            });

        }

    }


    // ======================================
    // 7. ФОРМАНЫ ҚАЙТА ЖІБЕРУДЕН ҚОРҒАУ
    // ======================================

    const forms = document.querySelectorAll(
        'form[method="POST"], form[method="post"]'
    );

    forms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            if (event.defaultPrevented) {
                return;
            }

            if (form.dataset.submitting === "true") {

                event.preventDefault();
                return;

            }

            form.dataset.submitting = "true";

            const button = event.submitter ||
                form.querySelector(
                    'button[type="submit"], button:not([type])'
                );

            if (button) {

                button.dataset.originalText = button.textContent;

                button.textContent = "Жүктелуде...";

                button.disabled = true;

                button.style.opacity = "0.7";
                button.style.cursor = "wait";

            }

        });

    });


    // ======================================
    // 8. БЕТКЕ ҚАЙТЫП КЕЛГЕНДЕ ФОРМАНЫ ҚАЛПЫНА КЕЛТІРУ
    // ======================================

    window.addEventListener("pageshow", function () {

        forms.forEach(function (form) {

            delete form.dataset.submitting;

            form.querySelectorAll(
                "button[data-original-text]"
            ).forEach(function (button) {

                button.textContent = button.dataset.originalText;

                button.disabled = false;

                button.style.opacity = "";
                button.style.cursor = "";

                delete button.dataset.originalText;

            });

        });

    });


    // ======================================
    // 9. СТАТИСТИКАЛЫҚ САНДАРДЫҢ АНИМАЦИЯСЫ
    // ======================================

    const counters = document.querySelectorAll(".stat-card h2");

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if (!reducedMotion && "IntersectionObserver" in window) {

        const counterObserver = new IntersectionObserver(
            function (entries, observer) {

                entries.forEach(function (entry) {

                    if (!entry.isIntersecting) {
                        return;
                    }

                    const element = entry.target;

                    const target = Number(
                        element.textContent.trim()
                    );

                    if (
                        !Number.isSafeInteger(target) ||
                        target < 0
                    ) {

                        observer.unobserve(element);
                        return;

                    }

                    const duration = 1000;
                    const startTime = performance.now();

                    function animate(currentTime) {

                        const progress = Math.min(
                            (currentTime - startTime) / duration,
                            1
                        );

                        const value = Math.floor(
                            target * progress
                        );

                        element.textContent =
                            value.toLocaleString("kk-KZ");

                        if (progress < 1) {

                            requestAnimationFrame(animate);

                        }

                    }

                    requestAnimationFrame(animate);

                    observer.unobserve(element);

                });

            },
            { threshold: 0.3 }
        );

        counters.forEach(function (counter) {

            counterObserver.observe(counter);

        });

    }


    // ======================================
    // 10. ЖОҒАРЫ КӨТЕРІЛУ БАТЫРМАСЫ
    // ======================================

    const scrollButton = document.createElement("button");

    scrollButton.type = "button";
    scrollButton.textContent = "↑";

    scrollButton.setAttribute(
        "aria-label",
        "Беттің жоғарғы жағына өту"
    );

    Object.assign(scrollButton.style, {

        position: "fixed",
        bottom: "25px",
        right: "25px",
        width: "48px",
        height: "48px",
        borderRadius: "14px",
        border: "none",
        background: "#5145e5",
        color: "#ffffff",
        fontSize: "24px",
        fontWeight: "bold",
        boxShadow: "0 8px 25px rgba(79,70,229,0.25)",
        cursor: "pointer",
        zIndex: "999",
        display: "none"

    });

    document.body.appendChild(scrollButton);

    window.addEventListener("scroll", function () {

        scrollButton.style.display =
            window.scrollY > 350 ? "block" : "none";

    }, { passive: true });

    scrollButton.addEventListener("click", function () {

        window.scrollTo({

            top: 0,

            behavior: reducedMotion
                ? "instant"
                : "smooth"

        });

    });


    // ======================================
    // 11. JAVASCRIPT ІСКЕ ҚОСЫЛҒАНЫН ТЕКСЕРУ
    // ======================================

    console.log("internStudent JavaScript successfully loaded.");

});