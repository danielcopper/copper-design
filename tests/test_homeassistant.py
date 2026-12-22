import re
import subprocess
import sys
import xml.etree.ElementTree as ElementTree
from pathlib import Path

import pytest
import yaml

from copper_design import contrast, homeassistant, palette, preview, render, tokens, variants

_PORT = "ports/homeassistant/copper.yaml"
_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def themes() -> dict[str, homeassistant.Theme]:
    outputs = render.outputs()
    assert [path for path in outputs if path.startswith("ports/homeassistant/")] == [_PORT]
    return yaml.safe_load(outputs[_PORT])


def test_one_yaml_file_matches_the_consumer_themes(themes: dict[str, homeassistant.Theme]) -> None:
    assert list(themes) == ["Classic", "Copper", "Midnight"]
    for theme in themes.values():
        assert list(theme) == ["modes"]
        assert list(theme["modes"]) == ["light", "dark"]
        assert theme["modes"]["light"].keys() == theme["modes"]["dark"].keys()

    assert themes == homeassistant.themes()


@pytest.mark.parametrize("mode", palette.MODES)
@pytest.mark.parametrize("variant", variants.VARIANTS)
def test_native_variables_and_copper_colours(
    themes: dict[str, homeassistant.Theme], variant: variants.Variant, mode: palette.Mode
) -> None:
    colours = variant.colours(mode, tokens.colours(mode))
    variables = themes[variant.name]["modes"][mode]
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


def test_native_contrast_on_background_card_and_fills(themes: dict[str, homeassistant.Theme]) -> None:
    text = ("primary-text", "secondary-text", "disabled-text", "primary", "accent")
    graphics = (
        "state-icon",
        "state-active",
        "state-inactive",
        "state-light-active",
        "success",
        "warning",
        "error",
        "info",
    )
    pairs = {
        (f"{key}-color", backdrop): 4.5 if key in text else 3.0
        for key in (*text, *graphics)
        for backdrop in ("primary-background-color", "card-background-color")
    }
    pairs["text-primary-color", "primary-color"] = 4.5
    pairs["text-accent-color", "accent-color"] = 4.5
    pairs["mdc-theme-on-secondary", "accent-color"] = 4.5
    for theme in themes.values():
        for colours in theme["modes"].values():
            checks = homeassistant.checks(colours)
            assert {(c.foreground, c.background): c.need for c in checks} == pairs
            for check in checks:
                assert check.ratio == contrast.ratio(colours[check.foreground], colours[check.background])
                assert check.passes, check


def test_preview_shows_native_contrast_and_colour_vision_for_every_theme(
    themes: dict[str, homeassistant.Theme],
) -> None:
    html = preview.page()
    for mode, section in zip(palette.MODES, html.split("copper, dark mode"), strict=True):
        for name, theme in themes.items():
            colours = theme["modes"][mode]
            article = section.split(f'<article data-variant="{name.lower()}">')[1].split("</article>")[0]
            panel = article.split("<summary>Home Assistant theme</summary>")[1].split("</details>")[0]
            _assert_card(panel.split("<table>", 1)[0], colours)
            cvd, native = re.findall(r"<table>.*?</table>", panel, re.S)
            _assert_colour_vision(cvd, colours)
            _assert_native_contrast(native, colours)


def _assert_card(html: str, colours: dict[str, str]) -> None:
    card = ElementTree.fromstring(html)
    assert card.get("class") == "card"
    assert card.get("style") == (
        f"background: {colours['ha-card-background']}; border: 1px solid {colours['ha-card-border-color']}; "
        f"color: {colours['primary-text-color']}"
    )
    assert [(button.text, button.get("style")) for button in card.findall("span[@class='button']")] == [
        ("Primary", f"background: {colours['primary-color']}; color: {colours['text-primary-color']}"),
        ("Accent", f"background: {colours['accent-color']}; color: {colours['text-accent-color']}"),
    ]


def _assert_colour_vision(cvd: str, colours: dict[str, str]) -> None:
    for kind in ("normal", *preview.CVD):
        row = cvd.split(f"<tr><th>{kind}</th>")[1].split("</tr>")[0]
        names = [
            "primary",
            "accent",
            "state-inactive",
            "state-light-active",
            "success",
            "warning",
            "error",
            "info",
        ]
        expected = [colours[f"{key}-color"] for key in names]
        if kind != "normal":
            expected = [preview.simulate(value, kind) for value in expected]
        assert re.findall(r"background: (#[0-9a-f]{6})", row) == expected


def _assert_native_contrast(native: str, colours: dict[str, str]) -> None:
    rows = ElementTree.fromstring(native).findall("tr")[1:]
    assert {row[0].text: row[2].text for row in rows} == {
        key: value for key, value in colours.items() if not key.startswith("copper-")
    }
    checks = homeassistant.checks(colours)
    for row in rows:
        assert [span.text for span in row[-1].findall("span")] == [
            f"{check.ratio:.2f} on {check.background} (needs {check.need})"
            for check in checks
            if check.foreground == row[0].text
        ]


def test_readme_installs_and_extends_classic_in_both_modes(themes: dict[str, homeassistant.Theme]) -> None:
    readme = (_ROOT / "README.md").read_text(encoding="utf-8")
    section = readme.split("#### Home Assistant\n")[1].split("\n## ")[0]
    installation = " ".join(section.split("```yaml", 1)[0].split())
    assert "Copy" in installation
    assert _PORT in installation
    assert "into your themes directory" in installation
    assert "`themes/`" in installation
    assert "frontend:\n  themes: !include_dir_merge_named themes" in section
    assert "frontend.reload_themes" in section
    assert "profile" in section
    assert "Classic" in section
    example = section.split("```python\n")[1].split("```")[0]
    result = subprocess.run([sys.executable, "-c", example], cwd=_ROOT, check=True, capture_output=True, text=True)
    original = themes["Classic"]
    expected = {mode: colours | {"badge-fill": colours["copper-teal-3"]} for mode, colours in original["modes"].items()}
    assert yaml.safe_load(result.stdout) == {"Custom Classic": {"modes": expected}}


def test_component_colours_stay_local_to_the_consumer() -> None:
    homeassistant.themes()["Classic"]["modes"]["light"]["badge-fill"] = "#000000"
    assert "badge-fill" not in homeassistant.themes()["Classic"]["modes"]["light"]
