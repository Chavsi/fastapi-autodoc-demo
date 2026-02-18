/**
 * AssetKit Frontend JS
 */

// Theme handling
document.addEventListener('DOMContentLoaded', () => {
    // Load saved theme
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);

    // Theme toggle
    const themeController = document.querySelector('.theme-controller');
    if (themeController) {
        themeController.checked = savedTheme === 'dark';
        themeController.addEventListener('change', (e) => {
            const theme = e.target.checked ? 'dark' : 'light';
            document.documentElement.setAttribute('data-theme', theme);
            localStorage.setItem('theme', theme);
        });
    }
});

// Alert system
const Alerts = {
    container: null,

    init() {
        this.container = document.getElementById('alerts');
    },

    show(message, type = 'info', duration = 5000) {
        if (!this.container) this.init();

        const alertClass = {
            'success': 'alert-success',
            'error': 'alert-error',
            'warning': 'alert-warning',
            'info': 'alert-info'
        }[type] || 'alert-info';

        const alert = document.createElement('div');
        alert.className = `alert ${alertClass} shadow-lg`;
        alert.innerHTML = `
            <span>${message}</span>
            <button class="btn btn-ghost btn-sm" onclick="this.parentElement.remove()">×</button>
        `;

        this.container.appendChild(alert);

        if (duration > 0) {
            setTimeout(() => alert.remove(), duration);
        }
    },

    success(message) { this.show(message, 'success'); },
    error(message) { this.show(message, 'error'); },
    warning(message) { this.show(message, 'warning'); },
    info(message) { this.show(message, 'info'); }
};

// HTMX event handlers
document.body.addEventListener('htmx:responseError', (e) => {
    const response = e.detail.xhr.response;
    try {
        const data = JSON.parse(response);
        Alerts.error(data.detail || 'An error occurred');
    } catch {
        Alerts.error('An error occurred');
    }
});

document.body.addEventListener('htmx:sendError', () => {
    Alerts.error('Network error. Please check your connection.');
});

// Format stats response
document.body.addEventListener('htmx:afterSwap', (e) => {
    if (e.target.classList.contains('stats')) {
        try {
            const data = JSON.parse(e.target.textContent);
            e.target.innerHTML = `
                <div class="stat">
                    <div class="stat-title">Users</div>
                    <div class="stat-value">${data.users}</div>
                </div>
                <div class="stat">
                    <div class="stat-title">Devices</div>
                    <div class="stat-value">${data.devices}</div>
                </div>
                <div class="stat">
                    <div class="stat-title">Assignments</div>
                    <div class="stat-value">${data.logs}</div>
                </div>
            `;
        } catch {
            // Not JSON, leave as-is
        }
    }
});

// Global exports
window.Alerts = Alerts;
