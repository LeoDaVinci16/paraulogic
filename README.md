# Anti-Paraulògic

Resol el [Paraulògic](https://www.vilaweb.cat/paraulogic/): escrius les lletres del dia (normalment 7, però
en val de 2 a 7; la primera és la central) i et diu totes les paraules possibles.

Web: https://leodavinci16.github.io/paraulogic/

## Executar en local

Obre `index.html` amb el navegador. No cal servidor ni instal·lar res.

Per terminal:

```
python tools/solve.py cedimot
```

## Com funciona

Pàgina estàtica (HTML + JS), pensada per GitHub Pages: `index.html`, `style.css`,
`app.js` (interfície), `solver.js` (lògica) i `data/words.js` (el diccionari).

Els accents s'ignoren, com al joc (`coedició` es forma amb c, e, d, i, m, o, t).

## El diccionari

No tinc la llista oficial del joc, així que la construeixo creuant fonts de Softcatalà:

- `tools/source/DISC2-LP.txt`: totes les formes que existeixen (conjugades, plurals...).
  Diu si una paraula existeix.
- `tools/source/hunspell-ca.dic`: els lemes del corrector (basat en el DIEC).
  Diu si és un infinitiu o un masculí singular, i no una forma flexionada.
- [Apertium](https://github.com/apertium/apertium-cat) (`tools/source/apertium-cat.cat.dix`):
  només per generar les femenines (*gata*) i recuperar noms que també són formes verbals.

Contrastat amb el joc real per a un dia: va acceptar totes les paraules que el
DISC2 + lemes donaven i va rebutjar les que no hi eren. No és perfecte i pot sobrar
o faltar alguna paraula.

Per regenerar-lo (només cal Python 3):

```
python tools/build_dictionary.py
```

Això escriu `data/words.txt` i `data/words.js`.

## Publicar

GitHub → Settings → Pages → *Deploy from a branch* → `main` / `(root)`.
