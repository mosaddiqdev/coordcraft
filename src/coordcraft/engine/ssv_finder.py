from cubiomespi import Structure, Generator, BiomeID, get_biome_at, find_structure_in_range
from coordcraft.models.results import SSVFortressResult
from coordcraft.engine.helpers import cx_region

SOUL_SAND_VALLEY = BiomeID.soul_sand_valley


def _check_biome_purity(
    gen: Generator, fx: int, fz: int, purity_radius: int, step: int = 16
) -> float:
    total = 0
    ssv = 0
    for dx in range(-purity_radius, purity_radius + 1, step):
        for dz in range(-purity_radius, purity_radius + 1, step):
            total += 1
            biome = get_biome_at(gen, fx + dx, 64, fz + dz)
            if biome == SOUL_SAND_VALLEY:
                ssv += 1
    return (ssv / total * 100) if total > 0 else 0.0


def find_ssv_fortresses(
    gen: Generator, cx: int, cz: int,
    purity_radius: int = 100, n: int = 5,
    search_radius_blocks: int = 20000
) -> list[SSVFortressResult]:
    max_region = min(search_radius_blocks // 512 + 1, 10)
    rx0, rz0 = cx_region(cx), cx_region(cz)
    seen = set()
    results: list[SSVFortressResult] = []

    for region_ring in range(max_region + 1):
        ring = region_ring
        pure = [res for res in results if res.purity == 100.0]
        if len(pure) >= n and (ring - 1) * 256 > pure[n - 1].distance:
            break

        found = find_structure_in_range(gen, Structure.Fortress, rx0 - ring, rz0 - ring, rx0 + ring, rz0 + ring)
        if not found:
            continue

        for x, z in found:
            key = (x, z)
            if key in seen:
                continue
            seen.add(key)
            dist = int(((x - cx) ** 2 + (z - cz) ** 2) ** 0.5)
            if dist > search_radius_blocks:
                continue

            purity = _check_biome_purity(gen, x, z, purity_radius)
            results.append(SSVFortressResult(
                x=x, z=z, distance=dist, purity=purity
            ))

    results.sort(key=lambda r: r.distance)
    return [r for r in results if r.purity == 100.0][:n]
