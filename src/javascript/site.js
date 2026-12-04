(() => {
    "use strict";

    const menu = document.querySelector(".menu-toggle");
    const navigation = document.querySelector("#primary-nav");
    const compact = matchMedia("(max-width: 760px)");

    function syncMenu(expanded = false) {
        menu.hidden = !compact.matches;
        navigation.hidden = compact.matches && !expanded;
        menu.setAttribute("aria-expanded", String(expanded));
    }

    menu.addEventListener("click", () => syncMenu(navigation.hidden));
    compact.addEventListener("change", () => {
        const returnFocus = compact.matches && navigation.contains(document.activeElement);
        syncMenu();
        if (returnFocus) menu.focus();
    });
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
            syncMenu();
            menu.focus();
        }
    });
    syncMenu();

    document.querySelectorAll("[data-carousel]").forEach((carousel) => {
        const slides = [...carousel.querySelectorAll("[data-slide]")];
        const indicators = [...carousel.querySelectorAll("[data-index]")];
        const status = carousel.querySelector("[role='status']");
        let current = 0;

        function show(index, announce = true) {
            current = (index + slides.length) % slides.length;
            slides.forEach((slide, position) => { slide.hidden = position !== current; });
            indicators.forEach((indicator, position) => {
                if (position === current) indicator.setAttribute("aria-current", "true");
                else indicator.removeAttribute("aria-current");
            });
            if (announce) status.textContent = "Imagem " + (current + 1) + " de " + slides.length;
        }

        carousel.querySelector("[data-prev]").addEventListener("click", () => show(current - 1));
        carousel.querySelector("[data-next]").addEventListener("click", () => show(current + 1));
        indicators.forEach((indicator, position) => indicator.addEventListener("click", () => show(position)));
        carousel.setAttribute("data-active", "");
        carousel.querySelector(".carousel-controls").hidden = false;
        show(0, false);
    });

    document.querySelectorAll("[data-filters]").forEach((filters) => {
        const buttons = [...filters.querySelectorAll("button")];
        const groups = [...filters.closest("[data-gallery]").querySelectorAll("[data-group]")];
        buttons.forEach((button) => button.addEventListener("click", () => {
            buttons.forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
            groups.forEach((group) => {
                group.hidden = button.dataset.filter !== "all" && button.dataset.filter !== group.dataset.group;
            });
        }));
        filters.hidden = false;
    });

    const form = document.querySelector("[data-quote]");
    if (!form) return;

    const fields = form.querySelector(".fields");
    const product = form.elements.produto;
    const date = form.elements.data;
    const messageArea = form.querySelector("[data-message]");
    const preview = form.querySelector("#message-preview");
    const feedback = form.querySelector("[data-feedback]");
    const number = form.dataset.number;
    const products = new Map([...product.options].filter((option) => option.value)
        .map((option) => [option.value, option.textContent]));
    const selected = new URLSearchParams(location.search).get("produto");
    if (products.has(selected)) product.value = selected;

    function setMinDate() {
        const today = new Date();
        const local = [today.getFullYear(), today.getMonth() + 1, today.getDate()];
        date.min = local.map((part) => String(part).padStart(2, "0")).join("-");
    }

    function prepare() {
        setMinDate();
        preview.disabled = true;
        preview.setCustomValidity("");
        messageArea.hidden = true;
        if (!form.reportValidity() || !products.has(product.value)) return;
        const parts = ["Olá, Dona Vilma! Gostaria de solicitar um orçamento.", "", "Produto: " + products.get(product.value)];
        const entries = [
            ["Nome", form.elements.nome.value],
            ["Data do evento", date.value.split("-").reverse().join("/")],
            ["Pessoas ou quantidade", form.elements.quantidade.value],
            ["Tema e referências", form.elements.referencias.value],
            ["Observações", form.elements.observacoes.value],
        ];
        entries.forEach(([label, value]) => {
            if (value.trim()) parts.push(label + ": " + value.trim());
        });
        parts.push("", "Poderia informar as opções e a disponibilidade?");
        feedback.textContent = "";
        preview.value = parts.join("\n");
        preview.disabled = false;
        messageArea.hidden = false;
        preview.focus();
    }

    fields.addEventListener("input", () => {
        messageArea.hidden = true;
        preview.disabled = true;
        preview.setCustomValidity("");
    });
    preview.addEventListener("input", () => {
        preview.setCustomValidity(preview.value.trim() ? "" : "Escreva uma mensagem para continuar.");
        feedback.textContent = "";
    });
    form.querySelector("[data-prepare]").addEventListener("click", prepare);
    form.addEventListener("submit", (event) => {
        event.preventDefault();
        if (preview.disabled) {
            prepare();
            return;
        }
        setMinDate();
        if (!form.reportValidity() || !products.has(product.value) || !preview.value.trim()) return;
        if (!/^55[1-9][0-9]9[0-9]{8}$/.test(number)) return;
        location.assign("https://wa.me/" + number + "?text=" + encodeURIComponent(preview.value.trim()));
    });

    form.querySelector("[data-copy]").addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(preview.value);
            feedback.textContent = "Mensagem copiada.";
        } catch {
            preview.focus();
            preview.select();
            feedback.textContent = "A mensagem foi selecionada. Use o comando de copiar do seu dispositivo.";
        }
    });

    setMinDate();
    form.hidden = false;
})();
