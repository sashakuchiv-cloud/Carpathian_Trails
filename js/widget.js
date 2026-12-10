"use strict";
(() => {
  const gear = { tent: "намет", bag: "спальник", mat: "каремат", pack: "рюкзак", poles: "палиці" };
  const advice = {
    easy: "Легкий маршрут: перевірте погоду, воду та час повернення.",
    medium: "Середній маршрут: потрібні відповідне взуття, дощовик і навігація.",
    hard: "Складний маршрут: потрібна підготовка, перевірка умов і спорядження; розгляньте гіда."
  };
  const money = cents => `${new Intl.NumberFormat("uk-UA", {minimumFractionDigits:2, maximumFractionDigits:2}).format(cents / 100)} грн`;
  function init() {
    const form = document.querySelector("#trip-calculator-form");
    if (!form) return;
    const f = key => form.querySelector(`#trip-${key}`);
    const o = key => document.querySelector(`#trip-${key}`);
    const categories = ["food", "stay", "transport", "gear", "guide"];
    let nightsEdited = false;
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
      o("route-advice").textContent = route ? advice[route] + " Складність сама по собі не додає витрат." : "";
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
        foodFormula = `${people ?? "?"} осіб × ${days ?? "?"} днів × ${money(day)} (сніданок + обід + вечеря)`;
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
        stayFormula = `${qty} ${unit === "person" ? "осіб" : unit === "tent" ? "наметів" : "місць"} × ${nights ?? "?"} ночей × ${money(rate)}`;
      } else ["stay-unit", "stay-qty", "stay-rate"].forEach(key => error(key, ""));
      let transportCost = 0, transportFormula = "Самостійний доїзд · не враховано";
      if (transport && transport !== "self") {
        const rate = readMoney("transport-rate", state);
        transportCost = transport === "public" ? (people ?? 0) * rate : rate;
        transportFormula = transport === "public" ? `${people ?? "?"} осіб × ${money(rate)} за квитки в обидва боки` : `Трансфер групи: ${money(rate)} за поїздку`;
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
      o("status").textContent = `${people} осіб · ${days} дн. · ${nights} ночей. Складність не змінює суму.`;
    }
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
