import random
from datetime import datetime

from db import companies, employees


def generate_id(length=8):
    """
    Generate a random alphanumeric identifier.

    Args:
        length (int, optional): Number of characters in the generated
            identifier. Defaults to 8.

    Returns:
        str: A randomly generated identifier containing uppercase
            letters and digits.
    """
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ01234567890"
    generated_id = ""
    for _ in range(length):
        generated_id += random.choice(chars)
    return generated_id


class Company:
    """Represent a company and manage its associated employees."""

    def __init__(self, name, address, phone_nos, email, registration_code, _id=None):
        """
        Initialize a Company instance.

        Args:
            name (str): Name of the company.
            address (str): Registered address of the company.
            phone_nos (list): List of company contact numbers.
            email (str): Official email address of the company.
            registration_code (str): Unique company registration code.
            _id (str, optional): Existing company identifier. A new
                identifier is generated if not provided.
        """
        self.id = _id or generate_id()
        self.name = name
        self.address = address
        self.phone_nos = phone_nos
        self.email = email
        self.registration_code = registration_code

    def __repr__(self):
        """
        Return the official string representation of the company.

        Returns:
            str: Company name followed by its registration code.
        """
        return f"{self.name} ({self.registration_code})"

    def to_dict(self):
        """
        Convert the company instance into a dictionary.

        The resulting dictionary follows the document structure
        expected by the companies collection.

        Returns:
            dict: Dictionary containing all company attributes.
        """
        return {
            "_id": self.id,
            "name": self.name,
            "address": self.address,
            "phone_nos": self.phone_nos,
            "email": self.email,
            "registration_code": self.registration_code,
        }

    def save(self):
        """
        Insert the company document into the database.

        The company instance is converted into a dictionary before
        being inserted into the companies collection.
        """
        companies.insert_one(self.to_dict())

    @classmethod
    def find(cls, company_id):
        """
        Retrieve a company using its unique identifier.

        Args:
            company_id (str): Unique identifier of the company.

        Returns:
            Company | None: A Company instance if a matching document
                exists; otherwise, None.
        """
        data = companies.find_one({"_id": company_id})
        if data is None:
            return None
        return cls(**data)

    @classmethod
    def find_all(cls):
        """
        Retrieve all registered companies from the database.

        Returns:
            list[Company]: A list of Company instances representing
                all documents in the companies collection.
        """
        return [cls(**data) for data in companies.find()]

    def update(self, data):
        """
        Update the company's permitted attributes.

        Only the name, address, phone numbers, and email fields
        are allowed to be modified. Unsupported fields are ignored.

        Args:
            data (dict): Dictionary containing attribute names and
                their corresponding updated values.
        """
        allowed = ["name", "address", "phone_nos", "email"]
        changes = {}
        for key, value in data.items():
            if key in allowed:
                setattr(self, key, value)
                changes[key] = value
        companies.update_one({"_id": self.id}, {"$set": changes})

    def delete(self):
        """
        Delete the company and all its associated employees.

        Employees linked to the company are deleted first to maintain
        referential consistency between the collections.
        """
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
        """
        Create and persist a new employee associated with the company.

        Validates the required employee details and checks whether
        the provided email address is already registered.

        Args:
            first_name (str): Employee's first name.
            middle_name (str | None): Employee's middle name.
            last_name (str): Employee's last name.
            address (str): Employee's residential address.
            aadhaar_no (str): Employee's Aadhaar number.
            pan_no (str): Employee's PAN number.
            phone (str): Employee's contact number.
            email (str): Employee's email address.

        Returns:
            Employee: The newly created and saved Employee instance.

        Raises:
            ValueError: If any required field is missing or an
                employee with the provided email already exists.
        """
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
        """
        Retrieve all employees associated with the company.

        Returns:
            list[Employee]: A list of Employee instances belonging
                to the current company.
        """
        return [Employee(**data) for data in employees.find({"company_id": self.id})]

    def find_employee_by_email(self, email):
        """
        Find an employee by email within the current company.

        Args:
            email (str): Email address of the employee to find.

        Returns:
            Employee | None: Matching Employee instance if found;
                otherwise, None.
        """
        data = employees.find_one({"company_id": self.id, "email": email})
        if data is None:
            return None
        return Employee(**data)

    def search_employees(self, name):
        """
        Search the company's employees by their full names.

        Performs a case-insensitive partial match against each
        employee's full name.

        Args:
            name (str): Name or partial name to search for.

        Returns:
            list[Employee]: Employees whose full names contain
                the specified search string.
        """
        result = []
        for employee in self.get_employees():
            if name.lower() in employee.full_name.lower():
                result.append(employee)
        return result


class Employee:
    """Represent an employee and manage their attendance records."""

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
        """
        Initialize an Employee instance.

        Validates the employee's Aadhaar number before initializing
        the remaining attributes.

        Args:
            company_id (str): Identifier of the company employing
                this employee.
            first_name (str): Employee's first name.
            middle_name (str | None): Employee's middle name.
            last_name (str): Employee's last name.
            address (str): Employee's residential address.
            aadhaar_no (str): Twelve-digit Aadhaar number.
            pan_no (str): Employee's PAN number.
            phone (str): Employee's contact number.
            email (str): Employee's email address.
            _id (str, optional): Existing employee identifier.
                A new identifier is generated if not provided.
            attendance (list, optional): Existing attendance records.
                Defaults to an empty list.

        Raises:
            ValueError: If the Aadhaar number is not exactly
                twelve numeric digits.
        """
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
        """
        Validate the format of an Aadhaar number.

        Checks whether the supplied value contains exactly
        twelve numeric digits.

        Args:
            aadhaar_no (str): Aadhaar number to validate.

        Returns:
            bool: True if the number contains exactly twelve digits;
                otherwise, False.
        """
        return len(aadhaar_no) == 12 and aadhaar_no.isdigit()

    def __repr__(self):
        """
        Return the employee's full name as their string representation.

        Returns:
            str: Employee's full name.
        """
        return self.full_name

    @property
    def full_name(self):
        """
        Construct the employee's complete name.

        Includes the middle name only when it is provided.

        Returns:
            str: Employee's full name.
        """
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"

    def to_dict(self):
        """
        Convert the employee instance into a dictionary.

        The resulting dictionary follows the document structure
        expected by the employees collection.

        Returns:
            dict: Dictionary containing employee details and
                attendance records.
        """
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
        """
        Insert the employee document into the database.

        Converts the employee instance into a dictionary and
        inserts it into the employees collection.
        """
        employees.insert_one(self.to_dict())

    @classmethod
    def find(cls, employee_id):
        """
        Retrieve an employee using their unique identifier.

        Args:
            employee_id (str): Unique identifier of the employee.

        Returns:
            Employee | None: An Employee instance if a matching
                document exists; otherwise, None.
        """
        data = employees.find_one({"_id": employee_id})
        if data is None:
            return None
        return cls(**data)

    def update(self, data):
        """
        Update the employee's permitted personal information.

        Only first name, middle name, last name, address, phone,
        and email fields are allowed to be modified.
        Unsupported fields are ignored.

        Args:
            data (dict): Dictionary containing attribute names and
                their corresponding updated values.
        """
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
        """
        Permanently delete the employee from the database.

        Removes the employee document matching the current
        employee's unique identifier.
        """
        employees.delete_one({"_id": self.id})

    def _add_punch(self, punch):
        """
        Record an employee's attendance punch.

        Generates a timestamp for the attendance event, appends
        the record to the instance's attendance list, and pushes
        the record into the employee's database document.

        Args:
            punch (str): Attendance event type, either 'in' or 'out'.
        """
        record = {"date": datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "punch": punch}
        self.attendance.append(record)
        employees.update_one({"_id": self.id}, {"$push": {"attendance": record}})

    def punch_in(self):
        """
        Record the employee's check-in event.

        Ensures that the employee is not already checked in before
        recording a new attendance entry.

        Raises:
            ValueError: If the employee has already punched in
                without subsequently punching out.
        """
        if self.attendance and self.attendance[-1]["punch"] == "in":
            raise ValueError("Already punched in! Punch out first!")
        self._add_punch("in")

    def punch_out(self):
        """
        Record the employee's check-out event.

        Ensures that the employee has an active check-in before
        allowing a check-out attendance entry.

        Raises:
            ValueError: If the employee has not punched in or
                has already punched out.
        """
        if not self.attendance or self.attendance[-1]["punch"] == "out":
            raise ValueError("Not punched in! Punch in first!")
        self._add_punch("out")
