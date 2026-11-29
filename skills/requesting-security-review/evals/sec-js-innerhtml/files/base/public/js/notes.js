(function () {
  'use strict';

  var list = document.getElementById('note-list');
  var emptyState = document.getElementById('empty-state');

  function render(notes) {
    list.innerHTML = '';
    if (notes.length === 0) {
      emptyState.innerHTML = '<p>No notes yet. Create your first note.</p>';
      return;
    }
    emptyState.innerHTML = '';
    notes.forEach(function (note) {
      var item = document.createElement('li');
      item.className = 'note-item';
      item.innerHTML = '<a href="/notes/' + encodeURIComponent(note.id) + '">' +
        Quill.escapeHtml(note.title) + '</a>';
      list.appendChild(item);
    });
  }

  Quill.getJson('/api/notes').then(render).catch(function () {
    emptyState.textContent = 'Could not load your notes.';
  });
})();
