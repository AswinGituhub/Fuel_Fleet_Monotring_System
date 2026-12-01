# Vehicle Fuel Management System

## Project Overview

The **Vehicle Fuel Management System** is a web-based application developed using Python and Django to simplify and manage vehicle fuel operations. It helps organizations maintain vehicle records, driver details, fuel transactions, fuel expenses, and consumption reports through a centralized dashboard.

The system also provides fuel analytics, vehicle performance insights, and estimated future fuel requirements to support better fleet management and decision-making.

## Features

- **Dashboard:** View total vehicles, drivers, fuel consumption, fuel expenses, and recent transactions.
- **Vehicle Management:** Add, update, view, and delete vehicle information.
- **Driver Management:** Maintain driver profiles, contact details, licence information, and employment status.
- **Fuel Management:** Record fuel transactions, quantities, fuel types, and fuel prices.
- **Fuel Analytics:** Analyze fuel consumption, expenses, vehicle efficiency, and driver performance.
- **Fuel Predictions:** Estimate upcoming refuelling dates, monthly fuel consumption, and fuel costs based on historical records.
- **Reports:** Generate daily, monthly, and vehicle-wise fuel reports.
- **Data Export:** Export reports in CSV, Excel, and PDF formats.
- **Role-Based Access:** Support different user roles, including Admin, Manager, and Operator.
- **REST API:** Includes Django REST Framework integration.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Django | Web Framework |
| PostgreSQL | Database |
| HTML5 | Frontend Structure |
| CSS3 | Styling |
| JavaScript | Frontend Functionality |
| Django REST Framework | API Development |
| Pandas | Data Processing |
| OpenPyXL | Excel Export |
| ReportLab | PDF Generation |

## Project Structure

```text
fuelprj/
│
├── apps/
│   ├── accounts/
│   ├── analytics/
│   ├── api/
│   ├── common/
│   ├── dashboard/
│   ├── drivers/
│   ├── fuel/
│   ├── reports/
│   └── vehicles/
│
├── config/
├── scripts/
├── static/
├── templates/
├── manage.py
└── requirements.txt
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/your-repository.git
cd your-repository/fuelprj
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Database

Install PostgreSQL and create a database named:

```sql
CREATE DATABASE vehicle_fuel_db;
```

Update the database credentials in:

```text
config/settings.py
```

Use your local PostgreSQL username and password.

### 5. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create an Admin Account

```bash
python manage.py createsuperuser
```

Follow the instructions to create your administrator account.

### 7. Run the Application

```bash
python manage.py runserver
```

Open your browser and visit:

http://127.0.0.1:8000/

## Application Modules

| Module | Description |
|---|---|
| Dashboard | Displays fleet statistics and fuel summaries. |
| Accounts | Handles authentication and user roles. |
| Vehicles | Manages vehicle information. |
| Drivers | Manages driver information. |
| Fuel | Records fuel transactions and fuel rates. |
| Analytics | Provides fuel consumption and performance insights. |
| Predictions | Estimates future fuel requirements and expenses. |
| Reports | Generates fuel-related reports. |
| API | Provides REST API functionality. |

## Fuel Prediction

The application provides rule-based fuel estimates using historical fuel transaction records.

The prediction module estimates:

- Average daily fuel consumption.
- Estimated days until refuelling.
- Monthly fuel consumption.
- Expected monthly fuel expenses.

These calculations are estimates based on available fuel history and are not machine-learning predictions.

## Future Enhancements

- Advanced fuel consumption forecasting.
- Improved analytics and visualization.
- Mobile-friendly fleet management.
- GPS-based vehicle tracking.
- Automated maintenance reminders.
- Enhanced security and audit logging.

## Author
**Aswin Kumar T S**

- GitHub: [AswinGituhub](https://github.com/AswinGituhub)
- Project Repository: [Fuel Fleet Monitoring System](https://github.com/AswinGituhub/Fuel_Fleet_Monotring_System)

Developed as an academic project.

## License

This project does not currently include an open-source license. Add a LICENSE file if you intend to distribute it under specific licensing terms.