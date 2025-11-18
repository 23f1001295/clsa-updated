import asyncio
from tasks.ingestion import process_ingestion

def main():
    sample_file = "./samples/CLSA - RIL.pdf" # Place your sample here
    doc_meta = {"doc_id": 1, "uploader": "seed", "filename": sample_file}
    ticker = "RIL"
    print("Starting sample ingestion—ensure all pipelines are up!")
    asyncio.run(process_ingestion(sample_file, doc_meta, ticker))

if __name__ == "__main__":
    main()