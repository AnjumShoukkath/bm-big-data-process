import asyncio
import uuid
from typing import List, Optional
from app.models.job import JobRequest, JobStatus
from app.storage.memory_store import job_store
from app.services.preprocessing.chunker import chunker
from app.services.summarization.reducer import reducer
from app.services.extraction.table_extractor import table_extractor
from app.core.config import settings
from loguru import logger

class JobManager:
    def __init__(self):
        self.semaphore = asyncio.Semaphore(settings.MAX_CONCURRENCY)

    async def submit_job(self, request: JobRequest) -> str:
        job_id = str(uuid.uuid4())
        await job_store.create_job(job_id)
        
        # Determine content source
        content = []
        if request.rows:
            content = request.rows
        elif request.text_content:
            content = [request.text_content] # Chunker handles splitting this further if needed
        
        if request.mode == "summary":
            asyncio.create_task(self._process_summary_job(job_id, content))
        elif request.mode == "table":
            asyncio.create_task(self._process_table_job(job_id, content))
        else:
            # Unsupported mode: mark job as failed immediately
            await job_store.update_job(job_id, {
                "status": JobStatus.FAILED,
                "error": f"Unsupported job mode: {request.mode}"
            })
            return job_id

        return job_id


    async def _process_summary_job(self, job_id: str, content: List[str]):
        try:
            await job_store.update_job(job_id, {"status": JobStatus.PROCESSING})
            
            # Step 1: Chunking
            # If input is rows, group them. If raw text, split it.
            # Using group_rows for list inputs implicitly
            chunks = chunker.group_rows(content)
            total_chunks = len(chunks)
            await job_store.update_job(job_id, {"total_chunks": total_chunks})
            
            logger.info(f"Job {job_id}: Processing {total_chunks} chunks")

            # Step 2: Parallel Summarization
            tasks = []
            for i, chunk in enumerate(chunks):
                tasks.append(self._process_chunk_safe(chunk, i, total_chunks))
            
            chunk_summaries = await asyncio.gather(*tasks)
            
            # Filter out failed chunks potentially? For now, keep them.
            
            await job_store.update_job(job_id, {"processed_chunks": total_chunks})

            # Step 3: Hierarchical Reduction (Simplification: 1 level for now, can be recursive)
            # If summaries are still too huge, we'd loop this. 
            # For 10k rows -> ~20 chunks -> 1 final summary is usually fine for 4b models 
            # if the summaries are concise.
            
            final_summary = await reducer.reduce_summaries(chunk_summaries)
            
            await job_store.update_job(job_id, {
                "status": JobStatus.COMPLETED,
                "summary": final_summary
            })
            logger.info(f"Job {job_id} completed.")

        except Exception as e:
            logger.error(f"Job {job_id} failed: {e}")
            await job_store.update_job(job_id, {
                "status": JobStatus.FAILED,
                "error": str(e)
            })

    async def _process_chunk_safe(self, chunk: str, index: int, total: int) -> str:
        async with self.semaphore:
            return await reducer.summarize_chunk(chunk, index, total)

    async def _process_table_job(self, job_id: str, content: List[str]):
        try:
            await job_store.update_job(job_id, {"status": JobStatus.PROCESSING})

            # Step 1: Chunking
            chunks = chunker.group_rows(content)
            total_chunks = len(chunks)
            await job_store.update_job(job_id, {"total_chunks": total_chunks})
            logger.info(f"Job {job_id}: Processing {total_chunks} chunks for table extraction")

            # Step 2: Parallel table extraction
            tasks = [
                self._process_table_chunk_safe(chunk, i)
                for i, chunk in enumerate(chunks)
            ]
            extracted_tables = await asyncio.gather(*tasks)
            await job_store.update_job(job_id, {"processed_chunks": total_chunks})

            # Step 3: Merge results into batch dictionary
            tables_result = {f"batch_{i}": table for i, table in enumerate(extracted_tables)}

            # Step 4: Mark completed
            await job_store.update_job(job_id, {
                "status": JobStatus.COMPLETED,
                "structured_output": tables_result
            })
            logger.info(f"Job {job_id} table extraction completed successfully.")

        except Exception as e:
            logger.error(f"Job {job_id} failed during table extraction: {e}")
            await job_store.update_job(job_id, {
                "status": JobStatus.FAILED,
                "error": str(e)
            })

    async def _process_table_chunk_safe(self, chunk: str, index: int) -> str:
        """
        Run table_extractor with concurrency control and error handling.
        """
        async with self.semaphore:
            try:
                # table_extractor.extract_tables expects a list of chunks
                tables = await table_extractor.extract_tables([chunk])
                # extract_tables returns a dict; get the first batch
                return tables.get("batch_0", "table not present")
            except Exception as e:
                logger.error(f"Batch {index} failed during table extraction: {e}")
                return "table not present"
                
job_manager = JobManager()
