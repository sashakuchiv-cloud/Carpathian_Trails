"use strict";

// Умовні навчальні тарифи, грн. Модуль не створює глобальних змінних.
(() => {
  const RATES = Object.freeze({ base: 350, easy: 0, medium: 150, hard: 300, gear: 180, guide: 1200 });
  const money = (amount) => `${new Intl.NumberFormat("uk-UA", { maximumFractionDigits: 0 }).format(amount)} грн`;

  function initCalculator() {
    const form = document.querySelector("#trip-calculator-form");
    if (!form) return;

    const fields = {
      people: form.querySelector("#trip-people"),
      days: form.querySelector("#trip-days"),
      route: form.querySelector("#trip-route"),
      gear: form.querySelector("#trip-gear"),
      guide: form.querySelector("#trip-guide")
    };
    const result = {
      total: document.querySelector("#trip-total"),
      status: document.querySelector("#trip-status"),
      base: document.querySelector("#trip-base-cost"),
      route: document.querySelector("#trip-route-cost"),
      gear: document.querySelector("#trip-gear-cost"),
      guide: document.querySelector("#trip-guide-cost")
    };
    const errors = {
      people: document.querySelector("#trip-people-error"),
      days: document.querySelector("#trip-days-error"),
      route: document.querySelector("#trip-route-error")
    };
    if ([...Object.values(fields), ...Object.values(result), ...Object.values(errors)].some((node) => !node)) return;

    const setError = (field, errorNode, message) => {
      const invalid = Boolean(message);
      field.setAttribute("aria-invalid", String(invalid));
      field.classList.toggle("is-invalid", invalid);
      errorNode.textContent = message;
      errorNode.hidden = !invalid;
    };

    const readInteger = (field, errorNode, min, max, label) => {
      const raw = field.value.trim();
      const value = /^\d+$/.test(raw) ? Number(raw) : NaN;
      const valid = Number.isSafeInteger(value) && value >= min && value <= max && !field.validity.badInput;
      setError(field, errorNode, valid ? "" : `Введіть ${label} від ${min} до ${max} цілим числом.`);
      return valid ? value : null;
    };

    function update() {
      const people = readInteger(fields.people, errors.people, 1, 20, "кількість учасників");
      const days = readInteger(fields.days, errors.days, 1, 14, "кількість днів");
      const route = fields.route.value;
      const routeValid = Object.hasOwn(RATES, route) && ["easy", "medium", "hard"].includes(route);
      setError(fields.route, errors.route, routeValid ? "" : "Оберіть доступну складність маршруту.");

      if (people === null || days === null || !routeValid) {
        result.total.textContent = "—";
        result.status.textContent = "Виправте позначені поля, щоб побачити розрахунок.";
        for (const key of ["base", "route", "gear", "guide"]) result[key].textContent = "—";
        return;
      }

      const base = people * days * RATES.base;
      const routeCost = people * days * RATES[route];
      const gear = fields.gear.checked ? people * days * RATES.gear : 0;
      const guide = fields.guide.checked ? days * RATES.guide : 0;
      const total = base + routeCost + gear + guide;
      // Додатковий захист на випадок майбутніх змін тарифів чи діапазонів.
      if (!Number.isSafeInteger(total) || total < 0) {
        result.total.textContent = "—";
        result.status.textContent = "Розрахунок зараз недоступний. Перевірте параметри.";
        for (const key of ["base", "route", "gear", "guide"]) result[key].textContent = "—";
        return;
      }

      result.total.textContent = money(total);
      result.status.textContent = `Учасників: ${people}; днів: ${days}. Сума за всю групу.`;
      result.base.textContent = money(base);
      result.route.textContent = money(routeCost);
      result.gear.textContent = money(gear);
      result.guide.textContent = money(guide);
    }

    form.addEventListener("input", update);
    form.addEventListener("change", update);
    form.addEventListener("submit", (event) => event.preventDefault());
    update();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initCalculator, { once: true });
  else initCalculator();
})();
