"""Entry for make.fun bounty: sum up 3 December 2026's world news in one image.

Copies the committed entry.png (rendered by generate.py) to /output/entry.png.
Standard library only, no network, byte-identical on every run.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/output"

os.makedirs(OUT, exist_ok=True)
shutil.copyfile(os.path.join(HERE, "entry.png"), os.path.join(OUT, "entry.png"))
