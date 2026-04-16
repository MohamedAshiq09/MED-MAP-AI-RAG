from src.rag import build_faiss_index, search

print("Building FAISS index...")
build_faiss_index()

print("Searching...")
results = search("Which service has the highest refused patients?")

for r in results:
    print(r.page_content)
    print("-----")