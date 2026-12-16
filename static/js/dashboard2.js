document.addEventListener("DOMContentLoaded", function () {

    // Sidebar Navigation

    const buttons = document.querySelectorAll(".menu-button[data-page]");

    const pages = document.querySelectorAll(".page");

    buttons.forEach(button => {

        button.addEventListener("click", function () {

            const page = this.dataset.page;

            pages.forEach(section => {
                section.classList.add("hidden");
            });

            document
                .getElementById(page)
                .classList.remove("hidden");

            buttons.forEach(btn => {
                btn.classList.remove("active");
            });

            this.classList.add("active");

        });

    });

});