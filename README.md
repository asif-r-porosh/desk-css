# desk.css

 

A small CSS library for everyday tools: admin screens, dashboards, and internal applications.

Many CSS frameworks are designed with presentation-oriented interfaces in mind, favouring generous spacing, larger typography, and prominent controls. For data-heavy applications, this can result in interfaces that use more screen space than necessary.

Classless libraries keep things simple by styling bare HTML elements, but layouts such as sidebars and components such as status badges still require custom CSS.

desk.css sits between the two. Plain HTML looks right without classes. A small set of utility classes handles everything else.

No JavaScript. No build step. No 12-column grid.

**[Live demos](https://asif-r-porosh.github.io/desk-css/):** [Dashboard](https://asif-r-porosh.github.io/desk-css/templates/dashboard.html) **|** [MailInbox](https://asif-r-porosh.github.io/desk-css/templates/mailinbox.html) **|** [Kanban](https://asif-r-porosh.github.io/desk-css/templates/kanban.html) **|** [Blog](https://asif-r-porosh.github.io/desk-css/templates/blog.html) **|** [Showcase](https://asif-r-porosh.github.io/desk-css/templates/showcase.html)

[Docs](https://asif-r-porosh.github.io/desk-css/docs.html)

## Features

- Plain HTML styled out of the box: text, tables, forms, dialogs, details.
- A small set of components: buttons, cards, alerts, badges, tabs, dropdowns, toasts, stats.
- An app shell with a sidebar that becomes a drawer on phones.
- Open Sans for text and Noto Sans Mono for code (Noto Sans comes from the same Droid Sans as Open Sans), bundled as Fontsource publishes them; serif text uses the system font.
- Light and dark mode, following the system setting by default.
- Ten accent presets (each tuned for AA contrast in light and dark mode), or any one color, from which the related shades are derived.
- An optional paper look, warm or neutral: matte surfaces, flat shadows and a fine grain.
- Touch-size controls by default (40px), with a compact mode (32px).
- 170 optional icons, typed straight into text.

About 10 KB over the wire, plus fonts.

## Getting started

Copy `desk.min.css` and the `fonts/` folder from `dist/` into the project, side by side. For icons, add `desk.icons.min.css` as well.

```html
<link rel="stylesheet" href="desk.min.css">
<link rel="stylesheet" href="desk.icons.min.css">
```

The readable `desk.css` and `desk.icons.css` in `dist/` hold the same rules, with comments and whitespace kept.

`docs.html` shows every element and component next to the markup.

## Settings

Four attributes on `<html>` change the whole page. Without these attributes, the defaults apply.

```html
<html data-theme="dark" data-density="compact" data-accent="indigo" data-paper>
```

- `data-theme`: `light` or `dark`. Default follows the system.
- `data-density`: `normal` (16px text, 40px controls) or `compact` (14px text, 32px controls).
- `data-accent`: `royalblue`, `slateblue`, `slategrey`, `seagreen`, `indigo`, `forestgreen`, `darkred`, `firebrick`, `orange` or `black`. Default is `forestgreen`. The presets and their contrast numbers are in `docs.html`.
- `data-paper`: absent, present (warm cream) or `normal` (neutral, newspaper-like). Matte surfaces, flat shadows and a fine grain made of two small pictures, `paper/grain.webp` and `paper/specks.webp`, which must be served next to the CSS (like `fonts/`). `--paper-strength` (0 to 1, default .25) sets how much grain shows. Default is absent.

Any other accent color takes one line:

```css
:root { --accent: #c2410c; }
```

Links, buttons, focus rings, switches and tints follow the accent. Status colors (ok, warning, danger, info) do not, so a failure never looks like a success.

## Icons

With `desk.icons.min.css` (or `desk.icons.css`) loaded, an icon is its character code placed in text:

```html
<h2>&#xF02DC; Dashboard</h2>
<button class="danger">&#xF01B4; Delete</button>
```

Each icon takes the size and color of the surrounding text. Using the character code, with no icon tags or classes, is deliberate: icon markup stays as short as the text around it. The full list, with search and copy, is in `docs.html`.

The icons are from [Material Design Icons](https://github.com/Templarian/MaterialDesign) by Pictogrammers (Apache 2.0), taken through [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) Symbols (MIT). Only the 170 listed glyphs are included.

## Templates

`templates/` holds single-page examples. Each links `../dist/desk.css`, so it opens straight from a clone. The live versions are at the [demo page](https://asif-r-porosh.github.io/desk-css/).

- [`mailinbox.html`](https://asif-r-porosh.github.io/desk-css/templates/mailinbox.html): MailInbox, a full mail app built with Alpine.js: folders, labels, a resizable reading pane, dialogs, and a Design panel with the ten accents and the paper look. Needs the Alpine.js script from a CDN.
- [`dashboard.html`](https://asif-r-porosh.github.io/desk-css/templates/dashboard.html): stat cards, a bar chart in CSS, a table with filter and pagination, an activity list.
- [`kanban.html`](https://asif-r-porosh.github.io/desk-css/templates/kanban.html): a board with scrolling columns. Cards move between columns by drag and drop with the mouse, or from a card menu on touch screens and keyboards. Search, a filter, and a dialog for new cards. Plain JavaScript.
- [`blog.html`](https://asif-r-porosh.github.io/desk-css/templates/blog.html): an article page with prose, a table, code, a sticky contents list and a sign-up form.
- [`showcase.html`](https://asif-r-porosh.github.io/desk-css/templates/showcase.html): every component, inside an app shell.

All data is invented. Apart from the showcase, the pages use script only for the theme and density buttons, except the kanban board (plain JavaScript) and MailInbox (Alpine.js).

## For coding agents

`dist/DESK.md` is a plain-text guide that any coding agent can follow: the rules, a snippet per component, the complete class list. `dist/check.py` checks a finished page against the real CSS, with Python 3 and nothing else:

```sh
python3 check.py page.html          # unknown classes, wrong icon codes, bad data-* values, basic accessibility
python3 check.py --icon home        # icon codes by name, never guessed
```

It exits with 1 when it finds an error, so an agent can run it until it passes. To use it in a project, copy `DESK.md`, `check.py` and `icons.json` next to the CSS and add two lines to the agent's instruction file (`AGENTS.md`, for example):

```
Build every page with desk.css: follow desk/DESK.md and use only the classes listed there.
After each change run: python3 desk/check.py <page.html> and fix every error.
```

The guide and the checker are tested against the CSS, so they cannot drift: `python3 -m unittest discover -s tests/guide`.

## Overrides

All rules live in cascade layers named `desk.tokens`, `desk.base`, `desk.components`, `desk.layout` and `desk.utilities`. CSS written outside a layer always wins, so `!important` is never needed. Every size, space and color is a CSS variable, changeable on `:root`.

## Browser support

Target: the latest stable release of Chrome, Edge, Firefox and Safari, and the release before it. Anything two or more releases behind is not supported and is not tested.

Tested: Chrome 158, Firefox 160 and Safari 27.2 on macOS, run after the skin change in `CHANGES.md`. Chromium 153 (Chrome for Testing, the engine behind Chrome and Edge) ran the accessibility matrix (axe-core): ten accents, light and dark, paper on and off, on the docs page and every template. Each browser run covers layout, fonts, light and dark colors, dialogs and the phone drawer on the docs page and the MailInbox template. Edge is not run separately. A real phone is not covered. The checks are in `tests/browser/` and run with `tests/browser/run.sh firefox safari chrome`.

Technical floor, from the web-features dataset (3.45.0) that Baseline is built on. This shows where each feature starts working. It is not a support promise: the support line is the one above.

| | Chrome, Edge | Firefox | Safari |
| --- | --- | --- | --- |
| Stylesheet | 125 | 128 | 18 |
| Dialog buttons in the docs and templates | 135 | 144 | 26.2 |

The stylesheet needs `light-dark()` and relative colors (`oklch(from ...)`), which set the floor above. `:has()`, cascade layers, popover and `color-mix()` are older. A few details fall back quietly instead of breaking: `accent-color` before Safari 26.2, `scrollbar-width` before Safari 18.2, and `text-wrap: balance`.

The dialog buttons in the docs and templates use `commandfor` and `command="show-modal"`. In older browsers those buttons do nothing; a dialog can still be opened with `showModal()` in script. The stylesheet itself does not depend on these attributes.

## Building

`dist/` is generated from `src/`. Edit `src/desk.css`, then run:

```sh
python3 tools/build.py
```

That writes the readable and minified files to `dist/`, copies `src/DESK.md` and `src/check.py` there, and refreshes the icon list in `docs.html`. Python 3 is the only requirement.

Updating the fonts needs only the two npm packages below; rebuilding the icon set needs `fonttools` and `brotli`:

```sh
python3 tools/build.py --fonts <open-sans-package> <noto-sans-mono-package>
python3 tools/build.py --icons <SymbolsNerdFont-Regular.ttf>
```

The font files come from the npm packages `@fontsource/open-sans` and `@fontsource/noto-sans-mono` (their `files/` folders, Latin and Latin Extended). They are copied unchanged. `tools/build.py --fonts` copies them from the installed packages.

## License

desk.css is released under the [MIT License](LICENSE).

Fonts and icons carry their own licenses, included in `dist/fonts/`:

- Open Sans and Noto Sans Mono: SIL Open Font License 1.1 (`LICENSE-Open-Sans.txt`, `LICENSE-Noto-Sans-Mono.txt`).
- Material Design Icons: Apache 2.0, with the Pictogrammers notice (`LICENSE-Material-Design-Icons.txt`).
- Nerd Fonts Symbols, the source of the icon glyphs: MIT (`LICENSE-Nerd-Fonts.txt`).

---
RnD: Used Claude Sonnet 5.5
