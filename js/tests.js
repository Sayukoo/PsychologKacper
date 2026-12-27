/**
 * Kacper Kulesza - Psycholog | Psychological Tests Runner Engine
 * Handles quiz progression, user input, score calculation, and PDF export.
 */

// Application State
let state = {
  activeTest: null,
  step: 0,
  answers: {},
  submitted: false
};

document.addEventListener('DOMContentLoaded', () => {
  renderHubCards();
  syncFromHash();
  window.addEventListener('hashchange', syncFromHash);
});

function syncFromHash() {
  const hash = window.location.hash.replace('#', '').toLowerCase();
  if (hash && typeof TESTS !== 'undefined' && TESTS[hash]) {
    startTest(hash);
  } else {
    goHub();
  }
}

function startTest(testKey) {
  state.activeTest = testKey;
  state.step = 0;
  state.answers = {};
  state.submitted = false;
  if (window.location.hash !== `#${testKey}`) {
    window.location.hash = testKey;
  }
  updateView();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function goHub() {
  state.activeTest = null;
  state.step = 0;
  state.answers = {};
  state.submitted = false;
  if (window.location.hash) {
    history.pushState('', document.title, window.location.pathname + window.location.search);
  }
  updateView();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function goBack() {
  if (state.step === 0) {
    goHub();
  } else {
    state.step--;
    updateView();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
}

function pickOption(slot, value, isLast) {
  state.answers[slot] = value;
  
  if (isLast) {
    state.submitted = true;
    updateView();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  } else {
    state.step++;
    updateView();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
}

function updateView() {
  const hubSec = document.getElementById('hub-section');
  const testSec = document.getElementById('runner-section');
  const resultSec = document.getElementById('result-section');
  
  if (!hubSec || !testSec || !resultSec) return;
  
  if (!state.activeTest) {
    hubSec.style.display = 'block';
    testSec.style.display = 'none';
    resultSec.style.display = 'none';
    return;
  }
  
  if (!state.submitted) {
    hubSec.style.display = 'none';
    testSec.style.display = 'block';
    resultSec.style.display = 'none';
    renderQuizRunner();
  } else {
    hubSec.style.display = 'none';
    testSec.style.display = 'none';
    resultSec.style.display = 'block';
    renderQuizResult();
  }
}

function renderHubCards() {
  const hubContainer = document.getElementById('tests-hub-cards') || document.getElementById('test-hub-grid');
  if (!hubContainer || typeof TESTS === 'undefined') return;
  
  hubContainer.innerHTML = Object.keys(TESTS).map(key => {
    const t = TESTS[key];
    return `
      <div class="test-hub-card" role="button" tabindex="0" aria-label="Rozpocznij test: ${t.title}"
           onclick="openTest('${key}')"
           onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();openTest('${key}');}">
        <span class="test-card-tag">${t.official}, ${t.meta}</span>
        <h3>${t.title}</h3>
        <p>${t.blurb}</p>
        <span class="test-hub-start">Zacznij test</span>
      </div>
    `;
  }).join('');
}

function openTest(key) {
  startTest(key);
}

function renderQuizRunner() {
  const t = TESTS[state.activeTest];
  const total = t.items.length;
  const isLast = state.step === total - 1;
  const currentItem = t.items[state.step];
  
  const runnerContainer = document.getElementById('quiz-runner-content');
  if (!runnerContainer) return;
  
  const progressPct = Math.round((state.step / total) * 100);
  const slot = `${state.step}-v`;
  const val = state.answers[slot];
  
  // ASRS liczy odpowiedzi od 1, pozostałe testy od 0.
  const base = t.scaleType === 'asrs' ? 1 : 0;
  const CHECK = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3.2" aria-hidden="true"><path d="m5 12.5 5 5 9-10"></path></svg>';
  const optionsHtml = t.options.map((opt, i) => {
    const scoreVal = i + base;
    const isSelected = val === scoreVal;
    return `
        <button type="button" class="quiz-option-btn ${isSelected ? 'selected' : ''}" onclick="pickOption('${slot}', ${scoreVal}, ${isLast})">
          <span class="quiz-option-mark">${isSelected ? CHECK : ''}</span>
          ${opt}
        </button>`;
  }).join('');

  runnerContainer.innerHTML = `
    <div class="quiz-top">
      <button type="button" class="quiz-back" onclick="goBack()" aria-label="Wstecz">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H6"></path><path d="M11 6l-6 6 6 6"></path></svg>
      </button>
      <div class="quiz-progress-bar"><span class="quiz-progress-fill" style="width: ${progressPct}%;"></span></div>
      <span class="quiz-count">${state.step + 1} z ${total}</span>
    </div>

    <p class="quiz-prompt">${t.prompt}</p>
    <h1 class="quiz-question">${currentItem}</h1>
    <div class="quiz-options">${optionsHtml}
    </div>
    <p class="quiz-privacy">Odpowiedzi zostają w Twojej przeglądarce.</p>
  `;
}

/** Na żółtym i pomarańczowym ciemny tekst, na niebieskim biały. */
function badgeInk(color) {
  return color === '#0F6FCC' ? '#FFFFFF' : '#16181C';
}

function renderQuizResult() {
  const t = TESTS[state.activeTest];
  const displayScore = Object.values(state.answers).reduce((a, b) => a + b, 0);
  const maxScore = state.activeTest === 'who5' ? 25 : (state.activeTest === 'asrs' ? 90 : (state.activeTest === 'gad7' ? 21 : 27));
  const band = BANDS[state.activeTest].find(b => displayScore <= b.max) || BANDS[state.activeTest][BANDS[state.activeTest].length - 1];
  
  const isCrisis = state.activeTest === 'phq9' && (state.answers['8-v'] > 0 || displayScore >= 20);
  
  const resultContainer = document.getElementById('quiz-result-content');
  if (!resultContainer) return;
  
  resultContainer.innerHTML = `
    <button type="button" onclick="goHub()" class="btn-outline btn-small">Wszystkie testy</button>

    <div class="result-box">
      <p class="result-name">Twój wynik: ${t.official}</p>
      <div class="result-grid">
        <div class="score-badge" style="background-color: ${band.color}; color: ${badgeInk(band.color)};">
          <b>${displayScore}</b>
          <span>na ${maxScore} pkt</span>
        </div>
        <div>
          <h2>${band.title}</h2>
          <p>${band.text}</p>
        </div>
      </div>
      <div class="result-actions">
        <button type="button" id="btn-copy-result" onclick="copyTestResult()" class="btn-outline btn-small">Skopiuj wynik na wizytę</button>
        <button type="button" id="btn-download-pdf" onclick="downloadTestPdf()" class="btn-outline btn-small">Pobierz raport (PDF)</button>
      </div>
    </div>

    ${isCrisis ? `
      <div class="crisis-box">
        <h3>Bezpłatna pomoc psychologiczna (całodobowo)</h3>
        <div class="crisis-list">
          <a href="tel:116123" class="crisis-card-btn"><b>116 123</b><span>Kryzysowy Telefon Zaufania</span></a>
          <a href="tel:800702222" class="crisis-card-btn"><b>800 70 2222</b><span>Centrum Wsparcia</span></a>
          <a href="tel:112" class="crisis-card-btn"><b>112</b><span>Numer alarmowy</span></a>
        </div>
      </div>
    ` : ''}

    <div class="cta-band result-cta">
      <div>
        <h2>Chcesz omówić ten wynik?</h2>
        <p>Możemy to zrobić na bezpłatnej, 15-minutowej rozmowie online.</p>
      </div>
      <a href="https://calendly.com/kacperkulesza/15min" target="_blank" rel="noopener" class="btn-cta">Umów 15 minut</a>
    </div>

    <div class="result-again">
      <button type="button" onclick="startTest('${state.activeTest}')" class="btn-outline btn-small">Wypełnij ponownie</button>
    </div>
  `;
}

function copyTestResult() {
  const t = TESTS[state.activeTest];
  const displayScore = Object.values(state.answers).reduce((a, b) => a + b, 0);
  const maxScore = state.activeTest === 'who5' ? 25 : (state.activeTest === 'asrs' ? 90 : (state.activeTest === 'gad7' ? 21 : 27));
  const band = BANDS[state.activeTest].find(b => displayScore <= b.max) || BANDS[state.activeTest][BANDS[state.activeTest].length - 1];
  const dateStr = new Date().toLocaleDateString('pl-PL', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' });
  
  let text = `Wynik testu samooceny (${t.official})\n`;
  text += `Data: ${dateStr}\n`;
  text += `Wynik: ${displayScore} / ${maxScore} pkt, ${band.title}\n`;
  text += `${band.text}\n\n`;
  text += `Konsultacja: https://psychologkacper.pl`;
  
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => {
      const btn = document.getElementById('btn-copy-result');
      if (btn) {
        const origHtml = btn.innerHTML;
        btn.textContent = 'Skopiowano';
        setTimeout(() => { btn.innerHTML = origHtml; }, 2000);
      }
    }).catch(() => fallbackCopy(text));
  } else {
    fallbackCopy(text);
  }
}

function fallbackCopy(text) {
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.position = 'fixed';
  ta.style.opacity = '0';
  document.body.appendChild(ta);
  ta.select();
  try {
    document.execCommand('copy');
    alert("Wynik został skopiowany do schowka!");
  } catch (err) {
    alert("Zaznacz i skopiuj wynik.");
  }
  document.body.removeChild(ta);
}

function downloadTestPdf() {
  const t = TESTS[state.activeTest];
  const displayScore = Object.values(state.answers).reduce((a, b) => a + b, 0);
  const maxScore = state.activeTest === 'who5' ? 25 : (state.activeTest === 'asrs' ? 90 : (state.activeTest === 'gad7' ? 21 : 27));
  const band = BANDS[state.activeTest].find(b => displayScore <= b.max) || BANDS[state.activeTest][BANDS[state.activeTest].length - 1];
  const dateStr = new Date().toLocaleDateString('pl-PL', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' });
  
  let answersListHtml = '';
  t.items.forEach((item, idx) => {
    let questionTitle = item.replace(/^\d+\.\s*/, '');
    let chosenAnsText = '';
    
    if (t.scaleType === 'asrs') {
      const ansVal = state.answers[`${idx}-v`] ?? 1;
      chosenAnsText = `${t.options[ansVal - 1] || '-'} (${ansVal} pkt)`;
    } else {
      const ansVal = state.answers[`${idx}-v`] ?? 0;
      chosenAnsText = `${t.options[ansVal] || '-'} (${ansVal} pkt)`;
    }
    
    answersListHtml += `
      <tr style="border-bottom: 1px solid #E2E8F0;">
        <td style="padding: 6px 8px; font-size: 11px; color: #334155; vertical-align: top; width: 55%; font-weight: 500;">${idx + 1}. ${questionTitle}</td>
        <td style="padding: 6px 8px; font-size: 11px; color: #0F172A; vertical-align: top; width: 45%; font-weight: 600;">${chosenAnsText}</td>
      </tr>
    `;
  });

  const printHtml = `
    <!DOCTYPE html>
    <html lang="pl">
    <head>
      <meta charset="UTF-8">
      <title>Raport_${state.activeTest.toUpperCase()}_PsychologKacper</title>
      <style>
        @page { size: A4 portrait; margin: 0mm; }
        * { box-sizing: border-box; }
        html, body { 
          margin: 0; 
          padding: 0; 
          background: #FFF; 
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif; 
          color: #0F172A; 
          -webkit-print-color-adjust: exact; 
          print-color-adjust: exact; 
        }
        .page-wrapper { padding: 14mm 16mm; width: 100%; }
        .header { display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 2px solid #1C86EE; padding-bottom: 10px; margin-bottom: 14px; }
        .logo { font-size: 17px; font-weight: 800; color: #0F172A; }
        .logo span { color: #1C86EE; }
        .sub { font-size: 10.5px; color: #64748B; margin-top: 2px; }
        .meta { text-align: right; font-size: 10.5px; color: #64748B; line-height: 1.4; }
        .score-card { display: flex; align-items: center; gap: 16px; background: #F8FAFC; border: 1.2px solid #E2E8F0; border-radius: 10px; padding: 12px 16px; margin-bottom: 14px; }
        .score-badge { width: 52px; height: 52px; border-radius: 50%; background: ${band.color}; color: ${badgeInk(band.color)}; display: flex; flex-direction: column; align-items: center; justify-content: center; font-weight: 800; font-size: 17px; line-height: 1; flex-shrink: 0; }
        .score-sub { font-size: 8px; font-weight: 600; opacity: 0.9; margin-top: 2px; }
        .score-title { font-size: 13.5px; font-weight: 800; color: #0F172A; margin: 0 0 3px; }
        .score-desc { font-size: 11px; line-height: 1.4; color: #475569; margin: 0; }
        .table-title { font-size: 11.5px; font-weight: 700; margin: 12px 0 6px; color: #0F172A; }
        table { width: 100%; border-collapse: collapse; margin-bottom: 14px; }
        th { text-align: left; padding: 6px 8px; font-size: 10px; font-weight: 700; text-transform: uppercase; color: #475569; background: #F1F5F9; border-top: 1px solid #E2E8F0; border-bottom: 1px solid #CBD5E1; }
        .footer { border-top: 1px solid #E2E8F0; padding-top: 8px; font-size: 9.5px; color: #94A3B8; line-height: 1.4; text-align: center; }
      </style>
    </head>
    <body>
      <div class="page-wrapper">
        <div class="header">
          <div>
            <div class="logo">Kacper Kulesza <span>·</span> Psycholog</div>
            <div class="sub">Konsultacje psychologiczne online | psychologkacper.pl</div>
          </div>
          <div class="meta">
            <div><strong>Data badania:</strong> ${dateStr}</div>
            <div><strong>Kwestionariusz:</strong> ${t.official}</div>
          </div>
        </div>
        
        <div class="score-card">
          <div class="score-badge">
            ${displayScore}
            <span class="score-sub">na ${maxScore} pkt</span>
          </div>
          <div>
            <div class="score-title">${band.title}</div>
            <p class="score-desc">${band.text}</p>
          </div>
        </div>
        
        <div class="table-title">Szczegółowy wykaz odpowiedzi:</div>
        <table>
          <thead>
            <tr>
              <th>Pytanie</th>
              <th>Twoja odpowiedź</th>
            </tr>
          </thead>
          <tbody>
            ${answersListHtml}
          </tbody>
        </table>
        
        <div class="footer">
          Raport stanowi wynik wstępnej samooceny i nie zastępuje diagnozy lekarskiej. | Kacper Kulesza – Psycholog | psychologkacper.pl
        </div>
      </div>
    </body>
    </html>
  `;

  const printIframe = document.createElement('iframe');
  printIframe.style.position = 'fixed';
  printIframe.style.right = '0';
  printIframe.style.bottom = '0';
  printIframe.style.width = '0';
  printIframe.style.height = '0';
  printIframe.style.border = '0';
  document.body.appendChild(printIframe);
  
  const iframeDoc = printIframe.contentWindow.document;
  iframeDoc.open();
  iframeDoc.write(printHtml);
  iframeDoc.close();
  
  setTimeout(() => {
    printIframe.contentWindow.focus();
    printIframe.contentWindow.print();
    setTimeout(() => {
      if (document.body.contains(printIframe)) document.body.removeChild(printIframe);
    }, 2500);
  }, 250);
}
