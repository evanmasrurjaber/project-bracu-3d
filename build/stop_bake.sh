#!/bin/bash
# Stops a running light calculation (also when the Windows user name contains a space)
for i in 1 2; do ps -ef | grep -E "bake_all\.sh|blender.*bake\.py" | grep -v grep | sed -E 's/^.{8} *([0-9]+).*/\1/' | while read p; do kill -9 "$p"; done; sleep 1; done; ps -ef | grep -E "blender.*bake\.py" | grep -vc grep
