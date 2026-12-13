from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["company_db"]

companies = db["companies"]
employees = db["employees"]
