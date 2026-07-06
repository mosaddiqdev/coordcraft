from rich.style import Style
from dataclasses import dataclass


@dataclass
class Theme:
    ink: Style        # primary text: names, values, coordinates
    graphite: Style   # secondary text: labels, captions
    iron: Style       # tertiary text: dividers, indices, hints
    signal: Style     # headings, selection, emphasis
    signal_dim: Style # muted variant of signal for hints and inactive states
    measure: Style    # distances and measurements
    warn: Style       # errors, empty states, cancellation notices
    good: Style       # success and high-purity indicators


THEME = Theme(
    ink=Style(color="#EDEDF2"),
    graphite=Style(color="#94939C"),
    iron=Style(color="#514F58"),

    signal=Style(color="#1E8A8A", bold=True),
    signal_dim=Style(color="#1E8A8A", dim=True),

    measure=Style(color="#E3A857"),
    warn=Style(color="#F0616B"),
    good=Style(color="#6FCB8E"),
)

# Raw hex strings for APIs that accept color tokens instead of Rich Style objects.
HEX = {
    "ink": "#EDEDF2",
    "graphite": "#94939C",
    "iron": "#514F58",
    "signal": "#1E8A8A",
    "measure": "#E3A857",
    "warn": "#F0616B",
    "good": "#6FCB8E",
}
