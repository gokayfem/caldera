# Caldera

**One bathhouse. 24 materials. 144 texture maps.**

Caldera turns details from a single image into reusable surfaces. Pick the hammered copper basin, follow the sampled patch into the six maps, and turn the finished material under a different light.

[Watch the film in 1080p](https://github.com/gokayfem/caldera/releases/download/v1.0.0/Caldera-1080p.mp4) · [Get the 4K master](https://github.com/gokayfem/caldera/releases/download/v1.0.0/Caldera-4K.mp4) · [Download the offline viewer](https://github.com/gokayfem/caldera/releases/download/v1.0.0/Caldera.html) · [Get the Blender library](https://github.com/gokayfem/caldera/releases/download/v1.0.0/Caldera-Materials.zip)

[![All 24 shader balls converge on their source regions before the copper material breakdown](example/process.gif)](https://github.com/gokayfem/caldera/releases/tag/v1.0.0)

## Explore the scene

![The bathhouse with a circular portal, spring, hammered basin and timber bench](example/scene.jpg)

Open the downloaded **Caldera.html** in a current browser. It runs locally. Choose **Scene** to find a surface or **Index** to filter by material family. The arrow keys step through the library. Click a studio render to magnify it. In **Relight**, drag to orbit the mesh and use the sliders to change the light, relief or roughness. Click a map to inspect its flat texture. The interactive view uses compressed previews. The Blender library contains the full resolution PNGs.

![Caldera viewer with source positioning and all six material channels](example/viewer.jpg)

## How it works

1. **Locate a surface.** The bathhouse is an AI-generated still from Nano Banana 3. The [catalogue](source/catalog.json) records the native 10,880 × 6,120 pixel rectangles, preview coordinates and color statistics for 24 hand-selected regions. Their [unmodified crops](source/chips) are included.
2. **Separate detail from lighting.** The [GLSL sampling pass](scripts/core.glsl) compares the original crop with a low-frequency mip level, suppresses broad lighting and crossfades offset tiles to carry local variation across repeat boundaries.
3. **Author the surface.** Each [material function](scripts/forms.glsl) defines a pigment, height, roughness and metal response. A field of overlapping tool impressions shapes the copper. On the willow, two periodic strips alternate at each crossing. On the marble, pale veins interrupt the pigment with very little relief.
4. **Derive the data maps.** A [second GPU pass](scripts/relief.frag) estimates tangent normals from wrapped height gradients and approximates ambient occlusion from eight directions at six scales.
5. **Light the result.** [Blender Cycles](scripts/studio.py) renders an original grooved test sphere with a turned base and five dimples. The [WebGL viewer](web/view.js) and [film renderer](film/direct.py) use the same parametric form.

A single photograph cannot establish absolute depth, reflectance or optical properties. The maps combine real sampled detail with artistic estimates of structure, color and material response. The scene selection and shader design are manual. Moss, fern and fabric are continuous relief surfaces. Their silhouettes stay on the test mesh.

## Material library

[![All 24 named materials on the same shader ball](example/collection.jpg)](https://github.com/gokayfem/caldera/releases/download/v1.0.0/Caldera-Index.jpg)

| Download | Contents |
| --- | --- |
| [Materials](https://github.com/gokayfem/caldera/releases/download/v1.0.0/Caldera-Materials.zip) | Blender 5.2 scene, 24 material assets, 144 full-size texture maps, GLSL passes and index |
| [Studio](https://github.com/gokayfem/caldera/releases/download/v1.0.0/Caldera-Studio.zip) | Original environment PNG and 24 studio renders at 1,800 × 1,800 in 16-bit RGB |
| [Viewer](https://github.com/gokayfem/caldera/releases/download/v1.0.0/Caldera.html) | Single offline HTML file with embedded previews and 3D mesh |
| [Release](https://github.com/gokayfem/caldera/releases/tag/v1.0.0) | Both film sizes, printable index and SHA-256 checksums |

The complete [planished copper example](materials/02-hammer) ships in the repository, including the [source patch](source/chips/02-hammer.png) and all six 2K maps. Each of the other material folders includes its assembled GLSL source.

| Map | Encoding | Use |
| --- | --- | --- |
| BaseColor | RGB8, sRGB | Pigment |
| Normal | RGB16, data | Tangent space, OpenGL +Y |
| Height | Gray16, data | Displacement centered at 0.5 |
| Roughness | Gray8, data | Higher values broaden reflections |
| Metallic | Gray8, data | Exposed metal versus nonmetal |
| AO | Gray8, data | White is unoccluded |

Keep the `materials` folder beside `Caldera.blend`. Choose a numbered material in Blender's material selector. The scene also sets transmission for reeded glass and water, sheen for fibres, and a clear coat for glazed or wet surfaces. See [library notes](LIBRARY.md).

## Bake the example

The reference build used Python 3.12, a working desktop OpenGL 3.3 context and Blender 5.2 on Apple silicon. The included chips let you run the material bake offline. You need neither a model endpoint nor an API key.

```sh
git clone https://github.com/gokayfem/caldera.git
cd caldera
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/bake.py 2
```

The last command regenerates the six copper maps in `materials/02-hammer`. Run `SIZE=512 python scripts/bake.py 2` for a quick draft in `draft/`. To rebuild everything, use the following commands from the repository root.

```sh
python scripts/bake.py
python scripts/check.py
python scripts/lathe.py
LIB=1 PX=1800 SPP=72 blender -b --python-exit-code 1 -P scripts/studio.py
PX=1800 SPP=72 blender -b --python-exit-code 1 -P scripts/studio.py
```

The audit validates dimensions, bit depth and normal-vector length. Its JSON report compares opposite-edge steps with mean interior steps. The ratio can be high when a designed feature, such as the valley between glass ribs, lies on the wrap boundary. Inspect the tiled surface before interpreting the ratio.

Use `IDS=1,2,4` to limit a preview run or `AZ=38 DST=alternate` to inspect the reverse lighting. The studio uses Metal when available. Other machines can render on CPU. Headless Linux requires a working OpenGL context, for example through Xvfb and Mesa.

## Rebuild the viewer and film

You can extract the Studio and Materials archives into the checkout to use the precomputed files. Run `python scripts/lathe.py` once to generate the browser mesh. The viewer build uses Node.js and npm. The film additionally requires FFmpeg with libx264. Set `SERIF` and `MONO` to local font file paths if Baskerville and Menlo are unavailable.

```sh
npm ci --prefix web
web/node_modules/.bin/esbuild web/view.js --bundle --minify --outfile=web/app.js
python scripts/pack.py
python film/index.py
bash film/master.sh
```

The film opens on all 24 shader balls. Each one moves to the spot it came from in the bathhouse. Five close-ups follow copper, marble, willow, fern and zellige from their source regions to the lit material. Its OpenGL renderer samples the mapped surface at several times within each shutter interval. The [score](film/score.py) synthesizes the water bed, struck notes, bass and percussion. The full film uses the original scene from the Studio archive when available. A smaller preview is bundled as a fallback.

## Make your own

Use the [atlas](scripts/atlas.txt) to choose a patch and give it a unique tag. The coordinates are center X, center Y, width and height on a 1920 × 1080 preview. For the original, place the full PNG at `source/Caldera.png` and run `python scripts/sample.py`. Adapt the scale in that script for a different resolution. Add a matching `// @surface tag` section to `scripts/forms.glsl`. Return a `Surface` with sRGB pigment, height, roughness and metallic in the 0–1 range. Use integer periods for wrapping noise. Run the bake with the row number and inspect the result under a moving light.

## Credits and license

Built with [Shader Skills](https://github.com/gokayfem/shader-skills/tree/6b5b79a60355a65126fede68501b22306bfc43be), including lattice, hash and color functions. The material studies in [GLSL Studies](https://github.com/gokayfem/glsl-studies) informed the hammering, joinery and oxidation techniques. The interactive renderer uses [Three.js](https://threejs.org/).

Original code and included assets are available under [MIT](LICENSE) to the extent rights apply. Retain the notices for [Shader Skills](scripts/shader-skills-LICENSE), [GLSL Studies](scripts/glsl-studies-LICENSE) and [Three.js](web/three-LICENSE).

## Citation

If you use this repository in your work, please cite it using the BibTeX below or the [citation metadata](CITATION.cff). Please also cite any third-party work you use.

Repository maintained by [Gökay Aydoğan](https://www.researchgate.net/profile/Goekay-Aydogan-2) at [fal.ai](https://fal.ai) ([ORCID](https://orcid.org/0000-0002-2343-9433) · [gokay@fal.ai](mailto:gokay@fal.ai)).

<details>
<summary>📚 <i>BibTeX</i></summary>

```bibtex
@misc{aydogan2026caldera,
  author       = {Gökay Aydoğan},
  title        = {{Caldera}},
  year         = {2026},
  howpublished = {\url{https://github.com/gokayfem/caldera}},
  note         = {GitHub repository, fal.ai},
  url          = {https://github.com/gokayfem/caldera}
}
```

</details>
