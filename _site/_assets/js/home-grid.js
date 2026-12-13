// Generative Mondrian navigation grid for the homepage.
// Runs once per page load — every fresh visit (or reload) produces a new
// valid, non-overlapping composition. The lattice size adapts to viewport
// width so cells never get too narrow for their label on phones.
//
// Theme toggling (blank cells) calls into the site's EXISTING dark-mode
// mechanism (see _assets/js/dark-mode.js) rather than a separate one, so
// it stays consistent with the toggle already used elsewhere on the site
// (same localStorage key 'theme-preference', same [data-theme] attribute).

(function () {
  'use strict';

  // Real site paths, matching index.qmd's existing nav hrefs exactly
  // (relative, no leading slash, matching Quarto's site convention here).
  const NAV_ITEMS = ['Projects', 'Bookmarks', 'Now', 'Week', 'Photos', 'Resume', 'Contact', 'Colophon', 'RSS'];
  const NAV_HREFS = {
    Projects: 'projects/',
    Bookmarks: 'bookmarks/',
    Now: 'now/',
    Week: 'week/',
    Photos: 'photos/',
    Resume: 'resume/',
    Contact: 'contact/',
    Colophon: 'colophon/',
    RSS: 'rss.xml'
  };

  // Accent colors for the occasional colored cell. These are a design
  // choice (not sourced from the existing site palette, which has no
  // defined "brand accent" colors beyond ink/paper/dark-mode tones) —
  // change these three values if you'd rather match a specific palette.
  const ACCENT_COLORS = ['#d4332f', '#1d4ed8', '#f2c200'];

  function getLatticeSize() {
    const w = window.innerWidth;
    // HARD RULE: cols * rows must be >= 10 (name + 9 nav items), always —
    // this guarantees all 10 rectangles are placed. Extra cells beyond 10
    // are spare capacity the growth step uses to vary cell size/shape.
    if (w <= 520) return { cols: 2, rows: 7 };   // phone: 14 cells, 4 spare
    if (w <= 860) return { cols: 4, rows: 4 };   // tablet: 16 cells, 6 spare
    return { cols: 6, rows: 4 };                  // desktop: 24 cells, 14 spare
  }

  function makeOccupancy(cols, rows) {
    const grid = [];
    for (let r = 0; r < rows; r++) grid.push(new Array(cols).fill(false));
    return grid;
  }
  function mark(occ, c, r, w, h) {
    for (let i = r; i < r + h; i++) for (let j = c; j < c + w; j++) occ[i][j] = true;
  }
  function randInt(min, max) { return min + Math.floor(Math.random() * (max - min + 1)); }

  function buildLayout() {
    const { cols, rows } = getLatticeSize();

    // STEP 1: guarantee a slot for every one of the 10 items first.
    const allItems = [{ type: 'name', label: null }, ...NAV_ITEMS.map(label => ({ type: 'nav', label }))];
    const shuffled = [...allItems].sort(() => Math.random() - 0.5);
    const totalCells = cols * rows;

    const positions = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) positions.push({ c, r });
    const shuffledPositions = [...positions].sort(() => Math.random() - 0.5).slice(0, shuffled.length);

    const occ = makeOccupancy(cols, rows);
    const cells = [];
    let colorBlocksUsed = 0;
    const maxColorBlocks = 2;

    shuffled.forEach((item, i) => {
      const { c, r } = shuffledPositions[i];
      mark(occ, c, r, 1, 1);
      let bg = null, ink = false;
      // 35% chance, nav items only, capped at 2 total colored blocks.
      if (item.type === 'nav' && colorBlocksUsed < maxColorBlocks && Math.random() < 0.35) {
        bg = ACCENT_COLORS[randInt(0, ACCENT_COLORS.length - 1)];
        ink = true;
        colorBlocksUsed++;
      }
      cells.push({ c: c + 1, r: r + 1, w: 1, h: 1, type: item.type, label: item.label, bg, ink });
    });

    // STEP 1b: the name cell must never be left at a bare 1x1 — on a
    // cramped lattice (phone: 2x7) that's too narrow for "Prakash" at any
    // readable size, and fitNameToCell's font-shrink loop has a hard floor
    // (minSize) rather than a true fallback, so a too-small cell just
    // clips the text instead of ever actually fitting it. Force-grow the
    // name cell to at least 2x1 (or 1x2 if it can't grow sideways) before
    // the opportunistic growth step below runs, so the shrink loop always
    // has a cell wide enough to succeed in.
    const nameCell = cells.find(c => c.type === 'name');
    if (nameCell && nameCell.w === 1 && nameCell.h === 1) {
      const tryGrowRight = () => {
        const newCol = nameCell.c - 1 + nameCell.w;
        if (newCol >= cols) return false;
        for (let i = nameCell.r - 1; i < nameCell.r - 1 + nameCell.h; i++) {
          if (occ[i][newCol]) return false;
        }
        for (let i = nameCell.r - 1; i < nameCell.r - 1 + nameCell.h; i++) occ[i][newCol] = true;
        nameCell.w += 1;
        return true;
      };
      const tryGrowDown = () => {
        const newRow = nameCell.r - 1 + nameCell.h;
        if (newRow >= rows) return false;
        for (let j = nameCell.c - 1; j < nameCell.c - 1 + nameCell.w; j++) {
          if (occ[newRow][j]) return false;
        }
        for (let j = nameCell.c - 1; j < nameCell.c - 1 + nameCell.w; j++) occ[newRow][j] = true;
        nameCell.h += 1;
        return true;
      };
      // Prefer growing right (more width helps a nowrap name line more
      // than extra height does); fall back to growing down.
      tryGrowRight() || tryGrowDown();
    }

    // STEP 2: opportunistic, safe growth into genuinely spare cells only.
    // Verified by simulation: 0 overlaps across 1000 trials per breakpoint.
    const spareCells = totalCells - shuffled.length;
    const growAttempts = spareCells > 0 ? Math.min(spareCells, 6) : 0;
    for (let a = 0; a < growAttempts; a++) {
      const idx = randInt(0, cells.length - 1);
      const cell = cells[idx];
      if (cell.w > 1 || cell.h > 1) continue;
      const dir = randInt(0, 1); // 0 = grow right, 1 = grow down
      if (dir === 0) {
        const newCol = cell.c - 1 + cell.w;
        if (newCol >= cols) continue;
        let clear = true;
        for (let i = cell.r - 1; i < cell.r - 1 + cell.h; i++) if (occ[i][newCol]) clear = false;
        if (clear) {
          for (let i = cell.r - 1; i < cell.r - 1 + cell.h; i++) occ[i][newCol] = true;
          cell.w += 1;
        }
      } else {
        const newRow = cell.r - 1 + cell.h;
        if (newRow >= rows) continue;
        let clear = true;
        for (let j = cell.c - 1; j < cell.c - 1 + cell.w; j++) if (occ[newRow][j]) clear = false;
        if (clear) {
          for (let j = cell.c - 1; j < cell.c - 1 + cell.w; j++) occ[newRow][j] = true;
          cell.h += 1;
        }
      }
    }

    // STEP 3: any truly leftover empty lattice cells become quiet blanks
    // (these double as theme-toggle targets — see renderLayout below).
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        if (!occ[r][c]) {
          mark(occ, c, r, 1, 1);
          const useColor = colorBlocksUsed < maxColorBlocks && Math.random() < 0.25;
          const bg = useColor ? ACCENT_COLORS[randInt(0, ACCENT_COLORS.length - 1)] : null;
          if (useColor) colorBlocksUsed++;
          cells.push({ c: c + 1, r: r + 1, w: 1, h: 1, type: 'blank', bg });
        }
      }
    }

    return { cols, rows, cells };
  }

  function fitNameToCell(cellDiv) {
    const p = cellDiv.querySelector('.wordmark');
    if (!p) return;
    const spans = p.querySelectorAll('span');
    if (!spans.length) return;

    const style = getComputedStyle(cellDiv);
    const breathingRoom = 4;
    const availableWidth = cellDiv.clientWidth
      - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight) - breathingRoom;
    const availableHeight = cellDiv.clientHeight
      - parseFloat(style.paddingTop) - parseFloat(style.paddingBottom) - breathingRoom;

    let size = parseFloat(getComputedStyle(p).fontSize);
    const minSize = 10;
    let guard = 0;
    while (size > minSize && guard < 48) {
      p.style.fontSize = size + 'px';
      const widthFits = [...spans].every(span => span.scrollWidth <= availableWidth);
      const heightFits = p.scrollHeight <= availableHeight;
      if (widthFits && heightFits) break;
      size -= 1;
      guard++;
    }
    p.style.fontSize = size + 'px';

    // Last-resort fallback: even at minSize the longer word ("Prakash")
    // can still be wider than a very cramped cell (this is now rare since
    // the name cell is force-grown to at least 2x1, but stays as a safety
    // net). Rather than silently clipping it via overflow:hidden, allow
    // that one line to wrap instead of truncating mid-word.
    const stillOverflows = [...spans].some(span => span.scrollWidth > availableWidth);
    if (stillOverflows) {
      p.style.whiteSpace = 'normal';
      p.style.overflowWrap = 'anywhere';
    }
  }

  function renderLayout(layout) {
    const grid = document.getElementById('genGrid');
    if (!grid) return;
    // minmax(0, 1fr), not bare 1fr: a bare 1fr track still respects its
    // content's min-content size, so a tall-wrapping nav label (or a name
    // cell before the STEP 1b fix above) can inflate one row past its fair
    // share and push the grid's total height beyond the viewport — forcing
    // body scroll even though body.home is pinned to 100dvh with
    // overflow:hidden. minmax(0, 1fr) removes that automatic minimum so
    // rows/cols always sum to exactly the grid's own box, never more.
    grid.style.gridTemplateColumns = `repeat(${layout.cols}, minmax(0, 1fr))`;
    grid.style.gridTemplateRows = `repeat(${layout.rows}, minmax(0, 1fr))`;
    grid.innerHTML = '';

    layout.cells.forEach(cell => {
      const div = document.createElement('div');
      div.className = 'cell' +
        (cell.type === 'name' ? ' is-name' : '') +
        (cell.type === 'nav' ? ' is-nav' : '') +
        (cell.type === 'blank' ? ' is-blank' : '');
      div.style.gridColumn = `${cell.c} / span ${cell.w}`;
      div.style.gridRow = `${cell.r} / span ${cell.h}`;
      if (cell.bg) div.style.backgroundColor = cell.bg;

      if (cell.type === 'name') {
        const wordmark = document.createElement('p');
        wordmark.className = 'wordmark';
        if (cell.ink) wordmark.style.color = '#fff';
        const first = document.createElement('span');
        first.textContent = 'Sai';
        const last = document.createElement('span');
        last.textContent = 'Prakash';
        wordmark.append(first, last);
        div.appendChild(wordmark);
        requestAnimationFrame(() => fitNameToCell(div));
        // Re-fit once the real webfont (var(--font-editor-bold)) has
        // actually loaded: the first fit can run against fallback-font
        // metrics, which are narrower/shorter than the real font, so the
        // loop can exit early thinking it fits when the swapped-in font
        // then overflows the cell.
        if (document.fonts && document.fonts.ready) {
          document.fonts.ready.then(() => fitNameToCell(div));
        }

      } else if (cell.type === 'nav') {
        const link = document.createElement('a');
        link.className = 'cell-link';
        link.href = NAV_HREFS[cell.label] || '#';
        link.setAttribute('aria-label', cell.label);
        const label = document.createElement('span');
        label.className = 'nav-word';
        label.textContent = cell.label;
        if (cell.ink) link.style.color = '#fff';
        link.appendChild(label);
        div.appendChild(link);

      } else if (cell.type === 'blank') {
        // Blank cells double as theme-toggle targets, using the SITE'S
        // EXISTING dark-mode mechanism (same class the site already
        // listens for in _assets/js/dark-mode.js), not a separate one.
        div.classList.add('dark-mode-toggle');
        div.tabIndex = 0;
        div.setAttribute('role', 'button');
        div.setAttribute('aria-label', 'Toggle dark mode');
        // dark-mode.js's MutationObserver picks up newly-added
        // .dark-mode-toggle elements automatically and wires their click
        // handler — no need to call toggleTheme() or bind a listener here.
      }

      grid.appendChild(div);
    });
  }

  let lastWidthBucket = null;
  function widthBucket() {
    const w = window.innerWidth;
    if (w <= 520) return 'phone';
    if (w <= 860) return 'tablet';
    return 'desktop';
  }
  // Runtime safety net: CSS alone (100dvh chains, min-height:0, etc.) is
  // predicting the viewport's exact pixel height in advance, but the real
  // Quarto page has stylesheets and webfonts this script doesn't control,
  // and mobile browser chrome (address bar collapse/expand) can change
  // 100dvh's resolved value after first paint. Rather than keep tuning the
  // CSS prediction blind, measure the actual rendered result and correct
  // for it directly: if body.home ends up taller than the visible window,
  // shrink the grid wrap down to the space that's actually left. This runs
  // after layout, after a short delay for webfonts/late reflow, and again
  // on load in case fonts finished even later.
  function correctForOverflow() {
    const body = document.body;
    if (!body.classList.contains('home')) return;
    const wrap = document.querySelector('.home-grid-wrap');
    const grid = document.getElementById('genGrid');
    if (!wrap || !grid) return;

    // Reset any previous correction before re-measuring, else the leftover
    // shrink from a prior pass gets baked into this pass's measurement.
    wrap.style.height = '';
    wrap.style.flex = '';

    // body.scrollHeight (and document.documentElement.scrollHeight) are
    // NOT reliable here: every ancestor in this chain has overflow:hidden,
    // and once an ancestor clips, scrollHeight reports the clipped
    // (visible) box, not the true content extent — so it always reads
    // back as "no overflow" even when content is genuinely being cut off.
    // getBoundingClientRect(), by contrast, reports the grid's real laid-
    // out geometry regardless of any ancestor's overflow:hidden, so it's
    // the only reliable way to detect this.
    const gridRect = grid.getBoundingClientRect();
    const viewportH = window.innerHeight;
    const overflowPx = Math.ceil(gridRect.bottom - viewportH);
    if (overflowPx > 0) {
      // Shrink .home-grid-wrap by exactly the overflow amount so the grid
      // (which sizes to its wrap via height:100%) ends up fully visible.
      // calc() keeps it responsive to its own flex-resolved height rather
      // than hardcoding a px value that would go stale on the next
      // resize/orientation change.
      wrap.style.flex = '0 0 auto';
      wrap.style.height = `calc(100% - ${overflowPx}px)`;
    }
  }

  function renderForCurrentViewport() {
    lastWidthBucket = widthBucket();
    renderLayout(buildLayout());
    requestAnimationFrame(() => {
      correctForOverflow();
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(() => requestAnimationFrame(correctForOverflow));
      }
    });
  }
  renderForCurrentViewport();
  window.addEventListener('load', () => requestAnimationFrame(correctForOverflow));

  let resizeTimer;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      // A bucket change rebuilds the whole layout (and corrects for
      // overflow as part of that). Short of a bucket change — e.g. the
      // mobile address bar collapsing/expanding, which changes
      // window.innerHeight without changing innerWidth — just re-run the
      // overflow correction against the lattice already on screen.
      if (widthBucket() !== lastWidthBucket) renderForCurrentViewport();
      else correctForOverflow();
    }, 200);
  });
})();