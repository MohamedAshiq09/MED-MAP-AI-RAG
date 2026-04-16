from src.ingestion import load_csv

df = load_csv("data/hospitals.csv")
print(df.head())
print(df.columns)