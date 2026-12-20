# Caldera · 24 materials

Extract the whole archive. Keep the `materials` folder next to `Caldera.blend`.

Open the scene in Blender 5.2 or later. The selected material is Rosso breccia. Select the shader ball, open Material Properties and use the material selector to switch between the numbered materials. Each one is also marked as an asset. Switch to the camera and press F12 to render. If you have no compatible GPU, choose CPU under Render Properties → Device.

Each folder contains a self-contained GLSL material pass and six 2048 × 2048 PNGs. Use sRGB for BaseColor and Non-Color for all other channels. Normal uses tangent space with +Y up. Both Normal and Height use 16-bit channels. Center displacement at 0.5 and adjust its amplitude for your physical tile size. Metallic and AO can be nearly constant on uniform surfaces. The Blender file also sets transmission for reeded glass and water, sheen for fibres and coat for wet or glazed surfaces.

The 24 materials are artistic reconstructions from one AI-generated scene. Surface parameters and depths were authored by eye. The botanical and textile surfaces describe relief on a continuous substrate. They do not include separate strands or foliage meshes.

Source code, build instructions, original environment, studio plates and animated walkthrough are available at [gokayfem/caldera](https://github.com/gokayfem/caldera).

The original material code and assets are supplied under the included MIT license to the extent rights apply. See the bundled Shader Skills and GLSL Studies notices for third-party code and references.
