// Scroll reveal for Journal: fires once per element, then stops observing.
// Only active when the head script added .js-reveal (motion allowed, IntersectionObserver present).
if (document.documentElement.classList.contains('js-reveal')) {
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      e.target.classList.add('is-in');
      io.unobserve(e.target);
    }
  }, { threshold: .12, rootMargin: '0px 0px -6% 0px' });
  document.querySelectorAll('.entries li, .cover, .table, .prompt, .post > footer').forEach((el) => {
    el.setAttribute('data-reveal', '');
    io.observe(el);
  });
}
