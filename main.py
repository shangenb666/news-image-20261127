"""Publish the news-image-20261127 entry: one image summing up the world
news of 27 November 2026 ($100 in USDC).

The poster is news.png, a 1024x1024 editorial image drawn for this
bounty: the date across the top, one illustrated panel per story. It
is a 256-colour quantized PNG of 419,090 bytes, comfortably under the
gate's 1 MiB cap. This program's whole job is to place that artwork
in the output directory as entry.png, byte for byte, after checking
it is really a PNG of an acceptable size.

The four panels, each checked against reporting from 26-27 November
2026 before the image was drawn (sources are listed in README.md):

* TRUMP TELLS PUTIN: PULL BACK -- Trump says he asked Putin to pull
  back military aggression in Europe, while Zelensky tells the BBC
  the US is too focused on the Middle East and is not pushing Russia
  hard enough.
* EBOLA PASSES 12,000 CASES -- the DR Congo Ebola outbreak passes
  12,000 confirmed cases and nearly 6,000 deaths, as fighting in
  Ituri province forces aid workers out of the affected areas.
* CAIRO TANKER CRASH KILLS 31 -- a fuel tanker overturns and catches
  fire on Cairo's Ring Road, killing 31 people and burning 27
  vehicles; the driver is detained while the investigation continues.
* THANKSGIVING STORM HITS U.S. -- a major storm brings flooding and
  flight delays across the US on Thanksgiving Day, and Macy's
  postpones its 100th Thanksgiving Day Parade in New York to
  Saturday, 28 November, its first ever weather postponement.

The harness runs the program twice with no network and both runs
must produce identical bytes, so the transfer is a plain streaming
copy in fixed-size blocks: no timestamps, no randomness, nothing
that can differ between runs. After copying, the program confirms
the published file is exactly the artwork's size, so a short write
cannot slip through unnoticed.

Run it by hand with:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

With no MAKEFUN_OUTPUT_DIR set it writes to /output, the directory
the grader provides. The output directory itself is never touched;
only the file the program creates is set to mode 0644, so the grader
can read it.
"""

import os

BLOCK = 65536
MAX_BYTES = 1048576  # the gate accepts at most 1 MiB
PNG_MAGIC = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])

# The poster's four panels, one story each:
#   Trump telling Putin to pull back, as Zelensky says the US is too
#   focused on the Middle East,
#   the DR Congo Ebola outbreak passing 12,000 confirmed cases,
#   the Cairo fuel tanker crash that killed 31 people,
#   and the Thanksgiving storm disrupting US travel and postponing
#   Macy's 100th parade.


def find_artwork():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "news.png")


def output_paths():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return folder, os.path.join(folder, "entry.png")


def validate_artwork(path):
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise SystemExit("news.png is over the 1 MiB limit: %d bytes" % size)
    with open(path, "rb") as handle:
        if handle.read(len(PNG_MAGIC)) != PNG_MAGIC:
            raise SystemExit("news.png is not a PNG file")
    return size


def publish():
    """Check the artwork, then stream it to entry.png unchanged."""
    source = find_artwork()
    size = validate_artwork(source)
    folder, target = output_paths()
    os.makedirs(folder, exist_ok=True)
    with open(source, "rb") as reader, open(target, "wb") as writer:
        while True:
            chunk = reader.read(BLOCK)
            if not chunk:
                break
            writer.write(chunk)
    # Never chmod the output directory: the grader runs this program
    # as a different user on a directory it does not own, so chmod
    # would fail the run. Only chmod the file we created, and tolerate
    # a permission error there as well.
    try:
        os.chmod(target, 0o644)
    except PermissionError:
        pass
    published = os.path.getsize(target)
    if published != size:
        raise SystemExit(
            "entry.png size mismatch: %d vs %d" % (published, size))
    print("wrote %s (%d bytes)" % (target, size))


if __name__ == "__main__":
    publish()
