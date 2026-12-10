from pathlib import Path

ROOT = Path(__file__).parent
FIELD = 'calculator-control w-full rounded-lg border px-4 py-3'


def number(key, label, value, minimum=0, maximum=100000, step='0.01', note=''):
    return f'''<div class="calculator-field"><label for="trip-{key}">{label}</label>
      <input class="{FIELD}" id="trip-{key}" type="number" min="{minimum}" max="{maximum}" step="{step}" inputmode="decimal" value="{value}" required aria-invalid="false" aria-describedby="trip-{key}-error">
      {f'<small class="calculator-hint">{note}</small>' if note else ''}<p class="calculator-error" id="trip-{key}-error" aria-live="polite" hidden></p></div>'''


def select(key, label, options):
    defaults = {'food': 'cook', 'stay': 'camp'}
    opts = ''.join(f'<option value="{value}"{" selected" if defaults.get(key) == value else ""}>{caption}</option>' for value, caption in options)
    return f'''<div class="calculator-field"><label for="trip-{key}">{label}</label><select class="{FIELD}" id="trip-{key}" aria-invalid="false" aria-describedby="trip-{key}-error">{opts}</select><p class="calculator-error" id="trip-{key}-error" aria-live="polite" hidden></p></div>'''


gear = [
    ('tent', 'Намет, 2 місця', 180, 'шт.'),
    ('bag', 'Спальний мішок', 120, 'шт.'),
    ('mat', 'Каремат', 50, 'шт.'),
    ('pack', 'Туристичний рюкзак', 140, 'шт.'),
    ('poles', 'Трекінгові палиці', 90, 'компл.'),
]
gear_html = ''.join(f'''<div class="gear-line"><strong>{name}</strong><span>{number('gear-'+key+'-qty', f'Кількість, {unit}', 0, 0, 20, '1')}</span><span>{number('gear-'+key+'-rate', 'Оренда, грн / доба / одиниця', rate)}</span></div>''' for key, name, rate, unit in gear)

section = f'''<section class="section trip-calculator" id="trip-calculator" aria-labelledby="trip-calculator-title">
  <div class="container"><div class="section-intro"><p class="eyebrow">Планування бюджету</p><h2 id="trip-calculator-title">Кошторис походу Карпатами</h2><p>Складіть бюджет групи за конкретними витратами. Усі тарифи можна змінити відповідно до власного маршруту.</p></div>
  <div class="calculator-layout grid grid-cols-1 lg:grid-cols-2 gap-6 lg:gap-8">
  <form class="calculator-form rounded-2xl p-5 sm:p-8" id="trip-calculator-form" novalidate>
    <fieldset class="calculator-group"><legend>01 · Група та маршрут</legend><div class="calculator-fields grid grid-cols-1 sm:grid-cols-2 gap-5">
    {number('people', 'Учасників', 2, 1, 20, '1')}{number('days', 'Днів походу', 3, 1, 14, '1')}{number('nights', 'Ночей', 2, 0, 13, '1', 'За замовчуванням: дні мінус один. Для одноденного походу — 0.')}
    {select('route', 'Складність маршруту', [('easy','Легкий'),('medium','Середній'),('hard','Складний')])}</div><p class="calculator-hint" id="trip-route-advice"></p></fieldset>
    <fieldset class="calculator-group"><legend>02 · Харчування</legend><div class="calculator-fields grid grid-cols-1 sm:grid-cols-2 gap-5">{select('food', 'Формат', [('own','Власні продукти · 0 грн у кошторисі'),('cook','Готуємо самі · бюджет продуктів'),('dining','Заклади або садиби · бюджет меню')])}</div>
    <div id="trip-meals" class="calculator-fields grid grid-cols-1 sm:grid-cols-3 gap-4" hidden>{number('breakfast','Сніданок, грн / особа / день',80)}{number('lunch','Обід, грн / особа / день',120)}{number('dinner','Вечеря, грн / особа / день',100)}</div><p class="calculator-hint" id="trip-food-hint">Власні продукти не включено в кошторис; за потреби оберіть бюджет продуктів.</p></fieldset>
    <fieldset class="calculator-group"><legend>03 · Ночівля</legend><div class="calculator-fields grid grid-cols-1 sm:grid-cols-2 gap-5">{select('stay', 'Варіант', [('free','Власний намет · дозволене безоплатне місце'),('camp','Платний кемпінг'),('shelter','Притулок або садиба')])}</div>
    <div id="trip-stay-fields" class="calculator-fields grid grid-cols-1 sm:grid-cols-3 gap-4" hidden>{select('stay-unit','Тариф за', [('person','особу / ніч'),('tent','намет / ніч'),('place','місце / ніч')])}{number('stay-qty','Кількість одиниць',2,1,20,'1')}{number('stay-rate','Тариф, грн / ніч',100)}</div><p class="calculator-hint" id="trip-stay-hint">Безоплатне розміщення можливе лише там, де воно дозволене. Перевірте правила локації.</p></fieldset>
    <fieldset class="calculator-group"><legend>04 · Доїзд</legend><div class="calculator-fields grid grid-cols-1 sm:grid-cols-2 gap-5">{select('transport','Спосіб', [('self','Самостійно · без витрат у кошторисі'),('public','Громадський транспорт'),('transfer','Груповий трансфер')])}</div><div id="trip-transport-fields" hidden>{number('transport-rate','Вартість, грн',0,0,100000,'0.01','Квитки в обидва боки на особу або повна сума трансферу для групи.')}</div></fieldset>
    <fieldset class="calculator-group"><legend>05 · Оренда спорядження</legend><p class="calculator-hint">Вкажіть лише речі, яких немає у групи. Кількість наметів задається окремо від кількості людей. Початкові тарифи — прайс 4RIDE за добу; мінімальна оплата 2 діб. Уточніть наявність та склад комплекту палиць.</p><details class="gear-details"><summary>Позиції та тарифи оренди</summary>{gear_html}</details></fieldset>
    <fieldset class="calculator-group"><legend>06 · Супровід гіда</legend><label class="calculator-option flex items-start gap-3 rounded-lg p-4" for="trip-guide"><input id="trip-guide" type="checkbox"><span><strong>Замовити гіда</strong><small>Індивідуальний літній супровід групи до 10 осіб від TURE — 10 000 грн за день, не середньоринковий тариф. Послуга включає інструктаж, перевірку спорядження й супровід. Харчування, доїзд і ночівля гіда уточнюються окремо.</small></span></label><div id="trip-guide-fields" hidden>{number('guide-rate','Тариф, грн / день / група до 10 осіб',10000)}</div></fieldset>
  </form>
  <aside class="calculator-result rounded-2xl p-5 sm:p-8" aria-label="Детальний кошторис"><p class="calculator-result-label">Бюджет усієї групи</p><output id="trip-total" aria-live="polite" aria-atomic="true">—</output><p class="calculator-result-status" id="trip-status" role="status" aria-live="polite"></p>
    <dl class="calculator-breakdown">{''.join(f'<div><dt>{label}<small id="trip-{key}-formula"></small></dt><dd id="trip-{key}-cost">—</dd></div>' for key,label in [('food','Харчування'),('stay','Проживання'),('transport','Транспорт'),('gear','Оренда спорядження'),('guide','Послуги гіда')])}</dl>
    <div class="calculator-averages"><div><span>На одну особу</span><strong id="trip-per-person">—</strong></div><div><span>На одну особу за день</span><strong id="trip-per-day">—</strong></div></div><p class="calculator-disclaimer">Орієнтир для планування, не пропозиція бронювання. Перевірте доступність маршруту й остаточні ціни перед поїздкою. <a href="PRICE_SOURCES.md">Джерела та одиниці тарифікації</a>.</p>
  </aside></div></div></section>'''

for html in [ROOT / 'index.html', ROOT / 'lab12/index.html']:
    old = html.read_text(encoding='utf-8')
    start = old.index('<section class="section trip-calculator"')
    start = old.rfind('\n', 0, start) + 1
    end = old.index('      <section class="section about"', start)
    html.write_text(old[:start] + section + '\n\n' + old[end:], encoding='utf-8')
