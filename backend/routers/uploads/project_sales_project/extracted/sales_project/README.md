# 📊 Sales Growth Trend Analysis System
### Full Stack Web Application — Production Ready

---

## 🏗️ PROJECT OVERVIEW

A professional, production-grade sales analytics dashboard built with **Flask**, **MySQL**, **Pandas**, **Scikit-learn**, and **Chart.js**. Authenticated users can manage sales records, visualize trends, and receive AI-powered 6-month revenue forecasts.

---

## ⚙️ TECH STACK

| Layer      | Technology                              |
|------------|-----------------------------------------|
| Frontend   | HTML5, CSS3, Bootstrap 5, Chart.js 4    |
| Backend    | Python 3.11+, Flask 3.0                 |
| Database   | MySQL 8.x                               |
| Analytics  | Pandas, NumPy, Scikit-learn             |
| Auth       | Werkzeug (PBKDF2 password hashing)      |
| Deployment | Any Python-compatible server (Gunicorn) |

---

## 📁 PROJECT STRUCTURE

```
sales_project/
│
├── app.py              ← Flask application factory
├── config.py           ← Environment configuration
├── models.py           ← DB connection + ORM-style models
├── routes.py           ← All API & page routes (Blueprint)
├── requirements.txt    ← Python dependencies
├── database.sql        ← MySQL schema + sample data
│
├── services/
│   ├── __init__.py
│   └── analytics.py    ← Pandas/NumPy/Scikit-learn engine
│
├── templates/
│   ├── base.html       ← Sidebar + Topbar layout shell
│   ├── login.html      ← Combined login/register page
│   ├── index.html      ← Analytics dashboard
│   ├── add_sales.html  ← Add/view sales form
│   ├── sales_report.html ← Paginated table with CRUD
│   └── error.html      ← 404/500 error page
│
└── static/
    ├── css/
    │   └── style.css   ← Custom dark UI theme
    └── js/
        └── dashboard.js ← Chart.js rendering engine
```

---

## 🚀 SETUP & RUN LOCALLY

### Prerequisites
- Python 3.11+
- MySQL 8.x
- pip

### Step 1 — Clone or extract project
```bash
unzip sales_project.zip
cd sales_project
```

### Step 2 — Create virtual environment
```bash
python -m venv venv

# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Configure database
Edit `config.py` or create a `.env` file:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=sales_analysis
SECRET_KEY=your-very-long-random-secret-key-here
```

### Step 5 — Set up MySQL database
```bash
mysql -u root -p < database.sql
```

### Step 6 — Create admin user
Open a Python shell:
```python
from werkzeug.security import generate_password_hash
print(generate_password_hash("Admin@1234"))
```
Then update the placeholder in `database.sql` users INSERT, or use the /register page.

### Step 7 — Run the application
```bash
# Development
python app.py

# OR with environment variable
FLASK_ENV=development python app.py
```

### Step 8 — Open in browser
```
http://localhost:5000
```

Register a new account (or use the admin credentials you set), then explore the dashboard!

---

## 🗄️ ER DIAGRAM EXPLANATION

```
┌──────────────────────┐         ┌──────────────────────────────────────┐
│       users          │         │              sales                    │
├──────────────────────┤         ├──────────────────────────────────────┤
│ id (PK, AUTO_INC)    │         │ id (PK, AUTO_INC)                    │
│ username VARCHAR(100)│         │ order_id VARCHAR(50) UNIQUE          │
│ email VARCHAR(150)   │         │ order_date DATE                       │
│ password VARCHAR(255)│         │ product_name VARCHAR(150)            │
│ created_at TIMESTAMP │         │ category VARCHAR(100)                 │
└──────────────────────┘         │ region VARCHAR(100)                   │
                                  │ sales_amount DECIMAL(10,2)           │
Relationship: users manage        │ quantity INT                          │
sales via session auth.           │ profit DECIMAL(10,2)                 │
No FK needed — auth is            │ created_at TIMESTAMP                 │
session-based.                    │ updated_at TIMESTAMP                 │
                                  └──────────────────────────────────────┘
```

**Indexes:**
- `users.email` — fast login lookup
- `sales.order_date` — date-range queries
- `sales.category` — category analytics
- `sales.region` — region analytics
- `sales.product_name` — product search

---

## 📡 API DOCUMENTATION

### Authentication
All API endpoints require an active session (login first).
Returns `401` JSON if not authenticated.

### Endpoints

#### Auth
| Method | Endpoint    | Body                              | Description       |
|--------|-------------|-----------------------------------|-------------------|
| POST   | /login      | Form: email, password             | Authenticate user |
| POST   | /register   | Form: username, email, password   | Create account    |
| GET    | /logout     | —                                 | Destroy session   |

#### Sales CRUD
| Method | Endpoint                  | Body/Params        | Description         |
|--------|---------------------------|--------------------|---------------------|
| POST   | /api/add-sale             | JSON sale object   | Create sales record |
| GET    | /api/get-sales            | ?page=1&per_page=20| Paginated sales list|
| GET    | /api/get-sale/<id>        | —                  | Single sale record  |
| PUT    | /api/update-sale/<id>     | JSON sale object   | Update a record     |
| DELETE | /api/delete-sale/<id>     | —                  | Delete a record     |

#### Analytics
| Method | Endpoint            | Description                        |
|--------|---------------------|------------------------------------|
| GET    | /api/dashboard-data | Full KPI + chart analytics payload |
| GET    | /api/forecast       | 6-month ML regression forecast     |

### Sample Request — Add Sale
```json
POST /api/add-sale
Content-Type: application/json

{
  "order_id":     "ORD-2025-001",
  "order_date":   "2025-01-15",
  "product_name": "MacBook Pro M4",
  "category":     "Electronics",
  "region":       "North",
  "sales_amount": 2499.00,
  "quantity":     2,
  "profit":       749.70
}
```

### Sample Response — Dashboard Data
```json
{
  "success": true,
  "data": {
    "kpis": {
      "total_sales": 87654.32,
      "total_profit": 26295.00,
      "total_orders": 74,
      "total_quantity": 348,
      "yoy_growth": 18.5,
      "profit_margin": 30.0,
      "avg_order_value": 1184.52
    },
    "monthly_sales": [...],
    "growth_rate": [...],
    "moving_avg": [...],
    "top_products": [...],
    "region_performance": [...],
    "category_performance": [...]
  }
}
```

---

## 📈 DATA ANALYTICS METHODOLOGY

### 1. Monthly Aggregation
Groups `order_date` by Year-Month period, sums `sales_amount`, `profit`.

### 2. Month-over-Month (MoM) Growth %
```
MoM% = ((Current Month Sales - Previous Month Sales) / Previous Month Sales) × 100
```
Computed via `pandas.Series.pct_change()`.

### 3. Year-over-Year (YoY) Growth %
Compares last two full calendar years.

### 4. 3-Month Moving Average
Rolling window of 3 months applied to monthly sales series.
Smooths short-term volatility to reveal the underlying trend.

### 5. Top 5 Products
GroupBy `product_name`, sort descending by `sum(sales_amount)`.

### 6. Region / Category Performance
GroupBy respective field, compute sales, profit, order count, margin.

### 7. Sales Forecasting (Linear Regression)
- **Input**: Monthly aggregated sales (historical)
- **Feature (X)**: Integer time index (0, 1, 2, …, n)
- **Target (y)**: Monthly sales amount
- **Model**: `sklearn.linear_model.LinearRegression`
- **Output**: Next 6 months predicted sales + R² score
- **Displayed**: Actual, fitted (in-sample), and forecast lines on one chart

---

## 🔒 SECURITY IMPLEMENTATION

| Concern              | Implementation                                  |
|----------------------|-------------------------------------------------|
| Password storage     | PBKDF2-SHA256 via `werkzeug.security`           |
| SQL injection        | Parameterized queries with `%s` placeholders    |
| Authentication       | Flask server-side session (signed cookie)       |
| Input validation     | Server-side validation in `routes.py`           |
| Error handling       | Try/except on all DB operations, JSON errors    |
| Security headers     | X-Content-Type-Options, X-Frame-Options, etc.   |
| Session expiry       | `PERMANENT_SESSION_LIFETIME = 3600` (1 hour)   |

---

## 💼 BUSINESS INSIGHTS

### What this system reveals:
1. **Revenue seasonality** — Monthly chart shows Q4 holiday spikes
2. **Category profitability** — Electronics has highest sales; Books highest margin %
3. **Regional gaps** — Identify underperforming territories for sales team focus
4. **Product portfolio** — Top 5 chart guides inventory and marketing investment
5. **Growth trajectory** — YoY growth % validates strategic decisions
6. **Revenue forecasting** — 6-month prediction enables cash flow planning
7. **Trend smoothing** — Moving average filters noise, reveals real direction

---

## 📝 RESUME-READY DESCRIPTION

> **Sales Growth Trend Analysis System** | Full Stack Web Application
>
> Designed and developed a production-ready sales analytics platform using **Python Flask**, **MySQL**, and **Chart.js**. Implemented RESTful APIs serving KPI metrics, MoM/YoY growth calculations, 3-month moving averages, and 6-month sales forecasting via **Scikit-learn Linear Regression**. Built a dark-themed responsive dashboard with **Bootstrap 5** featuring 7 interactive visualizations. Secured with **PBKDF2 password hashing**, parameterized SQL queries, and server-side session authentication. Followed **clean architecture** principles with separation of concerns across models, routes, services, and templates layers.

---

## 🎤 TECHNICAL INTERVIEW EXPLANATION

**Q: Walk me through the architecture of this project.**

A: I followed a layered clean architecture pattern:
- **Presentation layer** (templates/ + static/) handles all UI rendering and user interaction
- **Route layer** (routes.py) processes HTTP requests, validates input, and orchestrates calls
- **Service layer** (services/analytics.py) contains all business logic — this is where Pandas and Scikit-learn live, completely decoupled from Flask
- **Data layer** (models.py) wraps all MySQL operations with parameterized queries

This separation means I could swap Flask for FastAPI, or MySQL for PostgreSQL, by only changing the respective layer.

**Q: How does the forecasting work?**

A: I encode time as a monotonic integer index and train `sklearn.LinearRegression` on monthly aggregated sales. The model learns the linear trend component. For each of the next 6 months, I compute the next index value and call `model.predict()`. I return the R² score so users can see how well the linear assumption fits their data. For production, I'd enhance this with ARIMA or Prophet for seasonality handling.

**Q: How did you prevent SQL injection?**

A: All queries use parameterized placeholders (`%s`) with `mysql.connector`. I never concatenate user input directly into SQL strings. The `execute_query()` helper in models.py centralizes all DB access, so there's a single place to audit.

---

## 🤝 HR INTERVIEW EXPLANATION

**Q: What is this project about?**

A: I built a complete web application that helps businesses understand and predict their sales performance. Instead of just showing raw numbers, it transforms sales data into actionable insights — like which products are growing fastest, which regions need attention, and what revenue to expect over the next 6 months.

**Q: What challenges did you face?**

A: The biggest challenge was the forecasting feature. I had to think carefully about how to present predictions honestly — showing both the historical data, the regression fit, and the forecast on a single chart so users can judge the model's accuracy themselves. I also spent time on the architecture to keep analytics logic completely separate from web code, which makes the system much easier to test and maintain.

**Q: Why would a company want this?**

A: Most businesses track sales in spreadsheets. This gives them a live, interactive dashboard that automatically calculates growth rates, spots top performers, and generates 6-month forecasts — capabilities that typically require a data analyst team. It directly supports sales planning, inventory decisions, and investor reporting.

---

## 🔧 PRODUCTION DEPLOYMENT CHECKLIST

- [ ] Set `SECRET_KEY` to a long random string (e.g., `python -c "import secrets; print(secrets.token_hex(32))"`)
- [ ] Set `FLASK_ENV=production`
- [ ] Use `gunicorn -w 4 "app:create_app()"` instead of Flask dev server
- [ ] Put behind nginx reverse proxy
- [ ] Enable MySQL SSL connections
- [ ] Set up proper logging to file
- [ ] Configure session store (Redis for multi-worker deployments)
- [ ] Add rate limiting (Flask-Limiter)
- [ ] Enable HTTPS (Let's Encrypt)

---

## 📦 DEPENDENCIES

```
Flask==3.0.0
Flask-Session==0.6.0
mysql-connector-python==8.3.0
pandas==2.2.0
numpy==1.26.3
scikit-learn==1.4.0
Werkzeug==3.0.1
python-dotenv==1.0.0
```

---

*Built with ❤️ — Clean Code, Clean Architecture, Professional Results*
