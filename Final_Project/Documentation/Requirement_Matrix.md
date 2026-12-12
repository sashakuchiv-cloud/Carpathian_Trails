# Перевірка відповідності методичним вказівкам

Статуси стосуються лише цієї фінальної версії. «Частково» означає, що потрібна дія власниці або перевірка поза доступним середовищем.

| Вимога методички | Реалізація | Файл або доказ | Статус |
|---|---|---|---|
| Тематичний MVP із конкретною аудиторією | Вибір напрямку та кошторис для самостійних груп | `Website/index.html`, звіт §1 | Виконано |
| Не менше 4 логічних сторінок | П'ять повноцінних сторінок і сторінка приватності | `Website/*.html` | Виконано |
| Єдина навігація, активний стан, мобільне меню | Спільний header/footer, `aria-current`, мобільний toggle | `Website/js/main.js`, `Screenshots/` | Виконано |
| Якісні унікальні ШІ-медіа | 13 фактично створених ілюстрацій, 26 WebP | `Image_Prompts.md`, `Documentation/image_manifest.json` | Виконано |
| Оптимізація медіа | WebP, адаптивні ширини, srcset/sizes, alt, lazy, розміри | `Website/assets/images/generated/`, `Website/*.html`, `Website/js/routes.js` | Виконано |
| Повноцінний калькулятор ЛР №11 | Категорії, копійки, редаговані тарифи, мінімум оренди, перевірки | `Website/js/widget.js`, `Evidence/calculator_regression_results.json` | Виконано |
| Збереження кошторису | TXT-файл і остання сума у localStorage | `Website/planner.html`, `Website/js/widget.js`, `Evidence/final_qa_results.json` | Виконано |
| Каталог і фільтри за змістовними полями | П'ять маршрутів, регіон, складність, дні, бюджет, тип | `Website/data.json`, `Website/js/routes.js` | Виконано |
| JSON, fetch, async/await, стани помилки | Асинхронне завантаження та DOM-рендеринг | `Website/js/routes.js`, `Evidence/final_qa_results.json` | Виконано |
| Темна і світла теми | Tailwind dark:, localStorage, системний вибір, клавіатура | `Website/js/theme*.js`, `Website/tailwind.config.cjs` | Виконано |
| Валідована форма | Ім'я, email, телефон, повідомлення, згода, ARIA; mailto | `Website/js/validation.js`, `Website/contact.html` | Виконано |
| Серверне надсилання форми | Потрібна конфігурація сервісу власниці; сайт чесно позначає mailto | `MANUAL_STEPS.md` | Частково |
| SEO та Open Graph | Унікальні title/description, canonical, OG, sitemap, robots | `Website/*.html`, `Website/sitemap.xml`, `robots.txt` | Виконано |
| Вебаналітика | Потрібен GA4 ID і рішення щодо згоди | `MANUAL_STEPS.md` | Частково |
| Адаптивність 320–1440 px | Перевірено шість ширин на шести сторінках у Chromium | `Evidence/final_qa_results.json` | Виконано |
| Реальні фізичні пристрої, Safari, Samsung Internet | Потребує доступу власниці до пристроїв | `MANUAL_STEPS.md` | Частково |
| Продуктивність і Lighthouse | Свіжий мобільний аудит кожної з п'яти сторінок | `Evidence/lighthouse_final_summary.json`, звіт §4 | Виконано |
| Автоматизовані та браузерні тести | 43 регресійні та 159 браузерних кейсів | `Evidence/*results.json`, `Website/scripts/` | Виконано |
| CI/CD і публікація | GitHub Actions успішно завершив run 48977098744; обидва сайти перевірені за ресурсами й калькулятором | `.github/workflows/final-project-ci.yml`, `Evidence/published_verification.json`, звіт §5–6 | Виконано |
| Звіт DOCX/PDF, скріншоти, QR, промпт-паспорт | Фінальний звіт, фактичні скріншоти й задокументовані промпти | `Report/`, `Screenshots/`, `Documentation/Prompt_Passport.md` | Виконано |

Історичні показники ЛР №12 збережено в її матеріалах. Ця матриця не приписує новому сайту результати ЛР №12.
