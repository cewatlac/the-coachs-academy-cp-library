/* Isolated navigation; never changes lesson styles, content, shortcuts, or theme controls. */
(function () {
  "use strict";
  const script = document.currentScript;
  const base = new URL("../", script.src);
  if (!document.querySelector('link[rel~="icon"]')) {
    const icon = document.createElement("link");
    icon.rel = "icon";
    icon.href = new URL("assets/favicon.svg", base).href;
    document.head.append(icon);
  }
  try {
    if (sessionStorage.getItem("coach-library-hide-nav") === "true") return;
  } catch (_) {}
  const host = document.createElement("coach-library-navigation");
  host.id = "coach-library-navigation";
  const shadow = host.attachShadow({ mode: "open" });
  shadow.innerHTML =
    "<style>" +
    ":host{all:initial;position:fixed;bottom:14px;right:14px;z-index:10000;font-family:system-ui,-apple-system,sans-serif;font-size:12px;line-height:1.5;color:#edf3ff;color-scheme:dark}:host([hidden]){display:none}" +
    "*{box-sizing:border-box}button,a{font:inherit}button{cursor:pointer}a{color:inherit;text-decoration:none}button:focus-visible,a:focus-visible{outline:3px solid #9cbdff;outline-offset:3px}" +
    ".toggle{border:1px solid #617495;background:#13223b;color:#edf3ff;border-radius:24px;padding:9px 14px;box-shadow:0 3px 15px #0002;font-weight:600;min-height:38px}.toggle:hover{background:#223b5c}" +
    ".panel{position:absolute;bottom:49px;right:0;width:min(305px,calc(100vw - 28px));padding:17px;border:1px solid #536b8e;border-radius:12px;background:#13223b;box-shadow:0 12px 35px #0004}.panel[hidden]{display:none}.eyebrow{font-size:9px;letter-spacing:1.5px;color:#b1c5e5;margin:0 0 6px}.title{font-size:14px;font-weight:650;margin:0 0 13px;overflow-wrap:anywhere}" +
    ".links{display:grid;gap:7px}.links a{display:block;padding:10px 11px;border:1px solid #3c5272;border-radius:6px;font-size:11px}.links a:hover{background:#223b5c;border-color:#8daee0}.sequence{display:grid;grid-template-columns:1fr 1fr;gap:7px}.sequence a{font-size:10px}.sequence small{display:block;font-size:9px;color:#bdd0ec;margin-top:4px}.hide{border:0;background:transparent;color:#c3d1e8;padding:10px 0 0;font-size:10px;text-decoration:underline}.note{font-size:10px;color:#bdd0ec}" +
    "@media print{:host{display:none}}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}" +
    '</style><div class="panel" id="library-panel" hidden><p class="eyebrow">COACH ACADEMY</p><p class="title">Competitive Programming Library</p><nav class="links" aria-label="Lesson library"><a class="home">← Back to Home</a></nav><button class="hide" type="button">Hide navigation for this session</button></div><button class="toggle" type="button" aria-expanded="false" aria-controls="library-panel">☷ Library</button>';
  const panel = shadow.querySelector(".panel");
  const button = shadow.querySelector(".toggle");
  const home = shadow.querySelector(".home");
  home.href = base.href;
  function close() {
    panel.hidden = true;
    button.setAttribute("aria-expanded", "false");
  }
  button.addEventListener("click", () => {
    panel.hidden = !panel.hidden;
    button.setAttribute("aria-expanded", String(!panel.hidden));
  });
  shadow.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      close();
      button.focus();
      event.stopPropagation();
    }
  });
  shadow.querySelector(".hide").addEventListener("click", () => {
    try {
      sessionStorage.setItem("coach-library-hide-nav", "true");
    } catch (_) {}
    host.remove();
  });
  document.body.append(host);
  function syncPresentation() {
    const inPresentation =
      document.fullscreenElement ||
      [document.body, document.documentElement].some((el) =>
        /(?:^|\s)(?:projector-mode|presentation-mode|presenting)(?:\s|$)/.test(
          el.className,
        ),
      );
    host.hidden = !!inPresentation;
  }
  document.addEventListener("fullscreenchange", syncPresentation);
  const observer = new MutationObserver(syncPresentation);
  [document.body, document.documentElement].forEach((el) =>
    observer.observe(el, { attributes: true, attributeFilter: ["class"] }),
  );
  syncPresentation();
  fetch(new URL("data/lessons.json", base))
    .then((response) => {
      if (!response.ok) throw new Error("Library index unavailable");
      return response.json();
    })
    .then((manifest) => {
      const currentPath = decodeURIComponent(
        location.pathname.slice(base.pathname.length),
      );
      const index = manifest.lessons.findIndex(
        (lesson) => lesson.path === currentPath,
      );
      if (index < 0) return;
      const lesson = manifest.lessons[index];
      shadow.querySelector(".title").textContent = lesson.title;
      const links = shadow.querySelector(".links");
      const category = document.createElement("a");
      category.textContent = "↖ " + lesson.category;
      category.href = new URL(
        "?category=" + lesson.categoryId + "#category-" + lesson.categoryId,
        base,
      ).href;
      links.append(category);
      const sequence = document.createElement("div");
      sequence.className = "sequence";
      [
        [index - 1, "← Previous lesson"],
        [index + 1, "Next lesson →"],
      ].forEach(([position, label]) => {
        const item = manifest.lessons[position];
        if (!item) return;
        const link = document.createElement("a");
        link.href = new URL(item.url, base).href;
        link.textContent = label;
        const title = document.createElement("small");
        title.textContent = item.title;
        link.append(title);
        sequence.append(link);
      });
      links.append(sequence);
    })
    .catch(() => {
      const note = document.createElement("p");
      note.className = "note";
      note.textContent = "Open the library homepage to browse all lessons.";
      panel.append(note);
    });
})();
