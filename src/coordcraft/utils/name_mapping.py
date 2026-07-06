"""Minecraft biome and structure name history through MC 1.21.
Each entry lists names newest-first (index 0 is the current name)."""

from __future__ import annotations

BIOME_NAMES_OLD: dict[int, list[str]] = {
    0: ["Ocean"],
    1: ["Plains"],
    2: ["Desert"],
    3: ["Windswept Hills", "Mountains", "Extreme Hills"],
    4: ["Forest"],
    5: ["Taiga"],
    6: ["Swamp", "Swampland"],
    7: ["River"],
    8: ["Nether Wastes", "Hell"],
    9: ["The End", "Sky"],
    10: ["Frozen Ocean"],
    11: ["Frozen River"],
    12: ["Snowy Plains", "Snowy Tundra", "Ice Plains"],
    13: ["Snowy Mountains", "Ice Mountains"],
    14: ["Mushroom Fields", "Mushroom Island"],
    15: ["Mushroom Field Shore", "Mushroom Island Shore"],
    16: ["Beach"],
    17: ["Desert Hills"],
    18: ["Wooded Hills", "Forest Hills"],
    19: ["Taiga Hills"],
    20: ["Mountain Edge", "Extreme Hills Edge"],
    21: ["Jungle"],
    22: ["Jungle Hills"],
    23: ["Sparse Jungle", "Jungle Edge", "JungleEdge"],
    24: ["Deep Ocean"],
    25: ["Stony Shore", "Stone Shore", "Stone Beach"],
    26: ["Snowy Beach", "Cold Beach"],
    27: ["Birch Forest"],
    28: ["Birch Forest Hills"],
    29: ["Dark Forest", "Roofed Forest"],
    30: ["Snowy Taiga", "Cold Taiga"],
    31: ["Snowy Taiga Hills", "Cold Taiga Hills"],
    32: ["Old Growth Pine Taiga", "Giant Tree Taiga", "Mega Taiga"],
    33: ["Giant Tree Taiga Hills", "Mega Taiga Hills"],
    34: ["Windswept Forest", "Wooded Mountains", "Extreme Hills+"],
    35: ["Savanna"],
    36: ["Savanna Plateau"],
    37: ["Badlands", "Mesa"],
    38: ["Wooded Badlands", "Wooded Badlands Plateau", "Mesa Plateau F"],
    39: ["Badlands Plateau", "Mesa Plateau"],
    40: ["Small End Islands"],
    41: ["End Midlands"],
    42: ["End Highlands"],
    43: ["End Barrens"],
    44: ["Warm Ocean"],
    45: ["Lukewarm Ocean"],
    46: ["Cold Ocean"],
    47: ["Deep Warm Ocean"],
    48: ["Deep Lukewarm Ocean"],
    49: ["Deep Cold Ocean"],
    50: ["Deep Frozen Ocean"],
    51: ["Seasonal Forest"],
    52: ["Rainforest"],
    53: ["Shrubland"],
    127: ["The Void"],
    129: ["Sunflower Plains"],
    130: ["Desert Lakes"],
    131: ["Windswept Gravelly Hills", "Gravelly Mountains"],
    132: ["Flower Forest"],
    133: ["Taiga Mountains"],
    134: ["Swamp Hills"],
    140: ["Ice Spikes"],
    149: ["Modified Jungle"],
    151: ["Modified Jungle Edge"],
    155: ["Old Growth Birch Forest", "Tall Birch Forest"],
    156: ["Tall Birch Hills"],
    157: ["Dark Forest Hills"],
    158: ["Snowy Taiga Mountains"],
    160: ["Old Growth Spruce Taiga", "Giant Spruce Taiga"],
    161: ["Giant Spruce Taiga Hills"],
    162: ["Modified Gravelly Mountains"],
    163: ["Windswept Savanna", "Shattered Savanna"],
    164: ["Shattered Savanna Plateau"],
    165: ["Eroded Badlands"],
    166: ["Modified Wooded Badlands Plateau"],
    167: ["Modified Badlands Plateau"],
    168: ["Bamboo Jungle"],
    169: ["Bamboo Jungle Hills"],
    170: ["Soul Sand Valley"],
    171: ["Crimson Forest"],
    172: ["Warped Forest"],
    173: ["Basalt Deltas"],
    174: ["Dripstone Caves"],
    175: ["Lush Caves"],
    177: ["Meadow"],
    178: ["Grove"],
    179: ["Snowy Slopes"],
    180: ["Jagged Peaks"],
    181: ["Frozen Peaks"],
    182: ["Stony Peaks"],
    183: ["Deep Dark"],
    184: ["Mangrove Swamp"],
    185: ["Cherry Grove"],
}

STRUCTURE_NAMES_OLD: dict[int, list[str]] = {
    0: ["Village"],
    1: ["Mineshaft"],
    2: ["Stronghold"],
    3: ["Desert Pyramid"],
    4: ["Jungle Temple"],
    5: ["Swamp Hut"],
    6: ["Igloo"],
    7: ["Ocean Monument"],
    8: ["Woodland Mansion"],
    9: ["Buried Treasure"],
    10: ["Shipwreck"],
    11: ["Ocean Ruin"],
    12: ["Pillager Outpost"],
    13: ["Ancient City"],
    14: ["Geode"],
    15: ["Nether Fortress"],
    16: ["Bastion Remnant"],
    17: ["End City"],
    18: ["Nether Fossil"],
    19: ["Ruined Portal"],
    20: ["Ruined Portal (Nether)"],
    21: ["Trail Ruins"],
    22: ["Trial Chambers"],
}


def latest_biome_name(id: int) -> str:
    return BIOME_NAMES_OLD.get(id, [f"Unknown ({id})"])[0]


def all_biome_names(id: int) -> list[str]:
    return BIOME_NAMES_OLD.get(id, [])


def latest_structure_name(id: int) -> str:
    return STRUCTURE_NAMES_OLD.get(id, [f"Unknown ({id})"])[0]


def find_old_biome_name(id: int) -> str | None:
    names = BIOME_NAMES_OLD.get(id)
    if not names or len(names) < 2:
        return None
    return names[-1]


def find_old_structure_name(id: int) -> str | None:
    names = STRUCTURE_NAMES_OLD.get(id)
    if not names or len(names) < 2:
        return None
    return names[-1]
