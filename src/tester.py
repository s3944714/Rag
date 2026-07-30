from src.loader import DocumentProcessor

def test_chunk_text_shorter_than_chunk_size():
    processor = DocumentProcessor()
    result = processor.chunk_text("hello world")
    
    assert result == ["hello world"]