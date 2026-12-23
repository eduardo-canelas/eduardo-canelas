#!/bin/bash
# run.sh <script> args...   quiet Blender run
cd "$(dirname "$0")"; f=$1; shift
/Applications/Blender.app/Contents/MacOS/Blender -b -P $f -- "$@" 2>&1 | grep -E 'Error|error|Traceback|line [0-9]|TIMES' | grep -v Deprecation
