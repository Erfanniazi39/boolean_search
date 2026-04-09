import os
import re
from collections import defaultdict


# -------- PATHS --------
TOKENS_DIR = "tokens"
INDEX_FILE = "inverted_index.txt"


# -------- BUILD INDEX FROM TOKENS --------
def build_inverted_index():

    index = defaultdict(set)

    for filename in os.listdir(TOKENS_DIR):

        if not filename.endswith(".txt"):
            continue

        file_path = os.path.join(TOKENS_DIR, filename)

        with open(file_path, "r", encoding="utf-8") as f:

            for line in f:
                token = line.strip()

                if token:
                    index[token].add(filename)

    return index


# -------- SAVE INDEX --------
def save_inverted_index(index):

    with open(INDEX_FILE, "w", encoding="utf-8") as f:

        for term in sorted(index.keys()):

            docs = " ".join(sorted(index[term]))

            f.write(f"{term} {docs}\n")


# -------- BOOLEAN SEARCH --------
def evaluate_query(query, index, all_docs):

    tokens = re.findall(r"\(|\)|and|or|not|[a-z]{3,25}", query.lower())

    stack = []
    ops = []

    precedence = {"not": 3, "and": 2, "or": 1}

    def apply_op():

        op = ops.pop()

        if op == "not":

            a = stack.pop()
            stack.append(all_docs - a)

        else:

            b = stack.pop()
            a = stack.pop()

            if op == "and":
                stack.append(a & b)

            elif op == "or":
                stack.append(a | b)

    for t in tokens:

        if t == "(":
            ops.append(t)

        elif t == ")":

            while ops and ops[-1] != "(":
                apply_op()

            ops.pop()

        elif t in precedence:

            while (
                ops
                and ops[-1] in precedence
                and precedence[ops[-1]] >= precedence[t]
            ):
                apply_op()

            ops.append(t)

        else:

            stack.append(index.get(t, set()))

    while ops:
        apply_op()

    return stack[0] if stack else set()


# -------- MAIN --------
if __name__ == "__main__":

    print("Building inverted index from tokens...")

    inverted_index = build_inverted_index()

    save_inverted_index(inverted_index)

    all_docs = set()

    for docs in inverted_index.values():
        all_docs |= docs

    print(f"Index built. Documents: {len(all_docs)}")
    print(f"Index saved to {INDEX_FILE}")

    while True:

        query = input("\nEnter boolean query (or 'exit'): ")

        if query.lower() == "exit":
            break

        result = evaluate_query(query, inverted_index, all_docs)

        print(f"Found {len(result)} documents:")

        for doc in sorted(result):
            print(" -", doc)