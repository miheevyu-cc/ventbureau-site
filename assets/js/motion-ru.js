/* Shared motion controller for the Russian homepage and solutions pages. */
(() => {
  const motionPreference = window.matchMedia('(prefers-reduced-motion: reduce)');
  let reducedMotion = motionPreference.matches;
  if (reducedMotion) return;

  const items = [...document.querySelectorAll(
    '.service,.project-photo,.partner-visual,.visual,.tile,.type,.mode,.step,.faq details,.metric'
  )];
  const photos = [...document.querySelectorAll('.project-photo img,.partner-visual img')];
  const header = document.querySelector('.top');
  const hero = document.querySelector('#cinematic-hero');
  const heroImage = hero?.querySelector('.hero-back');
  let observer = null;

  if ('IntersectionObserver' in window && items.length) {
    observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('in-view');
        observer.unobserve(entry.target);
      });
    }, { threshold: .12, rootMargin: '0px 0px -4% 0px' });

    items.forEach((element, index) => {
      element.classList.add('motion-item');
      if (element.matches('.tile,.metric,.step')) element.dataset.delay = String(index % 4);
      observer.observe(element);
    });
  }

  let scrollFrame = 0;
  const updateOnScroll = () => {
    if (header) header.classList.toggle('stuck', window.scrollY > 80);
    if (hero && !reducedMotion) hero.classList.toggle('scrolling', window.scrollY > 24);
    if (reducedMotion || !photos.length) return;

    photos.forEach(image => {
      const rect = image.parentElement.getBoundingClientRect();
      const depth = (rect.top + rect.height / 2 - window.innerHeight / 2) / window.innerHeight;
      const shift = Math.max(-5, Math.min(5, depth * -7)).toFixed(1);
      image.parentElement.style.setProperty('--photo-shift', `${shift}px`);
    });
  };
  const onScroll = () => {
    if (scrollFrame) return;
    scrollFrame = requestAnimationFrame(() => {
      scrollFrame = 0;
      updateOnScroll();
    });
  };
  if (header || hero || photos.length) {
    window.addEventListener('scroll', onScroll, { passive: true });
    updateOnScroll();
  }

  let pointerFrame = 0;
  let latestPointer = null;
  if (hero && heroImage) {
    hero.addEventListener('pointermove', event => {
      if (reducedMotion || event.pointerType === 'touch') return;
      latestPointer = { x: event.clientX, y: event.clientY };
      if (pointerFrame) return;
      pointerFrame = requestAnimationFrame(() => {
        pointerFrame = 0;
        if (reducedMotion || !latestPointer) return;
        const rect = hero.getBoundingClientRect();
        const x = (latestPointer.x - rect.left) / rect.width;
        const y = (latestPointer.y - rect.top) / rect.height;
        hero.style.setProperty('--mx', `${x * 100}%`);
        hero.style.setProperty('--my', `${y * 100}%`);
        heroImage.style.transform = `scale(1.055) translate3d(${(0.5 - x) * 9}px, ${(0.5 - y) * 7}px, 0)`;
      });
    });
    hero.addEventListener('pointerleave', () => {
      latestPointer = null;
      if (pointerFrame) cancelAnimationFrame(pointerFrame);
      pointerFrame = 0;
      if (!reducedMotion) heroImage.style.transform = 'scale(1.045)';
    });
  }

  motionPreference.addEventListener?.('change', event => {
    reducedMotion = event.matches;
    if (!reducedMotion) return;
    if (observer) observer.disconnect();
    items.forEach(element => element.classList.add('in-view'));
    if (hero) hero.classList.remove('scrolling');
    if (heroImage) heroImage.style.transform = 'none';
    if (hero) {
      hero.style.removeProperty('--mx');
      hero.style.removeProperty('--my');
    }
    photos.forEach(image => image.parentElement.style.removeProperty('--photo-shift'));
    if (pointerFrame) cancelAnimationFrame(pointerFrame);
    if (scrollFrame) cancelAnimationFrame(scrollFrame);
    pointerFrame = 0;
    scrollFrame = 0;
    latestPointer = null;
  });
})();
