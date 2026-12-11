import re


def valid_word(word, analysis):
    # remove garbage
    if len(word) < 3:
        return False

    # only normal Catalan letters
    if not re.fullmatch(r"[a-zà-ÿ]+", word):
        return False

    # unknown words
    if "*" in analysis:
        return False

    # reject abbreviations
    if "<acr>" in analysis:
        return False

    # reject proper nouns
    if "<np>" in analysis:
        return False

    # keep only real lexical categories
    if not any(tag in analysis for tag in [
        "<n>",
        "<vblex>",
        "<adj>",
        "<adv>"
    ]):
        return False

    return True


def generate(input_file="dic.txt", output_file="paraulogic_words.txt"):
    words = set()

    with open(input_file, encoding="utf-8") as f:
        for line in f:
            if "\t" not in line:
                continue

            word, analysis = line.rstrip().split("\t", 1)

            if valid_word(word, analysis):
                words.add(word)

    with open(output_file, "w", encoding="utf-8") as f:
        for word in sorted(words):
            f.write(word + "\n")

    print(f"Generated {len(words)} words")


if __name__ == "__main__":
    generate()