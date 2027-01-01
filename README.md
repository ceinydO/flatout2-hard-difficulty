# FlatOut 2 Hard Difficulty

Career mode in FlatOut 2 is way too easy. As soon as an opponent gets ahead, they lift off and wait for you. In the very first race they're also capped at 119 km/h and drop to 46% throttle when they're 30 metres in front. No wonder you win everything.

This mod stops that. Works with the current Steam version, career and single races.

Po polsku: [CZYTAJ.txt](CZYTAJ.txt)

## Levels

- `1_trudny` - hard. They barely slow down and catch up better.
- `2_bardzo_trudny` - very hard. Full throttle the whole race. This is the one I play on, I usually end up 2nd or 3rd. Start here.
- `3_masakra` - same as 2, but they get extra power all the time. Not really tested over a full career yet.
- `0_test` - you can't catch them at all. Only useful to see if the mod loads.

Derby arenas and stunts are left alone. On the last lap the game turns off the AI boost by itself and I can't change that from a data file.

## Installing

1. Close the game and unpack `dist/fo2-hard-ai.zip`.
2. Pick a level and copy its `ai.bfs` to `FlatOut 2\mods\ai\`.
3. Open the file called `filesystem` in the game folder with Notepad and add `mods\ai\ai.bfs` as the last line. No empty line after it.

Want a different level? Just swap `ai.bfs`. To get rid of the mod, delete that line.

Watch out for the Save button in the official Mod Manager, it can rewrite `filesystem` and kick the mod out.

## If you're making your own mod

This one cost me a lot of time: the Steam version looks for scripts in a folder matching your screen ratio, like `data/scripts/16_9/handicap.bed`. If your mod only has `data/scripts/handicap.bed`, it does nothing on a 16:9 monitor and you get no error. That's why the same file is packed here four times.

`tools/build.sh` builds the zip (needs bfstool 1.1.0). `tools/test_handicap.py` compares every race with the original file from your game and fails if any of them got easier.

MIT license. Fan mod, nothing to do with Bugbear or the publisher.
