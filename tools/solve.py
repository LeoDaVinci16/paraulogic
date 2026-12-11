#!/usr/bin/env python3
"""Solucionador per terminal.   Ús:  python tools/solve.py cedimot
(de 2 a 7 lletres; la primera és la central; els accents s'ignoren com al joc)"""
import sys
import unicodedata
from pathlib import Path

WORDS = Path(__file__).resolve().parent.parent / "data" / "words.txt"


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s)
                   if unicodedata.category(c) != "Mn")


def main():
    if len(sys.argv) != 2 or not 2 <= len(set(fold(sys.argv[1]))) <= 7:
        sys.exit("Ús: python tools/solve.py <de 2 a 7 lletres diferents, la primera és la central>")
    letters = fold(sys.argv[1].lower())
    central, allowed = letters[0], set(letters)
    found = [w for w in WORDS.read_text(encoding="utf-8").split()
             if central in fold(w) and set(fold(w)) <= allowed]
    print(f"{len(found)} paraules:")
    print(", ".join(found))


if __name__ == "__main__":
    main()
