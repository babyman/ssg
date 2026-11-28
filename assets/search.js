(() => {
  "use strict";
  const MAX_BYTES = 5 * 1024 * 1024;
  const loads = new Map();
  const localPath = value => typeof value === "string" && value.startsWith("/") &&
    !value.startsWith("//") && !/[\\\u0000-\u0020\u007f]/.test(value);
  const validPage = page => page && localPath(page.url) &&
    ["title", "description", "text"].every(key => typeof page[key] === "string") &&
    Array.isArray(page.headings) && page.headings.every(heading => typeof heading === "string");
  function load(path) {
    const url = new URL(path, window.location.href);
    if (url.origin !== window.location.origin) return Promise.reject(new Error("External search index"));
    if (!loads.has(url.href)) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 10000);
      const pending = (async () => {
        const response = await fetch(url.href, {credentials: "same-origin", signal: controller.signal});
        if (!response.ok) throw new Error("Search request failed");
        const length = Number(response.headers.get("content-length"));
        if (length > MAX_BYTES) throw new Error("Search index too large");
        const body = await response.text();
        if (new TextEncoder().encode(body).length > MAX_BYTES) throw new Error("Search index too large");
        const index = JSON.parse(body);
        if (index.version !== 1 || !Array.isArray(index.pages) || index.pages.length > 10000 ||
            !index.pages.every(validPage)) throw new Error("Invalid search index");
        return index.pages.map(page => ({...page, fields: [page.title, page.headings.join(" "),
          page.description, page.text].map(text => text.toLowerCase())}));
      })().catch(error => { loads.delete(url.href); throw error; }).finally(() => clearTimeout(timer));
      loads.set(url.href, pending);
    }
    return loads.get(url.href);
  }
  for (const form of document.querySelectorAll("[data-ssg-search]")) {
    if (form.dataset.searchBound) continue;
    form.dataset.searchBound = "true";
    const input = form.querySelector("input[name=q]");
    const status = form.querySelector("[data-search-status]");
    const results = form.querySelector("[data-search-results]");
    const open = value => { form.dataset.searchOpen = String(value); };
    let pointerInside = false;
    open(false);
    // Clicking a link may blur the input without focusing the link. Keep the
    // panel mounted through the native click, including modified/new-tab clicks.
    document.addEventListener("pointerdown", event => {
      pointerInside = form.contains(event.target);
      open(pointerInside);
    });
    document.addEventListener("focusin", event => {
      if (form.contains(event.target)) open(true);
      else if (!pointerInside) open(false);
    });
    document.addEventListener("click", () => { pointerInside = false; });
    document.addEventListener("pointercancel", () => { pointerInside = false; });
    form.addEventListener("keydown", event => {
      pointerInside = false;
      if (event.key === "Escape") open(false);
    });
    let revision = 0;
    let timer;
    async function run() {
      const current = ++revision;
      const query = input.value.trim().slice(0, 200).toLowerCase();
      results.replaceChildren();
      if (!query) { status.textContent = "Enter a search term."; return; }
      const terms = query.split(/\s+/).slice(0, 8);
      status.textContent = "Searching…";
      try {
        const pages = await load(form.dataset.index);
        if (current !== revision) return;
        const matches = [];
        for (const page of pages) {
          if (!terms.every(term => page.fields.some(field => field.includes(term)))) continue;
          const score = terms.reduce((sum, term) => sum + page.fields.reduce((weight, field, i) =>
            weight + (field.includes(term) ? [8, 4, 2, 1][i] : 0), 0), page.fields[0] === query ? 16 : 0);
          matches.push({page, score});
        }
        matches.sort((a, b) => b.score - a.score || (a.page.url < b.page.url ? -1 : a.page.url > b.page.url ? 1 : 0));
        for (const {page} of matches.slice(0, 20)) {
          const item = document.createElement("li");
          const link = document.createElement("a");
          link.href = page.url;
          link.textContent = page.title;
          const snippet = document.createElement("p");
          const text = (page.description || page.text).replace(/\s+/g, " ");
          snippet.textContent = Array.from(text).slice(0, 180).join("");
          item.append(link, snippet);
          results.append(item);
        }
        status.textContent = matches.length ? `${matches.length} result${matches.length === 1 ? "" : "s"}${matches.length > 20 ? "; showing 20" : ""}.` : "No results found.";
      } catch (error) {
        if (current === revision) status.textContent = "Search unavailable. Please try again.";
      }
    }
    form.addEventListener("submit", event => { event.preventDefault(); open(true); clearTimeout(timer); void run(); });
    input.addEventListener("input", () => { open(true); ++revision; clearTimeout(timer); results.replaceChildren(); timer = setTimeout(run, 150); });
  }
})();
