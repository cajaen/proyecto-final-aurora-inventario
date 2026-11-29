document.addEventListener("DOMContentLoaded", () => {
  if (window.lucide) {
    window.lucide.createIcons();
  }

  const menuToggle = document.querySelector("#menu-toggle");
  const sidebar = document.querySelector("#sidebar");
  menuToggle?.addEventListener("click", () => sidebar?.classList.toggle("open"));

  const mainImage = document.querySelector("#main-product-image");
  document.querySelectorAll("[data-gallery-image]").forEach((button) => {
    button.addEventListener("click", () => {
      if (mainImage) mainImage.src = button.dataset.galleryImage;
      document.querySelectorAll("[data-gallery-image]").forEach((item) => item.classList.remove("active"));
      button.classList.add("active");
    });
  });

  document.querySelectorAll("img").forEach((image) => {
    image.addEventListener("error", () => {
      if (!image.dataset.fallbackApplied) {
        image.dataset.fallbackApplied = "true";
        image.src = "/static/img/product-placeholder.svg";
      }
    });
  });
});
