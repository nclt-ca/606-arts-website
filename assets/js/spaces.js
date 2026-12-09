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
  for (const input of [floor, status, term]) input.addEventListener("change", filter);
  controls.querySelector("[data-reset-filters]").addEventListener("click", () => {
    for (const input of [floor, status, term]) input.value = "all";
    filter();
  });
  controls.hidden = false;
  filter();
})();
