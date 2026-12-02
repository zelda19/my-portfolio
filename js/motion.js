(() => {
    if (typeof IntersectionObserver !== 'function' ||
        typeof matchMedia !== 'function' ||
        !matchMedia('(prefers-reduced-motion: no-preference)').matches) return;

    const observer = new IntersectionObserver((entries) => {
        for (const { target, isIntersecting } of entries) {
            if (!isIntersecting || target.classList.contains('is-entering')) continue;
            observer.unobserve(target);
            target.classList.add('is-entering');
        }
    });

    document.querySelectorAll('[data-motion]').forEach((target) => observer.observe(target));
})();
