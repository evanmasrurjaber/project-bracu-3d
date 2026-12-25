# Title film: shot plan

Format: **1920 x 1080, 30 frames per second**, about 65 seconds, H.264, no spoken words. Mood: a model city at low sun, the campus the
only thing in colour. Long lenses, slow moves, shallow focus. The titles use Anek Latin and Anek Bangla.

Render in Blender with Cycles on the graphics card: 192 to 256 samples, OptiX denoising with albedo and normal passes, motion blur on
(shutter 0.5), depth of field from the camera, AgX "Medium High Contrast". Start `scene.load()` for campus, ground and city, use
`leafcards()` for the greenery, real refraction for the pools (`poolbed` and `pipe` geometry lie ready under the water), and the lamps
of `data/lamps_*.npy` as area lights at night. Lens values below are for a 36 mm wide sensor. Coordinates are metres in the campus frame.

| # | Time | Shot | Words in the scene |
| --- | --- | --- | --- |
| 0 | morning | Very long lens over the white city, crane up. Fades in from black. | **BRAC UNIVERSITY** rises from behind the solar roof, 25 m high, the roof edge covers its feet. |
| 1 | morning | Straight down on the whole site like a plan: towers, roof lawn, ponds, annex and its open ground, slowly turning. | |
| 2 | morning | Lying on the ground beside the creeper wall, looking straight up. | |
| 3 | morning | One flight: over the rooftops, down the facade and under the campus, slower and slower, so that the plaza can be seen. | |
| 4 | afternoon | Along the lake and the row of columns, rising. | |
| 5 | afternoon | Straight down on the painted circle, turning. | |
| 6 | afternoon | Backwards away from the hall front. | |
| 7 | afternoon | One long drone move: up from the pond walkway, the whole north side, round to the annex and down over its open ground. | |
| 8 | afternoon | The open ground of the annex at eye level, people on the lawn. | |
| 9 | afternoon | Over the edge of the solar roof to the rooftop lawn. | |
| 10 | afternoon | Campus and annex together from the north-east, wide. | |
| 11 | sunset | From 1.2 km away with a 220 mm lens: the Hatirjheel arch bridge stands right behind the campus. Focus travels from the bridge to the green wall. | **MERUL BADDA, DHAKA** rises between campus and bridge. |
| 12 | sunset to night | Time lapse inside one wide shot with campus and annex: the light goes, the lamps come on. | |
| 13 | night | Low over the black water of the lake. | |
| 14 | night | Pulling back until the campus is one point of colour in a paper city. | **ব্র্যাক বিশ্ববিদ্যালয়** rises behind the roof, the credit stands on the white houses in front. |

Rules: the words are real surfaces in the scene (`TITLES` in `web/src/film.js`), so buildings, columns and leaves cover them and the lakes mirror them; each one follows an
edge of the building. Only the name, the place and the credit are written, no theme words. Most shots are wide and last about four seconds, two long moves nine. One move per shot. Every shot starts and ends softly and blends into the next one for .8 to 1.1 seconds (`x`), black only at the beginning and the end. In the recorded film both shots go on moving while they blend; the viewer blends the last picture of the old shot. Two neighbouring shots never share lens, height or direction. Picture 2.35 : 1.

All shots, paths and words are in `web/src/film.js`; the viewer (Play film) and `tools/record.mjs` both read that file. For a quick preview to judge shots and timing:
`SIZE=1280x720 node tools/record.mjs film film-frames 4`, then `tools/encode_film.py` with `preview` at the end. `AT=0,90,200` records only those frames. `ex` in a shot brightens it on top of the automatic exposure.

Render time at 1080p, as a rough guide: 2,000 frames at 10 to 20 seconds each is 6 to 11 hours. Render shots 1, 3, 9 and 11 first as
single frames at full quality and get them approved before starting the whole film.
