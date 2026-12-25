# Title film: shot plan

Format: **1920 x 1080, 30 frames per second**, 60 to 75 seconds, H.264, no spoken words. Mood: a model city at low sun, the campus the
only thing in colour. Long lenses, slow moves, shallow focus. The titles use Anek Latin and Anek Bangla.

Render in Blender with Cycles on the graphics card: 192 to 256 samples, OptiX denoising with albedo and normal passes, motion blur on
(shutter 0.5), depth of field from the camera, AgX "Medium High Contrast". Start `scene.load()` for campus, ground and city, use
`leafcards()` for the greenery, real refraction for the pools (`poolbed` and `pipe` geometry lie ready under the water), and the lamps
of `data/lamps_*.npy` as area lights at night. Lens values below are for a 36 mm wide sensor. Coordinates are metres in the campus frame.

| # | Seconds | Time | Lens | Camera from -> to | Looks at | What happens |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0 to 6 | dawn | 85 mm | (-420,-520,38) -> (-400,-505,41) | (0,-10,30) | White roofs in haze, out of focus. Focus pulls to the green wall: the first colour. |
| 2 | 6 to 10 | dawn | 300 mm | (-118,300,60) -> (-104,302,60) | tower grilles | Compressed rows of concrete fins, light creeping across them. Side slide. |
| 3 | 10 to 15 | morning | 35 mm | (18.6,-6.6,0.35) -> (18.4,-9.2,0.9) | (20.6,-60,3.6) | Rising out of the papyrus on the lake, bubblers in the foreground, ripples of light on the ceiling. |
| 4 | 15 to 19 | morning | 50 mm | straight down over (-13.5,-2), 9 m -> 13 m | painted circle | Slow turn over the painted floor while people cross it as long shadows. |
| 5 | 19 to 24 | morning | 24 mm | (-52,1,1.6) -> (-20,-2,1.6) | (20,-6,4) | Glide through the undercroft between columns, sun blades on the brick. |
| 6 | 24 to 29 | noon | 135 mm | (25.3,-150,30) -> (25.3,-150,46) | stair drums | Crane up along the stacked landings; the yellow and orange steps flash past. |
| 7 | 29 to 35 | afternoon | 28 mm drone | (-40,120,66) -> (30,20,60) | roof lawn | Over the edge of the solar roof, the lawn opens up below, people tiny on it. |
| 8 | 35 to 40 | afternoon | 200 mm | (-150,-120,70) | football field to roof | Tilt from the football game on the ground up to the lawn in the sky. |
| 9 | 40 to 47 | sunset | **220 mm**, from 1.2 km | (1112,473,146) -> (1088,515,146) | (-32,-26,45) | **The Hatirjheel arch bridge stands right behind the campus, pulled close by the long lens.** Slow side slide; focus travels from the bridge to the green wall. Little haze (1/20000 per metre), or the arches drown. For stronger compression go back along the same line, (0.869, 0.495) from the campus, and lengthen the lens. |
| 10 | 47 to 53 | dusk | 40 mm | (12.6,-78,0.5) -> (14.5,-73,1.4) | tower four | Lamps come on landing by landing, soffit turning gold (match the dusk photograph). |
| 11 | 53 to 60 | night | 85 mm | (-150,150,55) -> (-128,166,62) | north-west corner | Rows of balcony lamps, glowing solar roof, white hall lights. |
| 12 | 60 to 70 | night to dawn | 30 mm drone | (-120,-190,120) -> (-255,-370,265) | (0,0,10) | Pull back until the campus is one point of colour in a paper city. Title: BRAC University, ব্র্যাক বিশ্ববিদ্যালয়. End credit: created by evanmasrurjaber. |

Rules for every shot: one move only, eased at both ends; no two neighbouring shots with the same lens or direction; something close to the
lens in at least half of them; the horizon level except in shot 4. Cut on movement. Leave two seconds of stillness before the title.

Render time at 1080p, as a rough guide: 2,000 frames at 10 to 20 seconds each is 6 to 11 hours. Render shots 1, 3, 9 and 11 first as
single frames at full quality and get them approved before starting the whole film.
