// By the book, carte d'une collection : survoler (ou atteindre au clavier) le
// dessin d'un domaine met en avant ses livres dans la pile.
(() => {
  document.querySelectorAll(".bk-collection").forEach((carte) => {
    const pile = carte.querySelector(".bk-pile");
    const viser = (cle) => {
      pile.classList.toggle("est-active", Boolean(cle));
      pile.querySelectorAll(".bk-tranche").forEach((t) => {
        t.classList.toggle("est-visee", t.dataset.domaine === cle);
      });
    };
    carte.querySelectorAll(".bk-planche a").forEach((a) => {
      a.addEventListener("pointerenter", () => viser(a.dataset.domaine));
      a.addEventListener("pointerleave", () => viser(""));
      a.addEventListener("focus", () => viser(a.dataset.domaine));
      a.addEventListener("blur", () => viser(""));
    });
  });
})();
