from typing import List
from app.services.llm.ollama_client import ollama_client
from loguru import logger

class Reducer:
    async def summarize_chunk(self, text: str, chunk_index: int, total_chunks: int) -> str:
        prompt = f"""
        You are a precise data summarizer. 
        Task: Summarize the following data chunk. This is chunk {chunk_index + 1} of {total_chunks}.
        
        Rules:
        1. Be factual and concise.
        2. Capture key metrics, dates, and entities.
        3. Do not add intro/outro text.
        4. Output plain text.
        
        Data Chunk:
        {text}
        
        Summary:
        """
        try:
            return await ollama_client.generate(prompt)
        except Exception as e:
            logger.error(f"Failed to summarize chunk {chunk_index}: {e}")
            return "[Error summarizing chunk]"

    async def reduce_summaries(self, summaries: List[str]) -> str:
        # Recursive Step: If too many summaries, group them and reduce deeply first
        MAX_SUMMARIES_PER_PASS = 5
        
        if len(summaries) > MAX_SUMMARIES_PER_PASS:
            logger.info(f"Reducing {len(summaries)} summaries hierarchically...")
            intermediate_summaries = []
            
            # Chunk the summaries
            for i in range(0, len(summaries), MAX_SUMMARIES_PER_PASS):
                batch = summaries[i:i + MAX_SUMMARIES_PER_PASS]
                # Reduce this batch
                batch_summary = await self._reduce_batch(batch, f"Intermediate Summary Batch {i // MAX_SUMMARIES_PER_PASS + 1}")
                intermediate_summaries.append(batch_summary)
            
            # Recurse with the new smaller list
            return await self.reduce_summaries(intermediate_summaries)

        # Base Step: If few enough, reduce directly
        return await self._reduce_batch(summaries, "Final Report")

    async def _reduce_batch(self, summaries: List[str], title: str) -> str:
        combined_text = "\n\n".join([f"--- Part {i+1} ---\n{s}" for i, s in enumerate(summaries)])
        
        prompt = f"""
        You are a hierarchical summarizer.
        Task: Create a cohesive summary from the following partial summaries.
        Context: {title}
        
        Rules:
        1. Synthesize the information into a single structured report.
        2. Remove duplicates.
        3. Order chronologically or logically.
        4. Use bullet points for clarity.
        
        Input Summaries:
        {combined_text}
        
        Summary:
        """
        try:
            return await ollama_client.generate(prompt)
        except Exception as e:
            logger.error(f"Failed to reduce batch: {e}")
            return f"[Error in reduction: {e}]"

reducer = Reducer()
