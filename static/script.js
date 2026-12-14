// Confirm before deleting
document.querySelectorAll("form[data-confirm]").forEach(function (form) {
  form.addEventListener("submit", function (e) {
    if (!confirm(form.dataset.confirm)) e.preventDefault();
  });
});

// Auto-dismiss success messages
setTimeout(function () {
  document.querySelectorAll(".flash-success").forEach(function (el) {
    el.style.opacity = "0";
    setTimeout(function () { el.remove(); }, 400);
  });
}, 3500);
