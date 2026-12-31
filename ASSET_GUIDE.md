# Your first Kenshi asset · A DHN tool locker

Start with [DHN_Locker_Lesson.blend](art/Source/DHN_Locker_Lesson.blend). It's a copy of the in-game locker, split into 13 named objects. The texture is packed into the file. You can finish the exercise without changing the installed add-on.

## 1. Make a small change you can recognize

1. Open the file in Blender. Choose **File → Save As** and save a copy as `MyLocker.blend` in `art/Source`.
2. Press **Numpad 1** for the front view, or use **View → Viewpoint → Front**. Check the Outliner for **01 Case**, the two doors, vents, labels, handles and caps.
3. In Object Mode select **02 Left label**. Press **Shift+D**, then **Z**, type **-1.8** and press **Enter**. Press **F2** and name it **Second label**. You just made a double-striped maintenance locker.
4. Select **03 Right handle**, press **G**, **Z**, type **1** and press **Enter**. Orbit with the middle mouse button. Check that the new label sits on the door and the handle still protrudes.
5. Save. Keep **01 Case** at the origin. Its origin becomes the pivot when the objects are joined. For this exercise, leave the size of the case and its contact with the floor unchanged.

The original locker uses 13 boxes with 12 triangles each. One extra box should give you **168 triangles**. Moving a handle adds none.

## 2. Understand the texture

The [DHN atlas](art/Maps/DHN_Post.png) is a 4×4 sheet of surfaces. UV coordinates tell each face which patch to sample. The paint chips and vent slats are already in the texture.

For a second experiment, pick your new label, press **Tab**, then **A**, and switch to **UV Editing**. In the UV editor, display the DHN atlas. Select the UVs and move them together onto the rust-red tile at the left of the second row. Keep the islands a little inside the tile so a neighboring color won't appear along the edges at a distance. Check the result in Material Preview. Return to Object Mode before saving.

## 3. Export a practice mesh

Run these commands in a terminal. They use this computer's Blender and Kenshi IO Tools installation.

```bash
cd /path/to/DorulakExpansion
bash art/run.sh locker_lesson.py "$PWD/art/Source/MyLocker.blend"
```

The helper opens your copy, joins the visible meshes around **01 Case**, exports an OGRE mesh, then imports that mesh again and checks its size, UVs and triangle count. It writes [Practice_Locker.mesh](art/Review/Practice_Locker.mesh) and leaves the .blend and installed game files untouched. The next practice export replaces that mesh. Look for **Practice export verified** in the terminal. With the unmodified lesson file the result is 156 triangles.

For manual export, work in a separate copy. Select only the locker meshes with **01 Case** active last, join with **Ctrl+J**, then use the Kenshi OGRE object exporter. Use one UV map, a single material and four-component tangents. Leave skeletons, animations and poses disabled for this static object.

## 4. Give it a job in the game

Kenshi uses several linked records and files. Trace the installed locker through [Stationhouse.cs](tools/Stationhouse.cs) and [collisions.py](art/collisions.py).

| Piece | What it does |
| --- | --- |
| `DHN_Locker.mesh` | The visible geometry and UVs. |
| `DHN_Post.dds` | The shared texture with smaller versions for distance. Material record 23 points here. |
| `DHN_Locker.xml` | A simple collision box. It is 18 units wide, 9 deep and 22 high, centered at (0, 0, 11). The XML stores half dimensions. |
| Building part 35 | Connects the material, mesh and collision. |
| Building 34 | Gives the locker a name, Storage category, inventory size, construction cost and a link to Kenshi's general storage function. |
| Heavy Building Foundations | Its added `enable buildings` references determine when the locker appears for players. |

A change to the label needs only the visual mesh. A wider case needs a wider collision box too. If you want a second independent locker, give it a new filename, a free building ID and a free part ID. Add the building to the research list. Keep the original IDs intact so existing saves still find them. The offline project generates the FCS records, so record changes belong in the builder. A normal build copies only referenced assets from `art/Assets`. The practice file stays outside the release.

## 5. How the two-story version works

Open [DHN_Stationhouse.blend](art/Source/DHN_Stationhouse.blend). In the Outliner, use the eye toggles to hide **DHN_Hall_Shell** to see the loft. Show **DHN_Hall_Deck**, **DHN_Hall_Steps** and **DHN_Hall_Room**. Hide the deck and **DHN_Hall_Lower** to inspect the ground floor. Leave **DHN_Hall_Mask** hidden. It's a closed volume that tells the game where the interior is.

The ground floor is at Blender Z 5. The loft is at Z 59. The stair run is 108 units, rising 54. The visible steps sit over one smooth sloped collision box. A hole in the loft gives a walking character headroom. All pieces share the same origin, so exporting each in place keeps the door, floors and stairs aligned.

[workshop.json](art/workshop.json) contains the furnishing plan. Each row gives the existing building ID, floor, Blender X, Blender Y and rotation in degrees. The layout builder maps Blender (X, Y, Z) to Kenshi (X, Z, −Y). A room can refer to PAF's bench without bundling or redefining that bench.

When testing, walk in from outside, go upstairs and back, and issue a work order at the bench. Check the building again after saving and reloading. An export check can catch a missing mesh or a floor at the wrong height. Walking the route is how you catch an obstructed approach or an awkward placement on the actual terrain.
