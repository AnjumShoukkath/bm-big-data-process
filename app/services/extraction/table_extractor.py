from typing import List, Dict
from app.services.llm.ollama_client import ollama_client
from app.services.preprocessing.chunker import chunker
from loguru import logger
import asyncio

class TableExtractor:
    async def extract_tables(self, chunks: List[str]) -> Dict[str, str]:
        """
        Extracts tabular data from text chunks in Markdown format.
        Groups chunks into batches based on token size before processing.
        Returns a dictionary where keys are batch indices and values are the markdown table strings.
        """
        results = {}
        
        # 1. Format chunks with IDs to keep track of them within the batch
        formatted_chunks = [f"--- Chunk {i} ---\n{chunk}" for i, chunk in enumerate(chunks)]
        
        # 2. Group these formatted chunks into batches using the existing Chunker logic
        #    This ensures we respect the token limit (e.g. 2000 tokens)
        batches = chunker.group_rows(formatted_chunks)
        
        logger.info(f"Grouped {len(chunks)} chunks into {len(batches)} batches for extraction.")

        tasks = []
        for i, batch in enumerate(batches):
            tasks.append(self._process_batch(batch, i))
            
        extracted_tables = await asyncio.gather(*tasks)
        
        for i, table in enumerate(extracted_tables):
            results[f"batch_{i}"] = table
            
        return results

    async def _process_batch(self, batch_text: str, batch_index: int) -> str:
        prompt = f"""
        You are a data extraction agent.
        Task: Analyze the following text, which may contain multiple chunks. Extract any data that can be organized into a table.
        
        Rules:
        1. If data suitable for a table is found, format it as a Markdown table.
        2. The table should be helpful for answering computational questions.
        3. If NO suitable data is found for a table in the ENTIRE text, return exactly: "table not present".
        4. Do not include any introductory or concluding text. Output ONLY the markdown table(s) or the "table not present" string.
        5. The table structure does not need to be consistent across different chunks.
        
        Text to Analyze:
        {batch_text}
        
        Output:
        """
        try:
            return await ollama_client.generate(prompt)
        except Exception as e:
            logger.error(f"Failed to extract table from batch {batch_index}: {e}")
            return "table not present"

table_extractor = TableExtractor()
