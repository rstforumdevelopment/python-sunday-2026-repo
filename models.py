import random
from datetime import datetime

from db import companies, employees


def generate_id(length=8):
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ01234567890"
    generated_id = ""
    for _ in range(length):
        generated_id += random.choice(chars)
    return generated_id


class Company:
    def __init__(self, name, address, phone_nos, email, registration_code, _id=None):
        self.id = _id or generate_id()
        self.name = name
        self.address = address
        self.phone_nos = phone_nos
        self.email = email
        self.registration_code = registration_code

    def __repr__(self):
        return f"{self.name} ({self.registration_code})"

    def to_dict(self):
        return {
            "_id": self.id,
            "name": self.name,
            "address": self.address,
            "phone_nos": self.phone_nos,
            "email": self.email,
            "registration_code": self.registration_code,
        }

    def save(self):
        companies.insert_one(self.to_dict())

    @classmethod
    def find(cls, company_id):
        data = companies.find_one({"_id": company_id})
        if data is None:
            return None
        return cls(**data)

    @classmethod
    def find_all(cls):
        return [cls(**data) for data in companies.find()]

    def update(self, data):
        allowed = ["name", "address", "phone_nos", "email"]
        changes = {}
        for key, value in data.items():
            if key in allowed:
                setattr(self, key, value)
                changes[key] = value
        companies.update_one({"_id": self.id}, {"$set": changes})

    def delete(self):
        employees.delete_many({"company_id": self.id})
        companies.delete_one({"_id": self.id})

    def create_employee(
        self,
        first_name,
        middle_name,
        last_name,
        address,
        aadhaar_no,
        pan_no,
        phone,
        email,
    ):
        required = [first_name, last_name, address, aadhaar_no, pan_no, phone, email]
        if not all(required):
            raise ValueError("All fields except middle_name are required")
        if employees.find_one({"email": email}):
            raise ValueError("An employee with this email already exists")

        employee = Employee(
            self.id,
            first_name,
            middle_name,
            last_name,
            address,
            aadhaar_no,
            pan_no,
            phone,
            email,
        )
        employee.save()
        return employee

    def get_employees(self):
        return [Employee(**data) for data in employees.find({"company_id": self.id})]

    def find_employee_by_email(self, email):
        data = employees.find_one({"company_id": self.id, "email": email})
        if data is None:
            return None
        return Employee(**data)

    def search_employees(self, name):
        result = []
        for employee in self.get_employees():
            if name.lower() in employee.full_name.lower():
                result.append(employee)
        return result


class Employee:
    def __init__(
        self,
        company_id,
        first_name,
        middle_name,
        last_name,
        address,
        aadhaar_no,
        pan_no,
        phone,
        email,
        _id=None,
        attendance=None,
    ):
        if not Employee.validate_aadhaar(aadhaar_no):
            raise ValueError("Invalid Aadhaar number: it must be 12 digits")

        self.id = _id or generate_id()
        self.company_id = company_id
        self.first_name = first_name
        self.middle_name = middle_name
        self.last_name = last_name
        self.address = address
        self.aadhaar_no = aadhaar_no
        self.pan_no = pan_no
        self.phone = phone
        self.email = email
        self.attendance = attendance or []

    @staticmethod
    def validate_aadhaar(aadhaar_no):
        return len(aadhaar_no) == 12 and aadhaar_no.isdigit()

    def __repr__(self):
        return self.full_name

    @property
    def full_name(self):
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"

    def to_dict(self):
        return {
            "_id": self.id,
            "company_id": self.company_id,
            "first_name": self.first_name,
            "middle_name": self.middle_name,
            "last_name": self.last_name,
            "address": self.address,
            "aadhaar_no": self.aadhaar_no,
            "pan_no": self.pan_no,
            "phone": self.phone,
            "email": self.email,
            "attendance": self.attendance,
        }

    def save(self):
        employees.insert_one(self.to_dict())

    @classmethod
    def find(cls, employee_id):
        data = employees.find_one({"_id": employee_id})
        if data is None:
            return None
        return cls(**data)

    def update(self, data):
        allowed = [
            "first_name",
            "middle_name",
            "last_name",
            "address",
            "phone",
            "email",
        ]
        changes = {}
        for key, value in data.items():
            if key in allowed:
                setattr(self, key, value)
                changes[key] = value
        employees.update_one({"_id": self.id}, {"$set": changes})

    def delete(self):
        employees.delete_one({"_id": self.id})

    def _add_punch(self, punch):
        record = {"date": datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "punch": punch}
        self.attendance.append(record)
        employees.update_one({"_id": self.id}, {"$push": {"attendance": record}})

    def punch_in(self):
        if self.attendance and self.attendance[-1]["punch"] == "in":
            raise ValueError("Already punched in! Punch out first!")
        self._add_punch("in")

    def punch_out(self):
        if not self.attendance or self.attendance[-1]["punch"] == "out":
            raise ValueError("Not punched in! Punch in first!")
        self._add_punch("out")
