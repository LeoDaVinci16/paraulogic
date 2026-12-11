#!/usr/bin/env python3
"""
Construeix el diccionari del Paraulògic creuant tres fonts, totes de Softcatalà
o derivades del DIEC:

  DISC2-LP.txt     totes les formes que existeixen (conjugades, plurals...)
                   -> diu si una paraula existeix. Comprovat contra el joc:
                      accepta el 100 % de les paraules vàlides i rebutja les que el
                      joc rebutja.
  hunspell-ca.dic  els lemes del corrector
                   -> diu si és un infinitiu / masculí singular (no una forma flexionada)
  apertium-cat.cat.dix  només per generar les femenines (gata, cega...)

Normes del joc: només infinitius, masculí/femení singular, sense noms propis,
sigles ni paraules compostes, mínim 3 lletres.

Només fa servir la biblioteca estàndard de Python.

Ús (des de l'arrel del repo):   python tools/build_dictionary.py
Genera:  data/words.txt  (una paraula per línia, per a l'eina de terminal)
         data/words.js   (el que carrega la pàgina web)
"""
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIX = ROOT / "tools" / "source" / "apertium-cat.cat.dix"
HUNSPELL = ROOT / "tools" / "source" / "hunspell-ca.dic"
DISC2 = ROOT / "tools" / "source" / "DISC2-LP.txt"
OUT_TXT = ROOT / "data" / "words.txt"
OUT_JS = ROOT / "data" / "words.js"

# Etiquetes que descarten una forma
EXCLUDED = {"np", "ant", "cog", "top", "al", "acr", "enc", "num", "sent",
            "guio", "lpar", "rpar", "lquest", "rquest", "cm", "apos", "loc"}
VERBS = {"vblex", "vbmod", "vaux", "vbser", "vbhaver"}

hunspell_all = set()
root = ET.parse(DIX).getroot()
pardefs = {pd.get("n"): pd for pd in root.iter("pardef")}


def side_text(el):
    """Text d'un <l>/<r> (ignora <a/>, <j/>; <b/> = espai) i les seves etiquetes."""
    text, tags = [], []
    if el.text:
        text.append(el.text)
    for ch in el:
        if ch.tag == "s":
            tags.append(ch.get("n"))
        elif ch.tag == "b":
            text.append(" ")
        elif ch.tag == "g":
            t, tg = side_text(ch)
            text.append(t)
            tags += tg
        if ch.tail:
            text.append(ch.tail)
    return "".join(text), tags


@lru_cache(maxsize=None)
def expand_pardef(name):
    res = []
    for e in pardefs[name].findall("e"):
        res += expand_entry(e)
    return tuple(res)


def expand_entry(e):
    """Llista de (forma superficial, etiquetes) d'una <e>."""
    if e.get("r") == "RL":        # només generació, no apareix a l'anàlisi
        return []
    if e.find("re") is not None:  # expressions regulars
        return []
    parts = [("", [])]
    for ch in e:
        if ch.tag == "i":
            t, _ = side_text(ch)
            parts = [(s + t, tg) for s, tg in parts]
        elif ch.tag == "p":
            l, _ = side_text(ch.find("l"))
            _, tg = side_text(ch.find("r"))
            parts = [(s + l, tag + tg) for s, tag in parts]
        elif ch.tag == "par":
            sub = expand_pardef(ch.get("n"))
            parts = [(s + s2, tag + tg2) for s, tag in parts for s2, tg2 in sub]
    return parts


def is_valid(word, tags):
    t = set(tags)
    if t & EXCLUDED:
        return False
    if t & VERBS:
        if "inf" not in t:      # només infinitius
            return False
    elif "pl" in t:             # sense plurals
        return False
    if len(word) < 3:
        return False
    return re.fullmatch(r"[a-zàèéíïòóúüç]+", word) is not None


def fold(s):
    """Treu els accents."""
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def load_lemmas():
    """Lemes del corrector: en minúscula (sense noms propis) i amb algun codi de
    nom/adjectiu/verb. Els codis buits o _C/_D/_Z són formes conjugades soltes."""
    not_lemma = {"", "_C", "_D", "_Z", "ZZ", "_Y"}  # _Y sol = forma plural/femenina amb d'
    lemmas, entries = set(), {}
    global hunspell_all
    for line in HUNSPELL.read_text(encoding="utf-8").split("\n")[1:]:
        if not line:
            continue
        word, _, flags = line.partition("/")
        if word == word.lower():
            entries.setdefault(word, []).append(flags)
    # _C, _D i _Z marquen formes verbals conjugades (met, tem, demet...): no són lemes
    verb_forms = {"_C", "_D", "_Z"}
    for word, fl in entries.items():
        if any(f not in not_lemma for f in fl) and not (set(fl) & verb_forms):
            lemmas.add(word)
    hunspell_all = set(entries)
    return lemmas


def load_existing():
    """Paraules que existeixen al DISC2 (sense accents, perquè el fitxer en
    perd algunes)."""
    return {fold(l.strip().lower()) for l in DISC2.read_text(encoding="utf-8").split("\n") if l.strip()}


def main():
    lemmas = load_lemmas()
    existing = load_existing()
    words = set()

    # 1. Lemes del corrector (infinitius, masculí singular...) que existeixen al DISC2
    for w in lemmas:
        if is_valid(w, []) and fold(w) in existing:
            words.add(w)

    main_section = next(s for s in root.findall("section") if s.get("id") == "main")
    for e in main_section.findall("e"):
        lemma = (e.get("lm") or "").lower()
        for surface, tags in expand_entry(e):
            w = surface.lower()
            if not is_valid(w, tags):
                continue
            # 2. Femenines: formes d'un lema del corrector que existeixen al DISC2
            # (una forma que només difereix del lema en l'accent és una variant: comité)
            if lemma in lemmas and fold(w) != fold(lemma) and fold(w) in existing:
                words.add(w)
            # 3. Paraules que l'Apertium sap que són lemes (bata, beca...) encara que
            # el corrector també les tingui com a forma d'un verb
            elif w in hunspell_all and fold(w) in existing and fold(w) == fold(lemma):
                words.add(w)

    words = sorted(words)
    OUT_TXT.parent.mkdir(exist_ok=True)
    OUT_TXT.write_text("\n".join(words) + "\n", encoding="utf-8")
    # Es carrega amb <script>, així la pàgina també funciona obrint index.html
    # directament (sense servidor) i a GitHub Pages.
    OUT_JS.write_text('const WORDS = "' + " ".join(words) + '".split(" ");\n',
                      encoding="utf-8")
    print(f"{len(words)} paraules -> {OUT_TXT.relative_to(ROOT)}, {OUT_JS.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
