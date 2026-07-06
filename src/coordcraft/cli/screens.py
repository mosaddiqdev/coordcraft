from rich.console import Console
from rich.table import Table
from rich.text import Text
from coordcraft.cli.theme import THEME
from coordcraft.models.results import BiomeResult, StructureResult, SSVFortressResult
from coordcraft.utils.constants import DIM_LABELS

console = Console()


# Every screen uses three primitives: section header, context line, data table.

def eyebrow(text: str) -> Text:
    """Letter-spaced, uppercase section marker. The one recurring signature."""
    return Text(" " + " ".join(text.upper()), style=THEME.signal)


def print_section(title: str):
    console.print()
    console.print(eyebrow(title))
    console.print()


def print_context(*parts: str):
    """Breadcrumb line: seed · dimension · location — quiet, consistent, everywhere."""
    t = Text(" ")
    for i, p in enumerate(parts):
        if i:
            t.append("  ·  ", style=THEME.iron)
        t.append(p, style=THEME.graphite)
    console.print(t)


def print_no_results(kind: str):
    console.print(f" No {kind} found.", style=THEME.warn)


# Legacy aliases for callers still using print_separator, print_biome_header, etc.

def print_separator(title: str = ""):
    if title:
        print_section(title)
    else:
        console.print()


def print_biome_header():
    print_section("Biomes")


def print_structure_header():
    print_section("Structures")


def print_header(seed: int, dim: int, cx: int, cz: int):
    dim_name = DIM_LABELS.get(dim, "Unknown")
    console.print()
    t = Text(" ")
    t.append("Seed Analyzer", style=THEME.signal)
    console.print(t)
    console.print()
    print_context(f"Seed {seed}", dim_name, f"X {cx}  Z {cz}")
    console.print()


def print_spawn(sx: int, sz: int):
    t = Text()
    t.append(" Spawn  ", style=THEME.graphite)
    t.append(f"X {sx}", style=THEME.ink)
    t.append("   ")
    t.append(f"Z {sz}", style=THEME.ink)
    console.print(t)
    console.print()


def _base_table() -> Table:
    return Table(
        show_header=True,
        header_style=THEME.graphite,
        box=None,
        padding=(0, 2),
    )


def print_biomes(biomes: list[BiomeResult]):
    if not biomes:
        print_no_results("biomes")
        return
    table = _base_table()
    table.add_column("#", style=THEME.iron, width=3)
    table.add_column("Biome", style=THEME.ink)
    table.add_column("X", style=THEME.ink, justify="right")
    table.add_column("Z", style=THEME.ink, justify="right")
    table.add_column("Dist", style=THEME.measure, justify="right")

    for i, b in enumerate(biomes, 1):
        table.add_row(
            f"{i:02d}",
            b.name,
            str(b.x), str(b.z),
            f"{b.distance:,} blocks",
        )
    console.print(table)


def print_structures(structs: list[StructureResult]):
    if not structs:
        print_no_results("structures")
        return
    table = _base_table()
    table.add_column("#", style=THEME.iron, width=3)
    table.add_column("Structure", style=THEME.ink)
    table.add_column("X", style=THEME.ink, justify="right")
    table.add_column("Z", style=THEME.ink, justify="right")
    table.add_column("Dist", style=THEME.measure, justify="right")

    for i, s in enumerate(structs, 1):
        table.add_row(
            f"{i:02d}",
            s.name,
            str(s.x), str(s.z),
            f"{s.distance:,} blocks",
        )
    console.print(table)


def print_ssv_results(results: list[SSVFortressResult]):
    if not results:
        print_no_results("SSV fortresses")
        return
    table = _base_table()
    table.add_column("#", style=THEME.iron, width=3)
    table.add_column("X", style=THEME.ink, justify="right")
    table.add_column("Z", style=THEME.ink, justify="right")
    table.add_column("Dist", style=THEME.measure, justify="right")
    table.add_column("Purity", justify="right")

    for i, r in enumerate(results, 1):
        purity_style = THEME.good if r.purity >= 80 else (
            THEME.measure if r.purity >= 50 else THEME.warn
        )
        table.add_row(
            f"{i:02d}",
            str(r.x), str(r.z),
            f"{r.distance:,} blocks",
            Text(f"{r.purity:.0%}", style=purity_style),
        )
    console.print(table)
