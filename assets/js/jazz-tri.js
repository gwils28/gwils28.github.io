// Tri de l'onglet Albums (layouts/partials/jazz/albums.html). Par défaut,
// les disques sont mélangés à chaque ouverture de la page. Les boutons les
// rangent par titre (A-Z), année (du plus ancien) ou note (la meilleure
// d'abord, dorée avant verte) ; un second clic inverse le sens, et un clic
// sur « Aléatoire » remélange. Le tri choisi est reporté dans l'adresse
// (?tri=note, ?tri=note-inverse) pour qu'un lien trié se partage. Sans
// JavaScript, la barre reste cachée et l'ordre est celui du fichier.
(() => {
  const barre = document.querySelector(".jz-tris");
  const liste = document.querySelector(".jz-disques");
  if (!barre || !liste) return;
  const boutons = barre.querySelectorAll(".jz-filtre");
  const disques = [...liste.children];
  const alpha = new Intl.Collator(document.documentElement.lang || "fr", { sensitivity: "base", numeric: true });

  const parTitre = (a, b) =>
    alpha.compare(a.dataset.titre, b.dataset.titre) || alpha.compare(a.dataset.artiste, b.dataset.artiste);
  const note = (d) => Number(d.dataset.note) + ("dore" in d.dataset ? 0.25 : 0);
  // Chaque critère range dans son sens « naturel » (s = 1) ou l'inverse
  // (s = -1). Un disque sans année reste en fin de liste dans les deux sens.
  const criteres = {
    titre: (a, b, s) => s * parTitre(a, b),
    annee: (a, b, s) => {
      const ya = Number(a.dataset.annee) || 0;
      const yb = Number(b.dataset.annee) || 0;
      if (!ya || !yb) return yb - ya || parTitre(a, b);
      return s * (ya - yb) || parTitre(a, b);
    },
    note: (a, b, s) => s * (note(b) - note(a)) || parTitre(a, b),
  };

  const melanger = (t) => {
    for (let i = t.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [t[i], t[j]] = [t[j], t[i]];
    }
    return t;
  };

  let actuel = { tri: "aleatoire", inverse: false };

  const appliquer = (tri, inverse) => {
    if (!(tri in criteres)) { tri = "aleatoire"; inverse = false; }
    const ordre = tri === "aleatoire"
      ? melanger([...disques])
      : [...disques].sort((a, b) => criteres[tri](a, b, inverse ? -1 : 1));
    liste.append(...ordre);
    boutons.forEach((b) => {
      const actif = b.dataset.tri === tri;
      b.setAttribute("aria-pressed", String(actif));
      b.querySelector(".jz-tri-sens").textContent =
        actif && tri !== "aleatoire" ? (inverse ? "↑" : "↓") : "";
    });
    actuel = { tri, inverse };
    const url = new URL(location.href);
    if (tri === "aleatoire") url.searchParams.delete("tri");
    else url.searchParams.set("tri", inverse ? `${tri}-inverse` : tri);
    history.replaceState(null, "", url);
  };

  boutons.forEach((b) => b.addEventListener("click", () => {
    const tri = b.dataset.tri;
    appliquer(tri, tri === actuel.tri && tri !== "aleatoire" ? !actuel.inverse : false);
  }));

  const demande = new URLSearchParams(location.search).get("tri") || "";
  appliquer(demande.replace(/-inverse$/, ""), demande.endsWith("-inverse"));
  barre.hidden = false;
})();
