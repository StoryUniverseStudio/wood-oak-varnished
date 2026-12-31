# Varnished oak

Clear-varnished oak for Blender and Cycles, as used on modern furniture: light, honey or brown.

This repository has materials only, with no models.

![Pairs of light, honey and brown oak boards](images/preview.jpg)

## Files

| File | Textures |
|---|---|
| `Varnished oak.blend` | None. It works at any distance |

## How to use it

1. Link or append the material you want:

| Material | For |
|---|---|
| **Light oak** | Pale school and office furniture |
| **Honey oak** | Warmer, orange oak |
| **Brown oak** | Dark stained oak |
| **Light oak end grain**, and the same for honey and brown | The cut ends of boards |

2. Your model needs a UV map called `UVMap`, where 1 unit is 1 metre. The grain runs along U.

Each board is cut from an imaginary log, so growth rings make the grain and no two boards match. For bare or old oak, use [Oak wood](https://github.com/StoryUniverseStudio/wood-oak).

![Close-up of brown oak](images/close-up.jpg)

### Optional: wear and dirt

If your model has these point attributes, from 0 to 1, the material responds to them.

| Attribute | Shows |
|---|---|
| `wear` | Dull places where the varnish has rubbed through |
| `cavity`, `grime` | Dirt in hollows, or spread out |
| `damp` | Darker, wet wood |
| `tone` | Lighter below 0.5 and darker above |

**To change it,** append the material and change the settings on its **Varnished oak** node: three wood colours, ring width, contrast, shine, scuffs and yellowing.

Made and tested in Blender 5.3 with Cycles. Older versions haven't been tested.

## Where the look comes from

It was made by eye, from general knowledge of oak furniture with a clear finish. It isn't a copy of any particular piece.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. Nothing here uses any image files.

The boards in the pictures are [Wooden board](https://github.com/StoryUniverseStudio/wooden-board).

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.0.1:** the script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The materials are the same
- **1.0.0:** first version
