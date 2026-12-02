(() => {
    const form = document.getElementById('project-filters');
    const search = document.getElementById('project-search');
    const category = document.getElementById('project-category');
    const count = document.getElementById('project-count');
    const empty = document.getElementById('project-empty');
    const cards = [...document.querySelectorAll('.project[data-categories]')];
    if (!form || !search || !category || !count || !empty || !cards.length) return;

    const normalize = (text) => text.toLowerCase().replace(/\s+/g, ' ').trim();
    const entries = cards.map((card) => ({
        card,
        categories: card.dataset.categories.split(' '),
        text: normalize(card.textContent)
    }));

    function update(query, selected) {
        const words = normalize(query).split(' ');
        let visible = 0;
        entries.forEach(({ card, categories, text }) => {
            const match = (!selected || categories.includes(selected)) &&
                words.every((word) => text.includes(word));
            card.hidden = !match;
            if (match) visible++;
        });
        count.textContent = visible === cards.length ? `${visible} projects` :
            `${visible} of ${cards.length} projects`;
        empty.hidden = visible !== 0;
    }

    const apply = () => update(search.value, category.value);
    search.addEventListener('input', apply);
    category.addEventListener('change', apply);
    form.addEventListener('submit', (event) => event.preventDefault());
    form.addEventListener('reset', () => queueMicrotask(apply));
    apply();
    form.hidden = false;
})();
