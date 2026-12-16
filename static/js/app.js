document.addEventListener("submit", (event) => {
  const form = event.target;
  if (form.matches("[data-confirm]") && !window.confirm(form.dataset.confirm)) {
    event.preventDefault();
  }
});

document.addEventListener("click", (event) => {
  const thumb = event.target.closest("[data-gallery-thumb]");
  if (!thumb) return;
  const mainImg = document.querySelector("[data-gallery-main]");
  if (!mainImg || !thumb.dataset.galleryThumb) return;

  mainImg.src = thumb.dataset.galleryThumb;
  document.querySelectorAll("[data-gallery-thumb]").forEach((el) => {
    el.classList.remove("active");
  });
  thumb.classList.add("active");
});
