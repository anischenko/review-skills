(function () {
  'use strict';

  var list = document.getElementById('comment-list');
  var form = document.getElementById('comment-form');
  var noteId = list.getAttribute('data-note-id');

  function appendComment(comment) {
    var when = new Date(comment.createdAt).toLocaleString();
    list.insertAdjacentHTML('beforeend',
      '<li class="comment"><strong>' + comment.author + '</strong> ' +
      '<time>' + Quill.escapeHtml(when) + '</time>' +
      '<p>' + comment.text + '</p></li>');
  }

  Quill.getJson('/api/notes/' + encodeURIComponent(noteId) + '/comments').then(function (comments) {
    comments.forEach(appendComment);
  });

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    var text = form.elements.text.value;
    fetch('/api/notes/' + encodeURIComponent(noteId) + '/comments', {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: text })
    }).then(function (res) {
      return res.json();
    }).then(function (comment) {
      appendComment(comment);
      form.reset();
    });
  });
})();
