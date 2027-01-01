// The questions can be answered with the keyboard: Y for yes, N for no, the right arrow for later.
(() => {
  const keys = {y: ".answer-yes", n: ".answer-no", arrowright: ".answer-later"};
  document.addEventListener("keydown", event => {
    if (event.metaKey || event.ctrlKey || event.altKey || document.querySelector("dialog[open]")) return;
    if (event.target.matches("input:not([type=checkbox]), textarea, select")) return;
    const answers = document.querySelectorAll(`.question ${keys[event.key.toLowerCase()] ?? "none"}`);
    // Several pictures to choose from: Y does not say which.
    if (answers.length === 1) answers[0].click();
  });
})();
