from pathlib import Path

folder = Path("data/raw")

     


def load_document(file_path):
    try:
        with open(file_path, "r") as f:
            contents = f.read()
        return contents
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        return None

def load_all_documents(folder_path):
    all_documents = []
    for file_path in folder_path.glob("*.txt"):
            all_documents.append(load_document(file_path))
    return all_documents



if __name__ == "__main__":
    from pathlib import Path
    docs = load_all_documents(Path("data/raw"))
    print(docs)

    