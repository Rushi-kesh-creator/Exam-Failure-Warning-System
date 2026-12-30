/* =====================================================================
   AI Exam Failure Warning System — Frontend UI Interactions
   ===================================================================== */

document.addEventListener('DOMContentLoaded', function () {
    const shell = document.getElementById('appShell');
    const toggleBtn = document.getElementById('sidebarToggle');
    const backdrop = document.getElementById('sidebarBackdrop');

    // Sidebar collapse / mobile drawer
    if (shell && toggleBtn) {
        const storageKey = 'ed_sidebar_collapsed';
        const isDesktop = () => window.matchMedia('(min-width: 992px)').matches;

        if (isDesktop() && localStorage.getItem(storageKey) === 'true') {
            shell.classList.add('sidebar-collapsed');
        }

        toggleBtn.addEventListener('click', function () {
            if (isDesktop()) {
                const collapsed = shell.classList.toggle('sidebar-collapsed');
                localStorage.setItem(storageKey, collapsed ? 'true' : 'false');
            } else {
                shell.classList.toggle('sidebar-mobile-open');
            }
        });

        if (backdrop) {
            backdrop.addEventListener('click', function () {
                shell.classList.remove('sidebar-mobile-open');
            });
        }

        window.addEventListener('resize', function () {
            if (isDesktop()) {
                shell.classList.remove('sidebar-mobile-open');
            }
        });

        // Close mobile drawer when clicking a navigation link
        shell.querySelectorAll('.sidebar-link').forEach(function (link) {
            link.addEventListener('click', function () {
                if (!isDesktop()) {
                    shell.classList.remove('sidebar-mobile-open');
                }
            });
        });
    }

    // Highlight active sidebar link automatically (in addition to Jinja active checks)
    const currentPath = window.location.pathname;
    document.querySelectorAll('.sidebar-link[href]').forEach(function (link) {
        const href = link.getAttribute('href');
        if (!href || href.includes('#') || href.includes('logout')) return;
        if (link.classList.contains('active')) return;
        if (href === currentPath) {
            link.classList.add('active');
        }
    });

    // Password visibility toggle buttons
    document.querySelectorAll('[data-toggle-password]').forEach(function (btn) {
        btn.addEventListener('click', function () {
            const targetId = btn.getAttribute('data-toggle-password');
            const input = document.getElementById(targetId);
            if (!input) return;
            const icon = btn.querySelector('i');
            if (input.type === 'password') {
                input.type = 'text';
                if (icon) icon.className = 'bi bi-eye-slash';
            } else {
                input.type = 'password';
                if (icon) icon.className = 'bi bi-eye';
            }
        });
    });

    // Auto-dismiss non-danger flash messages after 6 seconds
    document.querySelectorAll('.ed-flash-container .alert:not(.alert-danger)').forEach(function (alertEl) {
        setTimeout(function () {
            if (typeof bootstrap !== 'undefined' && bootstrap.Alert) {
                const instance = bootstrap.Alert.getOrCreateInstance(alertEl);
                instance.close();
            }
        }, 6000);
    });
});
