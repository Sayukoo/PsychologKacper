/**
 * Kacper Kulesza - Psycholog | Main Layout & UI JavaScript
 *
 * Navigation drawer, FAQ accordion, privacy policy toggle, cookie bar,
 * scrollspy, back-to-top, copy buttons and the materials dialog.
 */

'use strict';

const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

document.addEventListener('DOMContentLoaded', () => {
  initMobileMenu();
  initFaqAccordion();
  initPrivacyToggle();
  initCookieBar();
  initBackToTop();
  initScrollSpy();
  initCopyButtons();
  initMaterialModal();
  initPromptToggle();
});

/* ==========================================================================
   Small helpers
   ========================================================================== */

/** Runs `fn` at most once per animation frame. */
function rafThrottle(fn) {
  let ticking = false;
  return function throttled(...args) {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(() => {
      ticking = false;
      fn.apply(this, args);
    });
  };
}

/* ==========================================================================
   Mobile navigation drawer
   ========================================================================== */

function initMobileMenu() {
  const menuBtn = document.getElementById('mobile-menu-btn');
  const drawer = document.getElementById('mobile-drawer');
  const backdrop = document.getElementById('mobile-backdrop');
  const closeBtn = document.getElementById('mobile-drawer-close');
  const drawerLinks = document.querySelectorAll('.mobile-nav-link, .mobile-drawer-contact a, .mobile-drawer .btn-cta');

  if (!menuBtn || !drawer) return;

  const closeMenu = () => {
    if (!drawer.classList.contains('open')) return;
    menuBtn.classList.remove('open');
    drawer.classList.remove('open');
    if (backdrop) backdrop.classList.remove('open');
    drawer.setAttribute('aria-hidden', 'true');
    menuBtn.setAttribute('aria-expanded', 'false');
    menuBtn.setAttribute('aria-label', 'Otwórz menu');
    document.body.style.overflow = '';
  };

  const openMenu = () => {
    menuBtn.classList.add('open');
    drawer.classList.add('open');
    if (backdrop) backdrop.classList.add('open');
    drawer.setAttribute('aria-hidden', 'false');
    menuBtn.setAttribute('aria-expanded', 'true');
    menuBtn.setAttribute('aria-label', 'Zamknij menu');
    document.body.style.overflow = 'hidden';
    if (closeBtn) closeBtn.focus({ preventScroll: true });
  };

  drawer.setAttribute('aria-hidden', 'true');

  menuBtn.addEventListener('click', () => {
    if (menuBtn.classList.contains('open')) closeMenu();
    else openMenu();
  });

  if (backdrop) backdrop.addEventListener('click', closeMenu);
  if (closeBtn) closeBtn.addEventListener('click', closeMenu);

  drawerLinks.forEach(link => link.addEventListener('click', closeMenu));

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeMenu();
  });

  // A resize past the mobile breakpoint must not leave the drawer stuck open.
  window.addEventListener('resize', rafThrottle(() => {
    if (window.innerWidth > 980) closeMenu();
  }));
}

/* ==========================================================================
   FAQ accordion
   ========================================================================== */

function initFaqAccordion() {
  const faqItems = Array.from(document.querySelectorAll('.faq-item'));
  if (!faqItems.length) return;

  faqItems.forEach((item, index) => {
    const btn = item.querySelector('.faq-question-btn');
    const answer = item.querySelector('.faq-answer');
    if (!btn || !answer) return;

    if (!answer.id) answer.id = `faq-answer-${index + 1}`;
    if (!btn.id) btn.id = `faq-question-${index + 1}`;
    btn.setAttribute('aria-controls', answer.id);
    btn.setAttribute('aria-expanded', item.classList.contains('active') ? 'true' : 'false');
    answer.setAttribute('role', 'region');
    answer.setAttribute('aria-labelledby', btn.id);

    btn.addEventListener('click', () => {
      const willOpen = !item.classList.contains('active');

      faqItems.forEach(other => {
        if (other === item) return;
        other.classList.remove('active');
        const otherBtn = other.querySelector('.faq-question-btn');
        if (otherBtn) otherBtn.setAttribute('aria-expanded', 'false');
      });

      item.classList.toggle('active', willOpen);
      btn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
    });
  });

  // Arrow-key navigation between questions.
  const buttons = faqItems.map(i => i.querySelector('.faq-question-btn')).filter(Boolean);
  buttons.forEach((btn, i) => {
    btn.addEventListener('keydown', (e) => {
      let target = null;
      if (e.key === 'ArrowDown') target = buttons[(i + 1) % buttons.length];
      else if (e.key === 'ArrowUp') target = buttons[(i - 1 + buttons.length) % buttons.length];
      else if (e.key === 'Home') target = buttons[0];
      else if (e.key === 'End') target = buttons[buttons.length - 1];
      if (!target) return;
      e.preventDefault();
      target.focus();
    });
  });
}

/* ==========================================================================
   Privacy & RODO collapsible
   ========================================================================== */

function initPrivacyToggle() {
  const toggleBtn = document.getElementById('privacy-toggle-btn');
  const privacyContent = document.getElementById('privacy-content');
  const privacyChevron = document.getElementById('privacy-chevron');

  if (!toggleBtn || !privacyContent) return;

  toggleBtn.setAttribute('aria-controls', privacyContent.id);

  toggleBtn.addEventListener('click', () => {
    const willOpen = !privacyContent.classList.contains('open');
    privacyContent.classList.toggle('open', willOpen);
    if (privacyChevron) privacyChevron.textContent = willOpen ? '−' : '+';
    toggleBtn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
  });
}

/* ==========================================================================
   Cookie bar
   ========================================================================== */

function initCookieBar() {
  const cookieBar = document.getElementById('cookie-bar-container');
  const acceptBtn = document.getElementById('cookie-accept-btn');

  if (!cookieBar || !acceptBtn) return;

  let isAccepted = false;
  try {
    isAccepted = localStorage.getItem('kk-cookies-ok') === '1';
  } catch (e) {
    // Private mode / blocked storage — show the bar, just don't remember it.
  }

  if (isAccepted) {
    cookieBar.style.display = 'none';
    return;
  }

  cookieBar.style.display = 'flex';

  acceptBtn.addEventListener('click', () => {
    try {
      localStorage.setItem('kk-cookies-ok', '1');
    } catch (e) { /* nothing we can do */ }

    cookieBar.style.display = 'none';
  });
}

/* ==========================================================================
   Back to top
   ========================================================================== */

function initBackToTop() {
  const btn = document.querySelector('.back-to-top');
  if (!btn) return;

  const update = () => btn.classList.toggle('is-visible', window.scrollY > 620);
  update();
  window.addEventListener('scroll', rafThrottle(update), { passive: true });

  btn.addEventListener('click', () => {
    window.scrollTo({
      top: 0,
      behavior: prefersReducedMotion.matches ? 'auto' : 'smooth'
    });
  });
}

/* ==========================================================================
   Scrollspy — highlights the nav entry for the section in view
   ========================================================================== */

function initScrollSpy() {
  const links = Array.from(document.querySelectorAll('.nav-link[href*="#"], .mobile-nav-link[href*="#"]'));
  const map = new Map();

  links.forEach(link => {
    const href = link.getAttribute('href') || '';
    const hashIndex = href.indexOf('#');
    if (hashIndex < 0) return;

    // Only spy on anchors that live on this page.
    const path = href.slice(0, hashIndex);
    if (path && !path.endsWith(location.pathname.split('/').pop() || 'index.html')) return;

    const id = href.slice(hashIndex + 1);
    if (!id) return;

    const section = document.getElementById(id);
    if (!section) return;

    if (!map.has(section)) map.set(section, []);
    map.get(section).push(link);
  });

  if (!map.size) return;

  const setActive = (section) => {
    links.forEach(l => l.classList.remove('active'));
    (map.get(section) || []).forEach(l => l.classList.add('active'));
  };

  const sections = Array.from(map.keys());

  const update = rafThrottle(() => {
    const line = window.innerHeight * 0.34;
    let current = null;
    sections.forEach(section => {
      const rect = section.getBoundingClientRect();
      if (rect.top <= line && rect.bottom > line) current = section;
    });
    if (current) setActive(current);
    else links.forEach(l => l.classList.remove('active'));
  });

  update();
  window.addEventListener('scroll', update, { passive: true });
  window.addEventListener('resize', update, { passive: true });
}

/* ==========================================================================
   Copy to clipboard utility (materials, prompts, snippets)
   ========================================================================== */

function initCopyButtons() {
  const copyButtons = document.querySelectorAll('[data-copy-target]');
  if (!copyButtons.length) return;

  copyButtons.forEach(btn => {
    btn.addEventListener('click', async () => {
      const targetSelector = btn.getAttribute('data-copy-target');
      const targetEl = document.querySelector(targetSelector);
      if (!targetEl) return;

      const textToCopy = targetEl.value !== undefined ? targetEl.value : (targetEl.innerText || targetEl.textContent);

      let success = false;
      try {
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(textToCopy.trim());
          success = true;
        } else {
          throw new Error('Clipboard API unvailable or insecure context');
        }
      } catch (err) {
        // Fallback for older browsers or file:// protocol
        try {
          const textarea = document.createElement('textarea');
          textarea.value = textToCopy.trim();
          textarea.setAttribute('readonly', '');
          textarea.style.position = 'fixed';
          textarea.style.left = '-9999px';
          textarea.style.top = '-9999px';
          document.body.appendChild(textarea);
          textarea.focus();
          textarea.select();
          success = document.execCommand('copy');
          document.body.removeChild(textarea);
        } catch (fallbackErr) {
          console.error('Kopiowanie nie powiodło się:', fallbackErr);
        }
      }

      if (success) {
        const relatedBtns = document.querySelectorAll(`[data-copy-target="${targetSelector}"]`);
        relatedBtns.forEach(b => {
          if (!b.hasAttribute('data-original-html')) {
            b.setAttribute('data-original-html', b.innerHTML);
          }
          b.classList.add('is-copied');
          b.textContent = 'Skopiowano';

          if (b._copyTimer) clearTimeout(b._copyTimer);
          b._copyTimer = setTimeout(() => {
            b.classList.remove('is-copied');
            b.innerHTML = b.getAttribute('data-original-html');
          }, 2400);
        });
      }
    });
  });
}

/* ==========================================================================
   Materials Modal Dialog (Open, Close, Keyboard Navigation)
   ========================================================================== */

function initMaterialModal() {
  const openBtns = document.querySelectorAll('[data-open-modal]');
  const closeBtns = document.querySelectorAll('[data-close-modal]');

  if (!openBtns.length) return;

  const openModal = (targetId) => {
    const modal = document.querySelector(targetId);
    if (!modal) return;
    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  };

  const closeModal = (modal) => {
    if (!modal) return;
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';

    // Reset prompt collapse state when modal closes
    const collapseEl = modal.querySelector('#prompt-preview-collapse');
    const toggleBtn = modal.querySelector('#toggle-prompt-btn');
    if (collapseEl && toggleBtn) {
      collapseEl.style.display = 'none';
      toggleBtn.setAttribute('aria-expanded', 'false');
      toggleBtn.classList.remove('is-expanded');
      const textSpan = toggleBtn.querySelector('.toggle-text');
      if (textSpan) textSpan.textContent = 'Pokaż treść promptu';
    }
  };

  openBtns.forEach(btn => {
    const target = btn.getAttribute('data-open-modal');
    btn.addEventListener('click', () => openModal(target));
    btn.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        openModal(target);
      }
    });
  });

  closeBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const modal = btn.closest('.material-modal-backdrop');
      closeModal(modal);
    });
  });

  document.querySelectorAll('.material-modal-backdrop').forEach(backdrop => {
    backdrop.addEventListener('click', (e) => {
      if (e.target === backdrop) closeModal(backdrop);
    });
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      const openModalEl = document.querySelector('.material-modal-backdrop.is-open');
      if (openModalEl) closeModal(openModalEl);
    }
  });
}

/* ==========================================================================
   Prompt Preview Accordion Toggle
   ========================================================================== */

function initPromptToggle() {
  const toggleBtn = document.getElementById('toggle-prompt-btn');
  const collapseEl = document.getElementById('prompt-preview-collapse');
  if (!toggleBtn || !collapseEl) return;

  toggleBtn.addEventListener('click', () => {
    const isExpanded = toggleBtn.getAttribute('aria-expanded') === 'true';
    if (isExpanded) {
      collapseEl.style.display = 'none';
      toggleBtn.setAttribute('aria-expanded', 'false');
      toggleBtn.classList.remove('is-expanded');
      const textSpan = toggleBtn.querySelector('.toggle-text');
      if (textSpan) textSpan.textContent = 'Pokaż treść promptu';
    } else {
      collapseEl.style.display = 'block';
      toggleBtn.setAttribute('aria-expanded', 'true');
      toggleBtn.classList.add('is-expanded');
      const textSpan = toggleBtn.querySelector('.toggle-text');
      if (textSpan) textSpan.textContent = 'Ukryj treść promptu';
    }
  });
}



