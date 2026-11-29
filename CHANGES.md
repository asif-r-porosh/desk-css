# Changes: the new skin takes over desk.css

The new skin replaced the original look of desk.css. The API stayed the same: all 99 classes of the old stylesheet exist, with the same names and meaning. Only one class is new (`.secondary`). Pages written for the old desk.css keep working, but look different, and a few attributes, tokens and files changed. This note lists every breaking change.

## Breaking changes

1. **Accent presets replaced.** `data-accent="green"`, `"teal"` and `"purple"` are gone; an unknown value now falls back to the default accent. `"orange"` stays but has a new color (`#FFA500`, adjusted per mode). The ten presets are `royalblue`, `slateblue`, `slategrey`, `seagreen`, `indigo`, `forestgreen`, `darkred`, `firebrick`, `orange` and `black`.
2. **Default accent changed** from blue to ForestGreen (light `#1E891F`, dark `#47AA44`).
3. **Fonts replaced.** Hanken Grotesk and JetBrains Mono are gone; IBM Plex Sans and IBM Plex Mono replace them, as IBM publishes them (Latin and extended Latin files). Every project must copy the new `dist/fonts/` folder next to the CSS. The old font files and licence texts are deleted.
4. **Cascade layers renamed.** The single `@layer desk` became five layers: `desk.tokens`, `desk.base`, `desk.components`, `desk.layout`, `desk.utilities`. Project CSS written outside a layer still wins. Project CSS that adds rules into the old `desk` layer by name needs the new layer names.
5. **Token changes.** `--shadow` is removed; `--shadow-sm`, `--shadow-md`, `--shadow-lg` and `--shadow-xl` replace the single value. New primitives: `--u`, `--ui-scale`, `--density`, `--radius-factor`, `--fs-base`. Other new tokens: `--bg-raised`, `--bg-overlay`, `--fg-off`, `--line-subtle`, `--focus-ring`, `--accent-hover`, `--fs-3xl`, `--w-medium`, `--h-control-sm`, `--h-control-lg`, the `-hover` and `-on` tokens of each status tone, the `--secondary` family, and `--bar-bg`, `--bar-fg` and `--bar-shade` for the top bar.
6. **Neutrals changed** from green-tinted greys to plain greys, so every accent sits well on them.
7. **Look of components changed:** the top bar is a bar in the accent color (it was neutral, with a bottom border); a pressed `.group` button is an accent tint with an underline (it was a solid accent fill); `.alert` has a full tone border (it had a left stripe); table heads are uppercase; `td.num` uses the mono font; toasts open at the left (they were at the right); checkboxes, radios and range sliders are drawn by the stylesheet; `h6` uses the mono font; the current item in `nav.vertical` is an accent tint with a bar at the start edge (it was a neutral tint). `.ghost` also combines with the status tones (`.ghost.danger`).
8. **`tools/build.py --fonts` removed.** `--plex <sans-package> <mono-package>` replaces the option.
9. **`check.py` and `DESK.md`** list the new accent values, `data-paper` and the touch-size default. Pages using removed accent values now fail `check.py`. `check.py` also warns when a `<table>` is not inside `.table-wrap`.
10. **`templates/inbox.html` removed.** `templates/mailinbox.html` (MailInbox) is the inbox template. Links to `inbox.html` need to point at `mailinbox.html`.

## Unchanged

- File names: `desk.css`, `desk.min.css`, `desk.icons.css`, `desk.icons.min.css`, and the `DeskIcons` icon font.
- Sizing: the default stays touch size (16px text, 40px controls); `data-density="compact"` stays 14px text and 32px controls.
- All class names and the `data-theme` and `data-density` attributes.

## Added

- `data-paper` on `<html>`: warm matte neutrals, flat shadows and a fine grain (one inline SVG, no image file). Works with every accent and in light and dark mode. In light mode the status colors used as text are a little darker, so they keep 4.5:1 on the warm surfaces.
- Each accent preset carries its own light and dark fill, the text color on the fill, the accent as text, the hover fill and the top bar colors, all at WCAG AA (4.5:1). Two light-mode fills are adjusted from the named color so white text passes: SlateGrey (`#708090` to `#687888`) and ForestGreen (`#228B22` to `#1E891F`). The table is in `docs.html`.
- A custom `--accent` on `:root` works without a preset: the text color on the fill comes from `contrast-color()` and the accent as text from an `oklch()` lightness clamp, where the browser supports them.
- `templates/mailinbox.html`: MailInbox, an Alpine.js mail app with a Design panel (ten accent swatches, paper switch, density, type base, corners).
- `templates/kanban.html` is interactive: drag and drop between columns and within a column, a card menu (move to a column, move up or down, delete) for touch screens and keyboards, search, a filter, and a working new-card dialog. Plain JavaScript, no saving.
- Forced colors (Windows High Contrast): the switch, the checked radio, the current tab, the current item in a nav, pagination or segmented control, and the pressed segmented button stay visible. Before, the switch and the checked radio showed nothing, and the current and pressed states looked the same as the unselected ones.
- `.topbar .brand` shrinks with an ellipsis instead of pushing the bar wider than a 320px screen.
- A breadcrumb inside `.topbar` takes the bar's colors; before, the link text kept the page-body grey and was unreadable on the accent bar.
- `tests/browser/` now opens `docs.html`, `templates/mailinbox.html` and `templates/kanban.html`, and moves a kanban card between columns with the card menu.
