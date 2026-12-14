(function () {
  "use strict";
  const root = document.documentElement;
  const themeButton = document.querySelector(".theme-toggle");
  const systemTheme = matchMedia("(prefers-color-scheme: dark)");
  function updateThemeButton() {
    themeButton.setAttribute(
      "aria-label",
      "Switch to " +
        (root.dataset.theme === "dark" ? "light" : "dark") +
        " theme",
    );
  }
  themeButton.hidden = false;
  updateThemeButton();
  themeButton.addEventListener("click", () => {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    try {
      localStorage.setItem("ca-theme", root.dataset.theme);
    } catch (_) {}
    updateThemeButton();
  });
  systemTheme.addEventListener("change", (event) => {
    let saved;
    try {
      saved = localStorage.getItem("ca-theme");
    } catch (_) {}
    if (saved !== "light" && saved !== "dark") {
      root.dataset.theme = event.matches ? "dark" : "light";
      updateThemeButton();
    }
  });
  addEventListener("storage", (event) => {
    if (event.key === "ca-theme") {
      root.dataset.theme =
        event.newValue === "light" || event.newValue === "dark"
          ? event.newValue
          : systemTheme.matches
            ? "dark"
            : "light";
      updateThemeButton();
    }
  });
  const menuButton = document.querySelector(".menu-toggle");
  const nav = document.querySelector(".main-nav");
  menuButton.hidden = false;
  function closeMenu() {
    nav.classList.remove("is-open");
    menuButton.setAttribute("aria-expanded", "false");
    menuButton.setAttribute("aria-label", "Open navigation");
  }
  menuButton.addEventListener("click", () => {
    const open = !nav.classList.contains("is-open");
    nav.classList.toggle("is-open", open);
    menuButton.setAttribute("aria-expanded", String(open));
    menuButton.setAttribute(
      "aria-label",
      open ? "Close navigation" : "Open navigation",
    );
  });
  nav.addEventListener("click", (event) => {
    if (event.target.closest("a")) closeMenu();
  });
  nav.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      closeMenu();
      menuButton.focus();
    }
  });
  const form = document.querySelector(".library-tools");
  const input = document.querySelector("#search");
  const select = document.querySelector("#category-filter");
  const clear = document.querySelector(".clear-search");
  const groups = [...document.querySelectorAll(".lesson-group")];
  const entries = groups.map((group) => ({
    group,
    rows: [...group.querySelectorAll("li")],
    count: group.querySelector(".group-count"),
  }));
  const status = document.querySelector("#result-count");
  const empty = document.querySelector(".empty-state");
  const total = entries.reduce((n, entry) => n + entry.rows.length, 0);
  function normalize(value) {
    return value
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  }
  entries.forEach((entry) =>
    entry.rows.forEach((row) => {
      row.searchText = normalize(row.dataset.search);
    }),
  );
  const validCategories = new Set(
    [...select.options].map((option) => option.value),
  );
  let searching = false;
  let previousOpen = null;
  function filter(updateURL = true) {
    const tokens = normalize(input.value.trim()).split(/\s+/).filter(Boolean);
    const active = tokens.length > 0 || select.value !== "all";
    if (active && !searching)
      previousOpen = new Map(groups.map((group) => [group, group.open]));
    if (!active && searching && previousOpen)
      groups.forEach((group) => {
        group.open = previousOpen.get(group);
      });
    searching = active;
    let found = 0;
    entries.forEach(({ group, rows, count }) => {
      const matchesCategory =
        select.value === "all" || group.dataset.category === select.value;
      let visible = 0;
      rows.forEach((row) => {
        row.hidden =
          !matchesCategory ||
          !tokens.every((token) => row.searchText.includes(token));
        if (!row.hidden) visible++;
      });
      group.hidden = visible === 0;
      count.textContent = visible + (visible === 1 ? " lesson" : " lessons");
      if (active && visible) group.open = true;
      found += visible;
    });
    status.textContent = active
      ? found + (found === 1 ? " lesson found" : " lessons found")
      : "Showing all " + total + " lessons";
    clear.hidden = !input.value;
    empty.hidden = found !== 0;
    document.querySelector(".expand-controls").hidden = found === 0;
    if (updateURL) {
      const url = new URL(location.href);
      if (input.value.trim()) url.searchParams.set("q", input.value.trim());
      else url.searchParams.delete("q");
      if (select.value !== "all")
        url.searchParams.set("category", select.value);
      else url.searchParams.delete("category");
      history.replaceState(null, "", url);
    }
  }
  function loadURL() {
    const params = new URLSearchParams(location.search);
    input.value = params.get("q") || "";
    const category = params.get("category") || "all";
    select.value = validCategories.has(category) ? category : "all";
    filter(false);
  }
  form.hidden = false;
  document.querySelector(".expand-controls").hidden = false;
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    filter();
  });
  input.addEventListener("input", () => filter());
  select.addEventListener("change", () => filter());
  clear.addEventListener("click", () => {
    input.value = "";
    filter();
    input.focus();
  });
  input.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      input.value = "";
      filter();
    }
  });
  document.querySelector("#reset-search").addEventListener("click", () => {
    input.value = "";
    select.value = "all";
    filter();
    input.focus();
  });
  document.querySelectorAll("[data-category-link]").forEach((link) =>
    link.addEventListener("click", (event) => {
      event.preventDefault();
      input.value = "";
      select.value = link.dataset.categoryLink;
      filter();
      const group = document.getElementById("category-" + select.value);
      history.replaceState(
        null,
        "",
        location.pathname + location.search + "#category-" + select.value,
      );
      group.scrollIntoView({
        behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
          ? "instant"
          : "smooth",
        block: "start",
      });
      group.querySelector("summary").focus({ preventScroll: true });
    }),
  );
  document.querySelectorAll("[data-expand]").forEach((button) =>
    button.addEventListener("click", () =>
      groups.forEach((group) => {
        if (!group.hidden) group.open = button.dataset.expand === "true";
      }),
    ),
  );
  document
    .querySelector(".search-shortcut")
    .addEventListener("click", (event) => {
      event.preventDefault();
      input.scrollIntoView({ block: "center" });
      input.focus({ preventScroll: true });
    });
  addEventListener("popstate", loadURL);
  loadURL();
})();
