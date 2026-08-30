/*
 * Animaciones GSAP de Taller El Dudu.
 *
 * Dos niveles segun prefers-reduced-motion:
 *   - Movimiento completo: hero por palabras, giros 3D, parallax, wipes, bucles.
 *   - Movimiento reducido: solo apariciones por opacidad (sin desplazamiento,
 *     sin parallax, sin animaciones infinitas). El sitio nunca queda "muerto".
 * Si GSAP no carga, el contenido queda visible tal cual.
 */
(function () {
  const gsap = window.gsap;
  if (!gsap) return;

  const ST = window.ScrollTrigger;
  if (ST) gsap.registerPlugin(ST);

  const motion = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const $ = (sel, ctx) => (ctx || document).querySelector(sel);
  const $$ = (sel, ctx) => Array.from((ctx || document).querySelectorAll(sel));
  const list = (t) => (Array.isArray(t) ? t : $$(t)).filter(Boolean);

  /**
   * Revela elementos al entrar en viewport (una sola vez).
   * Con movimiento reducido ignora x/y/scale/rotation: solo hace fade.
   */
  function reveal(targets, opts) {
    const items = list(targets);
    if (!items.length) return;
    opts = opts || {};

    const vars = motion
      ? {
          opacity: 0,
          y: opts.y != null ? opts.y : 28,
          x: opts.x || 0,
          scale: opts.scale != null ? opts.scale : 1,
          rotationX: opts.rotationX || 0,
          transformOrigin: opts.transformOrigin || '50% 50%',
          duration: opts.duration || 0.7,
          ease: opts.ease || 'power3.out',
          stagger: opts.stagger != null ? opts.stagger : 0.09,
        }
      : {
          opacity: 0,
          duration: 0.45,
          ease: 'power1.out',
          stagger: opts.stagger ? 0.05 : 0,
        };

    vars.delay = opts.delay || 0;
    vars.clearProps = 'transform,opacity,filter';
    if (opts.rotationX && motion) gsap.set(items, { transformPerspective: 900 });
    if (ST) {
      vars.scrollTrigger = {
        trigger: opts.trigger || items[0],
        start: opts.start || 'top 85%',
        once: true,
      };
    }
    gsap.from(items, vars);
  }

  // Parte un titular en palabras animables sin perder los <span> de color.
  function splitWords(root) {
    if (!root) return [];
    const original = Array.from(root.childNodes);
    const words = [];
    root.textContent = '';
    original.forEach((node) => {
      if (node.nodeType === 3) {
        node.textContent.split(/\s+/).filter(Boolean).forEach((word) => {
          const span = document.createElement('span');
          span.style.display = 'inline-block';
          span.style.willChange = 'transform';
          span.textContent = word;
          root.appendChild(span);
          root.appendChild(document.createTextNode(' '));
          words.push(span);
        });
      } else if (node.nodeType === 1) {
        node.style.display = 'inline-block';
        node.style.willChange = 'transform';
        root.appendChild(node);
        root.appendChild(document.createTextNode(' '));
        words.push(node);
      }
    });
    return words;
  }

  function init() {
    /* ---------- Navbar ---------- */
    const header = $('[data-site-header]');
    if (header) {
      const setScrolled = () =>
        header.classList.toggle('is-scrolled', window.scrollY > 30);
      setScrolled();
      window.addEventListener('scroll', setScrolled, { passive: true });

      if (motion) {
        gsap.from(header.querySelectorAll('nav > *'), {
          y: -14,
          opacity: 0,
          duration: 0.5,
          ease: 'power2.out',
          stagger: 0.06,
          clearProps: 'transform,opacity',
        });
      }
    }

    /* ---------- WhatsApp flotante ---------- */
    const whatsapp = document.querySelector('a[aria-label="Contactar por WhatsApp"]');
    if (whatsapp) {
      if (motion) {
        gsap.from(whatsapp, {
          scale: 0,
          opacity: 0,
          duration: 0.5,
          delay: 0.6,
          ease: 'back.out(1.7)',
          clearProps: 'opacity',
          onComplete: () =>
            gsap.to(whatsapp, {
              y: -5,
              duration: 1.8,
              ease: 'sine.inOut',
              repeat: -1,
              yoyo: true,
            }),
        });
      } else {
        gsap.from(whatsapp, { opacity: 0, duration: 0.4, delay: 0.4 });
      }
    }

    /* ================================================================
     * HERO (portada del inicio)
     * ============================================================== */
    const heroContent = $('[data-hero-content]');
    if (heroContent) {
      const badge = heroContent.querySelector('span.inline-flex');
      const heading = heroContent.querySelector('h1');
      const rest = $$(':scope > p, :scope > div', heroContent);

      if (motion) {
        const words = splitWords(heading);
        const tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
        if (badge) tl.from(badge, { y: -16, opacity: 0, scale: 0.9, duration: 0.5 });
        if (words.length) {
          tl.from(
            words,
            {
              yPercent: 120,
              opacity: 0,
              rotationX: -60,
              transformOrigin: '50% 100%',
              duration: 0.8,
              stagger: 0.05,
              clearProps: 'transform,opacity',
            },
            '-=0.2'
          );
        }
        if (rest.length) {
          tl.from(
            rest,
            { y: 24, opacity: 0, duration: 0.6, stagger: 0.1, clearProps: 'transform,opacity' },
            '-=0.4'
          );
        }

        const glow = $('[data-hero-glow]');
        if (glow) {
          gsap.to(glow, {
            scale: 1.15,
            opacity: 0.55,
            duration: 6,
            ease: 'sine.inOut',
            repeat: -1,
            yoyo: true,
            transformOrigin: 'top right',
          });
        }
        if (ST) {
          gsap.to('#inicio', {
            backgroundPosition: '50% 35%',
            ease: 'none',
            scrollTrigger: { trigger: '#inicio', start: 'top top', end: 'bottom top', scrub: true },
          });
        }
      } else {
        gsap.from([badge, heading, ...rest].filter(Boolean), {
          opacity: 0,
          duration: 0.5,
          stagger: 0.08,
          ease: 'power1.out',
        });
      }
    }

    /* ================================================================
     * Titulares de seccion (generico)
     * ============================================================== */
    $$('section h1.font-display, section h2.font-display').forEach((title) => {
      if (title.closest('[data-hero-content]')) return;
      if (title.closest('[data-anim="page-header"]')) return;
      if (title.closest('[data-anim="producto"]')) return;
      if (title.closest('[data-cotiza-content]')) return;
      const group = [title];
      const p = title.parentElement && title.parentElement.querySelector('p');
      if (p) group.push(p);
      reveal(group, { y: 26, stagger: 0.12, trigger: title });
    });

    /* ================================================================
     * INICIO
     * ============================================================== */

    reveal('[data-anim="pilares"] .card', {
      trigger: '[data-anim="pilares"]',
      y: 34,
      scale: 0.96,
      stagger: 0.1,
    });

    // Cotiza llantas y neumáticos: contenido entra desde la izquierda
    const cotiza = $('[data-cotiza-content]');
    if (cotiza) {
      reveal($$(':scope > *', cotiza), {
        trigger: '[data-anim="cotiza"]',
        x: motion ? -32 : 0,
        y: motion ? 0 : 12,
        stagger: 0.08,
        start: 'top 78%',
      });
    }

    // Servicios: mosaicos con giro 3D
    const servicioTiles = $$('#servicios [onclick*="showModal"]');
    if (servicioTiles.length) {
      reveal(servicioTiles, {
        trigger: '#servicios .grid',
        y: 44,
        rotationX: -28,
        transformOrigin: '50% 100%',
        duration: 0.8,
        stagger: 0.06,
      });
    }

    // Proceso: numeros 01/02/03
    const proceso = $('#proceso');
    if (proceso) {
      const nums = $$('#proceso .card > span');
      const bodies = $$('#proceso .card > h3, #proceso .card > p');
      if (motion && ST) {
        gsap.from(nums, {
          x: -40,
          opacity: 0,
          scale: 1.6,
          filter: 'blur(10px)',
          transformOrigin: '0% 50%',
          duration: 0.7,
          ease: 'power3.out',
          stagger: 0.14,
          clearProps: 'transform,opacity,filter',
          scrollTrigger: { trigger: '#proceso .grid', start: 'top 82%', once: true },
        });
        gsap.from(bodies, {
          y: 18,
          opacity: 0,
          duration: 0.6,
          ease: 'power2.out',
          stagger: 0.08,
          clearProps: 'transform,opacity',
          scrollTrigger: { trigger: '#proceso .grid', start: 'top 78%', once: true },
        });
      } else {
        reveal(nums.concat(bodies), { trigger: '#proceso .grid', stagger: 0.06 });
      }
    }

    // Talleres (preview): tarjetas desde lados opuestos
    const tallerCards = $$('[data-anim="talleres"] .card');
    if (tallerCards.length) {
      if (motion && ST) {
        gsap.from(tallerCards, {
          x: (i) => (i % 2 ? 70 : -70),
          opacity: 0,
          duration: 0.8,
          ease: 'power3.out',
          stagger: 0.12,
          clearProps: 'transform,opacity',
          scrollTrigger: { trigger: '[data-anim="talleres"] .grid', start: 'top 82%', once: true },
        });
      } else {
        reveal(tallerCards, { trigger: '[data-anim="talleres"] .grid', stagger: 0.1 });
      }
    }

    // Ofertas: banda roja con wipe + etiquetas que laten
    const ofertas = $('#ofertas');
    if (ofertas) {
      if (motion && ST) {
        gsap.from(ofertas, {
          clipPath: 'inset(0% 0% 100% 0%)',
          duration: 0.9,
          ease: 'power3.inOut',
          scrollTrigger: { trigger: ofertas, start: 'top 80%', once: true },
        });
        gsap.from('#ofertas .grid > *', {
          y: 40,
          opacity: 0,
          scale: 0.97,
          duration: 0.7,
          ease: 'power3.out',
          stagger: 0.1,
          clearProps: 'transform,opacity',
          scrollTrigger: { trigger: '#ofertas .grid', start: 'top 80%', once: true },
        });
        const badges = $$('#ofertas .grid span.bg-shop-red');
        if (badges.length) {
          gsap.from(badges, {
            scale: 0,
            rotation: -12,
            duration: 0.5,
            ease: 'back.out(2.2)',
            stagger: 0.08,
            delay: 0.3,
            scrollTrigger: { trigger: '#ofertas .grid', start: 'top 75%', once: true },
            onComplete: () =>
              gsap.to(badges, {
                scale: 1.07,
                duration: 1.1,
                ease: 'sine.inOut',
                repeat: -1,
                yoyo: true,
              }),
          });
        }
      } else {
        reveal('#ofertas .grid > *', { trigger: '#ofertas .grid', stagger: 0.08 });
      }
    }

    reveal('[data-anim="destacados"] .grid > *', {
      trigger: '[data-anim="destacados"] .grid',
      y: 32,
      scale: 0.97,
      stagger: 0.1,
    });

    /* ================================================================
     * Redes sociales
     * ============================================================== */
    const redesCards = $$('#redes .card');
    if (redesCards.length) {
      if (motion && ST) {
        gsap.from(redesCards, {
          x: (i) => (i === 0 ? -60 : 60),
          opacity: 0,
          duration: 0.8,
          ease: 'power3.out',
          clearProps: 'transform,opacity',
          scrollTrigger: { trigger: '#redes .grid', start: 'top 82%', once: true },
        });
      } else {
        reveal(redesCards, { trigger: '#redes .grid', stagger: 0.1 });
      }
    }

    /* ================================================================
     * Mapas
     * ============================================================== */
    $$('#mapa .card, footer iframe[src*="maps"]').forEach((node) => {
      reveal([node], {
        trigger: node,
        y: 0,
        scale: motion ? 1.06 : 1,
        duration: 0.9,
        ease: 'power2.out',
        stagger: 0,
      });
    });

    /* ================================================================
     * Footer
     * ============================================================== */
    reveal('footer .grid > div', { trigger: 'footer', y: 24, stagger: 0.12 });

    /* ================================================================
     * Cabecera roja de paginas internas (Servicios / Talleres)
     * ============================================================== */
    const pageHeader = $('[data-anim="page-header"]');
    if (pageHeader) {
      const heading = pageHeader.querySelector('h1');
      const sub = pageHeader.querySelector('p');

      if (motion) {
        const glow = document.createElement('div');
        glow.setAttribute('aria-hidden', 'true');
        glow.style.cssText =
          'position:absolute;inset:0;pointer-events:none;background:radial-gradient(circle at 28% 18%,rgba(212,160,23,.10),transparent 55%);';
        pageHeader.prepend(glow);
        gsap.to(glow, {
          xPercent: 12,
          yPercent: 14,
          scale: 1.25,
          duration: 9,
          ease: 'sine.inOut',
          repeat: -1,
          yoyo: true,
        });

        const words = splitWords(heading);
        const tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
        if (words.length) {
          tl.from(words, {
            yPercent: 110,
            opacity: 0,
            duration: 0.7,
            stagger: 0.06,
            clearProps: 'transform,opacity',
          });
        }
        if (sub) tl.from(sub, { y: 16, opacity: 0, duration: 0.5 }, '-=0.35');
      } else {
        gsap.from([heading, sub].filter(Boolean), {
          opacity: 0,
          duration: 0.5,
          stagger: 0.1,
        });
      }
    }

    /* ================================================================
     * Servicios (pagina de detalle)
     * ============================================================== */
    const servDetalle = $$('[data-anim="servicios-detalle"] .card');
    if (servDetalle.length) {
      if (motion && ST) {
        servDetalle.forEach((card, i) => {
          gsap.from(card, {
            x: i % 2 ? 50 : -50,
            opacity: 0,
            duration: 0.7,
            ease: 'power3.out',
            clearProps: 'transform,opacity',
            scrollTrigger: { trigger: card, start: 'top 85%', once: true },
          });
          const img = card.querySelector('img');
          if (img) {
            gsap.from(img, {
              scale: 1.18,
              duration: 1.1,
              ease: 'power2.out',
              scrollTrigger: { trigger: card, start: 'top 85%', once: true },
            });
          }
        });
      } else {
        servDetalle.forEach((card) => reveal([card], { trigger: card }));
      }
    }

    /* ================================================================
     * Talleres (pagina de detalle)
     * ============================================================== */
    const tallDetalle = $$('[data-anim="talleres-detalle"] .card');
    if (tallDetalle.length) {
      tallDetalle.forEach((card) => {
        if (motion && ST) {
          gsap.from(card, {
            y: 44,
            opacity: 0,
            duration: 0.75,
            ease: 'power3.out',
            clearProps: 'transform,opacity',
            scrollTrigger: { trigger: card, start: 'top 84%', once: true },
          });
          const frame = card.querySelector('iframe');
          if (frame) {
            gsap.from(frame, {
              scale: 1.08,
              opacity: 0.4,
              duration: 0.9,
              ease: 'power2.out',
              scrollTrigger: { trigger: frame, start: 'top 88%', once: true },
            });
          }
        } else {
          reveal([card], { trigger: card });
        }
      });
    }

    /* ================================================================
     * Catalogo
     * ============================================================== */
    const catalogo = $('[data-anim="catalogo"]');
    if (catalogo) {
      reveal('[data-anim="catalogo"] form > div', {
        trigger: '[data-anim="catalogo"] form',
        y: 18,
        duration: 0.5,
        stagger: 0.06,
        delay: 0.1,
      });
      reveal('[data-anim="catalogo"] .grid.gap-6 > *', {
        trigger: '[data-anim="catalogo"] .grid.gap-6',
        y: 30,
        scale: 0.97,
        stagger: 0.07,
      });
      reveal('[data-anim="catalogo"] nav[aria-label="Paginación"]', {
        trigger: '[data-anim="catalogo"] nav[aria-label="Paginación"]',
        y: 14,
      });
    }

    /* ================================================================
     * Producto (detalle)
     * ============================================================== */
    const prod = $('[data-anim="producto"]');
    if (prod) {
      const crumb = prod.querySelector('nav');
      const media = prod.querySelector('.grid > div:first-child');
      const info = prod.querySelector('.grid > div:last-child');
      const img = media && media.querySelector('img');

      if (motion) {
        const tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
        if (crumb) tl.from(crumb, { y: 10, opacity: 0, duration: 0.4 });
        if (media) tl.from(media, { x: -50, opacity: 0, duration: 0.7 }, '-=0.1');
        if (img) tl.from(img, { scale: 1.15, duration: 1.1 }, '<');
        if (info) {
          tl.from(
            info.children,
            { x: 34, opacity: 0, duration: 0.55, stagger: 0.09, clearProps: 'transform,opacity' },
            '-=0.5'
          );
        }
        const price = info && info.querySelector('.text-4xl');
        if (price) tl.from(price, { scale: 0.6, opacity: 0, duration: 0.5, ease: 'back.out(2)' }, '-=0.2');
      } else {
        const targets = [crumb, media].filter(Boolean);
        if (info) targets.push(...info.children);
        gsap.from(targets, { opacity: 0, duration: 0.5, stagger: 0.06 });
      }
    }

    /* ================================================================
     * Modales de servicio (inicio) — entrada al abrir el <dialog>
     * ============================================================== */
    $$('dialog[id^="modal-"]').forEach((dlg) => {
      const panel = dlg.querySelector('.p-6') || dlg.firstElementChild;
      if (!panel) return;
      const obs = new MutationObserver(() => {
        if (!dlg.open) return;
        if (motion) {
          gsap.fromTo(
            panel,
            { y: 24, scale: 0.94, opacity: 0 },
            { y: 0, scale: 1, opacity: 1, duration: 0.35, ease: 'power2.out' }
          );
        } else {
          gsap.fromTo(panel, { opacity: 0 }, { opacity: 1, duration: 0.2 });
        }
      });
      obs.observe(dlg, { attributes: true, attributeFilter: ['open'] });
    });

    /* ---------- recalculo tras cargar fuentes/imagenes ---------- */
    if (ST) {
      window.addEventListener('load', () => ST.refresh());
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(() => ST.refresh());
      }
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
