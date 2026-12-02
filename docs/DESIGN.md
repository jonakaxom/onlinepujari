# Online Pujari design system (v17: colourful)

**Product.** Online Pujari books verified pandits in the family's own language for home and business pujas across India, and confirms the muhurat before the family pays.
**Character.** Devout, warm, unhurried, exact about dates and prices.
**World.** The puja room: brass, marigold, kumkum, clay diya, cream paper, morning light.
**Signature.** English titles with the Devanagari name beside them in muted text (e.g. "Upcoming festivals · आने वाले त्योहार").
**One bright element per screen.** A real puja object from `assets/img/brand/` (family at puja on the home hero, temple on city pages, thali on general pages, scripture and mala on guides).

## Tokens (tools/css/ux.css)
- Warm neutral ramp: `--bg --card --raised --hair --hair-2 --text --text-2 --muted`; dark theme flips the same names.
- One accent, saffron: `--acc --acc-h --acc-text --on-acc`. Used for the main action, selected state and links only.
- Semantic: `--pos` (green), `--neg` (red). Inverse surfaces (footer, closing band): `--inv-*`.
- Scales: radius `--r-ctl 10 / --r-card 14 / --r-panel 20`; spacing multiples of 4; type 12-14-15-16-17-18-20-24-28 and display clamps; weights 400/500/600.
- Display serif (Eczar) for large headlines and the logo only. Mukta everywhere else (it covers Devanagari).
- Motion: one 160 ms ease for state changes, one short fade-and-rise on load, nothing loops. `prefers-reduced-motion` turns it all off.

## How the CSS is built
`python3 tools/build_css.py` (run automatically by `tools/build.py`) produces:
- `assets/css/site.css` (public pages) = legacy rules compiled onto the tokens by `tools/unslop_css.py` + `tools/css/ux.css` (tokens, base) + `tools/css/ux-late.css` (composition).
- `assets/css/app.css` (login and dashboards) = legacy dashboard rules compiled the same way + `tools/css/ux.css` + `tools/css/ux-app.css`.

Edit the files in `tools/css/`, never the generated files. The compiler maps every literal colour to a token, removes gradients, glows, loops and hover lifts, and snaps spacing, type and radius to the scales, so old rules cannot reintroduce them.

## v17: colour and effects
The quiet v16 direction was replaced by a festive, colourful one, built as a system rather than as decoration.
- **Three token layers** (tools/css/ux.css): primitives (`--p-saffron-700`, `--p-kumkum-700`, `--p-marigold-400`, `--p-leaf-500`, `--p-peacock-500`, `--p-royal-500`, `--p-plum-900`) -> semantic (`--bg --card --text --acc --pos ...`) -> component (`--btn-bg`, `--hero-bg`).
- **Six tones** (`--t1..--t6`, each with `-soft`, `-ink`, `-deep`) colour-code categories, languages, festivals, pandits and page types the same way everywhere. `-ink` on `-soft` and white on `-deep` are always >= 4.5:1.
- **Effects** (tools/css/ux-color.css, assets/js/fx.js): gradient headline phrase with a drawn underline, glow and one gentle float behind the family image, a languages ribbon, count-up facts, staggered entrances, hover lift with a tone glow on pointer devices, button shine, header depth on scroll, gradient progress bar.
- **Motion rules:** at most two looping animations per screen (hero float, ribbon); everything else plays once. `prefers-reduced-motion` and the on-page **Pause animations** button (bottom right, remembered) stop all of it. Nothing important depends on hover.
- Account area: plum sidebar with a saffron-to-kumkum active state, toned stat icons, festive greeting card and login panel (tools/css/ux-app-color.css).
