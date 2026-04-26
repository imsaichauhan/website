// Convert footnotes to sidenotes/margin notes (Works in Progress style)
(function() {
    'use strict';

    function createSidenotes() {
        // Don't create sidenotes on mobile – footnotes stay at bottom
        if (window.matchMedia('(max-width: 768px)').matches) return;

        // Disable Quarto's tippy.js tooltips
        if (window.tippy) {
            try { window.tippy.setDefaultProps({ trigger: 'manual' }); } catch(e) {}
        }

        const footnoteRefs = document.querySelectorAll('a.footnote-ref');
        if (footnoteRefs.length === 0) return;

        footnoteRefs.forEach((ref) => {
            // Remove tippy instance and Quarto tooltip attributes
            if (ref._tippy) {
                try { ref._tippy.destroy(); } catch(e) {}
            }
            ref.removeAttribute('data-tippy-content');
            ref.removeAttribute('title');

            const href = ref.getAttribute('href');
            if (!href) return;
            const footnoteId = href.startsWith('#') ? href.substring(1) : href;
            const footnoteNumber = ref.textContent.trim();
            const footnoteElement = document.getElementById(footnoteId);
            if (!footnoteElement) return;

            const clone = footnoteElement.cloneNode(true);
            const backLink = clone.querySelector('.footnote-back');
            if (backLink) backLink.remove();
            const footnoteText = clone.innerHTML.trim();

            const paragraph = ref.closest('p');
            if (!paragraph) return;

            if (getComputedStyle(paragraph).position === 'static') {
                paragraph.style.position = 'relative';
            }

            // Create sidenote
            const sidenote = document.createElement('div');
            sidenote.className = 'sidenote';
            sidenote.setAttribute('data-footnote-number', footnoteNumber);
            sidenote.innerHTML = `
                <div class="sidenote-content">
                    <span class="sidenote-number">${footnoteNumber}</span>
                    ${footnoteText}
                </div>
            `;

            // Calculate position
            const paragraphRect = paragraph.getBoundingClientRect();
            const refRect = ref.getBoundingClientRect();
            const offsetTop = refRect.top - paragraphRect.top;

            // Tablet: stack below content; Desktop: absolute in margin
            const isTablet = window.matchMedia('(min-width: 769px) and (max-width: 900px)').matches;
            if (isTablet) {
                sidenote.style.position = 'relative';
                sidenote.style.left = '0';
                sidenote.style.top = 'auto';
                sidenote.style.width = '100%';
            } else {
                // Desktop: absolute position in right margin
                let desiredTop = offsetTop;
                const existingSidenotes = paragraph.querySelectorAll('.sidenote');
                if (existingSidenotes.length > 0) {
                    const last = existingSidenotes[existingSidenotes.length - 1];
                    const lastTopStr = last.style.top || window.getComputedStyle(last).top;
                    const parsedLastTop = parseFloat(lastTopStr) || 0;
                    const lastHeight = last.getBoundingClientRect().height || 0;
                    desiredTop = Math.max(desiredTop, parsedLastTop + lastHeight + 8);
                }
                sidenote.style.top = desiredTop + 'px';
            }

            paragraph.appendChild(sidenote);
        });
    }

    // Clean up any tippy tooltips
    function destroyTippy() {
        document.querySelectorAll('a.footnote-ref').forEach(ref => {
            if (ref._tippy) {
                try { ref._tippy.destroy(); } catch(e) {}
            }
        });
    }

    // Run after DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', createSidenotes);
    } else {
        createSidenotes();
    }
    window.addEventListener('load', destroyTippy);

    // When resizing from desktop → mobile, hide any already‑created sidenotes
    window.addEventListener('resize', function() {
        const isMobile = window.matchMedia('(max-width: 768px)').matches;
        document.querySelectorAll('.sidenote').forEach(s => {
            s.style.display = isMobile ? 'none' : '';
        });
    });
})();