(function () {
    var el = document.getElementById('tracker');
    if (!el) return;

    fetch(el.getAttribute('data-summary-url'), { credentials: 'same-origin' })
        .then(function (response) { return response.json(); })
        .then(function (summary) {
            el.innerHTML = '<p>' + summary.status + ' &middot; ' +
                summary.weightKg.toFixed(1) + ' kg</p>';
        });
})();
