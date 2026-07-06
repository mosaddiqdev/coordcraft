from cubiomespi import Generator, MCVersion, Dimension, get_spawn_pos


class GenWrapper:
    def __init__(self, seed: int, version: int = MCVersion.MC_1_20):
        self.seed = seed
        self.version = version
        self._cache: dict[int, Generator] = {}

    def get(self, dim: int) -> Generator:
        return self._get(dim)

    def _get(self, dim: int) -> Generator:
        if dim not in self._cache:
            self._cache[dim] = Generator(self.version, self.seed, dim)
        return self._cache[dim]

    def spawn(self) -> tuple[int, int]:
        return get_spawn_pos(self._get(Dimension.DIM_OVERWORLD))
