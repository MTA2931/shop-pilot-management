
document.addEventListener('DOMContentLoaded', function () {

    // Sidebar toggle for mobile
    const sidebar = document.querySelector('.sidebar');
    const mainContent = document.querySelector('.main-content');
    const sidebarToggle = document.querySelector('.sidebar-toggle');
    const themeToggle = document.querySelector('.theme-toggle');

    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function () {
            sidebar.classList.toggle('collapsed');

            if (mainContent) {
                mainContent.classList.toggle('expanded');
            }
        });
    }

    // Theme toggle
    if (themeToggle) {
        const html = document.documentElement;

        // Restore saved theme
        const savedTheme = localStorage.getItem('theme');

        if (savedTheme) {
            html.setAttribute('data-theme', savedTheme);
        }

        themeToggle.addEventListener('click', function () {
            const currentTheme = html.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

            html.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
        });
    }

    // Confirmation dialogs for destructive actions
    const confirmLinks = document.querySelectorAll(
        '.confirm-delete, .confirm-action'
    );

    confirmLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            if (!confirm('Are you sure you want to perform this action?')) {
                e.preventDefault();
            }
        });
    });

    // Modal handling
    const modals = document.querySelectorAll('.modal');

    modals.forEach(modal => {
        const openBtns = modal.querySelectorAll('.open-modal');
        const closeBtn = modal.querySelector('.close-modal');

        openBtns.forEach(btn => {
            btn.addEventListener('click', function () {
                modal.style.display = 'block';
            });
        });

        if (closeBtn) {
            closeBtn.addEventListener('click', function () {
                modal.style.display = 'none';
            });
        }

        // Close on outside click
        window.addEventListener('click', function (e) {
            if (e.target === modal) {
                modal.style.display = 'none';
            }
        });
    });

    // Form enhancements
    const forms = document.querySelectorAll('form.form-enhanced');

    forms.forEach(form => {
        form.addEventListener('submit', function () {
            const invalids = form.querySelectorAll('.invalid');

            invalids.forEach(field => {
                field.classList.remove('invalid');
            });
        });
    });

    // Loading state buttons
    const loadingBtns = document.querySelectorAll('.btn-loading');

    loadingBtns.forEach(btn => {
        btn.addEventListener('click', function () {
            const form = this.closest('form');

            if (form) {
                this.disabled = true;
                this.classList.add('loading');
            }
        });
    });

    // Dropdown handling
    const dropdowns = document.querySelectorAll('.dropdown');

    dropdowns.forEach(dropdown => {
        const toggle = dropdown.querySelector('.dropdown-toggle');
        const menu = dropdown.querySelector('.dropdown-menu');

        if (toggle && menu) {
            toggle.addEventListener('click', function (e) {
                e.stopPropagation();
                menu.classList.toggle('active');
            });
        }

        // Close dropdown on outside click
        document.addEventListener('click', function (e) {
            if (!dropdown.contains(e.target) && menu) {
                menu.classList.remove('active');
            }
        });
    });

});
