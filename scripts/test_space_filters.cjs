// Run with: node --test scripts/test_space_filters.cjs
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { test } = require("node:test");
const vm = require("node:vm");

const source = readFileSync(`${__dirname}/../assets/js/spaces.js`, "utf8");

function directory(search = "", hash = "#directory") {
  const element = (properties = {}) => ({
    hidden: false,
    ...properties,
    listeners: {},
    addEventListener(type, callback) {
      this.listeners[type] = callback;
    },
    fire(type) {
      this.listeners[type]();
    },
  });
  const select = (values) => element({ value: "all", options: values.map((value) => ({ value })) });
  const inputs = {
    floor: select(["all", "lower", "main", "upper"]),
    status: select(["all", "available", "rented"]),
    term: select(["all", "short-term", "long-term"]),
  };
  const cards = [
    ["lower", "available", "long-term"],
    ["main", "rented", "long-term"],
    ["upper", "available", "short-term"],
  ].map(([floor, status, term]) => element({ dataset: { floor, status, term } }));
  const reset = element();
  const controls = element({ hidden: true, querySelector: () => reset });
  const count = element();
  const empty = element();
  const window = element({ location: new URL(`https://606arts.ca/spaces/${search}${hash}`) });
  const entries = [window.location.href];
  let index = 0;
  const history = {
    pushState(_state, _title, url) {
      window.location = new URL(url, window.location);
      entries.splice(++index, entries.length, window.location.href);
    },
    go(offset) {
      index += offset;
      window.location = new URL(entries[index]);
      window.fire("popstate");
    },
  };
  const elements = {
    "[data-space-filters]": controls,
    "[data-space-results]": count,
    "[data-space-empty]": empty,
    ...Object.fromEntries(
      Object.entries(inputs).map(([name, input]) => [`#filter-${name}`, input]),
    ),
  };
  vm.runInNewContext(source, {
    document: {
      querySelector: (selector) => elements[selector],
      querySelectorAll: (selector) => (selector === "[data-space-card]" ? cards : []),
    },
    window,
    history,
    URL,
  });
  return {
    inputs,
    cards,
    controls,
    count,
    empty,
    reset,
    window,
    history,
    entries,
    change(name, value) {
      inputs[name].value = value;
      inputs[name].fire("change");
    },
    visible() {
      return cards.filter((card) => !card.hidden);
    },
  };
}

test("summary query links select available spaces of the requested rental type", () => {
  for (const term of ["long-term", "short-term"]) {
    const page = directory(`?status=available&term=${term}`);
    assert.equal(page.inputs.status.value, "available");
    assert.equal(page.inputs.term.value, term);
    assert.equal(page.visible().length, 1);
    assert.equal(page.visible()[0].dataset.term, term);
    assert.equal(page.count.textContent, "Showing 1 of 3 spaces.");
    assert.equal(page.controls.hidden, false);
    assert.equal(page.entries.length, 1, "Loading should not add a history entry");
  }
});

test("floor query combines with other filters and reports empty results", () => {
  const page = directory("?floor=upper&status=rented&term=long-term");
  assert.equal(page.inputs.floor.value, "upper");
  assert.equal(page.visible().length, 0);
  assert.equal(page.empty.hidden, false);
  assert.equal(page.count.textContent, "Showing 0 of 3 spaces.");
});

test("unknown filter values fall back to all", () => {
  const page = directory("?floor=roof&status=unknown&term=forever");
  for (const input of Object.values(page.inputs)) assert.equal(input.value, "all");
  assert.equal(page.visible().length, 3);
  assert.equal(page.empty.hidden, true);
});

test("changes update the URL, preserve unrelated parameters and hash, and reload correctly", () => {
  const page = directory("?campaign=test", "#floor-upper");
  page.change("floor", "upper");
  page.change("status", "available");
  page.change("term", "short-term");
  const url = page.window.location;
  assert.equal(url.searchParams.get("floor"), "upper");
  assert.equal(url.searchParams.get("status"), "available");
  assert.equal(url.searchParams.get("term"), "short-term");
  assert.equal(url.searchParams.get("campaign"), "test");
  assert.equal(url.hash, "#floor-upper");
  assert.equal(directory(url.search, url.hash).visible().length, 1);
  page.change("floor", "all");
  assert.equal(page.window.location.searchParams.has("floor"), false);
});

test("reset removes only filter parameters and restores all spaces", () => {
  const page = directory("?campaign=test&floor=upper&status=available&term=short-term");
  page.reset.fire("click");
  assert.equal(page.window.location.search, "?campaign=test");
  assert.equal(page.window.location.hash, "#directory");
  for (const input of Object.values(page.inputs)) assert.equal(input.value, "all");
  assert.equal(page.visible().length, 3);
  assert.equal(page.empty.hidden, true);
});

test("Back and Forward restore filter controls and results, including after reset", () => {
  const page = directory();
  page.change("term", "long-term");
  page.change("status", "available");
  page.reset.fire("click");
  page.history.go(-1);
  assert.equal(page.inputs.term.value, "long-term");
  assert.equal(page.inputs.status.value, "available");
  assert.equal(page.visible().length, 1);
  page.history.go(-1);
  assert.equal(page.inputs.status.value, "all");
  assert.equal(page.visible().length, 2);
  page.history.go(1);
  assert.equal(page.inputs.status.value, "available");
  assert.equal(page.visible().length, 1);
  assert.equal(page.entries.length, 4);
});
