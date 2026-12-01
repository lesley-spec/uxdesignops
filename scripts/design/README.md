# Design MD source

`source.json` is a read-only extract of the Styleguide (V2) Figma file
(`Uwg1IvlTgvVA2IvX6WLxOd`). `scripts/build_design_md.py` turns it into
`DESIGN.md`, `tokens.css` and `tokens.json` under `site-next/styles/design-md/`.

Only the **VNext Light** and **VNext Dark** modes of the `Design Tokens`
collection are used. The `V2` mode and the `Primitives (V2)` collection are
ignored on purpose (library owner, 2026-12-01).

## Refresh

1. Read these four things from the Figma file with the Plugin API (read-only).
   Resolve aliases to final values. Read variables in slices of about 90, not the
   whole collection at once.
   - `Design Tokens`: for each variable `[name, type, VNext Light value, VNext Dark value]`
   - `Screen Size`: `[name, type, Desktop value, Mobile value]`
   - `Primitives (VNext)`: `[name, type, value]`
   - Local text styles: `name, fontName.family, fontName.style, fontSize, lineHeight, letterSpacing`
2. Replace the matching lists in `source.json` and set `meta.extracted` to today.
3. Run `python3 scripts/build_design_md.py`, then `python3 site-next/_build.py`.
4. The generator stops if two tokens would get the same CSS variable name. Fix the
   naming rule in `css_name()` rather than renaming tokens.

Resolving an alias (this is the helper the first extraction used):

```js
async function resolve(v, modeId, depth = 0) {
  const val = v.valuesByMode[modeId];
  if (val && val.type === 'VARIABLE_ALIAS' && depth < 8) {
    const t = await figma.variables.getVariableByIdAsync(val.id);
    const c = await figma.variables.getVariableCollectionByIdAsync(t.variableCollectionId);
    const m = c.modes.find(x => x.modeId === modeId) ? modeId : c.modes[0].modeId;
    return resolve(t, m, depth + 1);
  }
  return val; // colors come back as {r,g,b,a} in 0..1; convert to hex
}
```

## Apply to a prototype shell

```bash
python3 scripts/apply_design_to_shell.py --product partner --target /path/to/PartnerUI-shell
python3 scripts/apply_design_to_shell.py --product brand   --target /path/to/ai-inplatform   # the Brand shell: https://github.com/lesley-spec/ai-inplatform
```

It copies `tokens.css` and the product's `DESIGN.<product>.md` into the shell and
prints the lines that wire them in. It does not edit the shell's own theme. Import
`vnext-tokens.css` after the shell's theme so the Styleguide values win. In the Brand shell (`ai-inplatform`), add `@import './vnext-tokens.css';` to
`src/styles/index.css` after `theme.css`. The script was dry-run against it on
2026-12-01; the shell has not been built with the tokens. Its dark theme was not
compared to Styleguide V2 (an earlier check was on a different repo).
