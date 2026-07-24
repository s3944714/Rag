from pathlib import Path
from sentence_transformers import SentenceTransformer

folder = Path("data/raw")

class DocumentProcessor:
    def __init__(self, chunk_size=200, overlap=50):
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        
    def load_document(self, file_path):
        try:
            with open(file_path, "r") as f:
                contents = f.read()
            return contents
        except FileNotFoundError:
            print(f"File not found: {file_path}")
            return None
        
    def load_all_documents(self, folder_path):
        all_documents = []
        for file_path in folder_path.glob("*.txt"):
                all_documents.append(self.load_document(file_path))
        return all_documents
        
    def chunk_text(self, text):
        chunks = []
        start = 0
        while start < len(text):
            chunk = text[start : start + self.chunk_size]
            chunks.append(chunk)
            start += self.chunk_size - self.overlap
        return chunks
    
    def process_folder(self, folder_path):
        all_documents = self.load_all_documents(folder_path)
        all_chunks = []
        for doc in all_documents:
            all_chunks.extend(self.chunk_text(doc))
        return  all_chunks
    
    def embed_chunk(self, text):
        embedding = self.model.encode(text)
        return embedding
    
if __name__ == "__main__":
    processor = DocumentProcessor(chunk_size=200, overlap=50)
    chunks = processor.process_folder(Path("data/raw"))
    print(f"Total chunks from all documents: {len(chunks)}")

    embedding = processor.embed_chunk(chunks[0])
    print(f"Embedding length: {len(embedding)}")
    print(embedding[:5])  # just show the first 5 numbers