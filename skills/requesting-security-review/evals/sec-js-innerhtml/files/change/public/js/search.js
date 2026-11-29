(function () {
  'use strict';

  var title = document.getElementById('results-title');
  var results = document.getElementById('results');
  var query = Quill.getParam('q') || '';

  title.innerHTML = 'Results for <em>' + query + '</em>';

  if (query.trim() === '') {
    results.innerHTML = '<li class="muted">Type something to search your notes.</li>';
    return;
  }

  Quill.getJson('/api/notes/search?q=' + encodeURIComponent(query)).then(function (hits) {
    results.innerHTML = hits.map(function (hit) {
      return '<li><a href="/notes/' + encodeURIComponent(hit.id) + '">' +
        Quill.escapeHtml(hit.title) + '</a></li>';
    }).join('');
    if (hits.length === 0) {
      results.innerHTML = '<li class="muted">No notes match your search.</li>';
    }
  }).catch(function () {
    results.textContent = 'Search is unavailable right now.';
  });
})();
