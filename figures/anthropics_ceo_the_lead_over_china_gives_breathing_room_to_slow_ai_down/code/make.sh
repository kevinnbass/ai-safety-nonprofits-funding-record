#!/bin/sh
# Draws the picture again from out/SPEC.json and the saved page. The page's photograph was made by:
# shoot.py out/papers/amodei_pace.html https://darioamodei.com/post/we-must-pace-the-frontier --width 475 --tall 30000
cd "$(dirname "$0")/.." && nice -n 19 python3 program/draw.py out && nice -n 19 python3 program/check.py out
