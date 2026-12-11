import xml.etree.ElementTree as ET
import subprocess


# -----------------------------
# 1. Extract words from .dix
# -----------------------------
def generate_words_from_dix(dix_path="apertium-cat.cat.dix", output_file="paraules.txt"):
    tree = ET.parse(dix_path)
    root = tree.getroot()

    words = set()

    for e in root.iter("e"):
        p = e.find("p")
        if p is None:
            continue

        l = p.find("l")
        if l is None:
            continue

        lemma = "".join(l.itertext()).strip().lower()

        if lemma and " " not in lemma and "-" not in lemma:
            words.add(lemma)

    words = sorted(words)

    with open(output_file, "w", encoding="utf-8") as f:
        for w in words:
            f.write(w + "\n")

    print(f"[OK] Generated {len(words)} words -> {output_file}")
    return words


# -----------------------------
# 2. Analyze with Apertium
# -----------------------------
def analyze_word(word):
    result = subprocess.run(
        ["lt-proc", "/usr/share/apertium/apertium-spa-cat/spa-cat.automorf.bin"],
        input=(word + "\n"),
        text=True,
        capture_output=True
    )
    return result.stdout.strip()


def generate_analysis(input_file="paraules.txt", output_file="dic.txt"):
    with open(input_file, "r", encoding="utf-8") as f_in, \
         open(output_file, "w", encoding="utf-8") as f_out:

        words = [line.strip() for line in f_in if line.strip()]
        total = len(words)

        print(f"[INFO] Starting analysis of {total} words...")

        count = 0

        for i, word in enumerate(words, start=1):
            analysis = analyze_word(word)

            if analysis:
                f_out.write(f"{word}\t{analysis}\n")
                count += 1

            if i % 100 == 0 or i == total:
                print(f"[INFO] Processed {i}/{total} words...")

    print(f"[OK] Generated {count} analyzed words -> {output_file}")


# -----------------------------
# 3. Filter Paraulògic candidates
# -----------------------------
# def is_valid_analysis(analysis):
#     if "<vblex>" in analysis and "<inf>" in analysis:
#         return True

#     if "<n>" in analysis and "<sg>" in analysis:
#         return True

#     if "<adj>" in analysis and "<sg>" in analysis:
#         return True

#     return False

# def is_valid_analysis(analysis):
#     return (
#         "<n>" in analysis or
#         "<vblex>" in analysis or
#         "<adj>" in analysis
#     )

def is_valid_analysis(analysis):
    return "*" not in analysis

def generate_candidates(input_file="dic.txt", output_file="candidates.txt"):
    candidates = set()

    with open(input_file, "r", encoding="utf-8") as f:
        for line in f:
            if "\t" not in line:
                continue

            word, analysis = line.strip().split("\t", 1)

            if is_valid_analysis(analysis):
                if " " in word or "-" in word:
                    continue
                if len(word) >= 3:
                    candidates.add(word)

    candidates = sorted(candidates)

    with open(output_file, "w", encoding="utf-8") as f:
        for w in candidates:
            f.write(w + "\n")

    print(f"[OK] Generated {len(candidates)} candidates -> {output_file}")


# -----------------------------
# Main pipeline
# -----------------------------
def main():
    print("🚀 Starting Paraulògic pipeline...\n")

    generate_words_from_dix()
    generate_analysis()
    generate_candidates()

    print("\n✅ Pipeline finished.")


if __name__ == "__main__":
    main()