"""Accent pairs for web and Android. Other ports consume the mode's tokens unchanged."""

from collections.abc import Mapping
from typing import NamedTuple

from copper_design import contrast
from copper_design.palette import Mode


class Variant(NamedTuple):
    name: str
    first: str
    second: str

    def sources(self, mode: Mode) -> dict[str, str]:
        """Additional roles and overrides, by port name. Classic keeps every token."""
        light = mode == "light"
        steps = {"blue": 9, "orange": 11, "violet": 10}

        def solid(hue: str) -> str:
            return f"{hue}-{steps[hue] if light else 9}"

        sources = {
            "second-accent": solid(self.second),
            "on-second-accent": "neutral-1" if light else f"{self.second}-1",
        }
        if self != CLASSIC:
            sources.update(
                {
                    "accent": solid(self.first),
                    "on-accent": "neutral-1" if light else f"{self.first}-1",
                    "warning": "yellow-11" if light else "yellow-9",
                }
            )
        return sources

    def colours(self, mode: Mode, base: Mapping[str, str]) -> dict[str, str]:
        return dict(base) | {role: base[source] for role, source in self.sources(mode).items()}


CLASSIC = Variant("Classic", "blue", "violet")
VARIANTS = (CLASSIC, Variant("Copper", "orange", "blue"), Variant("Midnight", "violet", "orange"))


def checks(colours: Mapping[str, str]) -> list[contrast.Check]:
    pairs = [(role, backdrop) for role in ("accent", "second-accent") for backdrop in contrast.BACKDROPS]
    pairs.append(("on-second-accent", "second-accent"))
    return [check for check in contrast.checks(colours) if check.foreground != "accent"] + [
        contrast.Check(text, fill, contrast.NEEDS["text"], contrast.ratio(colours[text], colours[fill]))
        for text, fill in pairs
    ]
