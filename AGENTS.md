# Varnished oak: notes for AI agents

Clear-varnished oak for Blender and Cycles, as used on modern furniture: light, honey or brown. There are no models here. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Varnished oak.blend", link=True, relative=False) as (src, dst):
    dst.materials = ['Light oak', 'Light oak end grain', 'Honey oak', 'Honey oak end grain', 'Brown oak', 'Brown oak end grain']
material = dst.materials[0]
```

## What to rely on

- **Materials:** **Light oak**, **Light oak end grain**, **Honey oak**, **Honey oak end grain**, **Brown oak**, **Brown oak end grain**.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Grain runs along U.** Boards from Wooden board already do this.
- **Optional point attributes, 0 to 1:** `wear`, `cavity`, `grime`, `damp`, `tone`.
- **Different UVs give different grain.** Two boards with the same UV position look alike, so move each one's UVs. Wooden board's Seed does that.

## Change it

The script is `wood-oak-varnished/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Look at it close up and from a few metres away.
