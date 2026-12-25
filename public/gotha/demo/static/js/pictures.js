// A picture that cannot be loaded gives way to the initials.
(() => {
  function replace(image) {
    const initials = document.createElement("div");
    initials.className = `${image.className} avatar placeholder`;
    initials.textContent = image.dataset.initials;
    image.replaceWith(initials);
  }
  const isPhoto = element => element instanceof HTMLImageElement && "initials" in element.dataset;
  document.addEventListener("error", event => { if (isPhoto(event.target)) replace(event.target); }, true);
  // Some failed before this script ran.
  document.querySelectorAll("img[data-initials]").forEach(image => {
    if (image.complete && !image.naturalWidth) replace(image);
  });
})();
