// The one animated moment: terminal lines print in once on page load.
// (The `js` class is added by an inline script in <head> so there is no flash.)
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