"""
Flask REST API for Company and Employee Management.

This module provides RESTful endpoints for managing companies,
employees, and employee attendance records.

The API supports:
    - Creating, retrieving, updating, and deleting companies.
    - Creating, retrieving, updating, and deleting employees.
    - Listing and searching employees within a company.
    - Finding employees using their email addresses.
    - Recording employee punch-in and punch-out events.

The application uses MongoDB for persistent data storage and
the Company and Employee models for business logic.
"""

from flask import Flask, jsonify, request

from models import Company, Employee


app = Flask(__name__)
"""Flask application instance for the Company Management API."""


@app.get("/companies")
def list_companies():
    """
    Retrieve all registered companies.

    HTTP Method:
        GET

    Endpoint:
        /companies

    Returns:
        Response: JSON array containing all company records.
        HTTP 200: Companies retrieved successfully.
    """
    return jsonify([company.to_dict() for company in Company.find_all()])


@app.post("/companies")
def create_company():
    """
    Register a new company.

    HTTP Method:
        POST

    Endpoint:
        /companies

    Request Body:
        JSON object containing:
            name (str): Company name.
            address (str): Company address.
            phone_nos (list): Company contact numbers.
            email (str): Official company email.
            registration_code (str): Company registration code.

    Returns:
        Response: JSON representation of the newly created company.
        HTTP 201: Company created successfully.
    """
    data = request.get_json()
    company = Company(
        data["name"],
        data["address"],
        data["phone_nos"],
        data["email"],
        data["registration_code"],
    )
    company.save()
    return jsonify(company.to_dict()), 201


@app.get("/companies/<company_id>")
def get_company(company_id):
    """
    Retrieve a company using its unique identifier.

    HTTP Method:
        GET

    Endpoint:
        /companies/<company_id>

    URL Parameters:
        company_id (str): Unique identifier of the company.

    Returns:
        Response: JSON representation of the requested company.
        HTTP 200: Company retrieved successfully.
        HTTP 404: Company not found.
    """
    company = Company.find(company_id)
    if company is None:
        return jsonify({"error": "Company not found"}), 404
    return jsonify(company.to_dict())


@app.put("/companies/<company_id>")
def update_company(company_id):
    """
    Update an existing company's information.

    HTTP Method:
        PUT

    Endpoint:
        /companies/<company_id>

    URL Parameters:
        company_id (str): Unique identifier of the company.

    Request Body:
        JSON object containing the company fields to update.

    Returns:
        Response: JSON representation of the updated company.
        HTTP 200: Company updated successfully.
        HTTP 404: Company not found.
    """
    company = Company.find(company_id)
    if company is None:
        return jsonify({"error": "Company not found"}), 404
    company.update(request.get_json())
    return jsonify(company.to_dict())


@app.delete("/companies/<company_id>")
def delete_company(company_id):
    """
    Delete a company and its associated employees.

    HTTP Method:
        DELETE

    Endpoint:
        /companies/<company_id>

    URL Parameters:
        company_id (str): Unique identifier of the company.

    Returns:
        Response: JSON confirmation message.
        HTTP 200: Company and associated employees deleted.
        HTTP 404: Company not found.
    """
    company = Company.find(company_id)
    if company is None:
        return jsonify({"error": "Company not found"}), 404
    company.delete()
    return jsonify({"message": "Company deleted"})


@app.get("/companies/<company_id>/employees")
def list_employees(company_id):
    """
    Retrieve employees belonging to a specific company.

    Optionally supports searching employees by their names using
    the 'name' query parameter.

    HTTP Method:
        GET

    Endpoint:
        /companies/<company_id>/employees

    URL Parameters:
        company_id (str): Unique identifier of the company.

    Query Parameters:
        name (str, optional): Employee name or partial name to search.

    Returns:
        Response: JSON array containing matching employee records.
        HTTP 200: Employees retrieved successfully.
        HTTP 404: Company not found.

    Example:
        GET /companies/<company_id>/employees?name=John
    """
    company = Company.find(company_id)
    if company is None:
        return jsonify({"error": "Company not found"}), 404

    name = request.args.get("name")
    if name:
        found = company.search_employees(name)
    else:
        found = company.get_employees()
    return jsonify([employee.to_dict() for employee in found])


@app.post("/companies/<company_id>/employees")
def create_employee(company_id):
    """
    Register a new employee under a specific company.

    HTTP Method:
        POST

    Endpoint:
        /companies/<company_id>/employees

    URL Parameters:
        company_id (str): Unique identifier of the company.

    Request Body:
        JSON object containing:
            first_name (str): Employee's first name.
            middle_name (str, optional): Employee's middle name.
            last_name (str): Employee's last name.
            address (str): Employee's residential address.
            aadhaar_no (str): Twelve-digit Aadhaar number.
            pan_no (str): Employee's PAN number.
            phone (str): Employee's contact number.
            email (str): Employee's email address.

    Returns:
        Response: JSON representation of the newly created employee.
        HTTP 201: Employee created successfully.
        HTTP 404: Company not found.
    """
    company = Company.find(company_id)
    if company is None:
        return jsonify({"error": "Company not found"}), 404

    data = request.get_json()
    employee = company.create_employee(
        data.get("first_name"),
        data.get("middle_name", ""),
        data.get("last_name"),
        data.get("address"),
        data.get("aadhaar_no"),
        data.get("pan_no"),
        data.get("phone"),
        data.get("email"),
    )
    return jsonify(employee.to_dict()), 201


@app.get("/companies/<company_id>/employees/email/<email>")
def find_employee_by_email(company_id, email):
    """
    Find an employee by email within a specific company.

    HTTP Method:
        GET

    Endpoint:
        /companies/<company_id>/employees/email/<email>

    URL Parameters:
        company_id (str): Unique identifier of the company.
        email (str): Email address of the employee.

    Returns:
        Response: JSON representation of the matching employee.
        HTTP 200: Employee found successfully.
        HTTP 404: Company or employee not found.
    """
    company = Company.find(company_id)
    if company is None:
        return jsonify({"error": "Company not found"}), 404

    employee = company.find_employee_by_email(email)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    return jsonify(employee.to_dict())


@app.get("/employees/<employee_id>")
def get_employee(employee_id):
    """
    Retrieve an employee using their unique identifier.

    HTTP Method:
        GET

    Endpoint:
        /employees/<employee_id>

    URL Parameters:
        employee_id (str): Unique identifier of the employee.

    Returns:
        Response: JSON representation of the requested employee.
        HTTP 200: Employee retrieved successfully.
        HTTP 404: Employee not found.
    """
    employee = Employee.find(employee_id)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    return jsonify(employee.to_dict())


@app.put("/employees/<employee_id>")
def update_employee(employee_id):
    """
    Update an existing employee's personal information.

    HTTP Method:
        PUT

    Endpoint:
        /employees/<employee_id>

    URL Parameters:
        employee_id (str): Unique identifier of the employee.

    Request Body:
        JSON object containing the employee fields to update.

    Returns:
        Response: JSON representation of the updated employee.
        HTTP 200: Employee updated successfully.
        HTTP 404: Employee not found.
    """
    employee = Employee.find(employee_id)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    employee.update(request.get_json())
    return jsonify(employee.to_dict())


@app.delete("/employees/<employee_id>")
def delete_employee(employee_id):
    """
    Delete an employee using their unique identifier.

    HTTP Method:
        DELETE

    Endpoint:
        /employees/<employee_id>

    URL Parameters:
        employee_id (str): Unique identifier of the employee.

    Returns:
        Response: JSON confirmation message.
        HTTP 200: Employee deleted successfully.
        HTTP 404: Employee not found.
    """
    employee = Employee.find(employee_id)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    employee.delete()
    return jsonify({"message": "Employee deleted"})


@app.post("/employees/<employee_id>/punch-in")
def punch_in(employee_id):
    """
    Record an employee's attendance check-in event.

    Prevents an employee from checking in again without first
    recording a check-out event.

    HTTP Method:
        POST

    Endpoint:
        /employees/<employee_id>/punch-in

    URL Parameters:
        employee_id (str): Unique identifier of the employee.

    Returns:
        Response: JSON array containing the updated attendance records.
        HTTP 200: Attendance check-in recorded successfully.
        HTTP 404: Employee not found.
    """
    employee = Employee.find(employee_id)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    employee.punch_in()
    return jsonify(employee.attendance)


@app.post("/employees/<employee_id>/punch-out")
def punch_out(employee_id):
    """
    Record an employee's attendance check-out event.

    Ensures that an employee has an active check-in before
    recording a check-out event.

    HTTP Method:
        POST

    Endpoint:
        /employees/<employee_id>/punch-out

    URL Parameters:
        employee_id (str): Unique identifier of the employee.

    Returns:
        Response: JSON array containing the updated attendance records.
        HTTP 200: Attendance check-out recorded successfully.
        HTTP 404: Employee not found.
    """
    employee = Employee.find(employee_id)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    employee.punch_out()
    return jsonify(employee.attendance)


if __name__ == "__main__":
    """Start the Flask development server."""
    app.run(debug=True)
