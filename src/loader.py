from pathlib import Path


def load_document(file_path):
    with open(file_path, "r") as f:
        contents = f.read()
    return contents



if __name__ == "__main__":
    text = load_document("data/raw/sample.txt")
    print(text)