# Corgi Astronaut Slurping Ramen in Zero Gravity

[![make.fun competition](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)
[![make.fun rank](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/mikeytenji/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/rank.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)
[![make.fun reward](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/mikeytenji/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/reward.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)

A very pleased corgi is having lunch in orbit. Sealed in a clear
bubble helmet, the little astronaut goes cross-eyed with its tongue
out, chasing a cup of ramen that refuses to stay put. One heroic
noodle has slipped the chopsticks entirely and now circles the
helmet at a jaunty tilt, like a miniature ring of Saturn made of
dinner. Loose strands and broth droplets hang in the air around
the cup, the chopsticks point at the escaping noodle, and through
the round porthole behind the dog the whole Earth sits small,
blue, and calm. The joke lands in one glance: serious space
hardware, completely unserious snack.

## Running it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` and prints one short line naming the
file, its dimensions, its size in bytes, and the start of its
sha256 digest. When `MAKEFUN_OUTPUT_DIR` is not set, the program
writes to `/output/entry.png` instead, creating the directory if
needed. `MAKEFUN_BOT_DIR` can point at a different folder holding
the artwork; by default the artwork is read from beside `main.py`.

## What the program checks

The artwork ships in this repository as `entry.png`, holding JPEG
bytes at exactly 1024x1024 and comfortably under 1 MiB. Before
copying anything, `main.py` verifies the file exists and is a
plausible size, that it opens with the JPEG start-of-image marker
and closes with the end-of-image marker, that its frame header
declares 1024x1024, and that real scan data follows. The marker
walk is parsed by hand with the standard library only, so there
are no dependencies to install and no network access at any point.
Once every check passes, the bytes are copied across exactly as
they are: no resizing, no recompression, no quiet edits. The
delivered copy is then read back and compared against the original,
so a short or corrupted write is caught before success is claimed.
If a
check fails, the program says which one and exits nonzero without
delivering a file.

## License

MIT. See [LICENSE](LICENSE) for the full text.
