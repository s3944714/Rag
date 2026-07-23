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

class DocumentProcessor:
    def __init__(self, chunk_size=200, overlap=50):
        self.chunk_size = chunk_size
        self.overlap = overlap
        
    
    def chunk_text(self, text):
        chunks = []
        start = 0
        while start < len(text):
            chunk = text[start : start + self.chunk_size]
            chunks.append(chunk)
            start += self.chunk_size - self.overlap
        return chunks

    
if __name__ == "__main__":
    from pathlib import Path
    docs = load_all_documents(Path("data/raw"))
    
    processor = DocumentProcessor(chunk_size=200, overlap=50)
    chunks = processor.chunk_text(docs[0])
    print(f"Number of chunks: {len(chunks)}")
    print(chunks[0])