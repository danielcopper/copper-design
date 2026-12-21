import pytest
import yaml

from copper_design import homeassistant, palette, render, tokens, variants

_PORT = "ports/homeassistant/copper.yaml"


def test_one_yaml_file_matches_the_consumer_themes() -> None:
    outputs = render.outputs()
    assert [path for path in outputs if path.startswith("ports/homeassistant/")] == [_PORT]
    document = yaml.safe_load(outputs[_PORT])
    assert list(document) == ["Classic", "Copper", "Midnight"]
    for theme in document.values():
        assert list(theme) == ["modes"]
        assert list(theme["modes"]) == ["light", "dark"]
        assert theme["modes"]["light"].keys() == theme["modes"]["dark"].keys()

    assert document == homeassistant.themes()


@pytest.mark.parametrize("mode", palette.MODES)
@pytest.mark.parametrize("variant", variants.VARIANTS)
def test_native_variables_and_copper_colours(variant: variants.Variant, mode: palette.Mode) -> None:
    colours = variant.colours(mode, tokens.colours(mode))
    variables = yaml.safe_load(render.outputs()[_PORT])[variant.name]["modes"][mode]
    assert variables == {
        "primary-background-color": colours["bg"],
        "lovelace-background": colours["bg"],
        "secondary-background-color": colours["bg-alt"],
        "card-background-color": colours["surface"],
        "ha-card-background": colours["surface"],
        "ha-card-border-color": colours["border"],
        "divider-color": colours["border"],
        "primary-text-color": colours["text"],
        "secondary-text-color": colours["text-muted"],
        "disabled-text-color": colours["text-subtle"],
        "primary-color": colours["accent"],
        "text-primary-color": colours["on-accent"],
        "accent-color": colours["second-accent"],
        "text-accent-color": colours["on-second-accent"],
        "mdc-theme-on-secondary": colours["on-second-accent"],
        "state-icon-color": colours["text-muted"],
        "state-active-color": colours["accent"],
        "state-inactive-color": colours["text-subtle"],
        "state-light-active-color": colours["yellow-11" if mode == "light" else "yellow-9"],
        "success-color": colours["success"],
        "warning-color": colours["warning"],
        "error-color": colours["error"],
        "info-color": colours["info"],
        **{f"copper-{name}": value for name, value in colours.items()},
    }
