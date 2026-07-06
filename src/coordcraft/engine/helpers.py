def cx_region(bx: int) -> int:
    return bx // 256 if bx >= 0 else (bx - 255) // 256
