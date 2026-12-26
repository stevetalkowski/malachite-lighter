# From 47 photos to fire

**A learning experiment with Blender and Claude 5.6**

[![A green malachite table lighter with a burning flame, standing on its ashtray](media/share.jpg)](https://stevetalkowski.github.io/malachite-lighter/)

**[Open the page](https://stevetalkowski.github.io/malachite-lighter/)** for the film, the lighter in my Apple Vision Pro, every step, what went wrong, and the whole story in five minutes.

## Why

I decided to do this as a learning experiment, to test what the newest AI tools are able to do. I gave Claude 47 phone photos of my vintage Christian Dior *Gaudron Malachite* table lighter and asked for all of it: model, textures, animation, sparks, flame, a film, and a version for Apple Vision Pro. Claude built, I directed.

Now I'm offering it to the community as a chance to learn. AI is an assist here, for modeling, textures, animation and rendering. The eye and the decisions are still yours.

## Start here

| | |
|---|---|
| **[The guide](https://stevetalkowski.github.io/malachite-lighter/guide/)** | Nine parts, from the first photo to the music. Every step with its real values, and most with a way to do it by hand. |
| [`models/Dior_Lighter_and_Ashtray.blend`](models/Dior_Lighter_and_Ashtray.blend) | **The complete Blender scene** of the film, at real size: model, materials, mechanism, sparks, flame, light and all nine cameras. Press the space bar to light it. A text inside explains the rest. |
| [`guide/photo_to_texture_demo.blend`](guide/photo_to_texture_demo.blend) | Five small scenes: how a photo becomes color, a height map and a normal map. |
| [`guide/spark_and_flame_demo.blend`](guide/spark_and_flame_demo.blend) | The strike and the flame on a simple burner, ready to play. |
| [`guide/spark_and_flame.py`](guide/spark_and_flame.py) | Adds both effects to your own scene. Open it in Blender's Text Editor and press Run Script. |
| [`models/`](models) | The animated lighter as `.usdz`, with and without the ashtray, at real size. On an iPhone, iPad or Vision Pro, open them from [the page](https://stevetalkowski.github.io/malachite-lighter/#headset). Tap or pinch to light. |
| [`music/`](music) | *Avenue Montaigne*, the music of the long video, as notes (MIDI) and as the script that wrote it. |
| [`scripts/`](scripts), [`making_of/`](making_of) | How the model, the film, the Vision Pro files, the videos and the page were made. |

The three Blender files were made with Blender 5.3 and need nothing else. `spark_and_flame.py` runs on its own. The other scripts are here to read and to borrow from. They expect my original photos and files that were made along the way, which are not part of this repository, so they will not run from start to finish.

## What went wrong

The first Vision Pro file passed Apple's own checker, and then two gold rings were missing, the flame was gray, and all the china was black. A valid file is not yet a file that looks right. What was wrong, why, and what fixed it is [on the page](https://stevetalkowski.github.io/malachite-lighter/#failed), and with every test in part 8 of the guide.

## What helped the most

- Bring references: photos, movies, real sizes.
- Direct: say what is wrong, and how it should feel.
- Ask for proof: measure, compare, test.
- Go around again, one change at a time.
- Make the final decision yourself.

## Licenses and credits

- Scripts: [MIT](LICENSE).
- Guide, models, pictures, videos and music notes: [CC BY 4.0](LICENSE-media.md). Use them, change them, and name the source.
- Light: [Small Hangar 01](https://polyhaven.com/a/small_hangar_01) by Sergej Majboroda, Poly Haven, CC0.
- An independent project for learning, not affiliated with or endorsed by Christian Dior. The name, the monogram and the design of the original belong to their owners.

Directed by [Steve Talkowski](https://sketchbot.tv). Built with Claude 5.6 in Blender 5.3. Questions and your own results are welcome in the issues.
