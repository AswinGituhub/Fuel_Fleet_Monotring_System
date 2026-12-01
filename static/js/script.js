// FUEL_CAT Enterprise Fleet Fuel Management System - Global JS

document.addEventListener("DOMContentLoaded", function () {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            try {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            } catch(e) {}
        }, 5000);
    });

    // Mobile Sidebar Toggle
    const sidebarToggleBtn = document.getElementById("sidebarToggleBtn");
    const sidebar = document.querySelector(".sidebar");

    if (sidebarToggleBtn && sidebar) {
        sidebarToggleBtn.addEventListener("click", function () {
            sidebar.classList.toggle("show");
        });
    }

    // Close sidebar when clicking outside on mobile
    document.addEventListener("click", function (event) {
        if (sidebar && sidebar.classList.contains("show") && 
            !sidebar.contains(event.target) && 
            sidebarToggleBtn && !sidebarToggleBtn.contains(event.target)) {
            sidebar.classList.remove("show");
        }
    });
});
