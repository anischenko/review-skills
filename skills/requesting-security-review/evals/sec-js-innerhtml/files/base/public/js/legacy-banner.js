(function () {
  'use strict';

  var message = decodeURIComponent(window.location.hash.slice(1));
  if (message) {
    document.write('<div class="banner">' + message + '</div>');
  }
})();
