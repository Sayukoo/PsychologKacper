# Kacper Kulesza – Psycholog | Strona internetowa

Oficjalny serwis internetowy psychologa Kacpra Kuleszy ([psychologkacper.pl](https://psychologkacper.pl)).
Serwis zawiera prezentację oferty, kalendarz rezerwacji 15-minutowych konsultacji online (Calendly) oraz 4 przesiewowe testy psychologiczne (ASRS, GAD-7, PHQ-9, WHO-5) z raportem PDF.

---

## 📁 Architektura i struktura plików

Strona została zbudowana w nowoczesnej, modułowej architekturze opartej na czystym HTML5, CSS3 i JavaScript (ES6+), bez ciężkich zależności i frameworków, co gwarantuje błyskawiczne ładowanie i 100/100 w PageSpeed Insights.

### 🌐 Podstrony HTML
- [`index.html`](index.html) – Strona główna: hero, w czym pomagam, o mnie, artykuły z filmów, jak pracujemy, dla kogo, cennik, testy, FAQ, rezerwacja Calendly.
- [`testy.html`](testy.html) – Centrum testów psychologicznych: interaktywny quiz, wskaźniki punktacji i eksport do PDF.
- [`materialy.html`](materialy.html) – Darmowe materiały: prompt do nauki przed obroną i filmy z TikToka.
- [`kontakt.html`](kontakt.html) – Podstrona bezpośredniego kontaktu, formularz wiadomości i dane teleadresowe.

### 🧩 Podstrony generowane (`tools/build.py`)
Strona usługi, strony „W czym pomagam”, opisy testów i artykuły poradnika powstają z fragmentów w [`tools/content/`](tools/content) i wspólnego szablonu. **Nie edytuj wygenerowanych plików ręcznie** – zmień fragment i uruchom:

```bash
python tools/build.py
```

Skrypt zapisuje podstrony (katalog główny i `poradnik/`), odświeża `sitemap.xml`, `llms.txt` oraz mapę linków w stopkach stron pisanych ręcznie.

- **Nowy artykuł:** skopiuj dowolny plik `tools/content/a*.html`, zmień pola w nagłówku `<!--META {...} -->` (`slug`, `title`, `description`, `h1`, `lead`, `card`, `updated`, `faq`, `related`) i treść. Linki w treści pisz względem katalogu głównego (np. `href="natlok-mysli.html"`).
- **Zasada treści:** pierwsze dwa zdania (`lead`) odpowiadają na pytanie z tytułu; fakty i liczby zamiast przymiotników; źródła na końcu.
- **Po wdrożeniu:** `python tools/indexnow.py` zgłasza adresy z mapy strony do Binga (IndexNow).

### 🔎 Widoczność w wyszukiwarkach i asystentach AI
- [`robots.txt`](robots.txt) – jawna zgoda dla wyszukiwarek i botów wyszukiwania AI (m.in. `OAI-SearchBot`, od którego zależy obecność w wyszukiwaniu ChatGPT); boty trenujące modele (`GPTBot`, `ClaudeBot`, `Google-Extended` i inne) oraz katalogi robocze są zablokowane.
- [`sitemap.xml`](sitemap.xml), [`llms.txt`](llms.txt) – generowane przez `tools/build.py`.
- Dane strukturalne schema.org (JSON-LD) na każdej stronie: `ProfessionalService`, `Person`, `Service`, `FAQPage`, `Article`, `VideoObject`, `BreadcrumbList`.

### 🎨 Style CSS (`/css/`)
Plik główny [`css/style.css`](css/style.css) importuje moduły:
- [`css/variables.css`](css/variables.css) – kolory, font, promienie, odstępy.
- [`css/base.css`](css/base.css) – reset, typografia, kontenery, układ sekcji (`.section`, `.split`), `prefers-reduced-motion`.
- [`css/navigation.css`](css/navigation.css) – nagłówek i menu mobilne.
- [`css/components.css`](css/components.css) – przyciski, linki, pasek cookie, przycisk „na górę”.
- [`css/sections.css`](css/sections.css) – hero, kafle tematów, karty artykułów, cennik, kroki, karty testów, FAQ, rezerwacja.
- [`css/films.css`](css/films.css) – lista filmów i odtwarzacz.
- [`css/tests.css`](css/tests.css) – karty testów, pytania quizu, wynik.
- [`css/contact.css`](css/contact.css) – dane kontaktowe i formularz.
- [`css/materials.css`](css/materials.css) – okno z promptem na stronie materiałów.
- [`css/article.css`](css/article.css) – podstrony treściowe i poradnik.
- [`css/footer.css`](css/footer.css) – stopka i polityka prywatności.

Po zmianie CSS lub JS podbij numer `?v=` w `css/style.css`, w czterech stronach pisanych ręcznie i w `ASSET_VERSION` w `tools/build.py`.

**Zasady wyglądu:** kolory marki to niebieski `#1C86EE` (pod białym tekstem `#0F6FCC`), żółty `#FFC542` i pomarańczowy `#FF7A29`, font Plus Jakarta Sans. Pomarańczowy przycisk oznacza zapis na rozmowę. Kolory kładziemy płasko, a gradient marki pojawia się tylko w logo KK i w ramce napisów, takiej jak na filmach. Na żółtym i pomarańczowym tekst jest ciemny. Bez rozmytych plam, cieni pod kartami, animacji wejścia i emoji.

### 🎥 Filmy z TikToka i artykuły
Z filmu robimy artykuł w poradniku: Google czyta tekst, a czytelnik ma obok film i przycisk zapisu.

- **Nowy film:** dopisz go do [`tools/content/filmy.json`](tools/content/filmy.json) (`id` to numer z końca adresu, `kind`: `video` albo `photo` dla karuzeli) i uruchom `tools/build.py`. Lista w `materialy.html` odświeży się sama.
- **Artykuł z filmu:** skopiuj plik `tools/content/b*.html`. Poza zwykłymi polami ma on:
  - `films`: numery filmów, pierwszy trafia na okładkę obok tekstu, reszta na listę pod artykułem,
  - `book`: tytuł i zdanie w ramce z przyciskiem zapisu,
  - `group`: `relacje`, `mysli`, `adhd` albo `psycholog`,
  - `featured`: miejsce na stronie głównej i w stopce (1–6), pole nieobowiązkowe.
- **Okładka:** `images/poradnik/<nazwa strony>.jpg`, 1200 × 630. Bez niej używana jest `og-image.png`.
- Artykuły z filmem mają w danych strukturalnych `VideoObject`. Film wczytuje [`js/films.js`](js/films.js) po kliknięciu, a gdy TikTok odmówi, pokazuje link.
- Spis postów z datami i wyświetleniami: [`tools/tiktok-posty.md`](tools/tiktok-posty.md).

### 🖼️ Grafiki (`/images/`)
- `kacper-760.webp`, `kacper-1140.webp` – zoptymalizowany portret w hero (`srcset`), 79 KB zamiast 1,8 MB oryginału PNG.
- `og-image.png` – grafika do podglądu w mediach społecznościowych.

### ⚙️ Skrypty JavaScript (`/js/`)
- [`js/main.js`](js/main.js) – menu mobilne, FAQ, polityka prywatności, pasek cookie, podświetlanie aktywnej sekcji w nawigacji, przycisk „na górę”, okno z promptem i kopiowanie.
- [`js/films.js`](js/films.js) – odtwarzacz filmów z TikToka, wczytywany po kliknięciu.
- [`js/tests-data.js`](js/tests-data.js) – Słownik pytań, skale punktacji i przedziały interpretacyjne testów (ASRS, GAD-7, PHQ-9, WHO-5).
- [`js/tests.js`](js/tests.js) – Silnik quizu (przejścia pytań, obliczanie punktów, generowanie raportu PDF do druku).
- [`js/contact.js`](js/contact.js) – Walidacja formularza kontaktowego i obsługa wysyłki wiadomości.

---

## 🚀 Wdrożenie (GitHub Pages)

Każdy `git push origin main` automatycznie buduje i publikuje najnowszą wersję strony na GitHub Pages z podpiętą domeną `psychologkacper.pl` (zgodnie z plikiem `CNAME`).
