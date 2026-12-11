// Depèn de: data/words.js (WORDS) i solver.js (fold, solve).

const HEX_IDS = ["hex-center", "hex1", "hex2", "hex3", "hex4", "hex5", "hex6"];
const input = document.getElementById("letters");
const result = document.getElementById("result");

// Només a-z (sense accents), sense repetides, màxim 7
function cleanLetters() {
    const letters = [...new Set(fold(input.value.toLowerCase()).replace(/[^a-z]/g, ""))]
        .slice(0, 7).join("");
    input.value = letters;
    return letters;
}

// Mentre s'escriu només s'omplen els hexàgons
input.addEventListener("input", () => {
    const letters = cleanLetters();
    HEX_IDS.forEach((id, i) => {
        document.getElementById(id).querySelector("span").textContent = letters[i] || "";
    });
    result.replaceChildren();
});

// Les paraules surten en prémer Resoldre (o Enter)
function resolve() {
    const letters = cleanLetters();
    result.replaceChildren();
    if (letters.length < 2) {
        result.textContent = "Calen almenys 2 lletres diferents: la central i una d'exterior.";
        return;
    }
    const { words, tutis } = solve(letters, WORDS);
    const p = words.length === 1 ? "paraula" : "paraules";
    const t = tutis.length === 1 ? "tuti" : "tutis";
    result.append(
        `Has trobat ${words.length} ${p} de les ${words.length} possibles ` +
        `(i ${tutis.length} ${t} de les ${tutis.length} que hi ha)` + (words.length ? ": " : ".")
    );
    const tutiSet = new Set(tutis);
    words.forEach((w, i) => {
        const b = document.createElement("b");
        b.textContent = w;
        if (tutiSet.has(w)) b.className = "tuti";
        result.append(b, i < words.length - 1 ? ", " : "");
    });
}

document.getElementById("solve").addEventListener("click", resolve);
input.addEventListener("keydown", e => {
    if (e.key === "Enter") { e.preventDefault(); resolve(); }
});
