from rich.text import Text
from rich.prompt import IntPrompt
import questionary

from cubiomespi import MCVersion, Dimension, BiomeID

from coordcraft.cli.theme import THEME, HEX
from coordcraft.cli.screens import (
    print_header, print_spawn, print_biomes, print_structures,
    print_ssv_results, print_section, print_context, console
)
from coordcraft.engine.generator import GenWrapper
from coordcraft.engine.biome_search import closest_biomes_all, closest_specific_biome_top_n
from coordcraft.engine.structure_search import all_structures_near, closest_structure_top_n
from coordcraft.engine.ssv_finder import find_ssv_fortresses
from coordcraft.utils.constants import (
    BIOMES_BY_DIM, STRUCTURES_BY_DIM, DIM_LABELS,
    OVERWORLD_STRUCTURES, NETHER_STRUCTURES, END_STRUCTURES,
    OVERWORLD_BIOMES, NETHER_BIOMES, END_BIOMES, biome_name,
)
from coordcraft.utils.journal import write_entry, write_clean_entry, format_summary


class Cancelled(BaseException):
    """Raised when user presses Ctrl+C during a prompt."""


# ── shared prompt chrome ──────────────────────────────────────────────────
# One accent, used the same way everywhere a person makes a choice.

PROMPT_STYLE = questionary.Style([
    ("qmark", "hidden"),
    ("pointer", f"fg:{HEX['signal']} bold"),
    ("selected", f"fg:{HEX['signal']}"),
    ("question", f"fg:{HEX['ink']} bold"),
    ("answer", f"fg:{HEX['graphite']}"),
    ("instruction", f"fg:{HEX['iron']}"),
])


def _select(message, choices):
    return questionary.select(
        message,
        choices=choices,
        qmark="",
        pointer="›",
        style=PROMPT_STYLE,
    ).ask()


def _confirm(message, default=True):
    return questionary.confirm(message, default=default, qmark="", style=PROMPT_STYLE).ask()


def _q(prompt_fn):
    """Run a questionary prompt; raise Cancelled on Ctrl+C."""
    result = prompt_fn()
    if result is None:
        raise Cancelled()
    return result


def _positive(prompt, default, min_val=1, max_val=100000):
    while True:
        raw = _p(IntPrompt.ask, prompt, default=default)
        try:
            val = int(raw)
        except (ValueError, TypeError):
            console.print(f" Invalid number.", style=THEME.warn)
            continue
        if val < min_val:
            console.print(f" Value must be at least {min_val}.", style=THEME.warn)
            continue
        if val > max_val:
            console.print(f" Value must be at most {max_val}.", style=THEME.warn)
            continue
        return val


def _p(rich_prompt_fn, *args, **kwargs):
    """Run a Rich prompt; raise Cancelled on Ctrl+C."""
    result = rich_prompt_fn(*args, **kwargs)
    if result is None:
        raise Cancelled()
    return result


def _run_spinner(message, fn, *args, **kwargs):
    try:
        with console.status(message, spinner="dots"):
            return fn(*args, **kwargs)
    except KeyboardInterrupt:
        console.print()
        console.print(" Cancelled.", style=THEME.warn)
        raise Cancelled()


def _continue():
    try:
        _q(lambda: questionary.press_any_key_to_continue(
            "continue", style=PROMPT_STYLE
        ).ask())
    except Cancelled:
        pass


def select_seed_version() -> tuple[int, int]:
    while True:
        raw = _p(IntPrompt.ask, "Enter seed", default="12345")
        try:
            seed = int(raw)
        except (ValueError, TypeError):
            console.print(" Invalid seed. Enter an integer.", style=THEME.warn)
            continue
        if abs(seed) > 2**63:
            console.print(" Seed must be a valid 64-bit integer.", style=THEME.warn)
            continue
        return seed, MCVersion.MC_1_21


def select_dimension() -> int:
    choices = [
        questionary.Choice("Overworld", Dimension.DIM_OVERWORLD),
        questionary.Choice("Nether", Dimension.DIM_NETHER),
        questionary.Choice("End", Dimension.DIM_END),
    ]
    return _q(lambda: _select("Select dimension", choices))


def select_biome(dim: int) -> BiomeID:
    biomes = BIOMES_BY_DIM.get(dim, OVERWORLD_BIOMES)
    choices = [questionary.Choice(biome_name(b), b) for b in biomes]
    return _q(lambda: _select("Select biome", choices))


def select_structure(dim: int) -> tuple:
    structs = STRUCTURES_BY_DIM.get(dim, OVERWORLD_STRUCTURES)
    choices = [questionary.Choice(name, (s, name)) for s, name in structs]
    return _q(lambda: _select("Select structure", choices))


def _convert_coords(cx: int, cz: int, dim: int) -> tuple[int, int]:
    if dim == Dimension.DIM_NETHER:
        cx //= 8
        cz //= 8
    elif dim == Dimension.DIM_END:
        cx, cz = 0, 0
    return cx, cz


def get_coords(use_spawn: bool, gen: GenWrapper, dim: int = None) -> tuple[int, int]:
    if use_spawn:
        sx, sz = gen.spawn()
        sx, sz = _convert_coords(sx, sz, dim)
        console.print(f" Using spawn — X {sx}  Z {sz}", style=THEME.iron)
        return sx, sz
    cx = int(_p(IntPrompt.ask, "Enter Overworld X", default="0"))
    cz = int(_p(IntPrompt.ask, "Enter Overworld Z", default="0"))
    cx, cz = _convert_coords(cx, cz, dim)
    console.print(f" Converted — X {cx}  Z {cz}", style=THEME.iron)
    return cx, cz


def screen_search_all(seed: int, gen: GenWrapper):
    try:
        dim = select_dimension()
        use_spawn = _q(lambda: _confirm("Use spawn coordinates?"))
        cx, cz = get_coords(use_spawn, gen, dim)
        radius = _positive("Search radius (blocks)", "5000", max_val=100000)
    except Cancelled:
        return

    console.clear()
    print_header(seed, dim, cx, cz)
    sx, sz = gen.spawn()
    print_spawn(sx, sz)

    g = gen.get(dim)

    print_section("Biomes")
    try:
        biomes = _run_spinner("Scanning biomes...", closest_biomes_all, g, dim, cx, cz, radius=radius)
    except Cancelled:
        return
    print_biomes(biomes)

    print_section("Structures")
    try:
        structs = _run_spinner("Searching for structures...", all_structures_near, g, dim, cx, cz)
    except Cancelled:
        return
    print_structures(structs)

    write_entry(seed, "search_all", {
        "dimension": DIM_LABELS.get(dim, "Unknown"),
        "cx": cx, "cz": cz,
        "radius": radius,
    }, {
        "spawn": {"x": sx, "z": sz},
        "biomes": [{"name": r.name, "id": r.biome_id, "x": r.x, "z": r.z, "distance": r.distance} for r in biomes],
        "structures": [{"name": r.name, "id": r.structure_id, "x": r.x, "z": r.z, "distance": r.distance} for r in structs],
    })
    console.print()
    _continue()


def screen_find_structure(seed: int, gen: GenWrapper):
    try:
        dim = select_dimension()
        struct_type, struct_name = select_structure(dim)
        use_spawn = _q(lambda: _confirm("Use spawn coordinates?"))
        cx, cz = get_coords(use_spawn, gen, dim)
        top_n = _positive("Number of results", "10", max_val=100)
        max_dist = _positive("Max search radius", "50000", max_val=500000)
    except Cancelled:
        return

    console.clear()
    print_section(f"Top {top_n} · {struct_name}")
    print_context(f"From X {cx}  Z {cz}")
    console.print()

    g = gen.get(dim)
    try:
        results = _run_spinner(f"Searching for {struct_name}...", closest_structure_top_n, g, struct_type, struct_name, cx, cz, n=top_n, max_radius_blocks=max_dist)
    except Cancelled:
        return
    print_structures(results)

    write_entry(seed, "find_structure", {
        "dimension": DIM_LABELS.get(dim, "Unknown"),
        "structure": struct_name,
        "cx": cx, "cz": cz,
        "top_n": top_n,
        "max_distance": max_dist,
    }, {
        "structures": [{"name": r.name, "x": r.x, "z": r.z, "distance": r.distance} for r in results],
    })
    console.print()
    _continue()


def screen_find_biome(seed: int, gen: GenWrapper):
    try:
        dim = select_dimension()
        target = select_biome(dim)
        use_spawn = _q(lambda: _confirm("Use spawn coordinates?"))
        cx, cz = get_coords(use_spawn, gen, dim)
        top_n = _positive("Number of results", "10", max_val=100)
    except Cancelled:
        return

    console.clear()
    print_section(f"Top {top_n} · {biome_name(target)}")
    print_context(f"From X {cx}  Z {cz}")
    console.print()

    g = gen.get(dim)
    try:
        results = _run_spinner(f"Searching for {biome_name(target)}...", closest_specific_biome_top_n, g, target, cx, cz, n=top_n)
    except Cancelled:
        return
    print_biomes(results)

    write_entry(seed, "find_biome", {
        "dimension": DIM_LABELS.get(dim, "Unknown"),
        "biome": biome_name(target),
        "cx": cx, "cz": cz,
        "top_n": top_n,
    }, {
        "biomes": [{"name": r.name, "x": r.x, "z": r.z, "distance": r.distance} for r in results],
    })
    console.print()
    _continue()


def screen_ssv_fortress(seed: int, gen: GenWrapper):
    try:
        use_spawn = _q(lambda: _confirm("Use spawn coordinates?"))
        cx, cz = get_coords(use_spawn, gen, Dimension.DIM_NETHER)
        top_n = _positive("Number of results", "5", max_val=50)
        purity_radius = _positive("Biome purity radius (blocks)", "100", max_val=1000)
    except Cancelled:
        return

    console.clear()
    print_section("Fortresses · Soul Sand Valley")
    print_context(f"X {cx}  Z {cz}", f"Purity radius {purity_radius} blocks")
    console.print()

    g = gen.get(Dimension.DIM_NETHER)
    try:
        results = _run_spinner("Analyzing fortress purity...", find_ssv_fortresses, g, cx, cz, purity_radius=purity_radius, n=top_n)
    except Cancelled:
        return
    print_ssv_results(results)

    write_entry(seed, "ssv", {
        "cx": cx, "cz": cz,
        "top_n": top_n,
        "purity_radius": purity_radius,
    }, {
        "fortresses": [{"x": r.x, "z": r.z, "distance": r.distance, "purity": r.purity} for r in results],
    })
    console.print()
    _continue()


def screen_quick_scan(seed: int, gen: GenWrapper):
    sx, sz = gen.spawn()
    nx, nz = sx // 8, sz // 8

    console.clear()
    print_section("Quick Scan")
    print_context(f"Seed {seed}", f"Spawn X {sx}  Z {sz}")
    console.print()

    # Overworld
    print_section("Overworld · Biomes")
    g_ow = gen.get(Dimension.DIM_OVERWORLD)
    try:
        ow_biomes = _run_spinner("Scanning Overworld biomes...", closest_biomes_all, g_ow, Dimension.DIM_OVERWORLD, sx, sz, radius=5000)
    except Cancelled:
        return
    print_biomes(ow_biomes)

    print_section("Overworld · Structures")
    try:
        ow_structs = _run_spinner("Searching Overworld structures...", all_structures_near, g_ow, Dimension.DIM_OVERWORLD, sx, sz)
    except Cancelled:
        return
    print_structures(ow_structs)

    # Nether
    print_section("Nether · Biomes")
    g_nether = gen.get(Dimension.DIM_NETHER)
    try:
        nether_biomes = _run_spinner("Scanning Nether biomes...", closest_biomes_all, g_nether, Dimension.DIM_NETHER, nx, nz, radius=5000)
    except Cancelled:
        return
    print_biomes(nether_biomes)

    print_section("Nether · Structures")
    try:
        nether_structs = _run_spinner("Searching Nether structures...", all_structures_near, g_nether, Dimension.DIM_NETHER, nx, nz)
    except Cancelled:
        return
    print_structures(nether_structs)

    print_section("Nether · Fortresses in Soul Sand Valley")
    print_context(f"Center X {nx}  Z {nz}  (spawn ÷ 8)")
    console.print()
    try:
        fortresses = _run_spinner("Analyzing fortress purity...", find_ssv_fortresses, g_nether, nx, nz, purity_radius=100, n=5)
    except Cancelled:
        return
    print_ssv_results(fortresses)

    # End
    print_section("End · Biomes")
    g_end = gen.get(Dimension.DIM_END)
    try:
        end_biomes = _run_spinner("Scanning End biomes...", closest_biomes_all, g_end, Dimension.DIM_END, 0, 0, radius=5000)
    except Cancelled:
        return
    print_biomes(end_biomes)

    print_section("End · Structures")
    try:
        end_structs = _run_spinner("Searching End structures...", all_structures_near, g_end, Dimension.DIM_END, 0, 0)
    except Cancelled:
        return
    print_structures(end_structs)

    write_clean_entry(seed, {
        "seed": seed,
        "spawn": {"x": sx, "z": sz},
        "overworld_biomes": [
            {"name": r.name, "id": r.biome_id, "x": r.x, "z": r.z, "distance": r.distance}
            for r in ow_biomes
        ],
        "overworld_structures": [
            {"name": r.name, "id": r.structure_id, "x": r.x, "z": r.z, "distance": r.distance}
            for r in ow_structs
        ],
        "nether_biomes": [
            {"name": r.name, "id": r.biome_id, "x": r.x, "z": r.z, "distance": r.distance}
            for r in nether_biomes
        ],
        "nether_structures": [
            {"name": r.name, "id": r.structure_id, "x": r.x, "z": r.z, "distance": r.distance}
            for r in nether_structs
        ],
        "nether_fortresses": [
            {"x": r.x, "z": r.z, "distance": r.distance}
            for r in fortresses
        ],
        "end_biomes": [
            {"name": r.name, "id": r.biome_id, "x": r.x, "z": r.z, "distance": r.distance}
            for r in end_biomes
        ],
        "end_structures": [
            {"name": r.name, "id": r.structure_id, "x": r.x, "z": r.z, "distance": r.distance}
            for r in end_structs
        ],
    })
    console.print()
    _continue()


def screen_view_results(seed: int):
    console.clear()
    print_section(f"Saved Results · Seed {seed}")

    lines = format_summary(seed)
    if lines[0].startswith("No saved results"):
        console.print(f" {lines[0]}", style=THEME.warn)
    else:
        for l in lines:
            console.print(l)

    console.print()
    _continue()


def run():
    console.clear()
    console.print()
    title = Text(" Seed Analyzer", style=THEME.signal)
    console.print(title)
    console.print()

    try:
        seed, version = select_seed_version()
    except (Cancelled, KeyboardInterrupt):
        return
    gen = GenWrapper(seed, version)

    while True:
        console.clear()
        console.print()
        console.print(Text(" Seed Analyzer", style=THEME.signal))
        console.print()
        sx, sz = gen.spawn()
        print_context(f"Seed {seed}", f"Spawn X {sx}  Z {sz}")
        console.print()

        try:
            choice = _q(lambda: _select("", [
                questionary.Choice("Quick scan  ·  All dimensions", "quick_scan"),
                questionary.Choice("Search all biomes & structures near a location", "search_all"),
                questionary.Choice("Find top N closest specific structure", "find_struct"),
                questionary.Choice("Find top N closest specific biome", "find_biome"),
                questionary.Choice("Nether fortress in Soul Sand Valley", "ssv"),
                questionary.Choice("View saved results", "view_results"),
                questionary.Choice("Change seed", "change_seed"),
                questionary.Choice("Exit", "exit"),
            ]))
        except (Cancelled, KeyboardInterrupt):
            break

        if choice == "quick_scan":
            screen_quick_scan(seed, gen)
        elif choice == "search_all":
            screen_search_all(seed, gen)
        elif choice == "find_struct":
            screen_find_structure(seed, gen)
        elif choice == "find_biome":
            screen_find_biome(seed, gen)
        elif choice == "ssv":
            screen_ssv_fortress(seed, gen)
        elif choice == "view_results":
            screen_view_results(seed)
        elif choice == "change_seed":
            try:
                seed, version = select_seed_version()
                gen = GenWrapper(seed, version)
            except Cancelled:
                pass
        elif choice == "exit":
            break


if __name__ == "__main__":
    run()
