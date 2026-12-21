from collections.abc import Mapping
from typing import TypedDict

from copper_design import palette, tokens, variants

_NATIVE = {
    "primary-background-color": "bg",
    "lovelace-background": "bg",
    "secondary-background-color": "bg-alt",
    "card-background-color": "surface",
    "ha-card-background": "surface",
    "ha-card-border-color": "border",
    "divider-color": "border",
    "primary-text-color": "text",
    "secondary-text-color": "text-muted",
    "disabled-text-color": "text-subtle",
    "primary-color": "accent",
    "text-primary-color": "on-accent",
    "accent-color": "second-accent",
    "text-accent-color": "on-second-accent",
    "mdc-theme-on-secondary": "on-second-accent",
    "state-icon-color": "text-muted",
    "state-active-color": "accent",
    "state-inactive-color": "text-subtle",
    "success-color": "success",
    "warning-color": "warning",
    "error-color": "error",
    "info-color": "info",
}


class Theme(TypedDict):
    modes: dict[palette.Mode, dict[str, str]]


def variables(mode: palette.Mode, colours: Mapping[str, str]) -> dict[str, str]:
    native = {name: colours[source] for name, source in _NATIVE.items()}
    native["state-light-active-color"] = colours["yellow-11" if mode == "light" else "yellow-9"]
    return native | {f"copper-{name}": value for name, value in colours.items()}


def _themes(by_mode: Mapping[palette.Mode, Mapping[str, str]]) -> dict[str, Theme]:
    return {
        variant.name: Theme(
            modes={mode: variables(mode, variant.colours(mode, by_mode[mode])) for mode in palette.MODES}
        )
        for variant in variants.VARIANTS
    }


def themes() -> dict[str, Theme]:
    """Each call returns fresh dictionaries so consumers can add component colours in place."""
    return _themes({mode: tokens.colours(mode) for mode in palette.MODES})


def template_context(by_mode: Mapping[palette.Mode, Mapping[str, str]]) -> dict[str, dict[str, Theme]]:
    return {"themes": _themes(by_mode)}
