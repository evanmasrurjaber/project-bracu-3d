# Handover guide

Written for the person or agent who takes the model further on a stronger computer.

## 1. Set up (Windows, about 15 minutes)

| Tool | Version used | Where |
| --- | --- | --- |
| Blender (portable zip) | 5.2.6 | unpack to `.tools/blender` so that `.tools/blender/blender.exe` exists |
| Node.js | 20 or newer | system wide |
| Python packages for Blender's Python | numpy (included), `shapely` | `.tools\blender\5.2\python\bin\python.exe -m pip install --target .tools\pylib shapely` |
| Packing tools | `sharp` | `mkdir .tools\node`, `cd .tools\node`, `npm init -y`, `npm install sharp` |
| Viewer | three, meshoptimizer, vite | `cd web`, `npm install` |

`.tools/` and `reference/` are ignored by git. On another system adjust the paths at the top of `build/bake_all.sh`.
In the commands below, `PY` is `../.tools/blender/5.2/python/bin/python.exe -X utf8`, run from `build/`.

## 2. Pipeline

```
PY campus.py        main building            -> data/campus.npz, campus_leaf.npz, lamps_campus.npy   (uses roof.py, halls.py)
PY site_ground.py   everything on the ground -> data/ground.npz, ground_leaf.npz, lamps_ground.npy, jets.npy   (uses under.py, annex.py, plants.py)
PY city.py          the white city           -> data/city_mesh.npz                                   (from data/city*.json|npz)
./bake_all.sh 96 afternoon night sunset morning     light for every corner, leaf and the ground (Cycles)
PY pack.py          -> data/pack
node encode.mjs geo   ;   node encode.mjs maps   ;   node encode.mjs pics     -> web/public/data, split in the order a visitor needs it
node ../tools/mirrors.mjs     with the viewer running: what each group of panes mirrors (20 places, four times of day, about 20 s) -> mirror_*.webp
PY walk.py          where visitors can walk and how high the floor is
PY fly.py           what is solid, in 2.5 m cells: the viewer plans its flights between places through the free ones
PY check_floor.py   looks for gaps in the campus floor; run it after every change of the ground
blender -b --factory-startup -P leaf_atlas.py -- ../data/tex      the leaf pictures of climbers and shrubs (leaf_color.png, leaf_normal.png); once, and after every change of the leaves
blender -b --factory-startup -P tree_atlas.py -- <full path of data/tex> 2048      the leaf pictures of the trees (tree_color.png, tree_normal.png); the same
cd ../web && npm run build                              -> web/dist, a folder that any web server can host
```

After a small change in one place the light can be recalculated there alone, in about a minute: `rebake.py` keeps the light of every corner that did not
move. Copy the files it names into `data/bake/prev` before the change, then run it once for each time of day, followed by `maps.py`, `pack.py` and `encode.mjs`.
It refuses when the plants changed, because then the random numbers shifted for the whole campus.

The light is calculated on the graphics card if Blender finds one (OptiX, HIP, Metal, oneAPI, CUDA; `CYCLES_CPU=1` forces the processor): all four times of day in
six minutes on an RTX 3060. Every time of day needs its own Blender process, as `bake_all.sh` does it. `bake.py -- --nomaps` leaves the ground pictures out, for a quick test.

What the browser loads (`web/src/data.js`): first `campus.bin`, `city.bin`, the light of one time of day and the colour pictures, about 14 MB, enough for the
first picture; then the climbing plants, the fine relief of the surfaces and the light of the other three times of day (`rest()` in `main.js`). Trees are stored
as a few models and a planting list, and the browser puts the copies together (`trees.js`), so more trees of the same kinds cost almost nothing to load. New
detail that is not needed from the air belongs into the later part. `node tools/load-test.mjs 1 - - web/site` shows what a visitor with 1 MB per second sees.

The campus is online at https://bracu3d.pages.dev/ (Cloudflare Pages, project `bracu3d`, in the owner's Cloudflare account; it has a server in Dhaka and is
much faster there than GitHub). A push does not change that page. Once a new version is checked, publish it from a computer whose owner has signed in with
`npx wrangler login`:

```
cd web && npm run build:site && npx wrangler pages deploy site --project-name bracu3d --branch main
```

No file may be larger than 25 MB there. `web/public/_headers` lets browsers keep the model files; their addresses change with every version. The first address
on GitHub only forwards (`.github/moved`).

`campus.py` and `site_ground.py` take two seconds, so change, run, look, repeat. For a quick look without the viewer:

```
blender -b --factory-startup -P scene.py -- --cam aerial --out look.jpg --w 1200 --spp 16 --light day --az 200 --el 50
```

## 3. Coordinate system

Metres. X points east, Y north (along the building, 3.5 degrees off true north), Z up. The origin is the middle north tower on the first column
row, at plaza level. Towers stand at X = -54, -27, 0, 27, 54. The structural grid is 9 m. `ll2xy()` in `city_data.py` converts
latitude and longitude. Drawing and photo scales are in `docs/MEASUREMENTS.md`.

| File | Contains |
| --- | --- |
| `geom.py` | small geometry kit: boxes, beams, prisms, cylinders, strips |
| `campus.py` | towers, bays, hanging theatres, curtain walls, solar canopy, lamps in the building |
| `halls.py` | the corridors between the blocks: galleries, stairs, beams, dining rooms, everything seen through the open bays |
| `roof.py` | lawn, terraces, planters, stair hoods, track, pool (drawn 0.25 m too high, `campus.py` lowers it) |
| `site_ground.py` | columns, stair drums, brick portal, lakes, paths, gates, drives, planting, night lamps |
| `under.py` | the space under the campus: hall fronts, auditorium doors, open staircases, the brick spine with decks, passages and escalators |
| `annex.py` | Annex Building, canteen, nets, sheds, north lawn, football field, south wood |
| `plants.py`, `flora.py`, `leaf_atlas.py`, `tree_atlas.py` | leaf-by-leaf garden plants; trees grown branch by branch, one way of growing for each kind; the leaf pictures of climbers and of trees |
| `city_data.py`, `city.py` | the white city, streets, the Hatirjheel arch bridge |
| `bake.py`, `calm.py`, `maps.py`, `light.json` | light calculation, noise removal, ground light pictures, the four times of day |
| `pose.py`, `croppose.py` | find the camera of a photograph and render the model from exactly there |
| `web/src/shaders.js`, `engine.js` | materials (`CAMPUS` table: colour, roughness, pattern number), water, night windows, picture finishing |
| `web/src/main.js`, `life.js`, `camera.js`, `path.js` | places, labels, film shots; people, cars and buses; controls; flights through open air |
| `web/src/grass.js` | blades of grass close to the camera and the picture of them that the lawns farther away use; how worn, dry and high a lawn is stands in `LAWN` in `shaders.js` |
| `web/src/traffic.js`, `trees.js` | lanes and distances of cars and buses (test: `node tools/traffic-test.mjs`); copies of the tree models |
| `tools/sheet.mjs` | many viewer pictures on one sheet, the quickest way to check a change from all sides |

## 4. What to improve next, in this order

The owner's priority is realism, not resolution: surfaces and details that look real at normal screen sizes. Judge every step by a side-by-side
with a photograph. Decided: no 2K or 4K textures and no output above 1080p. They cost budget, memory and loading time without looking more real.
Spend the effort on surfaces, light and details instead.

1. **Compare again.** Take or collect new photographs, fit their cameras with `pose.py`, render with `scene.py --poses` and correct what differs.
   Corners that no available photograph showed clearly: the space under the raised running track, the roof lights on the east side of the deck,
   the east service yard, the inside of the halls, the back of the Annex Building, the basement and the two car ramps (built from the plan: the
   inner one is taken as the way in, the outer one as the way out), and the finished surface of the bend between the ponds and the Annex
   (bare earth in October 2026 with grey pavers stacked beside it, so built in grey pavers).
2. **Planting.** Trees and plants cover so much of the campus that they decide how real it looks; the owner asked for this one in particular.
   Work species by species: name each kind from close-up photographs, put it where it really grows, and build its true leaf, branching and bark.
   On campus so far: hanging creepers on the green walls and tower balconies, white ginger, canna and heliconia beds, papyrus and thalia in the
   lakes, water lilies, bamboo, frangipani in the sunken court, coconut palms, bananas, young street trees along the Annex road. Then make them
   grow like living plants: gaps, dead leaves and longer strands in the green walls, uneven beds, leaves of different age and size, bare soil and
   fallen leaves under them, light shining through thin leaves, a little wind. The code is in `flora.py` (trees), `plants.py` (garden plants),
   `leaf_atlas.py` (leaf pictures) and the functions `leaves()`, `hang()` and `vines()`. Real shapes matter more than more leaves. The viewer thins
   leaves by distance (`draw()` in `engine.js`); raise the factor 46 on strong graphics cards.
3. **Materials.** This is where most of the realism is still to be won. Rain streaks under sills and copings, moss and dust in corners, worn and
   chipped edges, patched concrete, paving that differs from stone to stone, real leaf shapes and bark. Base them on close-up photographs that
   you took yourself; the generated textures in `build/textures.py` are stand-ins. Then finer details: window frames and handles, railings,
   joints, drains, signs, furniture, and better people, cars and buses.
4. **Interiors** visible through the glass: lit rooms are painted by the shader at present; model the first metres of the halls and galleries.
5. **Finer light.** Raise the samples (`bake_all.sh 512 ...`). Halve the cell size in `G.build(3.2)` and `G.build(3.0)` for sharper contact shadows.
6. **Viewer.** On strong cards: ray-traced reflections. Shadows of the still picture are true already: every sample uses another point of the sun's disc
   (`shadows(1, off)` in `engine.js`, only where the computer draws fast enough).
7. **The title film**, see `docs/FILM.md`.

## 5. Things that cost time before

- Two faces on one plane turn black in the light calculation.
- A surface turned the wrong way catches light from the wrong side. Open the viewer with `?faces` in the address: such surfaces glow red (single
  sheets like the sports nets do so from behind, which is fine).
- Light samples between a wall and a strip a few centimetres in front of it are dark; `bake.py` marks them and `calm.py` fills them from
  their neighbours. Keep `data/bake/trapped.npy` out of the way when geometry changes (it is rebuilt when the number of corners changes).
- One Blender process per time of day; memory is not returned between bakes.
- `three.js` needs geometry and light from the same run. If the ground is black or colours are scrambled, pack and encode again.
- Blender calculates the light of one time of day per run. A second one in the same process comes out black.
- Leaves are boards in the light calculation. With every card as a solid board the inside of a tree goes black, so `bake.py` uses half of the crown
  cards (70 percent of the creepers) and lets them pass light on (`leafy()` in `scene.py`). Check plants that stand in the shade after every change of
  the number or size of leaves.
- Many small lamps at night leave single dark and bright corners. `SOFT` in `calm.py` blends them in the corridors, and `turn()` in `pack.py` lays the
  shared edge of the two triangles of a quad where the light differs less; without it pools of light get diagonal stripes.
- A test camera inside a closed lecture theatre shows black walls. That is no fault of the model: nobody can stand there.
- Surfaces marked `g: 1` in `engine.js` take their light from the overhead map at 3 cm above the ground. Anything lower or higher (benches, walls, sunken floors)
  needs a material without it, or it gets dark smears.
- Map data fetched again from OpenStreetMap brings e-mail addresses and telephone numbers with it (`email`, `phone`, `fax`, `contact:*`). Remove those
  tags before a commit; the model does not use them.

## 6. Sources

Looked at and measured, never copied into the project. Keep it that way: no photograph, drawing or video frame made by others goes into the repository.

- Drawings, plans and photographs: [RIBA](https://www.riba.org/explore/awards/international-awards/international-regional-awards/asia-pacific-awards/2025/brac-university/),
  [WOHA](https://woha.net/project/brac-university/), [Holcim Foundation](https://www.holcimfoundation.org/news/2024/brac-university-unveils-sustainable-campus)
- Articles with photographs: [The Business Standard](https://www.tbsnews.net/features/habitat/towering-legacy-brac-universitys-vertical-campus-1089721),
  [Ceramic Bangladesh](https://ceramicbangladesh.com/brac-universitys-new-eco-friendly-campus-a-blend-of-nature-and-innovation/),
  [The Daily Ittefaq](https://en.ittefaq.com.bd/7038/the-new-brac-university-building-a-place-of)
- Newest walks round the grounds: [September 2026](https://www.youtube.com/watch?v=MPqgxrd22tU) (from 18:58: past the ponds to the Annex),
  [October 2026](https://www.youtube.com/watch?v=TD_Q7nXn4us) (Annex road to the canteen). More campus videos on YouTube: TNK8PI9G4fE, LlBoO2rPCeM,
  fLgV7V2qOpo, SRwSrGVyvzA, qLjXACB1DbU, YptkyD34NdA, Ca5x3YIxoFI, vsuK-5F1a3E, Xlkb5C-8_JA, DKY41U7XR2w
- Visitors' photographs on Google Maps; the second Hatirjheel bridge on [Structurae](https://structurae.net/en/structures/hatirjheel-second-bridge) and Wikimedia Commons

Worth getting: BRAC University's own archive (dspace.bracu.ac.bd) holds the architects' detail drawings behind a university login. They may be viewed,
not passed on. Most useful items: 5c4be994-84c0-4958-95ab-d9344a7c6a82 (roof storey part plans, upper roof, roof details),
34de6d00-1df1-4965-a166-ef85ab2d4b3a (as-built coordination drawings of the roof), 6c9348c9-259d-4b5f-889c-d55e61e08dbe (roof frames, amphitheatre),
906026b7-2933-423b-b908-4019363fb404 and 26762963-c243-4e28-8050-3fba8d9363fb.
