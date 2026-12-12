# Зелені стежки Карпат — самостійна робота

Завершений навчальний вебсайт для планування бюджету походу. Чотири сторінки: `index.html` (головна й калькулятор), `routes.html` (каталог із `data/routes.json`), `about.html` (принципи розрахунку), `contact.html` (способи зв’язку). Політика конфіденційності — `privacy.html`.

Калькулятор на Vanilla JavaScript обчислює в цілих копійках харчування, ночівлю, транспорт, оренду й супровід гіда. Тарифи, одиниці й джерела наведені в [PRICE_SOURCES.md](PRICE_SOURCES.md). Складність дає пораду без автоматичної надбавки. Кнопка «Зберегти кошторис у файл» завантажує TXT із формулами й сумами; остання збережена сума також відображається з `localStorage`. Некоректний розрахунок не експортується.

Контактна форма перевіряє поля та готує лист до `sashakuchiv@gmail.com` через `mailto:`. Лист потрібно підтвердити у власному поштовому застосунку; сайт не заявляє про його доставку й не зберігає особисті дані форми.

Стек: семантичний HTML5, локальна збірка Tailwind CSS, власний CSS, Vanilla JavaScript, JSON/fetch, Swiper, Fancybox, Typed.js, Open-Meteo. Збережено WebP, `srcset`/`sizes`, SVG, адаптивність і доступність попередніх лабораторних. Аналітика потребує власного ідентифікатора й наразі не підключена.

Локальний запуск: у папці `lab12` виконайте `python -m http.server 8000`, відкрийте `http://localhost:8000/`. JSON-каталог потребує HTTP, тому відкриття `routes.html` через `file://` не підтримується.

Перевірки: `python scripts/check_site.py`, `python scripts/selfwork_qa.py`, `python scripts/run_lighthouse.py`. Для CSS: `npm ci`, `npm run build` (Node.js 24). Фактичні результати та скріншоти — `evidence/selfwork/`.

Публікація: [GitHub Pages](https://sashakuchiv-cloud.github.io/Carpathian_Trails/lab12/) та [Netlify](https://zeleni-stezhky-karpat-c1c44e.netlify.app/lab12/). Корінь репозиторію зберігає версію ЛР №11; `/lab12/` — оптимізовану й доповнену версію.
