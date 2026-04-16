from src.ingestion import load_csv
from src.database import create_table, insert_record
from src.extractor import row_to_record

create_table()

df = load_csv("data/hospitals.csv")

for _, row in df.iterrows():
    record = row_to_record(row)
    insert_record(record)

print("Inserted weekly service records into DB successfully!")