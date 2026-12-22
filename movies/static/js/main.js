document.addEventListener("DOMContentLoaded", () => {
  const modal = document.querySelector("#trailer-modal");
  const player = document.querySelector("#trailer-player");
  if (!modal || !player) return;
  const close = () => { modal.classList.remove("is-open"); modal.setAttribute("aria-hidden", "true"); player.src = ""; document.body.classList.remove("modal-open"); };
  document.querySelectorAll("[data-trailer]").forEach(button => button.addEventListener("click", () => {
    const key = button.dataset.trailer;
    if (!key) return;
    player.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(key)}?autoplay=1&rel=0`;
    modal.classList.add("is-open"); modal.setAttribute("aria-hidden", "false"); document.body.classList.add("modal-open");
  }));
  modal.querySelector(".trailer-close").addEventListener("click", close);
  modal.addEventListener("click", event => { if (event.target === modal) close(); });
  document.addEventListener("keydown", event => { if (event.key === "Escape" && modal.classList.contains("is-open")) close(); });
});
