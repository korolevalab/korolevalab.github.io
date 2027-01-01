// The kinds under the box of Home: one of them says in the box what to type, and those for a photo
// or a letter open the choice of a file, which is sent as soon as it is chosen.
(() => {
  const box = document.querySelector(".ask");
  const words = box.querySelector("textarea");
  const file = box.querySelector("input[type=file]");
  const everything = file.accept;
  let atOnce = false;
  for (const start of document.querySelectorAll(".starts button")) {
    start.addEventListener("click", () => {
      if (start.dataset.accept) {
        file.accept = start.dataset.accept;
        atOnce = true;
        file.click();
        file.accept = everything;
        return;
      }
      words.placeholder = start.dataset.hint;
      box.scrollIntoView({block: "center", behavior: "smooth"});
      words.focus({preventScroll: true});
    });
  }
  file.addEventListener("cancel", () => { atOnce = false; });
  file.addEventListener("change", () => {
    if (atOnce && file.files.length) box.requestSubmit(box.querySelector(".ask-actions button"));
    atOnce = false;
  });
})();
