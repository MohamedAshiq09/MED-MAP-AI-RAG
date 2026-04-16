import os
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
from src.database import connect_db

VECTOR_PATH = "vector_store/faiss_index"


def fetch_service_docs():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT week, month, service, available_beds,
               patients_request, patients_admitted, patients_refused,
               patient_satisfaction, staff_morale, event
        FROM weekly_services
    """)

    rows = cur.fetchall()
    conn.close()

    docs = []
    for r in rows:
        text = f"""
Week: {r[0]}
Month: {r[1]}
Service: {r[2]}
Available Beds: {r[3]}
Patients Requested: {r[4]}
Patients Admitted: {r[5]}
Patients Refused: {r[6]}
Patient Satisfaction: {r[7]}
Staff Morale: {r[8]}
Event: {r[9]}
"""
        docs.append(Document(page_content=text))

    return docs


def build_faiss_index():
    docs = fetch_service_docs()

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    db = FAISS.from_documents(docs, embeddings)

    if not os.path.exists("vector_store"):
        os.makedirs("vector_store")

    db.save_local(VECTOR_PATH)
    print("FAISS index built successfully!")


def load_faiss_index():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    return FAISS.load_local(
        VECTOR_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )


def search(query, k=5):
    db = load_faiss_index()
    return db.similarity_search(query, k=k)