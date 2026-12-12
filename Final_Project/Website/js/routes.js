"use strict";
(() => {
  const catalog = document.querySelector("#route-list"), home = document.querySelector("#home-route-list");
  if (!catalog && !home) return;
  const status = document.querySelector("#routes-status, .filter-status");
  const allowed = {difficulty:new Set(["easy","medium","hard"]), region:new Set(["ivano-frankivsk","zakarpattia"]), type:new Set(["summit","ridge","lake","waterfall"])};
  const labels = {easy:"Легкий",medium:"Помірний",hard:"Складний"};
  const types = {summit:"Вершина",ridge:"Хребет",lake:"Озеро",waterfall:"Водоспад"};
  const controls = Object.fromEntries(["region","difficulty","days","budget","type"].map(key => [key,document.querySelector(`#route-${key}`)]));
  const budget = route => route.days * 300 + (route.days - 1) * 100;
  const money = value => new Intl.NumberFormat("uk-UA").format(value);
  let routes = [];
  function node(tag, value, className="") { const el=document.createElement(tag); el.textContent=value; if(className) el.className=className; return el; }
  function image(route) {
    const el=document.createElement("img"); el.src=route.image; el.srcset=`${route.imageSmall} 640w, ${route.image} 1200w`;
    el.sizes="(max-width: 700px) 92vw, (max-width: 1100px) 45vw, 31vw";
    el.alt=route.alt; el.loading="lazy"; el.decoding="async"; el.width=1200; el.height=800; return el;
  }
  function link(route, big=false) {
    const a=node("a","Розрахувати бюджет →",big?"button button-primary":"card-link");
    a.href=`planner.html?route=${encodeURIComponent(route.difficulty)}&days=${route.days}&trail=${encodeURIComponent(route.id)}#trip-calculator`;
    return a;
  }
  function homeCard(route) {
    const card=node("article",""); card.className="route-card group transition-all duration-200 hover:-translate-y-1 hover:shadow-xl";
    card.id=route.id; card.dataset.difficulty=route.difficulty;
    const art=node("div",""); art.className="route-art"; art.append(image(route),node("span",labels[route.difficulty],"route-badge"));
    const body=node("div",""); body.className="route-body";
    const title=node("h3",route.name); title.id=`${route.id}-title`; card.setAttribute("aria-labelledby",title.id);
    body.append(node("p",`${route.region} · ${types[route.type]}`,"route-region"),title,node("p",route.description),
      node("p",`${route.days} дн. · від ${money(budget(route))} грн/особа за прикладом харчування й кемпінгу`,"route-estimate"),link(route));
    card.append(art,body); return card;
  }
  function catalogCard(route) {
    const card=node("article",""); card.className="catalog-card";
    const body=node("div",""); body.append(node("p",`${route.region} · ${route.location} · ${labels[route.difficulty]} · ${route.days} дн.`,"eyebrow"),
      node("h2",route.name),node("p",route.description),node("p",`Рекомендації: ${route.gear}`),
      node("p",`Приклад базового бюджету: ${money(budget(route))} грн/особа без доїзду й додаткових послуг.`,"route-estimate"),link(route,true));
    card.append(image(route),body); return card;
  }
  function readFilters() {
    if(!catalog) return {valid:true, match:()=>true};
    const region=controls.region.value,difficulty=controls.difficulty.value,type=controls.type.value;
    if(region!=="all"&&!allowed.region.has(region)||difficulty!=="all"&&!allowed.difficulty.has(difficulty)||type!=="all"&&!allowed.type.has(type))
      return {valid:false,message:"Оберіть значення фільтрів зі списку."};
    const count=(el,max)=>{const raw=el.value.trim();if(!raw)return null;if(!/^\d+$/.test(raw))return NaN;const n=Number(raw);return Number.isSafeInteger(n)&&n>=0&&n<=max?n:NaN;};
    const days=count(controls.days,14),cap=count(controls.budget,100000);
    if(Number.isNaN(days)||Number.isNaN(cap))return {valid:false,message:"Тривалість має бути 1–14 днів, а бюджет — від 0 до 100 000 грн на особу."};
    return {valid:true,match:route=>(region==="all"||route.regionId===region)&&(difficulty==="all"||route.difficulty===difficulty)&&
      (type==="all"||route.type===type)&&(days===null||route.days<=days)&&(cap===null||budget(route)<=cap)};
  }
  function render() {
    const filter=readFilters();
    if(home){home.replaceChildren(...routes.map(homeCard));status.textContent=`Показано ${routes.length} напрямків. Ілюстрації створені ШІ.`;}
    if(catalog){
      if(!filter.valid){catalog.replaceChildren();status.textContent=filter.message;return;}
      const shown=routes.filter(filter.match);catalog.replaceChildren(...shown.map(catalogCard));
      status.textContent=shown.length?`Показано ${shown.length} із ${routes.length} напрямків.`:"За вибраними умовами напрямків не знайдено. Змініть фільтри або бюджет.";
    }
  }
  Object.values(controls).filter(Boolean).forEach(el=>el.addEventListener(el.tagName==="SELECT"?"change":"input",render));
  (async()=>{try{
    const response=await fetch("data.json");if(!response.ok)throw new Error(`HTTP ${response.status}`);
    const data=await response.json();
    if(!Array.isArray(data)||!data.every(route=>route&&/^[a-z-]+$/.test(route.id)&&allowed.difficulty.has(route.difficulty)&&
      allowed.region.has(route.regionId)&&allowed.type.has(route.type)&&Number.isSafeInteger(route.days)&&route.days>=1&&route.days<=14&&
      ["name","region","location","description","gear","image","imageSmall","alt"].every(key=>typeof route[key]==="string"&&route[key].length>0)))throw new Error("Некоректні дані маршрутів");
    routes=data;render();
  }catch{status.textContent="Не вдалося завантажити каталог. Спробуйте оновити сторінку; кошторис доступний окремо.";}})();
})();
