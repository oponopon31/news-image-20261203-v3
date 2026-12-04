"""main.py -- entrypoint for the make.fun news-image-20261203 bounty.

Copies the committed entry.png to the output directory. Standard library
only: no dependencies, no network.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    src = os.path.join(HERE, "entry.png")
    os.makedirs(OUT, exist_ok=True)
    shutil.copyfile(src, os.path.join(OUT, "entry.png"))


if __name__ == "__main__":
    main()
