from typing import List
import tiktoken
from app.core.config import settings

class Chunker:
    def __init__(self, chunk_size: int = settings.CHUNK_SIZE_TOKENS):
        self.chunk_size = chunk_size
        # Using cl100k_base as a good general purpose tokenizer
        self.tokenizer = tiktoken.get_encoding("cl100k_base")

    def count_tokens(self, text: str) -> int:
        return len(self.tokenizer.encode(text))

    def chunk_text(self, text: str) -> List[str]:
        """
        Splits a single long text into chunks.
        """
        tokens = self.tokenizer.encode(text)
        chunks = []
        
        for i in range(0, len(tokens), self.chunk_size):
            chunk_tokens = tokens[i:i + self.chunk_size]
            chunks.append(self.tokenizer.decode(chunk_tokens))
            
        return chunks

    def group_rows(self, rows: List[str]) -> List[str]:
        """
        Groups list of rows into chunks suitable for LLM processing.
        Attempts to keep rows intact but group them up to chunk_size.
        """
        chunks = []
        current_chunk = []
        current_length = 0
        
        for row in rows:
            row_tokens = self.count_tokens(row)
            
            # If a single row is massive, we might need to split it (edge case)
            if row_tokens > self.chunk_size:
                # Flush current
                if current_chunk:
                    chunks.append("\n".join(current_chunk))
                    current_chunk = []
                    current_length = 0
                
                # Split huge row
                sub_chunks = self.chunk_text(row)
                chunks.extend(sub_chunks)
                continue

            if current_length + row_tokens > self.chunk_size:
                chunks.append("\n".join(current_chunk))
                current_chunk = [row]
                current_length = row_tokens
            else:
                current_chunk.append(row)
                current_length += row_tokens
        
        if current_chunk:
            chunks.append("\n".join(current_chunk))
            
        return chunks

chunker = Chunker()
