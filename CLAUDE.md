# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Wilson Goma's technical blog **and** portfolio — a Hugo static site using the **Blowfish** theme (v3.5), written in French with English translations. Deployed to GitHub Pages at `https://gwils28.github.io/` via GitHub Actions. It is a **user site**, so the repo must stay named `gwils28.github.io` and the site is served from the domain root (no path prefix).

## Commands

- `hugo server -D` — dev server with drafts (http://localhost:1313/mon-blog-tech/).
- `hugo --gc` — production build into `public/`.
- `hugo new posts/<slug>/index.md` — new article (uses `archetypes/posts.md`).
- `hugo new projects/<slug>/index.md` — new **Produit** portfolio entry (uses `archetypes/projects.md`).
- `hugo new --kind labo projects/<slug>/index.md` — new **Labo** entry, a learning project (uses `archetypes/labo.md`).
- `hugo new jazz/etudes/<slug>/index.md` — new jazz note in the Notes tab (uses `archetypes/jazz.md`).
- `hugo new migration/<slug>/index.md` — new photo album (uses `archetypes/migration.md`).
- `python3 scripts/album-photos.py <photos-dir> <slug>` — preferred way to fill an album: auto-rotates, resizes to 2500 px, strips all EXIF (GPS), numbers files by capture date, creates the album if missing. Keeps the repo light — originals never go in.
- `git submodule update --init --recursive` — required after a fresh clone; the theme is a submodule and nothing builds without it.

No test suite or linter — the build itself is the check.

## Architecture

### Config is split, not a single `hugo.toml`

Blowfish requires the `config/_default/` layout. There is **no root `hugo.toml`** — adding one would shadow this directory.

- `hugo.toml` — baseURL, taxonomies, outputs, pagination.
- `params.toml` — all theme behavior (homepage layout, article options, header/footer).
- `markup.toml` — **copied verbatim from the theme; required for it to function.** Don't set a `[highlight] style` here: Blowfish colors code via its own CSS so it adapts to light/dark, and a style would break that.
- `languages.{fr,en}.toml` — per-language title, description, and the `[params.author]` block (name, bio, social links) that feeds the homepage profile.
- `menus.{fr,en}.toml` — header and footer menus, per language.

Author identity lives in the `languages.*.toml` files, **not** in `params.toml`. Editing the profile (photo, headline, social links) means editing both language files.

### Content

- `content/posts/` — articles and veille notes.
- `content/projects/` — portfolio entries, rendered as cards. Front matter `nature` splits them: `produit` (default — finished projects, up to SaaS) or `labo` (learning a technology or concept). `layouts/projects/list.html` renders them as two tabs that are real pages (`partials/onglets-projets.html`, same tab bar as the jazz notebook): « Produits & SaaS » = `/projects/` (large cards) and « R&D Lab » = `/projects/lab/` (compact cards; `content/projects/lab/_index*.md` is only the tab page, every entry stays in `content/projects/<slug>/`). Title and intro shared from `content/projects/_index*.md`, tab labels and taglines from `projets.<nature>.*` in i18n; the homepage rows link to their tab; the card label (`partials/type-contenu.html`) reads « Produit » (filled diamond) or « Labo » (hollow diamond).
- `content/jazz/` — the jazz notebook. Deliberately **not** in `mainSections`, so it stays off the tech-focused homepage. One layout (`layouts/jazz/list.html`) renders two tabs as real pages, picked by the `onglet` front-matter param: `/jazz/` = **Albums** (cards from `data/jazz/albums.yaml`, rating 0–5 in stars; shuffled on every visit by `assets/js/jazz-tri.js`, with sort buttons by title, year or rating, a second click reversing, choice kept in `?tri=`; file order without JavaScript), `/jazz/pantheon/` = **Panthéon** (big cards from `data/jazz/pantheon.yaml`). A third tab, **Notes** (`/jazz/etudes/`), is currently **removed**: it is left out of the tab bar and `content/jazz/etudes/_index*.md` sets `build: render/list: never` (cascaded), so neither the section nor its notes are published. To bring it back, drop those `build` blocks and add `"etudes"` back to the tab slice in the layout. The code below is kept for it: free-form notes shown as paper cards on a board (`partials/jazz/carte-note.html`, full Markdown content on the card; `layouts/jazz/single.html` shows the same card large). Every note is a crumpled post-it in one of four colours (ambre, terre cuite, mousse, lichen), assigned in the partial: each block of four notes, oldest first, gets all four in a shuffled order, so adding a note never recolours older ones. Front matter `genre` picks the stamp label (`jazz.genre.*` in i18n). Above the board, one filter button per genre present (`assets/js/jazz-filtre.js`, choice kept in `?genre=`; the bar stays hidden without JavaScript). Task lists (`- [ ]` / `- [x]`) become tickable via `assets/js/jazz-cases.js` (jazz pages only; state kept per browser in localStorage, reset when the note's default checks change). Shortcodes `{{< grille >}}` (chord chart, `|` between bars, flats/sharps drawn as SVG) and `{{< audio src="…" >}}` (recording from the bundle). Handwriting font Caveat is loaded only on jazz pages (`partials/extend-head-uncached.html`). Album covers and Panthéon photos go in `assets/img/jazz/{albums,pantheon}/` — only resized WebP copies are published. The title and intro paragraph of every tab come from `content/jazz/_index.md`. Each tab also shows its own one-line tagline under the tab bar, from the `accroche` front-matter param of its `_index` page.
- `content/livres/` - the **By the book** page, shown as the second tab of the Articles section (`partials/onglets-articles.html`, same tab bar as the jazz notebook: « Veille » = `/posts/`, « By the book » = `/livres/`, both under the posts section title; the « Travaux » menu group stays highlighted on `/livres/`), also linked from the footer, off the homepage: a gallery of the technical books I study, all from `data/livres.yaml` (fields documented at the top of the file: title, authors, year, `premiere` (first edition year, shown when it differs), publisher, domain, cover, link, `note` 0-5 in stars with optional gold `dore` (same stars as the jazz albums, `partials/jazz/note.html`, gradients in `partials/jazz/etoiles-defs.html`), `depot` (my repo for the book: the whole card links to it, with a « Mon dépôt de travail » line), `statut` `reference`/`en-cours`, `pourquoi` (my personal word on the book, Markdown, shown as a quote like the Panthéon testimonies); texts can be `{ fr, en }`). `layouts/livres/list.html` lays them out like the jazz Panthéon (one big card per row, showcase and text side by side, alternating on desktop) and shows each book's cover flat, centred in its showcase; reference books get an amber ribbon. Covers go in `assets/img/livres/` (portrait, about 3:4, published as WebP); a book without a cover gets a typographic one in one of four palette colours. Styles: `.bk-*` in `custom.css`.
- `content/migration/` — travel photo albums, off the homepage like jazz. Each album is a page bundle: drop photos next to `index.md` (shown in filename order; optional captions via `resources` titles, optional `cover`, `place`, `coords` front matter). Custom layouts in `layouts/migration/` (polaroid cards, masonry, `<dialog>` lightbox). `publishResources: false` is cascaded so only resized WebP copies are published — never originals, so no EXIF/GPS leaks.
- `content/cv.md` — the CV page; everything comes from `data/cv.yaml` (bilingual fr/en fields) via the `{{< cv section="..." >}}` shortcode. Experience is rendered as a timeline (`partials/cv-parcours.html`: period and duration computed from `debut`/`fin`, summary, achievements, stack chips); the `freelance` section reuses it with an amber accent (primary palette remapped to secondary), the `benevolat` section with a terracotta one. The CV page shows them through `{{< cv section="parcours" >}}`: a tab switch « Salarié / Freelance / Bénévole », one tab per non-empty section (`assets/js/cv-bascule.js`, loaded on the CV page only; choice kept in `?parcours=`; without JavaScript the timelines are stacked under their own heading). Education and certifications are tables. Badges carry icons from `assets/img/cv/` used as CSS masks (`--cv-icone`), so they follow light/dark mode.
- `content/charte.md` — the style guide, linked from the footer and kept out of lists and search (`build.list: never`). Its swatches (`{{< nuancier gamme="…" >}}`) read the CSS variables of `assets/css/schemes/mousse.css` and compute the hex codes in the browser, so the page never needs updating when the palette changes; the typography specimens and the component examples do.
- `content/ia.md` — "How I use AI": where AI comes in, what stays mine, my rules. Linked from the footer and from the `{{< note-ia >}}` transparency note, kept out of lists and search (`build.list: never`).
- Each entry is a **page bundle** (`<slug>/index.md`) so images sit next to the Markdown and `featureImage: "cover.jpg"` resolves as a relative path.
- **Bilingual by filename suffix**: `index.md` is French (the default language), `index.en.md` is English. `defaultContentLanguageInSubdir = false`, so French is served at `/` and English at `/en/`.

### Theme customisation

`themes/blowfish/` is a git submodule — never edit inside it; changes are lost on update. To override a template, copy it to the matching path under the root `layouts/` (custom templates: `layouts/_default/about.html` for the About page, and `layouts/migration/` for the albums). Also overridden: `partials/recent-articles/main.html` (homepage split into a posts block and a projects block), `partials/article-link/card*.html` (type label from `partials/type-contenu.html`), `partials/related.html` (a page is "related" only if it shares at least 3 tags; the `[related]` block in `hugo.toml` is no longer used by it), `partials/header/components/{desktop,mobile}-menu.html` (menu entries sharing a `params.groupe` are folded into a desktop dropdown labelled `nav.groupe.<name>`, and get a titled section in the mobile menu), `partials/article-meta/basic.html` (the theme's Firebase view counter is swapped for the GoatCounter one, see Deployment), and `assets/js/chart.js` (site font + dark-mode-aware chart defaults; exposes `modeSombre` to `{{< chart >}}` bodies). Custom UI strings live in the root `i18n/{fr,en}.yaml`, merged with the theme's. Blowfish's CSS is Tailwind-based; custom styles go in `assets/css/custom.css`, which the theme picks up automatically.

**Profile video.** The homepage (`partials/home/profile.html`, overridden) and the About page show the animated double-bass duck instead of the profile photo, through `partials/video-contrebasse.html` (`format`: `rond` or `scene`). Files are `assets/video/contrebasse-{rond,scene}.{mp4,jpg}` (the JPG is the poster). It plays muted in a loop, with pause and sound buttons (`assets/js/video-contrebasse.js`); it stays on the poster without JavaScript or with reduced motion. The bass is rendered from the CC0 Meatbass samples (Karoryfer).

Profile photo (still used by the theme's author card and metadata) goes in `assets/img/` (referenced as `image = "img/profile.jpg"` in the language files — `resources.Get` resolves against `assets/`). Favicons live in the root `static/` (they shadow the theme's): `favicon.svg` is the source logo, the PNG/ICO sizes are rendered from it. `layouts/partials/favicons.html` emits the `<link>` tags with a `?v=` cache-buster — bump it whenever the logo changes, or browsers keep showing the old one.

### Deployment

`.github/workflows/deploy.yml` builds and publishes on push to `master`/`main`. Two things it depends on:

- The "Récupérer le thème" step (`git submodule update --init --recursive --depth 1`) — the theme won't be there otherwise. It is fetched shallow on purpose: `fetch-depth: 0` on the checkout (needed for git-based `.Lastmod`) would otherwise pull the theme's full ~600 MB history.
- `--baseURL` from `actions/configure-pages`, which overrides the config value at build time.

**Visit counters.** Post and project cards, and the pages themselves (header metadata), show a visit count with an eye icon (`showViews`, cascaded in `content/{posts,projects}/_index*.md`), computed at build time, never in the visitor's browser: the workflow runs `scripts/goatcounter-vues.py`, which reads the GoatCounter API (token in the `GOATCOUNTER_TOKEN` secret, site code and start date in `params.toml` `[goatcounter]`) and writes the gitignored `data/vues.json`; `partials/meta/vues.html` sums FR and EN, adds the frozen counts of the previous counting system from `data/vues-historiques.yaml` (up to 2026-12-14, keyed by the French page path, missing = 0), and shows every count, 0 included, as soon as the file exists (no threshold). A daily `schedule` in the workflow refreshes them. The script never fails the build: without a token or code, the site ships without counters. The cookie-free GoatCounter script is added by `partials/extend-footer.html` only in production and only when `code` is set.

**`public/` is gitignored** and must stay that way — it's a build artifact produced by CI, not source. (It was previously committed under the old Relearn theme; that history was cleaned up.)

### Shortcodes worth knowing

Blowfish ships `alert`, `button`, `badge`, `chart`, `timeline`, `gallery`, `katex` and others — documented at https://blowfish.page/docs/shortcodes/. The AI transparency note at the top of posts and projects is the custom `{{< note-ia >}}` shortcode; its text lives once in `i18n/{fr,en}.yaml` (`transparence.texte`), so edit it there, never per page. **KaTeX only loads on pages that call `{{< katex >}}` at least once**; raw `$$...$$` renders as plain text without it.
