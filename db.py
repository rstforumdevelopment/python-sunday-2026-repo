"""
Database configuration and collection initialization.

This module establishes a connection to the local MongoDB server
and provides access to the collections used by the application.

Database:
    company_db

Collections:
    companies: Stores company information.
    employees: Stores employee information and attendance records.
"""

from pymongo import MongoClient


# Establish connection with the MongoDB server.
client = MongoClient("mongodb://localhost:27017/")

# Select the application database.
db = client["company_db"]

# Initialize database collections.
companies = db["companies"]
employees = db["employees"]
