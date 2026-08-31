/*
 * Aparición suave de imágenes: cada <img class="js-fade"> arranca transparente
 * (ver .js-fade en el CSS) y hace fade-in al terminar de cargar. Cubre el caso
 * de imágenes que ya están en caché y no disparan el evento "load".
 */
(function () {
  function marcar(img) {
    img.classList.add('is-loaded');
  }

  function init() {
    document.querySelectorAll('img.js-fade').forEach(function (img) {
      if (img.complete && img.naturalWidth > 0) {
        marcar(img);
      } else {
        img.addEventListener('load', function () { marcar(img); }, { once: true });
        img.addEventListener('error', function () { marcar(img); }, { once: true });
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
