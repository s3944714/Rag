from pathlib import Path


def load_document(file_path):
    try: 
        with open(file_path, "r") as f:
            contents = f.read()
        return contents
    except FileNotFoundError:
     print(f"file does not exist {file_path}")   
    return None

if __name__ == "__main__":
    text = load_document("data/raw/.txt")
    print(text)