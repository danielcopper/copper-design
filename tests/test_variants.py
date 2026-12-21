import pytest

from copper_design import contrast, material, palette, tokens, variants

_ACCENTS = {
    "Classic": ("blue", "violet", "orange"),
    "Copper": ("orange", "blue", "yellow"),
    "Midnight": ("violet", "orange", "yellow"),
}


def test_the_app_variants_in_order() -> None:
    assert [v.name for v in variants.VARIANTS] == list(_ACCENTS)


@pytest.mark.parametrize("mode", palette.MODES)
@pytest.mark.parametrize("variant", variants.VARIANTS)
def test_app_colours_and_contrast(variant: variants.Variant, mode: palette.Mode) -> None:
    base = tokens.colours(mode)
    first, second, warning = _ACCENTS[variant.name]
    light = mode == "light"
    solids = {"orange": 11, "blue": 9, "violet": 10}
    colours = variant.colours(mode, base)
    expected = {
        "accent": base[f"{first}-{solids[first] if light else 9}"],
        "on-accent": base["neutral-1" if light else f"{first}-1"],
        "second-accent": base[f"{second}-{solids[second] if light else 9}"],
        "on-second-accent": base["neutral-1" if light else f"{second}-1"],
        "warning": base[f"{warning}-{11 if light and warning == 'yellow' else 9}"],
    }
    assert colours == dict(base) | expected
    if variant.name == "Classic":
        assert all(colours[name] == value for name, value in base.items())
    checks = variants.checks(colours)
    for foreground, background, need in (
        ("accent", "bg", 4.5),
        ("accent", "surface", 4.5),
        ("second-accent", "bg", 4.5),
        ("second-accent", "surface", 4.5),
        ("on-accent", "accent", 4.5),
        ("on-second-accent", "second-accent", 4.5),
        ("warning", "bg", 3.0),
        ("warning", "surface", 3.0),
    ):
        ratio = contrast.ratio(colours[foreground], colours[background])
        assert contrast.Check(foreground, background, need, ratio) in checks
    assert not [c for c in checks if not c.passes and not c.exception]


@pytest.mark.parametrize("mode", palette.MODES)
@pytest.mark.parametrize("variant", variants.VARIANTS)
def test_variant_material_roles_and_contrast(variant: variants.Variant, mode: palette.Mode) -> None:
    by_mode: material.ColoursByMode = {m: tokens.colours(m) for m in palette.MODES}
    classic = material.scheme(mode, by_mode)
    scheme = material.scheme(mode, by_mode, variant)
    first, second, _ = _ACCENTS[variant.name]
    light = mode == "light"
    light_steps = {"orange": 12, "blue": 9, "violet": 11}
    base = by_mode[mode]
    fixed = by_mode["light"]
    expected = classic | {
        "primary": base[f"{first}-{light_steps[first] if light else 9}"],
        "onPrimary": base["neutral-1" if light else f"{first}-1"],
        "surfaceTint": scheme["primary"],
        "inversePrimary": by_mode["dark"][f"{first}-9"] if light else fixed[f"{first}-{light_steps[first]}"],
        "primaryContainer": base[f"{first}-4"],
        "onPrimaryContainer": base[f"{first}-12"],
        "tertiary": base[f"{second}-{light_steps[second] if light else 9}"],
        "onTertiary": base["neutral-1" if light else f"{second}-1"],
        "tertiaryContainer": base[f"{second}-4"],
        "onTertiaryContainer": base[f"{second}-12"],
        "primaryFixed": fixed[f"{first}-3"],
        "primaryFixedDim": fixed[f"{first}-4"],
        "onPrimaryFixed": fixed[f"{first}-12"],
        "onPrimaryFixedVariant": fixed[f"{first}-{12 if first == 'orange' else 11}"],
        "tertiaryFixed": fixed[f"{second}-3"],
        "tertiaryFixedDim": fixed[f"{second}-4"],
        "onTertiaryFixed": fixed[f"{second}-12"],
        "onTertiaryFixedVariant": fixed[f"{second}-{12 if second == 'orange' else 11}"],
    }
    assert scheme == expected
    assert not [c for c in material.checks(scheme) if not c.passes]
