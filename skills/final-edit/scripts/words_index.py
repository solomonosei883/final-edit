"""Print the transcript with word numbers and times, one phrase per line, so beats can be written by index.
Usage: python3 words_index.py <project dir> [words.json]
Reads <project>/work/words.json ({"words": [{"w", "s", "e"}]}) and prints  index:word@seconds  grouped by sentence."""
import json, os, sys
d = os.path.abspath(sys.argv[1])
p = sys.argv[2] if len(sys.argv) > 2 else os.path.join(d, 'work', 'words.json')
W = json.load(open(p))['words']
line, first = '', 0
for i, w in enumerate(W):
    if not line:
        first = i
    line += f"{i}:{w['w']}@{w['s']:.2f} "
    if w['w'][-1:] in '.?!' or i == len(W) - 1:
        print(f"[{first}-{i}] {line.strip()}")
        line = ''
