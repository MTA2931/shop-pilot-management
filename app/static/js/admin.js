
'use strict';

document.addEventListener('DOMContentLoaded', () => {

    /* =====================================================
       1. Sidebar Management
    ===================================================== */

    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');

    const desktopToggle = document.getElementById('sidebarToggle');
    const mobileToggle = document.getElementById('mobileMenuButton');

    const STORAGE_KEY = 'adminSidebarCollapsed';

    // Restore desktop sidebar state
    if (window.innerWidth > 900) {
        const savedState = localStorage.getItem(STORAGE_KEY);

        if (savedState === 'true') {
            document.body.classList.add('sidebar-collapsed');
        }
    }

    // Desktop collapse
    desktopToggle?.addEventListener('click', () => {

        document.body.classList.toggle('sidebar-collapsed');

        const collapsed = document.body.classList.contains(
            'sidebar-collapsed'
        );

        localStorage.setItem(STORAGE_KEY, String(collapsed));

    });

    // Mobile sidebar
    function openMobileSidebar() {

        if (!sidebar || window.innerWidth > 900) return;

        sidebar.classList.add('mobile-open');
        overlay?.classList.add('active');

        document.body.classList.add('mobile-sidebar-open');

        mobileToggle?.setAttribute('aria-expanded', 'true');

    }

    function closeMobileSidebar() {

        sidebar?.classList.remove('mobile-open');
        overlay?.classList.remove('active');

        document.body.classList.remove('mobile-sidebar-open');

        mobileToggle?.setAttribute('aria-expanded', 'false');

    }

    mobileToggle?.addEventListener('click', () => {

        if (sidebar?.classList.contains('mobile-open')) {
            closeMobileSidebar();
        } else {
            openMobileSidebar();
        }

    });

    overlay?.addEventListener('click', closeMobileSidebar);

    // Close sidebar after navigation
    sidebar?.querySelectorAll('.menu-item').forEach(item => {

        item.addEventListener('click', () => {

            if (window.innerWidth <= 900) {
                closeMobileSidebar();
            }

        });

    });

    // Close sidebar with Escape
    document.addEventListener('keydown', event => {

        if (event.key === 'Escape') {
            closeMobileSidebar();
            closeAllDropdowns();
        }

    });

    // Handle resize
    window.addEventListener('resize', () => {

        if (window.innerWidth > 900) {
            closeMobileSidebar();
        }

    });


    /* =====================================================
       2. Theme Management
       Dark theme is the default ShopPilot theme.
    ===================================================== */

    const html = document.documentElement;

    html.setAttribute('data-theme', 'dark');


    /* =====================================================
       3. Confirmation Dialogs
    ===================================================== */

    const confirmElements = document.querySelectorAll(
        '.confirm-delete, .confirm-action'
    );

    confirmElements.forEach(element => {

        element.addEventListener('click', event => {

            const message = element.dataset.confirm ||
                'آیا از انجام این عملیات اطمینان دارید؟';

            if (!window.confirm(message)) {
                event.preventDefault();
                event.stopPropagation();
            }

        });

    });


    /* =====================================================
       4. Modal Management
    ===================================================== */

    const modals = document.querySelectorAll('.modal');

    function openModal(modal) {

        if (!modal) return;

        modal.style.display = 'flex';
        modal.classList.add('active');

        document.body.classList.add('modal-open');

        modal.setAttribute('aria-hidden', 'false');

    }

    function closeModal(modal) {

        if (!modal) return;

        modal.style.display = 'none';
        modal.classList.remove('active');

        modal.setAttribute('aria-hidden', 'true');

        if (!document.querySelector('.modal.active')) {
            document.body.classList.remove('modal-open');
        }

    }

    modals.forEach(modal => {

        // Open buttons
        document.querySelectorAll(
            `[data-modal-target="#${modal.id}"]`
        ).forEach(button => {

            button.addEventListener('click', () => {
                openModal(modal);
            });

        });

        // Close buttons
        modal.querySelectorAll(
            '.close-modal, [data-modal-close]'
        ).forEach(button => {

            button.addEventListener('click', () => {
                closeModal(modal);
            });

        });

        // Close when clicking outside modal content
        modal.addEventListener('click', event => {

            if (event.target === modal) {
                closeModal(modal);
            }

        });

    });


    /* =====================================================
       5. Dropdown Management
    ===================================================== */

    const dropdowns = document.querySelectorAll('.dropdown');

    function closeAllDropdowns(except = null) {

        dropdowns.forEach(dropdown => {

            if (dropdown === except) return;

            dropdown.classList.remove('active');

            const menu = dropdown.querySelector('.dropdown-menu');
            const toggle = dropdown.querySelector('.dropdown-toggle');

            menu?.classList.remove('active');
            toggle?.setAttribute('aria-expanded', 'false');

        });

    }

    dropdowns.forEach(dropdown => {

        const toggle = dropdown.querySelector('.dropdown-toggle');
        const menu = dropdown.querySelector('.dropdown-menu');

        if (!toggle || !menu) return;

        toggle.setAttribute('aria-expanded', 'false');

        toggle.addEventListener('click', event => {

            event.stopPropagation();

            const isOpen = dropdown.classList.contains('active');

            closeAllDropdowns();

            if (!isOpen) {

                dropdown.classList.add('active');
                menu.classList.add('active');

                toggle.setAttribute('aria-expanded', 'true');

            }

        });

    });

    document.addEventListener('click', event => {

        if (!event.target.closest('.dropdown')) {
            closeAllDropdowns();
        }

    });


    /* =====================================================
       6. Form Validation Enhancement
    ===================================================== */

    const enhancedForms = document.querySelectorAll(
        'form.form-enhanced'
    );

    enhancedForms.forEach(form => {

        form.querySelectorAll('input, select, textarea').forEach(field => {

            field.addEventListener('input', () => {
                field.classList.remove('invalid');
            });

            field.addEventListener('change', () => {
                field.classList.remove('invalid');
            });

        });

        form.addEventListener('submit', event => {

            let firstInvalid = null;

            form.querySelectorAll(
                'input, select, textarea'
            ).forEach(field => {

                if (!field.checkValidity()) {

                    field.classList.add('invalid');

                    if (!firstInvalid) {
                        firstInvalid = field;
                    }

                }

            });

            if (firstInvalid) {

                event.preventDefault();

                firstInvalid.focus();

            }

        });

    });


    /* =====================================================
       7. Loading Buttons
    ===================================================== */

    document.querySelectorAll('.btn-loading').forEach(button => {

        const form = button.closest('form');

        if (!form) return;

        button.addEventListener('click', () => {

            if (button.type === 'button') return;

            // Wait for native form validation and submission.
            requestAnimationFrame(() => {

                if (!form.checkValidity()) return;

                if (button.disabled) return;

                button.classList.add('loading');
                button.disabled = true;

                button.dataset.originalText =
                    button.innerHTML;

                button.innerHTML = `
                    <i class="fa-solid fa-spinner fa-spin"></i>
                    در حال پردازش...
                `;

            });

        });

    });


    /* =====================================================
       8. Current Date and Time
    ===================================================== */

    const dateElement = document.getElementById('currentDateTime');

    function updateDateTime() {

        if (!dateElement) return;

        dateElement.textContent = new Intl.DateTimeFormat(
            'fa-IR',
            {
                dateStyle: 'medium',
                timeStyle: 'short'
            }
        ).format(new Date());

    }

    updateDateTime();

    setInterval(updateDateTime, 60000);


    /* =====================================================
       9. Auto Dismiss Flash Messages
    ===================================================== */

    document.querySelectorAll('.flash-message').forEach(message => {

        message.setAttribute('role', 'status');

        // Only dismiss success and informational messages.
        if (
            message.classList.contains('success') ||
            message.classList.contains('info')
        ) {

            setTimeout(() => {

                message.classList.add('flash-dismissed');

                setTimeout(() => {
                    message.remove();
                }, 300);

            }, 5000);

        }

    });


    /* =====================================================
       10. Prevent Accidental Double Form Submission
    ===================================================== */

    document.querySelectorAll('form[data-prevent-double-submit]').forEach(form => {

        let submitted = false;

        form.addEventListener('submit', event => {

            if (submitted) {
                event.preventDefault();
                return;
            }

            if (!form.checkValidity()) return;

            submitted = true;

        });

    });

});
