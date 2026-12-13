from flask import Flask, jsonify, request

from models import Company, Employee

app = Flask(__name__)


@app.get("/companies")
def list_companies():
    return jsonify([company.to_dict() for company in Company.find_all()])


@app.post("/companies")
def create_company():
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
    company = Company.find(company_id)
    if company is None:
        return jsonify({"error": "Company not found"}), 404
    return jsonify(company.to_dict())


@app.put("/companies/<company_id>")
def update_company(company_id):
    company = Company.find(company_id)
    if company is None:
        return jsonify({"error": "Company not found"}), 404
    company.update(request.get_json())
    return jsonify(company.to_dict())


@app.delete("/companies/<company_id>")
def delete_company(company_id):
    company = Company.find(company_id)
    if company is None:
        return jsonify({"error": "Company not found"}), 404
    company.delete()
    return jsonify({"message": "Company deleted"})


# localhost:5000/companies/asdf3454w3g6vc54/employees?name=John
@app.get("/companies/<company_id>/employees")
def list_employees(company_id):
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
    company = Company.find(company_id)
    if company is None:
        return jsonify({"error": "Company not found"}), 404

    employee = company.find_employee_by_email(email)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    return jsonify(employee.to_dict())


@app.get("/employees/<employee_id>")
def get_employee(employee_id):
    employee = Employee.find(employee_id)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    return jsonify(employee.to_dict())


@app.put("/employees/<employee_id>")
def update_employee(employee_id):
    employee = Employee.find(employee_id)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    employee.update(request.get_json())
    return jsonify(employee.to_dict())


@app.delete("/employees/<employee_id>")
def delete_employee(employee_id):
    employee = Employee.find(employee_id)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    employee.delete()
    return jsonify({"message": "Employee deleted"})


@app.post("/employees/<employee_id>/punch-in")
def punch_in(employee_id):
    employee = Employee.find(employee_id)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    employee.punch_in()
    return jsonify(employee.attendance)


@app.post("/employees/<employee_id>/punch-out")
def punch_out(employee_id):
    employee = Employee.find(employee_id)
    if employee is None:
        return jsonify({"error": "Employee not found"}), 404
    employee.punch_out()
    return jsonify(employee.attendance)


if __name__ == "__main__":
    app.run(debug=True)
