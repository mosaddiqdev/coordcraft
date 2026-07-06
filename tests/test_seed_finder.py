from cubiomespi import Generator, MCVersion, Dimension, Structure, get_spawn_pos, find_closest_structure
import os, sys

def find_structures(seed, version=MCVersion.MC_1_20):
    gen = Generator(version, seed, Dimension.DIM_OVERWORLD)
    sx, sz = get_spawn_pos(gen)
    print(f"Seed: {seed}")
    print(f"Spawn: {sx}, {sz}")

    targets = [
        ("Village", Structure.Village),
        ("Desert Pyramid", Structure.Desert_Pyramid),
        ("Jungle Temple", Structure.Jungle_Temple),
        ("Swamp Hut", Structure.Swamp_Hut),
        ("Igloo", Structure.Igloo),
        ("Mansion", Structure.Mansion),
        ("Monument", Structure.Monument),
        ("Shipwreck", Structure.Shipwreck),
        ("Ocean Ruin", Structure.Ocean_Ruin),
        ("Pillager Outpost", Structure.Outpost),
        ("Ancient City", Structure.Ancient_City),
    ]
    for name, s in targets:
        try:
            x, z = find_closest_structure(gen, s, 0, 0, 50000)
            print(f"  {name}: ({x}, {z})")
        except:
            pass

if __name__ == "__main__":
    import sys
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 12345
    find_structures(seed)
