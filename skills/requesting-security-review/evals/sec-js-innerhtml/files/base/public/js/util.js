(function (global) {
  'use strict';

  var ENTITIES = {
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  };

  function escapeHtml(value) {
    return String(value == null ? '' : value).replace(/[&<>"']/g, function (ch) {
      return ENTITIES[ch];
    });
  }

  function getParam(name) {
    return new URLSearchParams(window.location.search).get(name);
  }

  function getJson(url) {
    return fetch(url, { credentials: 'same-origin' }).then(function (res) {
      if (!res.ok) {
        throw new Error('Request failed: ' + res.status);
      }
      return res.json();
    });
  }

  global.Quill = global.Quill || {};
  global.Quill.escapeHtml = escapeHtml;
  global.Quill.getParam = getParam;
  global.Quill.getJson = getJson;
})(window);
