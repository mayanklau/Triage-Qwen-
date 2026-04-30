const ICONS = {
  radar: '<circle cx="12" cy="12" r="2"/><path d="M16.24 7.76a6 6 0 1 1-8.48 8.48"/><path d="M19.07 4.93a10 10 0 1 1-14.14 14.14"/><path d="M12 12 21 3"/>',
  "rotate-ccw": '<path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 3v6h6"/>',
  "shield-alert": '<path d="M20 13c0 5-3.5 7.5-8 9-4.5-1.5-8-4-8-9V5l8-3 8 3v8Z"/><path d="M12 8v4"/><path d="M12 16h.01"/>',
  "book-open-check": '<path d="M8 3H5a2 2 0 0 0-2 2v14a1 1 0 0 0 1.4.9A7 7 0 0 1 8 19h1"/><path d="M16 3h3a2 2 0 0 1 2 2v14a1 1 0 0 1-1.4.9A7 7 0 0 0 16 19h-1"/><path d="m9 12 2 2 4-4"/>',
  "file-text": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
};

function createIcons() {
  for (const element of document.querySelectorAll("[data-lucide]")) {
    const name = element.getAttribute("data-lucide");
    const paths = ICONS[name];
    if (!paths) continue;
    element.outerHTML = `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${paths}</svg>`;
  }
}

window.triageIcons = { createIcons };
