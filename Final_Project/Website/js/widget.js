"use strict";
(() => {
  const gear = { tent: "намет", bag: "спальник", mat: "каремат", pack: "рюкзак", poles: "палиці" };
  const advice = {
    easy: "Легкий маршрут: перевірте погоду, воду та час повернення.",
    medium: "Середній маршрут: потрібні відповідне взуття, дощовик і навігація.",
    hard: "Складний маршрут: потрібна підготовка, перевірка умов і спорядження; розгляньте гіда."
  };
  const money = cents => `${new Intl.NumberFormat("uk-UA", {minimumFractionDigits:2, maximumFractionDigits:2}).format(cents / 100)} грн`;
  const noun = (number, one, few, many) => {
    const n = Math.abs(number), last = n % 10, lastTwo = n % 100;
    return lastTwo >= 11 && lastTwo <= 14 ? many : last === 1 ? one : last >= 2 && last <= 4 ? few : many;
  };
  function init() {
    const form = document.querySelector("#trip-calculator-form");
    if (!form) return;
    const f = key => form.querySelector(`#trip-${key}`);
    const o = key => document.querySelector(`#trip-${key}`);
    const categories = ["food", "stay", "transport", "gear", "guide"];
    const saveButton = o("save-budget");
    const saveStatus = o("save-status");
    const lastSaved = o("last-saved");
    let currentBudget = null;
    let nightsEdited = false;
    const params = new URLSearchParams(location.search);
    const selectedTrail = ({synevyr:"Озеро Синевир", borzhava:"Полонина Боржава", hoverla:"Стежка до Говерли", shypit:"Водоспад Шипіт", "pip-ivan":"Піп Іван"})[params.get("trail")] || "";
    if (Object.hasOwn(advice, params.get("route"))) f("route").value = params.get("route");
    if (/^\d+$/.test(params.get("days") || "")) {
      const presetDays = Number(params.get("days"));
      if (Number.isSafeInteger(presetDays) && presetDays >= 1 && presetDays <= 14) {
        f("days").value = String(presetDays);
        f("nights").value = String(presetDays - 1);
      }
    }
    try {
      const saved = JSON.parse(localStorage.getItem("carpathian-trails-budget-v1") || "null");
      if (saved && typeof saved.total === "string" && typeof saved.savedAt === "string") {
        lastSaved.textContent = `Останній збережений кошторис: ${saved.total} · ${saved.savedAt}. Файл також завантажено на ваш пристрій.`;
      }
    } catch { /* Storage may be unavailable or contain obsolete data. */ }
    function error(key, message) {
      const control = f(key), node = o(`${key}-error`);
      control.setAttribute("aria-invalid", String(Boolean(message)));
      control.classList.toggle("is-invalid", Boolean(message));
      node.textContent = message;
      node.hidden = !message;
    }
    function integer(key, min, max) {
      const raw = f(key).value.trim(), value = /^\d+$/.test(raw) ? Number(raw) : NaN;
      const ok = Number.isSafeInteger(value) && value >= min && value <= max && !f(key).validity.badInput;
      error(key, ok ? "" : `Введіть ціле число від ${min} до ${max}.`);
      return ok ? value : null;
    }
    function amount(key) {
      const raw = f(key).value.trim().replace(",", ".");
      const value = /^\d+(?:\.\d{1,2})?$/.test(raw) ? Number(raw) : NaN;
      const cents = Math.round(value * 100);
      const ok = Number.isFinite(value) && Number.isSafeInteger(cents) && value >= 0 && value <= 100000 && !f(key).validity.badInput;
      error(key, ok ? "" : "Введіть суму від 0 до 100 000 грн (до двох знаків після коми).");
      return ok ? cents : null;
    }
    function choice(key, allowed) {
      const value = f(key).value, ok = allowed.includes(value);
      error(key, ok ? "" : "Оберіть доступний варіант зі списку.");
      return ok ? value : null;
    }
    function readMoney(key, state) {
      const value = amount(key);
      if (value === null) state.valid = false;
      return value ?? 0;
    }
    function readCount(key, min, max, state) {
      const value = integer(key, min, max);
      if (value === null) state.valid = false;
      return value ?? 0;
    }
    function clear() {
      currentBudget = null;
      saveButton.disabled = true;
      saveStatus.textContent = "";
      for (const key of ["total", "per-person", "per-day"]) o(key).textContent = "—";
      o("status").textContent = "Виправте позначені поля, щоб побачити кошторис.";
      for (const key of categories) { o(`${key}-cost`).textContent = "—"; o(`${key}-formula`).textContent = ""; }
    }
    function update() {
      const people = integer("people", 1, 20), days = integer("days", 1, 14);
      const nights = integer("nights", 0, days === null ? 13 : days - 1);
      const route = choice("route", Object.keys(advice));
      const food = choice("food", ["own", "cook", "dining"]);
      const stay = choice("stay", ["free", "camp", "shelter"]);
      const transport = choice("transport", ["self", "public", "transfer"]);
      const state = { valid: [people, days, nights, route, food, stay, transport].every(x => x !== null) };
      o("route-advice").textContent = route ? `${selectedTrail ? `Обраний напрямок: ${selectedTrail}. ` : ""}${advice[route]} Складність сама по собі не додає витрат.` : "";
      o("meals").hidden = food === "own";
      o("stay-fields").hidden = nights === 0 || stay === "free";
      o("transport-fields").hidden = transport === "self";
      o("guide-fields").hidden = !f("guide").checked;
      o("food-hint").textContent = food === "own" ? "Власні продукти не включено в кошторис." : "Сніданок, обід і вечеря на особу за день. Початкові суми — приклад бюджету, не ринковий тариф.";
      o("stay-hint").textContent = nights === 0 ? "Ночей немає: проживання не нараховується." : stay === "free" ? "Безоплатне розміщення можливе лише там, де воно дозволене." : "Оберіть одиницю тарифу та кількість місць; ціну уточніть перед бронюванням.";
      let foodCost = 0, foodFormula = "Власні продукти · не враховано";
      if (food && food !== "own") {
        const day = ["breakfast", "lunch", "dinner"].reduce((sum, key) => sum + readMoney(key, state), 0);
        foodCost = (people ?? 0) * (days ?? 0) * day;
        foodFormula = `${people ?? "?"} ${noun(people ?? 0,"особа","особи","осіб")} × ${days ?? "?"} ${noun(days ?? 0,"день","дні","днів")} × ${money(day)} (сніданок + обід + вечеря)`;
      } else ["breakfast", "lunch", "dinner"].forEach(key => error(key, ""));
      let stayCost = 0, stayFormula = nights === 0 ? "0 ночей" : "Дозволене безоплатне місце";
      if (nights !== 0 && stay && stay !== "free") {
        const unit = choice("stay-unit", ["person", "tent", "place"]);
        if (!unit) state.valid = false;
        f("stay-qty").closest(".calculator-field").hidden = unit === "person";
        const qty = unit === "person" ? (people ?? 0) : readCount("stay-qty", 1, 20, state);
        if (unit === "person") error("stay-qty", "");
        if (unit === "place" && people !== null && qty > 0 && qty < people) {
          error("stay-qty", `Для ${people} учасників потрібно щонайменше ${people} індивідуальних місць. Змініть кількість або оберіть тариф за намет із відомою місткістю.`);
          state.valid = false;
        }
        const rate = readMoney("stay-rate", state);
        stayCost = qty * (nights ?? 0) * rate;
        stayFormula = `${qty} ${unit === "person" ? noun(qty,"особа","особи","осіб") : unit === "tent" ? noun(qty,"намет","намети","наметів") : noun(qty,"місце","місця","місць")} × ${nights ?? "?"} ${noun(nights ?? 0,"ніч","ночі","ночей")} × ${money(rate)}`;
      } else ["stay-unit", "stay-qty", "stay-rate"].forEach(key => error(key, ""));
      let transportCost = 0, transportFormula = "Самостійний доїзд · не враховано";
      if (transport && transport !== "self") {
        const rate = readMoney("transport-rate", state);
        transportCost = transport === "public" ? (people ?? 0) * rate : rate;
        transportFormula = transport === "public" ? `${people ?? "?"} ${noun(people ?? 0,"особа","особи","осіб")} × ${money(rate)} за квитки в обидва боки` : `Трансфер групи: ${money(rate)} за поїздку`;
      } else error("transport-rate", "");
      let gearCost = 0;
      const parts = [];
      for (const [key, name] of Object.entries(gear)) {
        const overnightOnly = ["tent", "bag", "mat"].includes(key);
        if (overnightOnly) f(`gear-${key}-qty`).closest(".gear-line").hidden = nights === 0;
        if (overnightOnly && nights === 0) {
          error(`gear-${key}-qty`, "");
          error(`gear-${key}-rate`, "");
          continue;
        }
        const qty = readCount(`gear-${key}-qty`, 0, 20, state);
        const rentalDays = days === null ? 0 : Math.max(days, 2); // 4RIDE: мінімум дві доби оренди.
        if (qty > 0 && rentalDays > 0) {
          const rate = readMoney(`gear-${key}-rate`, state);
          gearCost += qty * rentalDays * rate;
          parts.push(`${name}: ${qty} × ${rentalDays} дн. × ${money(rate)}`);
        } else error(`gear-${key}-rate`, "");
      }
      let guideCost = 0, guideFormula = "Без гіда";
      if (f("guide").checked) {
        const groups = Math.ceil((people ?? 0) / 10);
        const rate = readMoney("guide-rate", state);
        guideCost = groups * (days ?? 0) * rate;
        guideFormula = `${groups} гід(и) для груп до 10 осіб × ${days ?? "?"} дн. × ${money(rate)}`;
      } else error("guide-rate", "");
      const values = { food: [foodCost, foodFormula], stay: [stayCost, stayFormula], transport: [transportCost, transportFormula], gear: [gearCost, parts.join("; ") || "Власне спорядження або немає ночівлі"], guide: [guideCost, guideFormula] };
      const total = Object.values(values).reduce((sum, [cost]) => sum + cost, 0);
      if (!state.valid || !Number.isSafeInteger(total) || Object.values(values).some(([cost]) => !Number.isSafeInteger(cost) || cost < 0)) { clear(); return; }
      for (const [key, [cost, formula]] of Object.entries(values)) {
        o(`${key}-cost`).textContent = money(cost);
        o(`${key}-formula`).textContent = formula;
      }
      o("total").textContent = money(total);
      o("per-person").textContent = money(Math.round(total / people));
      o("per-day").textContent = money(Math.round(total / people / days));
      o("status").textContent = `${people} ${noun(people,"особа","особи","осіб")} · ${days} ${noun(days,"день","дні","днів")} · ${nights} ${noun(nights,"ніч","ночі","ночей")}. Складність не змінює суму.`;
      currentBudget = { people, days, nights, route, trail: selectedTrail, food, stay, transport,
        rows: Object.entries(values).map(([key, [cost, formula]]) => ({
          name: ({food:"Харчування", stay:"Проживання", transport:"Транспорт", gear:"Оренда спорядження", guide:"Послуги гіда"})[key],
          cost: money(cost), formula
        })),
        total: money(total), perPerson: money(Math.round(total / people)),
        perDay: money(Math.round(total / people / days)) };
      saveButton.disabled = false;
      saveStatus.textContent = "";
    }
    saveButton.addEventListener("click", () => {
      if (!currentBudget) return;
      const savedAt = new Date().toLocaleString("uk-UA");
      const budget = {...currentBudget, savedAt};
      const lines = ["ЗЕЛЕНІ СТЕЖКИ КАРПАТ · КОШТОРИС ПОХОДУ", `Збережено: ${savedAt}`,
        `Група: ${budget.people} ${noun(budget.people,"особа","особи","осіб")} · ${budget.days} ${noun(budget.days,"день","дні","днів")} · ${budget.nights} ${noun(budget.nights,"ніч","ночі","ночей")}`,
        `Складність: ${{easy:"легка",medium:"середня",hard:"складна"}[budget.route]}`,
        ...(budget.trail ? [`Обраний напрямок: ${budget.trail}`] : []),
        "", ...budget.rows.flatMap(row => [`${row.name}: ${row.cost}`, `  ${row.formula}`]), "",
        `УСЯ ГРУПА: ${budget.total}`, `НА ОДНУ ОСОБУ: ${budget.perPerson}`,
        `НА ОДНУ ОСОБУ ЗА ДЕНЬ: ${budget.perDay}`, "",
        "Орієнтир для планування, не бронювання. Перевірте актуальні ціни й умови маршруту.",
        `${location.origin}${location.pathname.replace(/[^/]*$/, "")}PRICE_SOURCES.md`];
      const blob = new Blob(["\uFEFF", lines.join("\n")], {type:"text/plain;charset=utf-8"});
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `koshtorys-karpaty-${new Date().toISOString().slice(0, 10)}.txt`;
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      try { localStorage.setItem("carpathian-trails-budget-v1", JSON.stringify(budget)); }
      catch { /* The downloadable file is still available. */ }
      lastSaved.textContent = `Останній збережений кошторис: ${budget.total} · ${savedAt}. Файл також завантажено на ваш пристрій.`;
      saveStatus.textContent = "Кошторис збережено у файлі TXT. Знайдіть його у завантаженнях браузера.";
    });
    form.addEventListener("input", event => {
      if (event.target.id === "trip-nights") nightsEdited = true;
      if (event.target.id === "trip-days") {
        const days = Number(f("days").value);
        if (Number.isSafeInteger(days) && days >= 1 && days <= 14) {
          if (!nightsEdited || days === 1) f("nights").value = String(days - 1);
          f("nights").max = String(days - 1);
        }
      }
      update();
    });
    form.addEventListener("change", event => {
      if (event.target.id === "trip-food") {
        const preset = {cook:[80,120,100], dining:[150,250,250]}[f("food").value];
        if (preset) ["breakfast","lunch","dinner"].forEach((key, i) => { f(key).value = preset[i]; });
      }
      if (event.target.id === "trip-stay") {
        f("stay-unit").value = f("stay").value === "camp" ? "person" : "place";
        f("stay-rate").value = f("stay").value === "camp" ? "100" : "500";
      }
      if (event.target.id === "trip-transport") f("transport-rate").value = "0";
      update();
    });
    form.addEventListener("submit", event => event.preventDefault());
    update();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init, {once:true});
  else init();
})();
