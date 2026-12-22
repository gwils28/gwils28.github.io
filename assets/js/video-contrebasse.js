// Vidéo du contrebassiste (accueil et page À propos) : lecture muette en
// boucle, un bouton pause et un bouton son. Activer le son reprend le morceau
// au début. Si le visiteur demande moins d'animations, rien ne part tout seul.
document.querySelectorAll("[data-vc]").forEach((bloc) => {
  const video = bloc.querySelector("video");
  const lecture = bloc.querySelector(".vc-lecture");
  const son = bloc.querySelector(".vc-son");

  const afficher = (bouton, actif) => {
    bouton.classList.toggle("est-actif", actif);
    bouton.setAttribute("aria-label", actif ? bouton.dataset.actif : bouton.dataset.inactif);
  };
  const synchroniser = () => {
    afficher(lecture, !video.paused);
    afficher(son, !video.paused && !video.muted);
  };
  const lire = () => video.play().catch(synchroniser);

  ["play", "pause", "volumechange"].forEach((e) => video.addEventListener(e, synchroniser));
  lecture.addEventListener("click", () => (video.paused ? lire() : video.pause()));
  son.addEventListener("click", () => {
    if (video.paused || video.muted) {
      video.muted = false;
      video.currentTime = 0;
      lire();
    } else {
      video.muted = true;
    }
  });

  lecture.hidden = son.hidden = false;
  video.muted = true;
  if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) lire();
});
