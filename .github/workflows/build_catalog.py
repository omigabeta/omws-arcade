#!/usr/bin/env python3
"""Scan the data/ folder and (re)write games.json for the omws Arcade.

Runs in GitHub Actions on every push that touches data/. You never edit
games.json by hand — just add or remove game files in data/.

Folder layout in the repo:

    data/                 game files go here (and games.json is built at the repo root)
    data/thumbnails/      optional cover images, named to match a game

Display names are derived from the file name: underscores become spaces and
the case is kept exactly as typed, so Super_Mario.html -> "Super Mario" and
super_mario.html -> "super mario". A cover image named to match a game is
picked up automatically from data/thumbnails/ (2048.html ->
data/thumbnails/2048.png) or from right beside the game (data/2048.png).

To override a name, author, cover, or description, add an optional
data/meta.json:

    {
      "pizza_tower_r11": { "name": "Pizza Tower R11", "author": "OmegaCat_1325" },
      "2048":            { "cover": "data/thumbnails/2048_custom.png" }
    }

Keys are the file's base name (without extension); every field is optional.
"""
import json, os

DATA = "data"
THUMBS = os.path.join(DATA, "thumbnails")

# file extension -> arcade engine type
GAME_EXT = {
    ".html": "html", ".htm": "html",
    ".zip":  "zip",
    ".swf":  "swf",
    ".sb3":  "scratch", ".sb2": "scratch",
    # ROMs (kept to unambiguous extensions so a stray README.md isn't a "game")
    ".nes": "rom", ".gb": "rom", ".gbc": "rom", ".gba": "rom",
    ".smc": "rom", ".sfc": "rom", ".n64": "rom", ".z64": "rom",
    ".gen": "rom", ".smd": "rom", ".sms": "rom", ".gg": "rom",
}
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif")


def nice(stem):
    # Underscores become spaces; case is left exactly as typed. Nothing is
    # auto-capitalized, so super_mario -> "super mario" and Super_Mario ->
    # "Super Mario". Dashes are kept as-is.
    return " ".join(stem.replace("_", " ").split()) or stem


def find_cover(dir_path, stem):
    # Prefer data/thumbnails/<stem>.<img>, then an image beside the game.
    for base in (THUMBS, dir_path):
        for e in IMG_EXT:
            p = os.path.join(base, stem + e)
            if os.path.isfile(p):
                return p.replace(os.sep, "/")
    return None


def main():
    meta = {}
    mp = os.path.join(DATA, "meta.json")
    if os.path.isfile(mp):
        try:
            meta = json.load(open(mp, encoding="utf-8"))
        except Exception as e:
            print("meta.json ignored (" + str(e) + ")")

    games = []
    if os.path.isdir(DATA):
        for root, _, files in os.walk(DATA):
            for fn in sorted(files):
                if fn == "meta.json":
                    continue
                stem, ext = os.path.splitext(fn)
                ext = ext.lower()
                if ext not in GAME_EXT:
                    continue
                rel = os.path.join(root, fn).replace(os.sep, "/")
                o = meta.get(stem) or meta.get(fn) or {}
                entry = {
                    "id": stem,
                    "name": o.get("name") or nice(stem),
                    "file": rel,
                    "type": GAME_EXT[ext],
                }
                cover = o.get("cover") or find_cover(root, stem)
                if cover:
                    entry["cover"] = cover
                if o.get("author"):
                    entry["author"] = o["author"]
                if o.get("desc"):
                    entry["desc"] = o["desc"]
                games.append(entry)

    games.sort(key=lambda g: g["name"].lower())
    with open("games.json", "w", encoding="utf-8") as f:
        json.dump({"games": games}, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("Wrote games.json with " + str(len(games)) + " game(s).")


if __name__ == "__main__":
    main()
