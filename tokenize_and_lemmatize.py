import os
import re
from collections import defaultdict

from bs4 import BeautifulSoup
import nltk
from nltk.corpus import stopwords, wordnet
from nltk.stem import WordNetLemmatizer


# ------------------ NLTK SETUP ------------------
def setup_nltk():
    resources = [
        "punkt",
        "stopwords",
        "wordnet",
        "omw-1.4",
        "averaged_perceptron_tagger",
        "averaged_perceptron_tagger_eng"
    ]
    for r in resources:
        try:
            nltk.download(r, quiet=True)
        except:
            pass


setup_nltk()


# ------------------ PATHS ------------------
PAGES_DIR = "pages"
TOKENS_DIR = "tokens"
LEMMAS_DIR = "lemmas"

os.makedirs(TOKENS_DIR, exist_ok=True)
os.makedirs(LEMMAS_DIR, exist_ok=True)


# ------------------ NLP TOOLS ------------------
stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()


def get_wordnet_pos(word):
    try:
        tag = nltk.pos_tag([word])[0][1][0].upper()
        tag_map = {
            "J": wordnet.ADJ,
            "N": wordnet.NOUN,
            "V": wordnet.VERB,
            "R": wordnet.ADV
        }
        return tag_map.get(tag, wordnet.NOUN)
    except:
        return wordnet.NOUN


# ------------------ PROCESS EACH FILE ------------------
if not os.path.exists(PAGES_DIR):
    raise FileNotFoundError(f"Folder '{PAGES_DIR}' not found.")


for filename in os.listdir(PAGES_DIR):

    if not filename.endswith(".txt"):
        continue

    tokens_set = set()

    file_path = os.path.join(PAGES_DIR, filename)

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:

        soup = BeautifulSoup(f.read(), "html.parser")

        for tag in soup(["script", "style", "meta", "link", "noscript"]):
            tag.decompose()

        text = soup.get_text(separator=" ").lower()

        words = re.findall(r"\b[a-z]{3,25}\b", text)

        for word in words:
            if word not in stop_words:
                tokens_set.add(word)

    sorted_tokens = sorted(tokens_set)

    name = os.path.splitext(filename)[0]

    # -------- WRITE TOKENS --------
    token_file = os.path.join(TOKENS_DIR, f"{name}_tokens.txt")

    with open(token_file, "w", encoding="utf-8") as f:
        for t in sorted_tokens:
            f.write(t + "\n")

    # -------- LEMMAS --------
    lemma_map = defaultdict(set)

    for token in sorted_tokens:
        pos = get_wordnet_pos(token)
        lemma = lemmatizer.lemmatize(token, pos)
        lemma_map[lemma].add(token)

    lemma_file = os.path.join(LEMMAS_DIR, f"{name}_lemmas.txt")

    with open(lemma_file, "w", encoding="utf-8") as f:
        for lemma in sorted(lemma_map.keys()):
            token_list = " ".join(sorted(lemma_map[lemma]))
            f.write(f"{lemma} {token_list}\n")

    print(f"Processed: {filename}")


print("Done.")