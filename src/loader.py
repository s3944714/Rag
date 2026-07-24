from pathlib import Path
from sentence_transformers import SentenceTransformer
import chromadb

folder = Path("data/raw")

class DocumentProcessor:
    def __init__(self, chunk_size=200, overlap=50):
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.client = chromadb.PersistentClient(path="./chroma_db")
        self.collection = self.collection = self.client.get_or_create_collection(name="documents")
        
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
    
    def store_chunks(self, chunks):
      for i, chunk in enumerate(chunks):
          chunk_id = f"chunk{i}"
          embeddings = self.embed_chunk(chunk)
          self.collection.add(ids=[chunk_id], embeddings=[embeddings],documents=[chunk])


    def search (self, query, n_results=3):
        query_embeddings = self.embed_chunk(query)
        results = self.collection.query(query_embeddings=[query_embeddings], n_results=n_results)
        return results
           
      
    
if __name__ == "__main__":
    processor = DocumentProcessor(chunk_size=200, overlap=50)
    chunks = processor.process_folder(Path("data/raw"))
    print(f"Total chunks from all documents: {len(chunks)}")

    processor.store_chunks(chunks)
    print(f"Stored {processor.collection.count()} chunks in ChromaDB")

    results = processor.search("What is Python used for?", n_results=2)
    print(results)