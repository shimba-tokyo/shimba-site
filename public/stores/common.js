// Common scroll/reveal behavior for store pages
document.addEventListener('DOMContentLoaded', () => {
  const menuToggle = document.getElementById('menuToggle');
  const menuOverlay = document.getElementById('menuOverlay');
  if (menuToggle) {
    function toggleMenu() { document.body.classList.toggle('menu-open'); }
    menuToggle.addEventListener('click', toggleMenu);
    if (menuOverlay) menuOverlay.addEventListener('click', toggleMenu);
    document.querySelectorAll('.menu-panel a').forEach(a => {
      a.addEventListener('click', () => {
        if (a.getAttribute('href').startsWith('#')) document.body.classList.remove('menu-open');
      });
    });
  }

  const hero = document.getElementById('store-hero');
  if (hero) {
    const noImage = hero.classList.contains('no-image');
    if (noImage) {
      document.body.classList.add('no-hero-image');
    } else {
      function updateScroll() {
        const heroBottom = hero.getBoundingClientRect().bottom;
        if (heroBottom < 80) document.body.classList.add('scrolled-past-hero');
        else document.body.classList.remove('scrolled-past-hero');
      }
      window.addEventListener('scroll', updateScroll);
      updateScroll();
    }
  }

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        setTimeout(() => entry.target.classList.add('visible'), i * 100);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.15 });
  document.querySelectorAll('.reveal').forEach(el => observer.observe(el));

  // Concept accordion
  const conceptToggle = document.querySelector('.concept-toggle');
  const conceptSection = document.querySelector('.concept');
  if (conceptToggle && conceptSection) {
    conceptToggle.addEventListener('click', () => {
      const isOpen = conceptSection.dataset.open === 'true';
      conceptSection.dataset.open = isOpen ? 'false' : 'true';
      conceptToggle.setAttribute('aria-expanded', !isOpen);
    });
  }

  // Hero slideshow — slowly crossfade between multiple photos
  const slides = document.querySelectorAll('.store-hero-bg .hero-slide');
  if (slides.length > 1) {
    let current = 0;
    slides[0].classList.add('active');
    setInterval(() => {
      slides[current].classList.remove('active');
      current = (current + 1) % slides.length;
      slides[current].classList.add('active');
    }, 4000);
  }

  // Language switcher — swap text content for elements with data-i18n
  function applyLang(lang) {
    document.documentElement.lang = lang;
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const ja = el.dataset.ja;
      const en = el.dataset.en;
      const zhTw = el.dataset.zhTw;
      const zhCn = el.dataset.zhCn;
      let text;
      if (lang === 'en' && en) text = en;
      else if (lang === 'zh-TW' && zhTw) text = zhTw;
      else if (lang === 'zh-CN' && zhCn) text = zhCn;
      else text = ja;
      if (text) el.innerHTML = text;
    });
    document.querySelectorAll('.menu-lang button').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.lang === lang);
    });
    try { localStorage.setItem('shimba-lang', lang); } catch(e) {}
  }
  // Initial apply
  let savedLang = 'ja';
  try { savedLang = localStorage.getItem('shimba-lang') || 'ja'; } catch(e) {}
  applyLang(savedLang);
  // Hook up buttons
  document.querySelectorAll('.menu-lang button').forEach(btn => {
    btn.addEventListener('click', () => applyLang(btn.dataset.lang));
  });
});
