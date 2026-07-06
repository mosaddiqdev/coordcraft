from dataclasses import dataclass
from coordcraft.utils.constants import biome_name


@dataclass
class BiomeResult:
    biome_id: int
    x: int
    z: int
    distance: int

    @property
    def name(self) -> str:
        return biome_name(self.biome_id)


@dataclass
class StructureResult:
    structure_id: int | None
    name: str
    x: int
    z: int
    distance: int

    def __post_init__(self):
        if isinstance(self.structure_id, tuple):
            self.structure_id = self.structure_id[0]


@dataclass
class SSVFortressResult:
    x: int
    z: int
    distance: int
    purity: float
