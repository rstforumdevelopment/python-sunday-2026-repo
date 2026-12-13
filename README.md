# Company & Employee Management API

A RESTful API built with **Python, Flask, and MongoDB** for managing companies, employees, and employee attendance records.

The application provides CRUD operations for companies and employees, employee search functionality, email-based employee lookup, and attendance tracking through punch-in and punch-out operations.

## Features

### Company Management
- Create and register companies.
- Retrieve all registered companies.
- Retrieve individual company details.
- Update company information.
- Delete companies along with their associated employees.

### Employee Management
- Register employees under a specific company.
- Retrieve employees belonging to a company.
- Retrieve individual employee details.
- Update employee information.
- Delete employee records.
- Search employees by full name or partial name.
- Find employees using their email addresses.
- Validate Aadhaar number format during employee creation.

### Attendance Management
- Record employee punch-in events.
- Record employee punch-out events.
- Maintain timestamped attendance records.
- Prevent consecutive punch-in operations.
- Prevent punch-out operations without an active check-in.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Flask | REST API framework |
| MongoDB | NoSQL database |
| PyMongo | MongoDB integration |
| Postman | API testing |

## Project Structure

```text
company-management-api/
│
├── app.py              # Flask application and API endpoints
├── models.py           # Company and Employee models
├── db.py               # MongoDB connection and collections
├── README.md           # Project documentation
└── requirements.txt    # Project dependencies
```

## Prerequisites

Before running the application, ensure that you have:

- Python 3.9 or later.
- MongoDB Community Server installed and running.
- pip (Python package manager).
- Postman or another REST API client (optional).

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <your-repository-url>
```

Navigate to the project directory:

```bash
cd company-management-api
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment.

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

Create a `requirements.txt` file containing:

```text
Flask
pymongo
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### 4. Start MongoDB

Ensure that your MongoDB server is running locally on:

```text
mongodb://localhost:27017/
```

The application automatically uses the following database and collections:

- Database: `company_db`
- Collection: `companies`
- Collection: `employees`

MongoDB creates the database and collections when data is first inserted.

### 5. Run the Application

Start the Flask development server:

```bash
python app.py
```

The API will be available at:

```text
http://localhost:5000
```

## API Documentation

All request and response bodies use JSON.

### Company Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/companies` | Retrieve all companies |
| POST | `/companies` | Create a company |
| GET | `/companies/<company_id>` | Retrieve a company |
| PUT | `/companies/<company_id>` | Update a company |
| DELETE | `/companies/<company_id>` | Delete a company and its employees |

### Employee Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/companies/<company_id>/employees` | List company employees |
| POST | `/companies/<company_id>/employees` | Create an employee |
| GET | `/companies/<company_id>/employees/email/<email>` | Find employee by email |
| GET | `/employees/<employee_id>` | Retrieve an employee |
| PUT | `/employees/<employee_id>` | Update an employee |
| DELETE | `/employees/<employee_id>` | Delete an employee |

### Attendance Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/employees/<employee_id>/punch-in` | Record employee check-in |
| POST | `/employees/<employee_id>/punch-out` | Record employee check-out |

## API Usage Examples

The following examples use `http://localhost:5000` as the base URL.

### 1. Create a Company

**Request:**

```http
POST /companies
Content-Type: application/json
```

**Request Body:**

```json
{
    "name": "ABC Technologies",
    "address": "Mumbai, Maharashtra",
    "phone_nos": ["9876543210", "9123456780"],
    "email": "contact@abctech.com",
    "registration_code": "ABC12345"
}
```

**Response:** `201 Created`

```json
{
    "_id": "A1B2C3D4",
    "name": "ABC Technologies",
    "address": "Mumbai, Maharashtra",
    "phone_nos": ["9876543210", "9123456780"],
    "email": "contact@abctech.com",
    "registration_code": "ABC12345"
}
```

### 2. Create an Employee

**Request:**

```http
POST /companies/<company_id>/employees
Content-Type: application/json
```

**Request Body:**

```json
{
    "first_name": "John",
    "middle_name": "Michael",
    "last_name": "Doe",
    "address": "Andheri, Mumbai",
    "aadhaar_no": "123456789012",
    "pan_no": "ABCDE1234F",
    "phone": "9876543210",
    "email": "john@example.com"
}
```

**Response:** `201 Created`

Returns the newly created employee record, including the generated employee ID and an initially empty attendance list.

### 3. Retrieve Company Employees

**Request:**

```http
GET /companies/<company_id>/employees
```

Returns all employees associated with the specified company.

### 4. Search Employees by Name

**Request:**

```http
GET /companies/<company_id>/employees?name=John
```

Returns employees whose full names contain the search term. The search is case-insensitive.

### 5. Find an Employee by Email

**Request:**

```http
GET /companies/<company_id>/employees/email/john@example.com
```

Returns the employee matching the specified email address within the company.

### 6. Update Employee Information

**Request:**

```http
PUT /employees/<employee_id>
Content-Type: application/json
```

**Request Body:**

```json
{
    "first_name": "Jonathan",
    "phone": "9999999999"
}
```

Only supported employee fields are updated.

### 7. Record Attendance

**Punch In:**

```http
POST /employees/<employee_id>/punch-in
```

**Punch Out:**

```http
POST /employees/<employee_id>/punch-out
```

**Example Attendance Response:**

```json
[
    {
        "date": "13/12/2026 09:30:00",
        "punch": "in"
    },
    {
        "date": "13/12/2026 18:00:00",
        "punch": "out"
    }
]
```

*The timestamps above are illustrative.*

## Database Design

The application uses two MongoDB collections.

### Companies Collection

Stores company-related information.

| Field | Description |
|---|---|
| `_id` | Unique company identifier |
| `name` | Company name |
| `address` | Company address |
| `phone_nos` | List of contact numbers |
| `email` | Official email address |
| `registration_code` | Company registration code |

### Employees Collection

Stores employee details and attendance information.

| Field | Description |
|---|---|
| `_id` | Unique employee identifier |
| `company_id` | Identifier of the associated company |
| `first_name` | Employee's first name |
| `middle_name` | Employee's middle name |
| `last_name` | Employee's last name |
| `address` | Residential address |
| `aadhaar_no` | Aadhaar number |
| `pan_no` | PAN number |
| `phone` | Contact number |
| `email` | Email address |
| `attendance` | List of attendance records |

### Relationship

Each employee document contains a `company_id` field that associates the employee with a company.

Deleting a company also deletes all employees associated with that company.

## Error Handling

The application currently handles the following conditions:

| HTTP Status | Description |
|---|---|
| 200 OK | Request completed successfully |
| 201 Created | Resource created successfully |
| 404 Not Found | Requested company or employee does not exist |

Business-level validation errors are raised using Python's `ValueError`, including:

- Invalid Aadhaar number format.
- Duplicate employee email addresses.
- Attempting to punch in without punching out.
- Attempting to punch out without an active check-in.

## Future Improvements

Potential enhancements for future versions include:

- Centralized exception handling and consistent JSON error responses.
- Request payload validation.
- Email and phone number validation.
- Unique database indexes for email and registration codes.
- Authentication and role-based authorization.
- Pagination for company and employee listings.
- Environment-based configuration for database credentials.
- Improved attendance reporting and date filtering.
- Automated unit and integration testing.
- Production deployment using a WSGI server.

## Security Considerations

This project is intended as a learning and development project.

Before production deployment, consider:

- Moving database connection settings into environment variables.
- Disabling Flask debug mode.
- Protecting sensitive employee information such as Aadhaar and PAN numbers.
- Implementing authentication and authorization.
- Enforcing HTTPS.
- Adding database indexes and server-side validation.
- Avoiding the exposure of sensitive employee information in API responses.

## License

This project is available for educational and personal development purposes. Add an appropriate open-source license if you intend to distribute it publicly.

---

**Developed using Python, Flask, and MongoDB.**
