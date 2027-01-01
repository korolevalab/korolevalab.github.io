// The look: as this computer has it, until somebody asks for the other one. Read before the page is
// drawn, so that it does not flash, and kept in the browser. Choosing what the computer has gives
// the look back to the computer.
(() => {
  const KEPT = "gotha-look";
  const root = document.documentElement;
  const dark = matchMedia("(prefers-color-scheme: dark)");
  const system = () => (dark.matches ? "dark" : "light");
  const asked = () => {
    try { return localStorage.getItem(KEPT); } catch { return null; }
  };
  const wear = () => {
    const look = ["light", "dark"].includes(asked()) ? asked() : system();
    if (root.dataset.look === look) return;
    root.dataset.look = look;
    // What is painted on a canvas does not follow the style sheet by itself.
    document.dispatchEvent(new Event("gotha:look"));
  };
  wear();
  dark.addEventListener("change", wear);
  addEventListener("storage", wear);
  document.addEventListener("click", event => {
    const button = event.target.closest("[data-look-switch]");
    if (!button) return;
    const other = root.dataset.look === "dark" ? "light" : "dark";
    if (other === system()) localStorage.removeItem(KEPT);
    else localStorage.setItem(KEPT, other);
    wear();
    button.closest("dialog")?.close();
  });
})();
