---
status: accepted
decided: 2026-12-21
updated: 2026-12-21
---

# Web and Android choose an accent pair independently of mode

## Context

An app may follow the system between light and dark while keeping its accent pair
([issue 36](https://github.com/danielcopper/copper-design/issues/36)). The
[general roles](0005-named-colours-and-general-roles.md) give it one accent. Android already treats that accent as
Material's primary, with a neutral secondary and violet as tertiary. Existing callers rely on those colours.

## Decision

The web and Android ports share a variant mapping in `copper_design/variants.py`. Each mode supplies its usual tokens.
Classic keeps the blue accent and orange warning and adds violet as the second accent. Copper pairs orange with blue.
Midnight pairs violet with orange. Both use yellow for warnings to keep orange distinct from a warning. A warning is a
graphic, so yellow step 11 in light mode and step 9 in dark mode must reach 3:1 on the background and surface.

The two accents support text on the fill and can also serve as text on the background and surface. To reach 4.5:1 in
light mode they use blue 9, orange 11 and violet 10. All three use step 9 in dark mode.

Material keeps its neutral secondary and maps the pair to primary and tertiary. Text buttons also use these colours on
`surfaceContainerHighest`. On that light surface orange 11 reaches 4.23:1 and violet 10 reaches 4.16:1, so Material uses
orange 12 and violet 11 in light mode. The inverse primary comes from the opposite mode. Fixed colours always come from
light mode. Orange 11 reaches only 4.20:1 on orange 4 (`FixedDim`), so orange uses step 12 for both `onFixed` and
`onFixedVariant`.

## Consequences

The token files and other ports keep their existing meanings. The app ports expose a second accent and its on-colour
alongside the general roles. Existing Android properties and resource names select Classic. Apps that need the exact
Material colours use the colour scheme, since its light primary and tertiary can differ from the corresponding fills.

## Alternatives considered

Treating each pair as a new mode would duplicate the palette and couple the choice to the system appearance. Separate
mappings in each port could drift. Putting the second accent in Material's secondary would recolour existing neutral
controls in Classic.
