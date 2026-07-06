from cubiomespi import BiomeID, Structure, Dimension
from coordcraft.utils.name_mapping import latest_biome_name as biome_name

OVERWORLD_BIOMES = [
    BiomeID.ocean, BiomeID.deep_ocean,
    BiomeID.warm_ocean, BiomeID.lukewarm_ocean, BiomeID.cold_ocean, BiomeID.frozen_ocean,
    BiomeID.deep_warm_ocean, BiomeID.deep_lukewarm_ocean, BiomeID.deep_cold_ocean, BiomeID.deep_frozen_ocean,
    BiomeID.river, BiomeID.frozen_river,
    BiomeID.plains, BiomeID.sunflower_plains,
    BiomeID.savanna, BiomeID.savanna_plateau, BiomeID.windswept_savanna,
    BiomeID.desert, BiomeID.badlands, BiomeID.eroded_badlands,
    BiomeID.wooded_badlands, BiomeID.badlands_plateau,
    BiomeID.forest, BiomeID.flower_forest,
    BiomeID.birch_forest, BiomeID.old_growth_birch_forest,
    BiomeID.dark_forest,
    BiomeID.jungle, BiomeID.sparse_jungle, BiomeID.bamboo_jungle,
    BiomeID.taiga, BiomeID.old_growth_pine_taiga, BiomeID.old_growth_spruce_taiga,
    BiomeID.snowy_taiga,
    BiomeID.swamp, BiomeID.mangrove_swamp,
    BiomeID.snowy_plains, BiomeID.ice_spikes,
    BiomeID.windswept_hills, BiomeID.windswept_forest, BiomeID.windswept_gravelly_hills,
    BiomeID.meadow, BiomeID.grove, BiomeID.snowy_slopes,
    BiomeID.jagged_peaks, BiomeID.frozen_peaks, BiomeID.stony_peaks,
    BiomeID.beach, BiomeID.snowy_beach, BiomeID.stony_shore,
    BiomeID.mushroom_fields,
    BiomeID.cherry_grove,
    BiomeID.dripstone_caves, BiomeID.lush_caves, BiomeID.deep_dark,
]

NETHER_BIOMES = [
    BiomeID.nether_wastes, BiomeID.soul_sand_valley,
    BiomeID.crimson_forest, BiomeID.warped_forest, BiomeID.basalt_deltas,
]

END_BIOMES = [
    BiomeID.the_end, BiomeID.small_end_islands,
    BiomeID.end_midlands, BiomeID.end_highlands, BiomeID.end_barrens,
]

BIOMES_BY_DIM = {
    Dimension.DIM_OVERWORLD: OVERWORLD_BIOMES,
    Dimension.DIM_NETHER: NETHER_BIOMES,
    Dimension.DIM_END: END_BIOMES,
}

OVERWORLD_STRUCTURES = [
    (None, "Stronghold"),
    (Structure.Village, "Village"),
    (Structure.Desert_Pyramid, "Desert Pyramid"),
    (Structure.Jungle_Temple, "Jungle Temple"),
    (Structure.Swamp_Hut, "Swamp Hut"),
    (Structure.Igloo, "Igloo"),
    (Structure.Mansion, "Woodland Mansion"),
    (Structure.Monument, "Ocean Monument"),
    (Structure.Shipwreck, "Shipwreck"),
    (Structure.Ocean_Ruin, "Ocean Ruin"),
    (Structure.Outpost, "Pillager Outpost"),
    (Structure.Ancient_City, "Ancient City"),
    (Structure.Mineshaft, "Mineshaft"),
    (Structure.Treasure, "Buried Treasure"),
    (Structure.Desert_Well, "Desert Well"),
    (Structure.Geode, "Geode"),
    (Structure.Ruined_Portal, "Ruined Portal"),
    (Structure.Trail_Ruin, "Trail Ruins"),
    (Structure.Trial_Chambers, "Trial Chambers"),
]

NETHER_STRUCTURES = [
    (Structure.Fortress, "Nether Fortress"),
    (Structure.Bastion, "Bastion Remnant"),
    (Structure.Ruined_Portal_N, "Ruined Portal (Nether)"),
]

END_STRUCTURES = [
    (Structure.End_City, "End City"),
    (Structure.End_Gateway, "End Gateway"),
]

STRUCTURES_BY_DIM = {
    Dimension.DIM_OVERWORLD: OVERWORLD_STRUCTURES,
    Dimension.DIM_NETHER: NETHER_STRUCTURES,
    Dimension.DIM_END: END_STRUCTURES,
}

DIM_LABELS = {
    Dimension.DIM_OVERWORLD: "Overworld",
    Dimension.DIM_NETHER: "Nether",
    Dimension.DIM_END: "End",
}
