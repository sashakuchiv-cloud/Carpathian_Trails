"""Generate the final study report only from files and measured evidence."""
import json
import os
from datetime import datetime
from pathlib import Path

import qrcode
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "Evidence"
SHOTS = ROOT / "Screenshots"
OUT = ROOT / "Report"
OUT.mkdir(exist_ok=True)
DOCX = OUT / "Final_Project_Report.docx"
PDF = OUT / "Final_Project_Report.pdf"
GITHUB = "https://github.com/sashakuchiv-cloud/Carpathian_Trails"
PAGES = "https://sashakuchiv-cloud.github.io/Carpathian_Trails/Final_Project/Website/"
NETLIFY = os.environ.get("FINAL_NETLIFY", "https://zeleni-stezhky-karpat-c1c44e.netlify.app/")
COMMIT = os.environ.get("FINAL_COMMIT", "32f166de698832358edba7d953f1da0fab56e479")
RUN = os.environ.get("FINAL_RUN", "https://github.com/sashakuchiv-cloud/Carpathian_Trails/actions/runs/48977098744")

qa = json.loads((EVIDENCE / "final_qa_results.json").read_text(encoding="utf-8"))
reg = json.loads((EVIDENCE / "calculator_regression_results.json").read_text(encoding="utf-8"))
lh = json.loads((EVIDENCE / "lighthouse_final_summary.json").read_text(encoding="utf-8"))
ux = json.loads((EVIDENCE / "ux_visual_audit.json").read_text(encoding="utf-8"))
published = json.loads((EVIDENCE / "published_verification.json").read_text(encoding="utf-8"))
assert qa["cases"] and all(c["passed"] for c in qa["cases"])
assert not qa["page_errors"] and not qa["console_errors"]
assert reg["cases"] and all(c["pass"] for c in reg["cases"])
assert all(site["passed"] for site in published["sites"].values())

qrcode.make(NETLIFY).save(SHOTS / "final-site-qr.png")

doc = Document()
section = doc.sections[0]
section.top_margin = Cm(2)
section.bottom_margin = Cm(2)
section.left_margin = Cm(2.5)
section.right_margin = Cm(2)
for name, size in (("Normal", 11), ("Title", 17), ("Heading 1", 14), ("Heading 2", 12)):
    style = doc.styles[name]
    style.font.name = "Times New Roman"
    style.font.size = Pt(size)
    if name != "Normal":
        style.font.color.rgb = RGBColor(31, 107, 79)
doc.styles["Normal"].paragraph_format.space_after = Pt(6)

def p(text="", bold=False, align=None):
    para = doc.add_paragraph()
    if align: para.alignment = align
    para.add_run(str(text)).bold = bold
    return para

def h(text, level=1): doc.add_heading(text, level)

def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, value in zip(t.rows[0].cells, headers):
        cell.text = str(value)
        for run in cell.paragraphs[0].runs: run.bold = True
    for row in rows:
        cells = t.add_row().cells
        for cell, value in zip(cells, row):
            cell.text = str(value)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    doc.add_paragraph()

def figure(name, caption, width=15.5):
    path = SHOTS / name
    if not path.exists():
        p(f"Доказ {name} недоступний на момент формування звіту; див. каталог Screenshots.")
        return
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run().add_picture(str(path), width=Cm(width))
    cap = p("Рисунок. " + caption, align=WD_ALIGN_PARAGRAPH.CENTER)
    cap.runs[0].italic = True
    cap.runs[0].font.size = Pt(9)

def link(label, url):
    para = doc.add_paragraph()
    para.add_run(label + ": ")
    rel = para.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    item = OxmlElement("w:hyperlink")
    item.set(qn("r:id"), rel)
    run = OxmlElement("w:r")
    prop = OxmlElement("w:rPr")
    col = OxmlElement("w:color")
    col.set(qn("w:val"), "1F6B4F")
    prop.append(col)
    run.append(prop)
    txt = OxmlElement("w:t")
    txt.text = url
    run.append(txt)
    item.append(run)
    para._p.append(item)

p("МІНІСТЕРСТВО ОСВІТИ І НАУКИ УКРАЇНИ", align=WD_ALIGN_PARAGRAPH.CENTER)
p("НАЦІОНАЛЬНИЙ УНІВЕРСИТЕТ «ЛЬВІВСЬКА ПОЛІТЕХНІКА»", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Кафедра «Систем автоматизованого проектування»", align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph("\n\n\n")
p("ЗВІТ", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
p("до самостійної роботи", align=WD_ALIGN_PARAGRAPH.CENTER)
p("з дисципліни «Технології веб-розробки та дизайну»", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Фінальний вебпродукт платформи еко-туризму «Зелені стежки Карпат»", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph("\n\n\n")
p("Виконала: студентка групи ПП-24-1 Кучів Олександра")
p("Перевірила: Стефанович Т. О.")
doc.add_paragraph("\n\n\n")
p("Львів — 2026", align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

h("1. Дослідницький бриф")
p("Мета — допомогти самостійним туристичним групам обрати напрямок Карпат і скласти перевірюваний попередній кошторис. Проблема: загальна сума без складу витрат не дає змоги порівняти варіанти харчування, ночівлі, доїзду й спорядження. Платформа показує формулу кожної категорії та дозволяє зберегти результат у TXT.")
p("Цільова аудиторія — студенти, сім'ї й невеликі групи, які планують похід без готового пакета. Основні потреби: вибір локації, оцінка тривалості, прозорі витрати на кожну особу і групу, доступність на телефоні та зрозумілі застереження щодо актуальності цін.")
p("Аналіз аналогів: AllTrails пропонує фільтри пошуку стежок, а Komoot — вебпланування маршруту з урахуванням виду активності. У нашому навчальному MVP вибір напрямку поєднаний із прозорим кошторисом групи та TXT-збереженням. Це не твердження про відсутність таких функцій в інших сервісах. Джерела й дата перевірки: Documentation/Competitor_Analysis.md. Сайт не бронює послуг, не приймає платежів і не гарантує безпечності маршруту.")
link("AllTrails: офіційна довідка про фільтри", "https://support.alltrails.com/hc/en-us/articles/37227964040852-How-to-use-filters-to-find-trails")
link("Komoot: офіційна довідка про планування", "https://support.komoot.com/hc/en-us/articles/10194270667034-Plan-routes-on-the-website")
p("Дизайн зберігає брендову зелену палітру та 3D-ілюстрацію попередніх лабораторних. Нові пейзажі створені як художні ШІ-ілюстрації; вони не слугують фотографічним підтвердженням конкретної точки. Світла й темна теми, великі інтерактивні елементи і спільна навігація полегшують використання на різних екранах.")
p("Можлива майбутня монетизація: партнерські комісії від бронювання садиб, роботи гідів або прокату спорядження. Наразі партнерств і бронювання на сайті немає.")
figure("final-home-light.png", "Головна сторінка у світлій темі", 14)
figure("final-home-dark.png", "Головна сторінка у темній темі", 14)

h("2. Технічний опис вебпродукту")
table(["Сторінка", "Призначення"], [("index.html", "Презентація, добірка маршрутів, слайдер і галерея."),("routes.html", "П'ять напрямків і фільтри за регіоном, складністю, днями, бюджетом та типом."),("planner.html", "Кошторис, валідація, збереження TXT."),("about.html", "Концепція, відповідальні подорожі, межі даних."),("contact.html", "Контакти та валідована форма через mailto."),("privacy.html", "Пояснення локального зберігання і зовнішніх ресурсів.")])
p("Технології: семантичний HTML5, локально зібраний Tailwind CSS 3.4.17 і власний CSS, Vanilla JavaScript, JSON/fetch/async-await, Swiper, Fancybox, Typed.js, Open-Meteo, Python для QA та створення звіту. `data.json` завантажується асинхронно, схема і значення перевіряються, картки створюються через DOM. Показуються завантаження, збій і порожній результат.")
p("Фільтр бюджету порівнює параметри маршруту з прикладом 300 грн харчування за особу/день + 100 грн кемпінгу за особу/ніч. Це демонстраційний орієнтир, а не підтверджений тариф маршруту. Кнопка маршруту передає початкові параметри в калькулятор.")
h("2.1. Формули калькулятора", 2)
table(["Стаття", "Алгоритм"],[("Харчування", "Учасники × дні × (сніданок + обід + вечеря)."),("Проживання", "Тарифовані особи / намети / місця × ночі × тариф; за 0 ночей — 0."),("Доїзд", "Учасники × квиток туди й назад або одна сума групового трансферу."),("Спорядження", "Σ(кількість речей × max(дні, 2) × тариф за добу)."),("Гід", "Дні × ceil(учасники / 10) × денний тариф індивідуального супроводу групи."),("Підсумок", "Сума статей; середнє = підсумок / учасники та / учасники / дні.")])
p("Проміжні грошові значення обчислюються у цілих копійках. Перевіряються Number.isSafeInteger(), діапазони, NaN/Infinity, порожні значення та whitelist select. Помилки стоять під полями з aria-invalid і aria-describedby; некоректні результати приховуються. За одноденного походу приховані поля нічного спорядження не блокують розрахунок. Для індивідуальних місць проживання кількість має покривати групу, а місткість намету не виводиться автоматично з числа учасників.")
p("Тарифи 4RIDE на спорядження, конкретний літній супровід TURE 10 000 грн/група до 10 осіб і альтернативна маршрутна пропозиція «ЙО, Верховина» описані з одиницями та датою перевірки в Website/PRICE_SOURCES.md. Харчування й садиба мають редаговані умовні приклади. Складність сама по собі не додає вартості.")
p("Перемикач теми використовує клас dark, утиліти Tailwind dark:, системну тему під час першого відвідування й localStorage надалі. Збереження кошторису створює TXT-файл із формулами; остання сума й час залишаються локально. Форма перевіряє ім'я, email RegEx, телефон, повідомлення та згоду; після перевірки відкриває поштову програму. Серверного надсилання немає.")
p("Зображення конвертовано в WebP двох ширин, з srcset/sizes, alt, width/height і lazy loading поза першим екраном. Логотип SVG оптимізовано, відео DeeVid AI з водяним знаком збережено. CI встановлює залежності, збирає Tailwind, перевіряє файли та запускає браузерні тести.")
figure("final-routes-filtered.png", "Каталог після фільтрації", 14)
figure("final-planner-result.png", "Деталізований розрахунок і кнопка збереження", 14)

h("3. Промпт-паспорт")
p("Фактично застосовано Codex для аналізу методички, програмування, перевірок і документації та вбудований image_gen для 13 унікальних зображень. Інші ШІ-сервіси не використовувалися. Повні промпти, назви файлів, пропорції, місця використання і маніфест оптимізації наведено в Image_Prompts.md та Documentation/Prompt_Passport.md.")
table(["Завдання / інструмент", "Ключова інструкція й результат", "Перевірка та уточнення"],[("Архітектура / Codex", "На основі ЛР №11–12 створити п'ять змістовних сторінок зі спільною навігацією.", "Перевірено всі переходи й 6 ширин браузерними тестами."),("Кошторис / Codex", "Зберегти фінальні формули без абстрактних базових витрат; додати TXT.", "43 регресійні сценарії; суми 2 200 і 44 080 грн."),("Ілюстрації / image_gen", "13 окремих природних пейзажів Карпат у єдиній преміальній палітрі без тексту і знаків.", "Візуальний огляд, WebP-конверсія, перевірка завантаження; позначено художній характер."),("Звіт / Codex", "Спиратися лише на файли тестів, Lighthouse і реальні скріншоти.", "Дані в Evidence; невиконані зовнішні перевірки позначено окремо.")])
figure("final-gallery-open.png", "Третє оригінальне зображення галереї у Fancybox", 13)

h("4. Тестування та аудит")
p(f"Повторний запуск у Chromium: {sum(c['passed'] for c in qa['cases'])}/{len(qa['cases'])} браузерних сценаріїв, {sum(c['pass'] for c in reg['cases'])}/{len(reg['cases'])} регресійних сценаріїв калькулятора; помилок сторінки {len(qa['page_errors'])}, консольних помилок {len(qa['console_errors'])}. Вимірювання проведено {qa['checked_utc']} (UTC). Перевірені ширини 320, 375, 390, 768, 1024 і 1440 px. Фізичні смартфони, Safari та Samsung Internet не тестувалися в цьому середовищі.")
p(f"Після UX-правок окремо проведено геометричний браузерний аудит: {sum(c['passed'] for c in ux['cases'])}/{len(ux['cases'])} перевірок для шести сторінок, восьми ширин 320–1920 px і двох тем; горизонтального переповнення, зсуву select за межі поля, зламаних зображень та JS-помилок не виявлено. Деталі: Evidence/ux_visual_audit.json. У цьому локальному запуску повний сценарій Swiper/Fancybox не підтверджено: CDN не розв’язався через DNS (ERR_NAME_NOT_RESOLVED). Код цих компонентів не змінювався; їхні попередні перевірки залишаються історичними.")
selected = [c for c in qa["cases"] if any(word in c["name"].lower() for word in ("filter","theme","download","contact","image","mobile","gallery","slider","json","console","navigation","overflow"))][:22]
selected += [c for c in qa["cases"] if "Reduced motion" in c["name"]]
table(["Сценарій", "Очікувано", "Фактично / статус"],[(c["name"],str(c["expected"]),str(c["actual"])+(" — пройдено" if c["passed"] else " — збій")) for c in selected])
p("Окремо перевірено від'ємні, нульові, надмірні та дробові значення, пусті поля, недопустимі select, некоректні тарифи, 0 ночей, приховані поля, покриття місць, групові та індивідуальні тарифи, швидкі зміни. Контрольні суми фінальної ЛР №11: 2 200 грн та 44 080 грн; відповідні параметри й фактичні відповіді містяться у calculator_regression_results.json.")
figure("final-planner-invalid.png", "Некоректне введення приховує результат і показує помилку", 14)
figure("final-planner-mobile.png", "Калькулятор на мобільному екрані 390 px", 10)
p("Історичний результат ЛР №12 96/100/100/100 стосувався попередньої версії сайту. Нижче — нові локальні аудити вже багатосторінкового MVP за мобільними налаштуваннями Lighthouse 13.7.0: 412×823, DPR 1,75, simulated throttling. Числа не замінюють історичні результати.")
rows=[]
for page, data in lh["pages"].items():
    score=data["scores"]; metric=data["metrics"]
    rows.append((page,score["performance"],score["accessibility"],score["best-practices"],score["seo"],metric["first-contentful-paint"],metric["largest-contentful-paint"],metric["total-blocking-time"],metric["cumulative-layout-shift"]))
table(["Сторінка", "P", "A", "BP", "SEO", "FCP", "LCP", "TBT", "CLS"],rows)
p("JSON/HTML-звіти Lighthouse для кожної сторінки збережено в Evidence. Продуктивність залежить від мережі, системи та моменту вимірювання; окремі відхилення від 90 балів зазначені фактично, без підміни показників.")
figure("final-lighthouse-index.png", "Фактичний звіт Lighthouse для головної сторінки", 14)
figure("final-devtools-console.png", "DevTools Console після перевірки сайту", 14)

h("5. Код та автоматизація")
link("Репозиторій", GITHUB)
link("Конкретний коміт фінального проєкту", GITHUB + "/commit/" + COMMIT if len(COMMIT)==40 else GITHUB)
p("Хеш версії: " + COMMIT)
p("Це коміт коду фінального сайту; пізніший коміт із цим звітом і скріншотами не змінює Website/. Для оцінювання сайту використовуйте зазначений коміт коду та посилання на опубліковану версію.")
p("GitHub Actions: " + RUN + ". Workflow `final-project-ci.yml` виконує npm ci, збірку Tailwind, статичну перевірку й браузерні тести. Знімок фактичного успішного запуску наведено нижче, якщо CI завершився до формування звіту.")
figure("final-github-actions.png", "GitHub Actions для фінальної версії", 14)

h("6. Опублікована версія")
link("Netlify — фінальний сайт", NETLIFY)
link("GitHub Pages — фінальна версія в каталозі", PAGES)
p("Netlify переспрямовує корінь сайту на Final_Project/Website. Стара версія лабораторної №12 лишається в /lab12/. Після розгортання на обох хостах перевірено шість точних збігів ресурсів із локальною версією, динамічні маршрути й контрольну суму 2 200 грн; фактичний результат — Evidence/published_verification.json. QR-код містить адресу Netlify, а не стару адресу ЛР №12.")
figure("final-site-qr.png", "QR-код фінального Netlify-сайту", 5)
figure("final-published-address.png", "Опублікований сайт із видимим адресним рядком браузера", 14)

h("7. Висновки")
p("Створено окремий багатосторінковий MVP із асинхронним каталогом, змістовними фільтрами, прозорим калькулятором, TXT-збереженням, двома темами, валідованою формою та оптимізованими унікальними ілюстраціями. Збережено розрахункову логіку ЛР №11 і оптимізації ЛР №12. ШІ використовувався для розробки та ілюстрацій, але його результати перевірялися тестами, візуальним оглядом і аудитом.")
p("Основні труднощі: перенесення калькулятора без регресій, створення узгоджених медіа та збереження продуктивності. Їх вирішено регресійними тестами, WebP-конверсією та Lighthouse-перевіркою всіх сторінок. Обмеження: сайт не бронює послуг, форма використовує поштову програму, тарифи потребують повторної перевірки, аналітика вимагає акаунта та рішення щодо згоди. Наступний розвиток — серверна форма, оновлювані дані маршрутів і перевірена аналітика.")
p("Повна матриця вимог: Documentation/Requirement_Matrix.md. Ручні дії власниці: MANUAL_STEPS.md.")

doc.save(DOCX)
try:
    import win32com.client
    word=win32com.client.DispatchEx("Word.Application")
    word.Visible=False
    file=word.Documents.Open(str(DOCX),ReadOnly=True)
    file.ExportAsFixedFormat(str(PDF),17)
    file.Close(False)
    word.Quit()
except Exception as exc:
    print(f"PDF export unavailable: {exc}")
print(DOCX)
print(PDF if PDF.exists() else "PDF unavailable")
