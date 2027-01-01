// News as notifications of the computer, while a page of Gotha is open somewhere. The server
// gives each of them to one page only, so several windows do not say the same thing.
(() => {
  const EVERY_MS = 30000;
  const mine = document.documentElement.dataset.profile;
  const address = "/notifications/next" + (mine ? `?profile=${mine}` : "");

  // A slider without a value of its own stands in the middle, so it counts once it was moved.
  const moved = new WeakSet();
  addEventListener("input", event => moved.add(event.target), true);
  const changed = field => {
    if (field.type === "hidden") return false;
    if (field.type === "range") return moved.has(field);
    if (field.type === "checkbox" || field.type === "radio") return field.checked !== field.defaultChecked;
    if (field.options) {
      const usual = Math.max(0, [...field.options].findIndex(option => option.defaultSelected));
      return field.options.length > 0 && field.selectedIndex !== usual;
    }
    return field.value !== field.defaultValue;
  };
  // A click must not take away what somebody is just writing. A form that came back because
  // something was wrong with it holds their words as well, and there is no way back to it.
  const busy = () => "refused" in document.documentElement.dataset
    || Boolean(document.querySelector("dialog[open]"))
    || [...document.querySelectorAll("input, textarea, select")].some(changed);
  const open = () => {
    window.focus();
    if (!busy()) location.assign("/updates");
  };

  async function look() {
    if (window.Notification?.permission !== "granted") return;
    const answer = await fetch(address, {method: "POST"}).then(r => r.ok ? r.json() : null).catch(() => null);
    for (const {title, text} of answer?.news ?? []) {
      const shown = new Notification(title, {body: text, icon: "/static/img/icon-180.png"});
      shown.onclick = () => { shown.close(); open(); };
    }
  }
  addEventListener("notice", open);  // the Mac app says that one was clicked
  look();
  setInterval(look, EVERY_MS);
})();
