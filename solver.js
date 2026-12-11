// Lògica del solucionador (sense DOM, es pot provar amb Node).

// Treu els accents: ó -> o, è -> e, ç -> c (el joc els tracta com a lletres base)
function fold(s) {
    return s.normalize("NFD").replace(/[̀-ͯ]/g, "");
}

// letters: 7 lletres diferents, la primera és la central.
// Torna { words, tutis }, ordenades alfabèticament.
function solve(letters, dictionary) {
    const chars = [...fold(letters.toLowerCase())];
    const central = chars[0];
    const allowed = new Set(chars);
    const words = dictionary.filter(w => {
        const f = fold(w);
        return f.includes(central) && [...f].every(c => allowed.has(c));
    });
    words.sort((a, b) => a.localeCompare(b, "ca"));
    const tutis = words.filter(w => new Set(fold(w)).size === allowed.size);
    return { words, tutis };
}

if (typeof module !== "undefined") module.exports = { fold, solve };
