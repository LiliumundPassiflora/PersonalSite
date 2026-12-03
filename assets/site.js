(function () {
    const hero = document.querySelector('[data-rotating-bg]');
    if (hero) {
        const media = hero.querySelector('.hero-media');
        const counter = hero.querySelector('.hero-index');
        const images = (hero.dataset.bg || '')
            .split(',')
            .map(src => src.trim())
            .filter(Boolean);

        images.forEach(src => {
            const image = new Image();
            image.src = src;
        });

        let index = 0;
        const show = next => {
            if (!images.length || !media) return;
            index = next % images.length;
            media.style.opacity = '0';
            window.setTimeout(() => {
                media.style.backgroundImage = `url("${images[index]}")`;
                media.style.opacity = '0.68';
            }, 260);
            if (counter) {
                counter.textContent = `${String(index + 1).padStart(2, '0')} / ${String(images.length).padStart(2, '0')}`;
            }
        };

        show(0);

        const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (images.length > 1 && !reduced) {
            window.setInterval(() => show(index + 1), 6500);
        }
    }

    const writingList = document.querySelector('[data-writing-list]');
    if (!writingList) return;

    const writingTitle = document.querySelector('[data-writing-title]');
    const defaultTitle = writingTitle
        ? writingTitle.dataset.writingDefault || writingTitle.textContent
        : '';
    const categoryLinks = Array.from(document.querySelectorAll('[data-category-link]'));
    const overview = document.querySelector('[data-writing-overview]');
    const rows = Array.from(writingList.querySelectorAll('[data-post-category]'));
    const seriesBlock = document.querySelector('.writing-series-index');
    const seriesLinks = Array.from(document.querySelectorAll('[data-series-categories]'));

    function applyWritingFilter() {
        let id = decodeURIComponent(location.hash.replace(/^#/, '')) || 'all';
        let activeLink = categoryLinks.find(link => link.dataset.categoryLink === id);
        if (!activeLink) {
            id = 'all';
            activeLink = categoryLinks.find(link => link.dataset.categoryLink === 'all');
        }

        rows.forEach(row => {
            row.hidden = id !== 'all' && row.dataset.postCategory !== id;
        });

        seriesLinks.forEach(link => {
            const categories = (link.dataset.seriesCategories || '').split(/\s+/).filter(Boolean);
            link.hidden = id === 'all' || !categories.includes(id);
        });
        if (seriesBlock) {
            seriesBlock.hidden = !seriesLinks.some(link => !link.hidden);
        }

        categoryLinks.forEach(link => {
            if (link === activeLink) {
                link.setAttribute('aria-current', 'page');
            } else {
                link.removeAttribute('aria-current');
            }
        });

        if (writingTitle) {
            writingTitle.textContent = id === 'all'
                ? defaultTitle
                : activeLink?.dataset.categoryTitle || defaultTitle;
        }

        if (overview) {
            overview.textContent = activeLink?.dataset.categoryOverview || '';
        }
    }

    window.addEventListener('hashchange', applyWritingFilter);
    applyWritingFilter();
})();
