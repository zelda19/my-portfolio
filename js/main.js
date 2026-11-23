(function () {
    const lines = document.querySelectorAll('#term .tl');
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    if (reduce) {
        lines.forEach(function (l) { l.classList.add('is-on'); });
        return;
    }

    lines.forEach(function (line, i) {
        // The ASCII art appears first, then each info line follows quickly.
        setTimeout(function () { line.classList.add('is-on'); }, 250 + i * 130);
    });
})();