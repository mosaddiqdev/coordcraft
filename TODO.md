# Remaining Work

## Bugs
- [ ] M6: `_check_biome_purity` can crash if `purity_radius` ever bypasses validation (edge case with non-standard callers)
- [ ] B4: Journal file read/write not thread-safe (race condition on concurrent writes)

## Missing Features
- [ ] M1: No real tests — `tests/test_seed_finder.py` is a smoke script with `except: pass`, zero assertions
- [ ] m9: GitHub URL placeholder in `pyproject.toml` (`yourname/coordcraft`)
- [ ] m13: No README.md for new users

## Polish
- [ ] m2: End dimension forces (0,0) — intentional but could warn user
- [ ] m3: `BIOMES_BY_DIM.get(dim, OVERWORLD_BIOMES)` — silent fallback, should error on unknown dim
- [ ] m6: `suppress_stderr()` hides all stderr (cubiomespi noise + real errors); consider selective filtering
- [ ] m12: Two journal formats coexist (old timestamped + clean quick-scan) — clear separation already done via `-quick` suffix
- [ ] m14: No CI/lint/typecheck config (`ruff`, `mypy`, CI workflow)

## Documentation
- [ ] m13: README with install/usage examples
