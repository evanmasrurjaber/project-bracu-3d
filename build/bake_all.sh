#!/bin/bash
# Full light bake, one time of day after another (Cycles already uses every core). Usage: bake_all.sh samples preset...
cd "$(dirname "$0")"; S=$1; shift
for p in "$@"; do "../.tools/blender/blender.exe" -b --factory-startup -P bake.py -- --spp $S --only $p 2>&1 | grep --line-buffered -E "BAKE|Traceback|Error" | grep --line-buffered -v -E "CUEW|Not freed"; "../.tools/blender/blender.exe" -b --factory-startup -P maps.py -- $p 2>&1 | grep MAPS; done
