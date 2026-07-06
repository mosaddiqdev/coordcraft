from cubiomespi import BiomeID, Generator, get_biome_at
from coordcraft.models.results import BiomeResult
from coordcraft.utils.constants import BIOMES_BY_DIM


def closest_biomes_all(
    gen: Generator, dim: int, cx: int, cz: int,
    radius: int = 5000, step: int = 16
) -> list[BiomeResult]:
    targets = set(BIOMES_BY_DIM.get(dim, []))
    found: dict[int, BiomeResult] = {}
    stop_at = radius // step

    for ring in range(stop_at + 1):
        r = ring * step
        edges = []

        if ring == 0:
            edges.append((cx, cz))
        else:
            for dx in range(-r, r + 1, step):
                edges.append((cx + dx, cz - r))
                edges.append((cx + dx, cz + r))
            for dz in range(-r + step, r, step):
                edges.append((cx - r, cz + dz))
                edges.append((cx + r, cz + dz))

        for x, z in edges:
            if not targets:
                break
            biome = get_biome_at(gen, x, 64, z)
            if biome in targets and biome not in found:
                dist = int(((x - cx) ** 2 + (z - cz) ** 2) ** 0.5)
                found[biome] = BiomeResult(
                    biome_id=biome, x=x, z=z, distance=dist
                )
                targets.remove(biome)

        if not targets:
            break

    return sorted(found.values(), key=lambda r: r.distance)


def closest_specific_biome_top_n(
    gen: Generator, target: int, cx: int, cz: int,
    n: int = 10, max_radius: int = 50000, step: int = 16
) -> list[BiomeResult]:
    results: list[BiomeResult] = []
    stop_at = max_radius // step

    for ring in range(stop_at + 1):
        r = ring * step
        edges = []

        if ring == 0:
            edges.append((cx, cz))
        else:
            for dx in range(-r, r + 1, step):
                edges.append((cx + dx, cz - r))
                edges.append((cx + dx, cz + r))
            for dz in range(-r + step, r, step):
                edges.append((cx - r, cz + dz))
                edges.append((cx + r, cz + dz))

        for x, z in edges:
            biome = get_biome_at(gen, x, 64, z)
            if biome == target:
                dist = int(((x - cx) ** 2 + (z - cz) ** 2) ** 0.5)
                results.append(BiomeResult(
                    biome_id=target, x=x, z=z, distance=dist
                ))

        if len(results) >= n:
            break

    return sorted(results, key=lambda r: r.distance)[:n]
