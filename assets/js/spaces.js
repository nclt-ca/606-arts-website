// Progressive enhancement: all floor plans and room links work without JS.
(() => {
  const floorLinks = [...document.querySelectorAll("[data-floor-link]")];
  const floorPanels = [...document.querySelectorAll("[data-floor-panel]")];
  const showFloor = (floor) => {
    if (!floorPanels.some((panel) => panel.dataset.floorPanel === floor)) return;
    for (const panel of floorPanels) panel.hidden = panel.dataset.floorPanel !== floor;
    for (const link of floorLinks) {
      if (link.dataset.floorLink === floor) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    }
  };
  const floorFromHash = () => window.location.hash.replace(/^#floor-/, "");
  showFloor(floorFromHash() || "lower");
  // A non-floor anchor (e.g. #directory) should still leave one plan visible.
  if (!floorPanels.some((panel) => !panel.hidden) || floorPanels.every((panel) => !panel.hidden))
    showFloor("lower");
  for (const link of floorLinks) {
    link.addEventListener("click", (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      showFloor(link.dataset.floorLink);
      history.replaceState(null, "", link.getAttribute("href"));
    });
  }
  window.addEventListener("hashchange", () => showFloor(floorFromHash()));

  const controls = document.querySelector("[data-space-filters]");
  if (!controls) return;
  const cards = [...document.querySelectorAll("[data-space-card]")];
  const floor = document.querySelector("#filter-floor");
  const status = document.querySelector("#filter-status");
  const term = document.querySelector("#filter-term");
  const inputs = { floor, status, term };
  const count = document.querySelector("[data-space-results]");
  const empty = document.querySelector("[data-space-empty]");
  const filter = () => {
    let visible = 0;
    for (const card of cards) {
      const matches =
        (floor.value === "all" || card.dataset.floor === floor.value) &&
        (status.value === "all" || card.dataset.status === status.value) &&
        (term.value === "all" || card.dataset.term === term.value);
      card.hidden = !matches;
      if (matches) visible++;
    }
    count.textContent = `Showing ${visible} of ${cards.length} spaces.`;
    empty.hidden = visible !== 0;
  };
  const readFilters = () => {
    const params = new URL(window.location.href).searchParams;
    for (const [name, input] of Object.entries(inputs)) {
      const value = params.get(name);
      input.value = [...input.options].some((option) => option.value === value) ? value : "all";
    }
    filter();
  };
  const updateFilters = () => {
    const url = new URL(window.location.href);
    for (const [name, input] of Object.entries(inputs)) {
      if (input.value === "all") url.searchParams.delete(name);
      else url.searchParams.set(name, input.value);
    }
    if (url.href !== window.location.href) history.pushState(null, "", url.href);
    filter();
  };
  for (const input of Object.values(inputs)) input.addEventListener("change", updateFilters);
  controls.querySelector("[data-reset-filters]").addEventListener("click", () => {
    for (const input of Object.values(inputs)) input.value = "all";
    updateFilters();
  });
  window.addEventListener("popstate", readFilters);
  readFilters();
  controls.hidden = false;
})();
