// The part of a page that shows something running (data-running) stays current: it is fetched
// again until nothing in it runs. The rest of the page, and what the user types, is never touched.
(() => {
  const REFRESH_MS = 4000;
  // A quick check says that it wants to be looked at more often: data-running="1000".
  const pause = () => Number(document.querySelector("[data-running]")?.dataset.running) || REFRESH_MS;
  async function refresh() {
    const part = document.querySelector("[data-running]");
    if (!part) return;
    if (!document.hidden && !part.contains(document.activeElement)) {
      const response = await fetch(location.pathname).catch(() => null);
      if (response?.ok) {
        const page = new DOMParser().parseFromString(await response.text(), "text/html");
        for (const [old, next] of [
          [part, page.getElementById(part.id)],
          [document.querySelector(".sidebar .menu"), page.querySelector(".sidebar .menu")],
        ]) if (next) old.replaceWith(document.importNode(next, true));
        document.dispatchEvent(new Event("gotha:refreshed"));
      }
    }
    setTimeout(refresh, pause());
  }
  setTimeout(refresh, pause());
})();
