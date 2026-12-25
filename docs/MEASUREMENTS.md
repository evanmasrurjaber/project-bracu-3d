# Campus measurements (metres)

Frame: X east, Y north, Z up, building-aligned. Origin = centre line of the middle north tower (T3) x column row 0.
Ground (plaza) z = 0. Structural grid 9.0 m. Tower centres X = -54, -27, 0, 27, 54.
Column rows Y = 9k: +45 +36 +27 +18 +9 0 -9 -18 -27 -36 -45 -54. Columns come in pairs above; single dia 1.5 below.

Pixel -> metre (original 2600 px drawings)
- site/roof plan (draw_16, draw_17): X=(px-1300)/7.722, Y=(910.4-py)/7.722
- 4th storey plan (draw_20): X=(px-1355.5)/7.722, Y=(848.7-py)/7.722
- south elevation (draw_21): 12.373 px/m, ground y=1143, T1..T5 centres px 491 + 334.06k
- sections DD/HH (draw_18, draw_19): 15.476 px/m, ground y=1276; HH: X=(px-1300)/15.476

Position on the real map: UTM46 = (E0,N0) + (-15.5, +16.0) + R(-3.5 deg)*(X,Y); E0,N0 = UTM of 23.7731N 90.4245E
(data/register_height.json). True north is 2.5 deg anticlockwise of building +Y.

## Levels
- underside of academic block 12.35; base band 12.35-14.01
- tower front panels: 14.01-18.05, 18.53-22.55, 23.02-26.16, 26.59-29.73, 30.20-33.33, 33.80-36.93, 37.40-40.54, 40.98-44.11, 44.55-47.73; parapet 48.19-49.55
- floors: 13.92 18.44 22.84 26.43 30.01 33.60 37.19 40.80 44.40; roof deck 48.9-49.5; railing top 50.4
- running track (raised oval trough): underside 52.1, deck 52.7, parapet 55.05
- canopy: beam bottom 56.65, beam top 57.2, eave 57.5, ridge 58.15, edge rail 57.2-58.2

## Academic block outline (wall lines)
- north wall Y 50.7, tower fronts to Y 55.1 (fins), tower width 10.1 (X centre +-5.05), side cheeks 0.55 thick
- west wall X -59; west green wall Y 8.6..39.9 at X -60.8 (wall) to -62.1 (fins)
- west wing south wall Y -23.7, tower fronts Y -28.1 (T1, T2)
- west wing east side X -19.0, green wall Y -14.9..-23.9
- recess wall Y -14.7 from X -19 to 19.6; T3 south tower front Y -19.2
- east wing: west green wall X 19.6 (fins to 18.7), Y -14.9..-49; south wall Y -59.9; towers T4 T5 fronts Y -64.3
- east wall X 59 north part; east green wall Y 9.3..-49 at X 61.4 (fins to 62.4)
- green wall fins every 0.90; tower front fins every 0.598 (16 fins, -4.44..+4.53)
- tower side slits: 3 pairs per storey, offsets from tower front 5.2 6.5 / 8.3 9.7 / 11.2 12.2 (angled blades)

## Bays (between towers); mullions every 0.746
South view and drone pictures with fitted cameras, plans and sections of the architects. FL0 to FL8 are the floors listed above.
- open garden floors: south A, C, D on FL2, B on FL3; north A, C on FL3, B, D on FL2
- hanging theatres, two storeys high: south A, C from FL4, B from FL5; north A, C from FL5, B from FL4, D has none
- closed fronts below the gardens: south A, D and all of the north from 12.35; south D also from 28.85 to FL6 with a second garden on top; south B and C are
  open decks on FL0 and FL1 with a panel strip and a clear glass rail
- window band of a storey (south photograph of bay D): glass from the floor to 2.80 on FL0 and FL1, from 0.10 to 2.37 higher up; deep ledges (0.42) 0.89 and
  2.37 above the floor, thin bars at 1.62, 2.80 and 3.27; sheet metal between the bands
- white units: pairs of panes 3.47-4.06 above FL0 (every sixth pane), single panes 2.84-3.23 above FL1 (every ninth), pairs behind the lowest panes from FL4 up
  (every fourth)
- creepers 1.0 wide, 2.7 in from the tower flank. South side, lower ends left and right: A 24.3 / 29.0, B 30.5 / 32.8, C 36.0 / none, D 41.0 / 40.2. North side: to the garden
  floor in A, B, C, bare fins in D; no planting boxes in the north garden of C
- theatre front: top edge in line with the bay wall, leaning out 4.3 over 9.2; from the floor -1.13 to the garden floor +0.95; per storey a solid row to +0.06, low glass to
  +0.94, tall glass to +2.46; clear top row (barrier of the garden) from +0.10 to +0.95; pane 0.771; top width .487 of the foot; side facets upright; depth 20.45
- theatre garden: planters 1.20 high, inner railing 1.05 behind the glass
- balconies on the tower flanks, the same on every storey (south D only on FL3, FL7, FL8 and the roof): front 3.86 behind the fins, band from the floor -1.16 to +0.10,
  bars every 0.166 up to +1.30 from the tower wall to 1.65, closed end to 2.35; openings in the tower wall 4.88-6.15 and 6.95-8.2 behind the fins
- lamps under the theatres 0.68 x 0.16 directly on the ceiling, 3.2 apart

## Corridors between the rooms (`halls.py`)
Concrete beams every 9 m, ribs every 1.6 m. Galleries: edge X centre +-5.95, slats from the floor -1.10 to +1.25, pale slab edge 0.48, dark ceiling at the floor above -1.08, room
walls +-8.40.
- A and C: stair shaft Y 13.8-22.6; seating steps from FL3 (Y 43.1) to FL2 (Y 34.3); broad flights FL3-4, 5-6, 7-8 rise to the south, pairs FL2-3, 4-5, 6-7 to the north.
  B is the mirror image (garden to Y -7.1, steps to Y 1.7). 24 risers a storey, treads 0.336, landing 1.7, parapets 1.17
- D: lift core +-3.8, Y -19.4..1.9; round stair, axis (40.4, -28.1), radius 2.4, FL2 to FL7 in five turns; escalators; atria Y -45..-24.5 and 9.5..26; dining rooms
  Y -43.9..-5.2 west and -28.4..-5.2 east

## Canopy (plan)
Outline: (-62.95,47.46)(59.35,47.46)(59.35,11.4)(63.3,11.4)(63.3,-61)(18,-61)(18,-16.35)(-17.55,-16.35)(-17.55,-24.3)(-59.06,-24.3)(-59.06,2)(-62.95,2)
Hole (football field): X -45.4..18, Y 2.35..28.8
14 strips, centres X = -58.4+9k, each 7.8 wide, gap 1.2; ridge along Y; cross gutters at Y 28.8, 2.4, -16, -38.3
Panels 0.97 (E-W) x 1.95 (N-S), 4 columns per slope. Stair/lift house X 37..44, Y -11..-18.6, top 59.6
Struts: at each tower an inverted V from the column feet (+-4.5) to the middle of the canopy

## Roof (levels as built, read from photographs: lawn 49.75, deck 48.40, rails 50.97, tower parapets 49.55)
Lawn X -49.3..22, Y -2.95..34.15 with a planted bed west of it to X -58.5; five concrete stair hoods beside the towers.
Canopy columns at X = tower centre +-4.5 on rows Y = -2.4+9k; spot lights at z 52.8.
Track oval: outer X 22.9..58.7, Y 35.9..-49.7; inner X 31.4..50.3, Y 30.4..-44.1. Pool X 34.4..46.4, Y about -20..-37

## Ground and lower storeys (checked against photographs of 2024 to 2026)
- storeys under the building: 0, 3.30, 6.35, 9.45; ceiling 12.35 with panels 2.4 x 1.2
- columns 1.56 m thick, funnel tops 11.25-12.0 (2.7 m wide), climbing rings every 1.14 m; planters in the lake 3.44 m square, top 1.0 m
- stair drums: 6.04 x 6.95 m with 2.15 m corners, nine steps each side and four across the back, storey 3.07 m, front landings 3.35 / 6.42 / 9.49
- halls: X -45..-4.5, Y 4.7..49.2; glass to 9.2, pale sill to 9.62, clear band with fins to 12.35; auditorium X 4.7..22.7
- brick spine: wall lines X 31.5, 37.0, 43.9; glass rooms 6.2-12.35 at X 28.5 (Y -47..-20) and X 44.3-52.4
- long side walls (aerial photo of the lake side, street photo, fourth-storey plan): blue glass from slab to slab, west X -59.05 Y -11.8..8.6,
  east X 59.05 Y 9.3..38.7; panes 0.72 and 1.08 m in turn, a wide one on every column line (period 1.8 m); three grey sunshade blades per storey,
  0.6 m deep, 0.45 / 1.30 / 2.15 m above the floor; pale solid panels 1.8 m either side of each column line in the top row, the same on every storey and both sides;
  planted boxes close the ends of the green walls on every storey
- bus ramp: X 95.5 to 54.4, down to -6.07 (section D-D), between walls at Y -67.0 / -74.3 at the gate and -63.7 / -71.4 at the foot, tunnel to X 33
- car ramps: in X 55.0-58.8, Y 0 to 27, down to -3.75; out X 62.2-66.2, Y -43.2 to -9.1, down to -4.6. All drives plain cast concrete
- main gate posts 1.17, 6.66, 15.70, 21.0 and 24.6 m from its north end (cars out, buses, cars in, walkers)
- south portal: piers X 31.1-31.9 and 36.75-37.3, front Y -65.0; garden terrace 6.35 m high between walls X 37.3 and 44.25, to Y -84
- south pool water -0.20, floor about 0.75 m lower; garden path -0.55 and -0.92, three pairs of steps X 21.1-26.7 up to 0
- sunken court X 21.7..29.45, Y -71.6..-64.0 (from the architect's photograph, camera solved with the floor plan: 1497 px focal length at 2000 px width, from
  (23.27, -76.22, 1.25)): wall 0.22 thick with its top at +0.12, bench along the inside with its front 0.62 from the outer edge (0.79 in the north) and its top
  at -0.015, floor -0.455, 6 cm shadow gap below the bench; round planter at (25.6, -67.6), seat ring radius 1.52, upper drum radius 1.07 up to +0.44; steps to
  the plaza between Y -69.1 and -66.24 at X 29.22, 29.79 and 30.36. Floor painted with petals (photograph from the roof)
- wall between the south pool and the walkway: Y -74.36..-74.0, top at +0.35
- north garden 0.75 m below the plaza; ponds at -1.2 and -1.9
- main drive: chevron-jointed bus lane between two planted islands, car loop north, lane south, covered walkway (roof 3.70) along Y -78.3
- west drive: from (-110.6, 72.4) to the passage X -91..-82.6, Y 68.7..73.3 through the green-roofed block (10.2 m high)
- gate on DIT Road: beam underside 5.3, top 9.0; brick piers each end; floodlights at both ends of each name

## Annex, canteen, field
- Annex frame: origin (33.8, 65.4), turned 3.7 degrees anticlockwise. South block 51.2 x 20 m, north block 49.2 x 19 m, eaves 10.9, ridge 13.45
- paver road 6.2 m wide from (28.6, 55) to (20.1, 172.6); slab path of 0.6 x 0.3 m slabs from (-6.1, 124.2) to the canteen gate (-22.2, 159.4)
- cricket nets on the old red court, corners (-17.2,117.7) (-25.9,119) (-32.6,94.1) (-23.4,92.5), 4.3 m high
- football field (-53.9,-32.6) (-49.6,-77.8) (-78.4,-79.8) (-80.7,-59.4) (-90.3,-59.4) (-88.8,-36.9), fence 7.4 m, four floodlights 9.4 m

## Second Hatirjheel bridge
Three pairs of concrete arches, spans 53.74 / 73.0 / 40.5 m (Structurae), centre (-1133, -646), axis from (-1066,-716) to (-1201,-577); arch heights read from photographs.

## North garden (videos of September and October 2026, overhead photo, architects' plan)
- promenade in front of the halls: washed concrete with red brick bands, Y 49.6-58.05; six shallow steps down to the garden at -0.75
- water: west pond -1.20, round pond -1.90
- walkway: grey pavers, 3.2 m wide, over (-31.5, 70) (-20, 88) (-12.3, 99.4) (-2.7, 113.4) (9.5, 118.9) to the annex road at Y 119.3, with a
  1.84 m path beside it that turns off round the pond; the canteen's slab path starts at (-4.4, 115.1)

## Chiller block (photo from the roof, overhead photo)
- walls X -83.4..-71.9, Y 28.5..58.3, deck 4.6, coping 7.6; green-roofed block beside it 10.55
- four cooling towers 6.3 x 3.84 x 4.35 m, centres X -75.95, Y 54.3 / 48.6 / 39.4 / 32.9, fans 3.3 m; red flue at (-79.7, 46.4)

## Under the campus (ground plan of the RIBA award page, calibrated on 29 columns, about 5 cm; photographs and event videos)

Campus frame, metres. Storeys at 0, 3.30, 6.35, 9.45, ceiling 12.35.

- Brickwork: every storey ends in a flush concrete band 31 cm high (top at 3.30, 6.35, 9.45). Below it eight rows of upright bricks 25 cm high, one above the other, 12.3 cm apart, with one flat course between the rows, two flat courses at the foot, one under the band. Pale mortar. Pierced strips: four slots 5 cm wide in each row, not in the top row.
- Hall fronts: dark brown fins 24 cm wide and 1.15 m deep every 1.95 m, from X -44.05 to -32.35 and from -21.20 to -5.60, front Y 4.45, glass and double doors Y 5.60, up to 9.2 m, then a pale ledge and a smooth dark red panel to the ceiling. North side the same at Y 49.4 and 48.3, clear glass above the ledge. The ground plan draws a double door in every bay (6 west, 8 east); the finished building has fewer (told by Evan Masrur Jaber). Which bays are doors is a guess until a photograph shows it: `DOORS` in `build/under.py`.
- Auditorium front, X 4.85 to 22.25, Y 4.45: nine doors 1.93 m wide that turn on pivots at X 5.85, 7.75, 9.70, 11.60, 13.55, 15.45, 17.40, 19.30, 21.25. Glossy dark red boards 17.5 cm wide in lengths of 1.22 and 2.44 m, joints staggered, pale joint lines, up to 6.05 m; ribbed grey cladding above. A recessed pull beside each door from 0.7 to 2.4 m.
- Open staircases round the columns at (-27, 9), (0, 9), (27, 9): front flight Y 6.0 to 8.1, back flight Y 9.75 to 11.85, eleven risers each, treads 29 cm, X +-1.45 m; both flights with a concrete parapet 1.1 m above the steps and a stepped underside 45 cm below them. Storey landing east at 27, west at -27 and 0. Side walls of brick up to the ceiling, from Y 4.45 to 11.9.
- Spine, west edge X 31.20 to 31.85: one pier 3.6 m long at every column (9k-1.85 to 9k+1.75), pierced at both ends, openings 5.4 m, deck edge 31 cm with a beam 44 cm high set back below it, railings of upright bars 11 cm apart, 1.1 m high. On the first floor every second opening from Y -1.85 to -7.25 on has a balcony 1.2 m deep that reaches 80 cm past the opening on both sides.
- Spine walls X 36.75 to 37.35 and 43.65 to 44.35: long pierced fields, doors, passages at Y 19.8 to 21.6, -18.0 to -21.7 and -30.3 to -34.3; escalators X 37.7 to 39.3 and 41.8 to 43.4 from Y -56 to 6.35 m high at Y -44.5.
- Paving: thin bricks 5.5 by 25 cm side by side, a wide pale joint every 25 cm along X.
