"""Material 3 uses its colour roles as text even on surfaceContainerHighest.
This requires darker light-mode steps than a solid fill alone (ADR-0006).
"""

from collections.abc import Mapping
from typing import Any, Literal, NamedTuple, cast, get_args

from copper_design import contrast
from copper_design.palette import MODES, Mode
from copper_design.variants import CLASSIC, VARIANTS, Variant

MATERIAL3 = "1.4.0"
"""The material3 version whose ColorScheme the Role type follows: the one Compose BOM 2026.09.00 resolves to."""

type Role = Literal[
    "primary",
    "onPrimary",
    "primaryContainer",
    "onPrimaryContainer",
    "inversePrimary",
    "secondary",
    "onSecondary",
    "secondaryContainer",
    "onSecondaryContainer",
    "tertiary",
    "onTertiary",
    "tertiaryContainer",
    "onTertiaryContainer",
    "background",
    "onBackground",
    "surface",
    "onSurface",
    "surfaceVariant",
    "onSurfaceVariant",
    "surfaceTint",
    "inverseSurface",
    "inverseOnSurface",
    "error",
    "onError",
    "errorContainer",
    "onErrorContainer",
    "outline",
    "outlineVariant",
    "scrim",
    "surfaceBright",
    "surfaceDim",
    "surfaceContainer",
    "surfaceContainerHigh",
    "surfaceContainerHighest",
    "surfaceContainerLow",
    "surfaceContainerLowest",
    "primaryFixed",
    "primaryFixedDim",
    "onPrimaryFixed",
    "onPrimaryFixedVariant",
    "secondaryFixed",
    "secondaryFixedDim",
    "onSecondaryFixed",
    "onSecondaryFixedVariant",
    "tertiaryFixed",
    "tertiaryFixedDim",
    "onTertiaryFixed",
    "onTertiaryFixedVariant",
]
"""A role of material3's ColorScheme."""
ROLES: tuple[Role, ...] = get_args(Role.__value__)
"""Every role of material3's ColorScheme, in the order of its constructor."""


class Source(NamedTuple):
    """Where a Material role's colour comes from in one mode."""

    name: str
    """A copper port name: a role (``accent``) or a named colour (``blue-4``)."""
    mode: Mode | None = None
    """The mode the colour is taken from; None for the scheme's own mode."""

    @classmethod
    def parse(cls, value: str) -> "Source":
        """A source as the table writes it: ``name`` or ``<mode>:<name>``."""
        own, separator, name = value.partition(":")
        if not separator:
            return cls(value)
        if own not in MODES:
            raise ValueError(f"{value!r} names no mode")
        return cls(name, cast(Mode, own))

    def __str__(self) -> str:
        return self.name if self.mode is None else f"{self.mode}:{self.name}"


class Row(NamedTuple):
    """A Material role's source in light and in dark mode."""

    light: Source
    dark: Source

    def of(self, mode: Mode) -> Source:
        return self.light if mode == "light" else self.dark


def _row(light: str, dark: str) -> Row:
    return Row(Source.parse(light), Source.parse(dark))


def _colour(hue: str) -> Row:
    light_step = {"blue": 9, "orange": 12, "violet": 11}[hue]
    return _row(f"{hue}-{light_step}", f"{hue}-9")


def _fixed(hue: str, step: int) -> Row:
    source = f"light:{hue}-{step}"
    return _row(source, source)


def _mapping(variant: Variant) -> dict[Role, Row]:
    first, second = variant.first, variant.second
    primary = _row("accent", "accent") if variant == CLASSIC else _colour(first)
    on_primary = _row("on-accent", "on-accent") if variant == CLASSIC else _row("neutral-1", f"{first}-1")

    # High and Highest share light step 4 because text-muted falls short on 5.
    # Secondary needs neutral 11 in light and 10 in dark to read on Highest.
    # Fixed pairs always use light colours. On orange 4, orange 11 reaches only 4.20:1.
    # The scrim uses dark neutral 1 in both modes, drawn at 32% opacity.
    return {
        "primary": primary,
        "onPrimary": on_primary,
        "primaryContainer": _row(f"{first}-4", f"{first}-4"),
        "onPrimaryContainer": _row(f"{first}-12", f"{first}-12"),
        "inversePrimary": _row(f"dark:{primary.dark}", f"light:{primary.light}"),
        "secondary": _row("neutral-11", "neutral-10"),
        "onSecondary": _row("neutral-1", "neutral-1"),
        "secondaryContainer": _row("neutral-4", "neutral-4"),
        "onSecondaryContainer": _row("neutral-12", "neutral-12"),
        "tertiary": _colour(second),
        "onTertiary": _row("neutral-1", f"{second}-1"),
        "tertiaryContainer": _row(f"{second}-4", f"{second}-4"),
        "onTertiaryContainer": _row(f"{second}-12", f"{second}-12"),
        "background": _row("bg", "bg"),
        "onBackground": _row("text", "text"),
        "surface": _row("bg", "bg"),
        "onSurface": _row("text", "text"),
        "surfaceVariant": _row("surface-raised", "surface-raised"),
        "onSurfaceVariant": _row("text-muted", "text-muted"),
        "surfaceTint": primary,
        "inverseSurface": _row("dark:surface", "light:surface"),
        "inverseOnSurface": _row("dark:text", "light:text"),
        "error": _row("red-11", "error"),
        "onError": _row("neutral-1", "red-1"),
        "errorContainer": _row("red-4", "red-4"),
        "onErrorContainer": _row("red-12", "red-12"),
        "outline": _row("border-strong", "border-strong"),
        "outlineVariant": _row("border", "border"),
        "scrim": _row("dark:neutral-1", "dark:neutral-1"),
        "surfaceBright": _row("bg", "neutral-6"),
        "surfaceDim": _row("neutral-4", "bg"),
        "surfaceContainer": _row("neutral-3", "neutral-3"),
        "surfaceContainerHigh": _row("neutral-4", "neutral-4"),
        "surfaceContainerHighest": _row("neutral-4", "neutral-5"),
        "surfaceContainerLow": _row("neutral-2", "neutral-2"),
        "surfaceContainerLowest": _row("neutral-1", "neutral-1"),
        "primaryFixed": _fixed(first, 3),
        "primaryFixedDim": _fixed(first, 4),
        "onPrimaryFixed": _fixed(first, 12),
        "onPrimaryFixedVariant": _fixed(first, 12 if first == "orange" else 11),
        "secondaryFixed": _fixed("neutral", 3),
        "secondaryFixedDim": _fixed("neutral", 4),
        "onSecondaryFixed": _fixed("neutral", 12),
        "onSecondaryFixedVariant": _fixed("neutral", 11),
        "tertiaryFixed": _fixed(second, 3),
        "tertiaryFixedDim": _fixed(second, 4),
        "onTertiaryFixed": _fixed(second, 12),
        "onTertiaryFixedVariant": _fixed(second, 12 if second == "orange" else 11),
    }


SCHEMES = {variant: _mapping(variant) for variant in VARIANTS}
SCHEME = SCHEMES[CLASSIC]
_SURFACES: tuple[Role, ...] = (
    "surface",
    "surfaceDim",
    "surfaceBright",
    "surfaceContainerLowest",
    "surfaceContainerLow",
    "surfaceContainer",
    "surfaceContainerHigh",
    "surfaceContainerHighest",
    "surfaceVariant",
)
"""Every surface onSurface and onSurfaceVariant are measured on."""
GROUNDS: tuple[Role, ...] = (
    "background",
    "surface",
    "surfaceContainerLowest",
    "surfaceContainerLow",
    "surfaceContainer",
    "surfaceContainerHigh",
    "surfaceContainerHighest",
)
"""The grounds the colour roles are measured on as text: the app's background, its surface and its containers."""
COLOURS_AS_TEXT: tuple[Role, ...] = ("primary", "secondary", "tertiary", "error")
"""The colour roles Material also draws as text on the grounds."""

_TEXT_ON_SURFACES: tuple[tuple[Role, Role], ...] = tuple(
    (text, surface) for text in ("onSurface", "onSurfaceVariant") for surface in _SURFACES
)
_COLOURS_ON_GROUNDS: tuple[tuple[Role, Role], ...] = tuple(
    (colour, ground) for colour in COLOURS_AS_TEXT for ground in GROUNDS
)
PAIRS: tuple[tuple[Role, Role], ...] = (
    ("onPrimary", "primary"),
    ("onPrimaryContainer", "primaryContainer"),
    ("onSecondary", "secondary"),
    ("onSecondaryContainer", "secondaryContainer"),
    ("onTertiary", "tertiary"),
    ("onTertiaryContainer", "tertiaryContainer"),
    ("onError", "error"),
    ("onErrorContainer", "errorContainer"),
    ("onBackground", "background"),
    *_TEXT_ON_SURFACES,
    ("inverseOnSurface", "inverseSurface"),
    ("inversePrimary", "inverseSurface"),
    *_COLOURS_ON_GROUNDS,
    ("onPrimaryFixed", "primaryFixed"),
    ("onPrimaryFixed", "primaryFixedDim"),
    ("onPrimaryFixedVariant", "primaryFixed"),
    ("onPrimaryFixedVariant", "primaryFixedDim"),
    ("onSecondaryFixed", "secondaryFixed"),
    ("onSecondaryFixed", "secondaryFixedDim"),
    ("onSecondaryFixedVariant", "secondaryFixed"),
    ("onSecondaryFixedVariant", "secondaryFixedDim"),
    ("onTertiaryFixed", "tertiaryFixed"),
    ("onTertiaryFixed", "tertiaryFixedDim"),
    ("onTertiaryFixedVariant", "tertiaryFixed"),
    ("onTertiaryFixedVariant", "tertiaryFixedDim"),
)
"""The pairs of a colour (second) and the text drawn on it (first) that must reach 4.5:1:

- material3's own pairs (its ``contentColorFor``): each colour with its ``on``
  colour, surface, Dim, Bright and every surface container with onSurface,
  and each fixed colour with its onFixed;
- onSurface and onSurfaceVariant on surface, Dim, Bright, every surface
  container and surfaceVariant;
- the snackbar's action, inversePrimary, on inverseSurface;
- primary, secondary, tertiary and error as text on background, surface and
  every surface container (GROUNDS);
- each fixed role's variant text on its Fixed and FixedDim colours.
"""

NEED = contrast.NEEDS["text"]


class Resolved(NamedTuple):
    """A Material role's colour in one mode: the mode and the copper name it is taken from, and its ``#rrggbb``."""

    mode: Mode
    name: str
    hex: str


type ColoursByMode = Mapping[Mode, Mapping[str, str]]
"""Both modes' colours by port name, as tokens.ModeTokens.colours holds them."""


def resolve(role: Role, mode: Mode, colours: ColoursByMode, variant: Variant = CLASSIC) -> Resolved:
    """A Material role's colour in one mode; a source that names no colour of its mode raises a ValueError."""
    source = SCHEMES[variant][role].of(mode)
    own = source.mode or mode
    hex_colour = colours[own].get(source.name)
    if hex_colour is None:
        raise ValueError(f"{role} ({mode}): {str(source)!r} names no {own} colour")
    return Resolved(own, source.name, hex_colour)


def resolved(mode: Mode, colours: ColoursByMode, variant: Variant = CLASSIC) -> dict[Role, Resolved]:
    """Every Material role's colour in one mode, in ROLES's order."""
    return {role: resolve(role, mode, colours, variant) for role in ROLES}


def scheme(mode: Mode, colours: ColoursByMode, variant: Variant = CLASSIC) -> dict[Role, str]:
    """One mode's colour scheme: every Material role, in ROLES's order, as ``#rrggbb``."""
    return {role: colour.hex for role, colour in resolved(mode, colours, variant).items()}


def template_context(colours: ColoursByMode) -> dict[str, Any]:
    schemes = []
    for mode in MODES:
        classic = resolved(mode, colours)
        copies = {}
        for variant in VARIANTS[1:]:
            copies[variant.name] = [
                (role, colour.mode, colour.name)
                for role, colour in resolved(mode, colours, variant).items()
                if colour != classic[role]
            ]
        schemes.append(
            {
                "mode": mode,
                "roles": [(role, colour.mode, colour.name) for role, colour in classic.items()],
                "copies": copies,
            }
        )
    return {"material3": MATERIAL3, "schemes": schemes}


def checks(colour_scheme: Mapping[Role, str]) -> list[contrast.Check]:
    """Every pair's contrast in one mode's colour scheme, in PAIRS's order."""
    return [
        contrast.Check(text, fill, NEED, contrast.ratio(colour_scheme[text], colour_scheme[fill]))
        for text, fill in PAIRS
    ]
