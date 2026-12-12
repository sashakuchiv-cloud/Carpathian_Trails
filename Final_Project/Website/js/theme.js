"use strict";
(() => {
  const buttons = document.querySelectorAll(".theme-toggle");
  if (!buttons.length) return;
  const render = () => {
    const dark = document.documentElement.classList.contains("dark");
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(dark));
      button.setAttribute("aria-label", dark ? "Увімкнути світлу тему" : "Увімкнути темну тему");
      button.querySelector("span").textContent = dark ? "☀" : "☾";
    }
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", dark ? "#0e1815" : "#1f6b4f");
  };
  for (const button of buttons) button.addEventListener("click", () => {
    const dark = document.documentElement.classList.toggle("dark");
    document.documentElement.style.colorScheme = dark ? "dark" : "light";
    try { localStorage.setItem("carpathian-theme", dark ? "dark" : "light"); } catch { /* Theme still works in this tab. */ }
    render();
  });
  render();
})();
