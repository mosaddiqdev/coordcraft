import warnings
from cubiomespi import Structure, Dimension, Generator, find_structure_in_range
from coordcraft.models.results import StructureResult
from coordcraft.utils.constants import STRUCTURES_BY_DIM
from coordcraft.engine.helpers import cx_region


def _find_closest_one(
    gen: Generator, struct_val: int, cx: int, cz: int, max_radius_blocks: int = 50000
) -> tuple[int, int] | None:
    max_region = max_radius_blocks // 512 + 1
    rx0, rz0 = cx_region(cx), cx_region(cz)
    seen: set[tuple[int, int]] = set()
    best: tuple[int, int] | None = None
    best_dist = float("inf")

    for region_ring in range(max_region + 1):
        r = region_ring
        if best is not None and (r - 1) * 256 > best_dist:
            break
        found = find_structure_in_range(gen, struct_val, rx0 - r, rz0 - r, rx0 + r, rz0 + r)
        if not found:
            continue
        for x, z in found:
            key = (x, z)
            if key in seen:
                continue
            seen.add(key)
            dist = abs(x - cx) + abs(z - cz)
            if dist < best_dist:
                best_dist = dist
                best = (x, z)

    return best


def all_structures_near(
    gen: Generator, dim: int, cx: int, cz: int, max_radius_blocks: int = 50000
) -> list[StructureResult]:
    results: list[StructureResult] = []
    for struct_val, name in STRUCTURES_BY_DIM.get(dim, []):
        try:
            if struct_val is None:
                # Strongholds are a special case - accessed via get_stronghold_pos
                shs = gen.get_stronghold_pos(3)
                for sx, sz in shs:
                    sd = int(((sx - cx) ** 2 + (sz - cz) ** 2) ** 0.5)
                    results.append(StructureResult(
                        structure_id=None, name="Stronghold",
                        x=sx, z=sz, distance=sd
                    ))
                continue
            found = _find_closest_one(gen, struct_val, cx, cz, max_radius_blocks)
            if found:
                x, z = found
                dist = int(((x - cx) ** 2 + (z - cz) ** 2) ** 0.5)
                results.append(StructureResult(
                    structure_id=struct_val, name=name,
                    x=x, z=z, distance=dist
                ))
        except Exception as e:
            warnings.warn(f"Failed to find structure '{name}': {e}")
    return sorted(results, key=lambda r: r.distance)


def closest_structure_top_n(
    gen: Generator, struct_val: int | None, name: str,
    cx: int, cz: int, n: int = 10, max_radius_blocks: int = 100000
) -> list[StructureResult]:
    if struct_val is None:
        shs = gen.get_stronghold_pos(min(n, 3))
        results = []
        for sx, sz in shs:
            sd = int(((sx - cx) ** 2 + (sz - cz) ** 2) ** 0.5)
            results.append(StructureResult(
                structure_id=None, name="Stronghold",
                x=sx, z=sz, distance=sd
            ))
        results.sort(key=lambda r: r.distance)
        return results[:n]

    max_region = max_radius_blocks // 512 + 1
    rx0, rz0 = cx_region(cx), cx_region(cz)
    seen: set[tuple[int, int]] = set()
    results: list[StructureResult] = []

    for region_ring in range(max_region + 1):
        if len(results) >= n:
            break
        r = region_ring
        furthest_any = max((s.distance for s in results), default=0)
        if len(results) > 0 and (r - 1) * 256 > furthest_any:
            break
        found = find_structure_in_range(gen, struct_val, rx0 - r, rz0 - r, rx0 + r, rz0 + r)
        if not found:
            continue
        for x, z in found:
            key = (x, z)
            if key in seen:
                continue
            seen.add(key)
            dist = int(((x - cx) ** 2 + (z - cz) ** 2) ** 0.5)
            results.append(StructureResult(
                structure_id=struct_val, name=name,
                x=x, z=z, distance=dist
            ))

    results.sort(key=lambda r: r.distance)
    return results[:n]
