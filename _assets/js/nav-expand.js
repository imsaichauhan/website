// nav-expand.js
// Navigation expand/collapse toggle for homepage – prevents vertical shift

(function() {
  // Only run on homepage
  if (!document.body.classList.contains('home')) {
    return;
  }

  const navToggle = document.getElementById('nav-expand-toggle');
  const homeNavGrid = document.querySelector('.home-nav-grid');

  if (!navToggle || !homeNavGrid) return;

  // Check saved state in localStorage
  const savedNavState = localStorage.getItem('navExpanded');
  if (savedNavState === 'true') {
    expandNav();
  }

  // Toggle on click – prevent scroll shift
  navToggle.addEventListener('click', () => {
    // Remember current scroll position
    const scrollYBefore = window.scrollY;

    if (homeNavGrid.classList.contains('nav-expanded')) {
      collapseNav();
    } else {
      expandNav();
    }

    // Restore scroll position after the DOM updates
    requestAnimationFrame(() => {
      window.scrollTo(0, scrollYBefore);
    });
  });

  function expandNav() {
    homeNavGrid.classList.add('nav-expanded');
    navToggle.classList.add('is-expanded');
    navToggle.setAttribute('aria-expanded', 'true');
    navToggle.setAttribute('title', 'Hide all pages');
    localStorage.setItem('navExpanded', 'true');
    // Reveal portrait stamp
    document.body.classList.add('portrait-visible');
  }

  function collapseNav() {
    homeNavGrid.classList.remove('nav-expanded');
    navToggle.classList.remove('is-expanded');
    navToggle.setAttribute('aria-expanded', 'false');
    navToggle.setAttribute('title', 'Show all pages');
    localStorage.setItem('navExpanded', 'false');
    // Hide portrait stamp
    document.body.classList.remove('portrait-visible');
  }
})();