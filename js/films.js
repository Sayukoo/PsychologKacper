/**
 * Filmy z TikToka: jeden odtwarzacz na sekcję, wczytywany dopiero po kliknięciu.
 *
 * Pozycje listy to zwykłe linki do TikToka z atrybutem data-film="ID".
 * Lista filmów: tools/content/filmy.json, potem uruchom tools/build.py.
 */

'use strict';

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-films]').forEach(initFilms);
});

const TIKTOK_ORIGIN = 'https://www.tiktok.com';
const PLAYER_TIMEOUT = 12000;

function initFilms(section) {
  const player = section.querySelector('.film-player');
  if (!player) return;

  let frame = null;
  let timer = 0;
  let current = null;

  const stop = () => {
    window.clearTimeout(timer);
    frame = null;
  };

  /** TikTok nie odtworzył filmu (limit zapytań, blokada ramek): dajemy zwykły link. */
  const showFallback = () => {
    if (!current) return;
    stop();
    const link = document.createElement('a');
    link.className = 'film-poster';
    link.href = current.href;
    link.target = '_blank';
    link.rel = 'noopener';
    link.innerHTML =
      '<span class="film-poster-title"></span>' +
      '<span class="film-poster-msg">TikTok nie pozwolił teraz odtworzyć filmu na tej stronie.</span>' +
      '<span class="film-poster-action">Otwórz w TikToku</span>';
    link.querySelector('.film-poster-title').textContent = current.title;
    player.replaceChildren(link);
  };

  const play = (link) => {
    stop();
    current = { href: link.href, title: link.dataset.title || link.querySelector('.film-title').textContent };

    frame = document.createElement('iframe');
    frame.src = `${TIKTOK_ORIGIN}/player/v1/${encodeURIComponent(link.dataset.film)}` +
      '?autoplay=1&rel=0&music_info=0&description=0';
    frame.title = `Film: ${current.title}`;
    frame.allow = 'autoplay; encrypted-media; fullscreen; picture-in-picture';
    frame.allowFullscreen = true;
    player.replaceChildren(frame);
    timer = window.setTimeout(showFallback, PLAYER_TIMEOUT);

    section.querySelectorAll('.film-link').forEach(item => {
      if (item.dataset.film === link.dataset.film) item.setAttribute('aria-current', 'true');
      else item.removeAttribute('aria-current');
    });

    const box = player.getBoundingClientRect();
    if (box.top < 0 || box.bottom > window.innerHeight) {
      player.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
  };

  section.addEventListener('click', (e) => {
    const link = e.target.closest('a[data-film]');
    if (!link || e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    play(link);
  });

  window.addEventListener('message', (e) => {
    if (e.origin !== TIKTOK_ORIGIN || !frame || e.source !== frame.contentWindow) return;
    let data = e.data;
    if (typeof data === 'string') {
      try { data = JSON.parse(data); } catch (err) { return; }
    }
    if (!data || !data['x-tiktok-player']) return;
    if (data.type === 'onPlayerReady') window.clearTimeout(timer);
    if (data.type === 'onError' || data.type === 'onPlayerError') showFallback();
  });
}
