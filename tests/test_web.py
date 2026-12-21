import re
from pathlib import Path

from copper_design import palette, tokens, variants

_CSS = Path(__file__).resolve().parents[1] / "ports/web/copper.css"


def _rules(text: str, mode: palette.Mode, root: str) -> None:
    blocks = re.findall(r"([^{}]+)\{([^{}]*)\}", text)
    assert [selector.strip() for selector, _ in blocks] == [
        root,
        f'{root}[data-variant="copper"]',
        f'{root}[data-variant="midnight"]',
    ]
    base = tokens.colours(mode)
    default = {}
    for (_, body), variant in zip(blocks, variants.VARIANTS, strict=True):
        declarations = {}
        for line in body.strip().splitlines():
            if line.strip() == f"color-scheme: {mode};":
                continue
            match = re.fullmatch(r"\s*--copper-([a-z0-9-]+): (#[a-f0-9]{6});", line)
            assert match, line
            assert match[1] not in declarations
            declarations[match[1]] = match[2]
        if variant == variants.CLASSIC:
            assert f"color-scheme: {mode};" in body
            default = declarations
        assert default | declarations == variant.colours(mode, base)


def test_web_defaults_to_classic_light_and_follows_system_dark_unless_forced_light() -> None:
    css = _CSS.read_text(encoding="utf-8").split("*/", 1)[1]
    normal, system = css.split("@media (prefers-color-scheme: dark) {")
    _rules(normal.split(':root[data-theme="dark"]')[0], "light", ":root")
    assert system.rstrip().endswith("}")
    _rules(system.rstrip()[:-1], "dark", ':root:not([data-theme="light"])')


def test_web_can_force_dark_in_a_light_system() -> None:
    css = _CSS.read_text(encoding="utf-8")
    forced = css[css.index(':root[data-theme="dark"]') : css.index("@media")]
    _rules(forced, "dark", ':root[data-theme="dark"]')
