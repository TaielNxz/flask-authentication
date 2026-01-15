# Flask QuickStart Template

A quickstart template for Flask projects with MySQL database integration.

## Prerequisites

- Python 3.8 or higher
- MySQL Server installed and running
- pip (Python package installer)

## Setup Instructions

### 1. Create virtual environment
```bash
python -m venv .venv
```

### 2. Activate virtual environment
**Windows (CMD):**
```bash
.venv\Scripts\activate
```

**Windows (PowerShell):**
```bash
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Copy the example environment file and edit with your actual database credentials:
```bash
copy .env.example .env
```

Edit `.env` file with your MySQL credentials:
- `DB_USER`: Your MySQL username
- `DB_PASSWORD`: Your MySQL password
- `DB_HOST`: Database host (default: localhost)
- `DB_PORT`: Database port (default: 3306)
- `DB_DATABASE_NAME`: Your database name
- `SECRET_KEY`: A secure secret key for Flask sessions

### 5. Run the project
**Important:** Make sure MySQL Database is running before starting the application.

```bash
python run.py
```

The application will be available at `http://127.0.0.1:5000/`

## Project Structure

```
├── app/
│   ├── models/       # Database models
│   ├── routes/       # Application routes
│   ├── static/       # CSS, JS, images
│   ├── templates/    # HTML templates
│   └── utils/        # Utility functions
├── .env              # Environment variables (not in git)
├── .env.example      # Example environment file
├── config.py         # Configuration settings
├── requirements.txt  # Python dependencies
└── run.py           # Application entry point
```