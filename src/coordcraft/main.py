import sys
import io
import contextlib
import argparse
from coordcraft import __version__


class NullWriter(io.StringIO):
    def write(self, *_):
        pass


@contextlib.contextmanager
def suppress_stderr():
    old = sys.stderr
    sys.stderr = NullWriter()
    try:
        yield
    finally:
        sys.stderr = old


def run_cli():
    from coordcraft.cli.app import run as cli_run
    try:
        with suppress_stderr():
            cli_run()
    except KeyboardInterrupt:
        print(file=sys.stderr)


def run_cmd(args):
    from cubiomespi import MCVersion, Dimension
    from coordcraft.engine.generator import GenWrapper
    from coordcraft.engine.biome_search import closest_biomes_all
    from coordcraft.engine.structure_search import all_structures_near
    from coordcraft.engine.ssv_finder import find_ssv_fortresses
    from coordcraft.utils.constants import DIM_LABELS, biome_name
    from coordcraft.utils.journal import write_entry

    dim_map = {
        "overworld": Dimension.DIM_OVERWORLD,
        "nether": Dimension.DIM_NETHER,
        "end": Dimension.DIM_END,
    }
    dim = dim_map[args.dimension]

    gen = GenWrapper(args.seed, args.mc_version)
    g = gen.get(dim)
    spawn = gen.spawn()

    print(f"Seed: {args.seed}  |  Version: {MCVersion(args.mc_version).name}  |  {DIM_LABELS[dim]}")
    print(f"Spawn: X={spawn[0]}  Z={spawn[1]}")
    print()

    cx, cz = args.x, args.z
    if cx is None:
        if dim == Dimension.DIM_NETHER:
            cx, cz = spawn[0] // 8, spawn[1] // 8
        elif dim == Dimension.DIM_END:
            cx, cz = 0, 0
        else:
            cx, cz = spawn
    print(f"Center: X={cx}  Z={cz}")
    print()

    if args.mode in ("all", "biomes"):
        biomes = closest_biomes_all(g, dim, cx, cz, radius=args.radius)
        print(f"--- Biomes ({len(biomes)}) ---")
        for r in biomes[:args.top_n]:
            print(f"  {biome_name(r.biome_id):25s}  ({r.x:6d}, {r.z:6d})  {r.distance:>7d} blocks")
        write_entry(args.seed, "find_biome", {
            "dimension": DIM_LABELS.get(dim, "Unknown"),
            "biome": "all",
            "cx": cx, "cz": cz,
            "radius": args.radius,
            "top_n": args.top_n,
        }, {
            "biomes": [{"name": r.name, "id": r.biome_id, "x": r.x, "z": r.z, "distance": r.distance} for r in biomes[:args.top_n]],
        })
        print()

    if args.mode in ("all", "structures"):
        structs = all_structures_near(g, dim, cx, cz)
        if structs:
            print(f"--- Structures ({len(structs)}) ---")
            for r in structs:
                print(f"  {r.name:25s}  ({r.x:6d}, {r.z:6d})  {r.distance:>7d} blocks")
        write_entry(args.seed, "find_structure", {
            "dimension": DIM_LABELS.get(dim, "Unknown"),
            "structure": "all",
            "cx": cx, "cz": cz,
        }, {
            "structures": [{"name": r.name, "x": r.x, "z": r.z, "distance": r.distance} for r in structs],
        })
        print()

    if args.mode in ("all", "ssv"):
        if dim != Dimension.DIM_NETHER:
            if args.mode == "ssv":
                print("SSV mode requires the Nether dimension. Use -d nether.")
                print()
        else:
            results = find_ssv_fortresses(g, cx, cz, n=args.top_n, purity_radius=args.ssv_radius)
            print(f"--- SSV Fortresses ({len(results)}) ---")
            for r in results:
                print(f"  Fortress at ({r.x:6d}, {r.z:6d})  dist={r.distance}")
            write_entry(args.seed, "ssv", {
                "cx": cx, "cz": cz,
                "top_n": args.top_n,
                "purity_radius": args.ssv_radius,
            }, {
                "fortresses": [{"x": r.x, "z": r.z, "distance": r.distance, "purity": r.purity} for r in results],
            })
            print()


def main():
    parser = argparse.ArgumentParser(
        prog="coordcraft",
        description="Find biomes, structures, and SSV-pure Nether fortresses for any Minecraft seed.",
        epilog="Examples:\n"
               "  coordcraft -s 12345 -d nether -m ssv\n"
               "  coordcraft -s 42 -d overworld -m all -r 2000 -n 5\n"
               "  coordcraft -s 99 -d overworld -m structures --x 0 --z 0\n"
               "  coordcraft                                      (interactive mode)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-V", "--version", action="version", version=f"coordcraft {__version__}")
    parser.add_argument("-s", "--seed", type=int, default=0, help="World seed (required in CLI mode)")
    parser.add_argument("--mc-version", type=int, default=26, help="MC version number (26 = 1.21)")
    parser.add_argument("-d", "--dimension", choices=["overworld", "nether", "end"], default="overworld", help="Dimension to search")
    parser.add_argument("-m", "--mode", choices=["all", "biomes", "structures", "ssv"], default="all", help="Search mode")
    parser.add_argument("--x", type=int, help="Center X block (default: spawn)")
    parser.add_argument("--z", type=int, help="Center Z block (default: spawn)")
    parser.add_argument("-r", "--radius", type=int, default=5000, help="Search radius in blocks (biomes)")
    parser.add_argument("-n", "--top-n", type=int, default=10, help="Max results to show")
    parser.add_argument("--ssv-radius", type=int, default=100, help="SSV biome purity radius")

    args = parser.parse_args()

    if len(sys.argv) == 1:
        run_cli()
        return

    if abs(args.seed) > 2**63:
        print("error: seed must be a valid 64-bit integer", file=sys.stderr)
        sys.exit(1)
    if args.radius < 1 or args.radius > 100000:
        print("error: radius must be 1–100000", file=sys.stderr)
        sys.exit(1)
    if args.top_n < 1 or args.top_n > 100:
        print("error: top-n must be 1–100", file=sys.stderr)
        sys.exit(1)
    if args.ssv_radius < 1 or args.ssv_radius > 1000:
        print("error: ssv-radius must be 1–1000", file=sys.stderr)
        sys.exit(1)

    try:
        with suppress_stderr():
            run_cmd(args)
    except KeyboardInterrupt:
        print(file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
