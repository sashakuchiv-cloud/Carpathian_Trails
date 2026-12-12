"use strict";
const routeList = document.getElementById("route-list");
if (routeList) {
  const status = document.getElementById("routes-status");
  const filter = document.getElementById("route-difficulty");
  const labels = {easy:"Легкий", medium:"Середній", hard:"Складний"};
  let routes = [];
  function render() {
    routeList.replaceChildren();
    const value = Object.hasOwn(labels, filter.value) ? filter.value : "all";
    const shown = routes.filter(route => value === "all" || route.difficulty === value);
    for (const route of shown) {
      const card = document.createElement("article");
      card.className = "catalog-card";
      const picture = document.createElement("img");
      picture.src = route.image;
      picture.alt = route.alt;
      picture.width = 800;
      picture.height = 520;
      picture.loading = "lazy";
      const body = document.createElement("div");
      const eyebrow = document.createElement("p");
      eyebrow.className = "eyebrow";
      eyebrow.textContent = `${route.region} · ${labels[route.difficulty]} · ${route.days} дн.`;
      const title = document.createElement("h2");
      title.textContent = route.name;
      const description = document.createElement("p");
      description.textContent = route.description;
      const link = document.createElement("a");
      link.className = "button button-primary";
      link.href = `index.html?route=${encodeURIComponent(route.difficulty)}&days=${route.days}&trail=${encodeURIComponent(route.id)}#trip-calculator`;
      link.textContent = "Розрахувати бюджет";
      body.append(eyebrow, title, description, link);
      card.append(picture, body);
      routeList.append(card);
    }
    status.textContent = `Показано ${shown.length} із ${routes.length} маршрутів.`;
  }
  filter.addEventListener("change", render);
  (async () => {
    try {
      const response = await fetch("data/routes.json");
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      if (!Array.isArray(data) || !data.every(item => item && Object.hasOwn(labels, item.difficulty) && Number.isInteger(item.days) && item.days >= 1 && item.days <= 14)) throw new Error("Некоректні дані маршрутів");
      routes = data;
      render();
    } catch {
      status.textContent = "Каталог тимчасово недоступний. Калькулятор можна відкрити на головній сторінці.";
    }
  })();
}
