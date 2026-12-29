"""Creates the Film 01 folder tree. Existing files are never touched.   python setup_film01.py D:\\OfflineAIStudio\\Film_01"""
import sys, pathlib
TREE = """characters/hero characters/heroine characters/villain characters/sidekick characters/henchmen rigs/retarget_presets
environments/env_rooftop_city environments/env_villain_base environments/env_emotional_sunset_rain environments/env_comedy_hangout
scenes/sc01_intro_hangout scenes/sc02_villain_threat scenes/sc03_combat_rooftop scenes/sc04_emotional_climax scenes/sc05_resolution
audio/dialogue audio/foley_sfx audio/score final_export/segments final_export/master_stitched""".split()
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'Film_01')
for t in TREE: (root / t).mkdir(parents=True, exist_ok=True)
print(len(TREE), 'folders ready in', root.resolve())
