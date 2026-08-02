from pathlib import Path
import os
import logging
from dotenv import load_dotenv
from anthropic import Anthropic
import anthropic
from sentence_transformers import SentenceTransformer
import chromadb
import pymupdf
import uuid

logging.basicConfig(
    filename = 'logs/app.log',
    format = '%(asctime)s %(message)s',
    level=logging.INFO,

)

logger = logging.getLogger(__name__)

class DocumentProcessor:
    def __init__(self, chunk_size=200, overlap=50):
        load_dotenv()
        self.claude = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.client = chromadb.PersistentClient(path="./chroma_db")
        self.collection = self.collection = self.client.get_or_create_collection(name="documents")

        
    def load_document(self, file_path):
        try:    
            if file_path.suffix ==".txt":
                with open(file_path, "r") as f:
                    contents = f.read()
                return contents
            elif file_path.suffix ==".pdf":
                context = []
                doc = pymupdf.open(file_path)
                for page in doc:
                    context.append(page.get_text())
                return "\n".join(context)
        except FileNotFoundError:
            logger.warning(f"File not found: {file_path}")
            return None
        
           
    def load_all_documents(self, folder_path):
        all_documents = []
        for file_path in folder_path.glob("*.txt"):
                all_documents.append((file_path.name, self.load_document(file_path)))
        for file_path in folder_path.glob("*.pdf"):  
                all_documents.append((file_path.name, self.load_document(file_path)))  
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
        for filename, text in all_documents:
            chunks = self.chunk_text(text)
            for chunk in chunks:
                all_chunks.append((filename, chunk))
        return all_chunks
    
    def embed_chunk(self, text):
        embedding = self.model.encode(text)
        return embedding
    
    def store_chunks(self, chunks):
      for filename, chunk in chunks:
          chunk_id = str(uuid.uuid4())
          embeddings = self.embed_chunk(chunk)
          self.collection.add(ids=[chunk_id], embeddings=[embeddings],documents=[chunk],metadatas=[{"source": filename}])
          result = processor.collection.get(limit=3, include=["metadatas", "documents"])
          print(result["metadatas"])

    def search (self, query, n_results=3):
        query_embeddings = self.embed_chunk(query)
        results = self.collection.query(query_embeddings=[query_embeddings], n_results=n_results)
        return results
    
    def answer_question(self, query, n_results=3):
        results = self.search(query, n_results)
        chunk_texts = results["documents"][0]
        combined_results ="\n\n".join(chunk_texts)
        prompt = f"Answer the Question using only this context: \n\n{combined_results}\n\nquestion: {query}"
        try:
            response = self.claude.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        except anthropic.APIConnectionError as e:
            logger.error("Underlying issue: %s", e.__cause__)
            return("The server cannot be reached")
            
        except anthropic.RateLimitError as e:
            logger.error("Rate limit hit for query '%s': %s", query, e)
            return "Sorry, the assistant is receiving too many requests right now. Please try again shortly."
        
        except anthropic.AuthenticationError as e:
            logger.error(f"authentication failed: {e.message}")
            return "Authentication has failed"
        except Exception as e:
            logger.error(f"Error has been identified for query {query} {str(e)}")
            return("Error, Please try again")
              
        return response.content[0].text
    

if __name__ == "__main__":
    processor = DocumentProcessor(chunk_size=200, overlap=50)
    count = processor.collection.count()
    print(f"DEBUG: count is {count}")
    if count == 0:
        chunks = processor.process_folder(Path("data/raw"))
        logger.info(f"Total chunks from all documents: {len(chunks)}")
        print(f"Total chunks from all documents: {len(chunks)}")
        processor.store_chunks(chunks)
        print(f"Stored {processor.collection.count()} chunks in ChromaDB")
                   
    answer = processor.answer_question("What is Python used for?")
    logger.info(f"Answer to 'What is Python used for?': {answer}")
    print("\n--- ANSWER ---")
    print(answer)

    answer2 = processor.answer_question("What is the large language ocean?")
    print("\n--- ANSWER 2 ---")
    print(answer2)

         # and this one too, just to see the difference