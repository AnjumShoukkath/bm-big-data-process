import httpx
import time
import sys
import json
from pathlib import Path

def main():
    api_url = "http://localhost:8000/api/v1"
    file_path = "sample.txt"
    
    if not Path(file_path).exists():
        print(f"Error: {file_path} not found.")
        return

    print("Reading sample.txt...")
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Split into paragraphs (simple splitting strategy)
    # This simulates "chunks" or "rows" of data being fed to the system
    raw_rows = [p.strip() for p in content.split("\n\n") if p.strip()]
    
    print(f"Split file into {len(raw_rows)} rows (paragraphs).")
    
    # Payload
    payload = {
        "rows": raw_rows,
        "metadata": {"source": "sample.txt"}
    }
    
    print("Submitting job to API...")
    try:
        response = httpx.post(f"{api_url}/jobs/submit", json=payload, timeout=30.0)
        response.raise_for_status()
        data = response.json()
        job_id = data["job_id"]
        print(f"Job submitted successfully. ID: {job_id}")
    except Exception as e:
        print(f"Failed to submit job: {e}")
        return

    # Poll status
    print("Polling for results...")
    while True:
        try:
            r = httpx.get(f"{api_url}/jobs/{job_id}", timeout=10.0)
            status_data = r.json()
            status = status_data["status"]
            
            sys.stdout.write(f"\rStatus: {status} | Processed: {status_data.get('processed_chunks', 0)}/{status_data.get('total_chunks', 0)}")
            sys.stdout.flush()
            
            if status in ["completed", "failed"]:
                print("\n")
                if status == "completed":
                    print("--- Summary ---")
                    print(status_data.get("summary"))
                    print("---------------")
                else:
                    print(f"Error: {status_data.get('error')}")
                break
            
            time.sleep(2)
        except KeyboardInterrupt:
            print("\nPolling stopped.")
            break
        except Exception as e:
            print(f"\nError polling status: {e}")
            break

if __name__ == "__main__":
    main()
