# Database Setup Guide

This guide explains how to set up the MySQL database for the Medical Diagnosis Application.

## Prerequisites

- **MySQL 8.0+** installed and running
- **Python 3.12+** with required dependencies installed
- Database credentials with permission to create databases and tables

## Database Requirements

The application requires:
- **Database name**: `diagnosis_db`
- **Character set**: `utf8mb4` (for Unicode support including emoji and non-Latin scripts)
- **Collation**: `utf8mb4_unicode_ci`
- **Driver**: PyMySQL
- **Connection pooling**: Enabled with `pool_pre_ping=True`

## Setup Methods

You can initialize the database using either SQL scripts or Python scripts.

### Method 1: Using SQL Script (Recommended for Production)

1. **Start MySQL server** (if not already running):
   ```bash
   # On Linux/macOS
   sudo systemctl start mysql
   # or
   sudo service mysql start
   
   # On macOS with Homebrew
   brew services start mysql
   
   # On Windows
   net start MySQL80
   ```

2. **Run the initialization script**:
   ```bash
   mysql -u root -p < backend/init_db.sql
   ```
   
   Or connect to MySQL first, then run:
   ```bash
   mysql -u root -p
   ```
   ```sql
   source backend/init_db.sql;
   ```

3. **Verify tables were created**:
   ```sql
   USE diagnosis_db;
   SHOW TABLES;
   DESCRIBE patients;
   DESCRIBE visits;
   ```

### Method 2: Using Python Script (Recommended for Development)

1. **Configure environment variables**:
   
   Copy the example environment file:
   ```bash
   cp backend/.env.example backend/.env
   ```
   
   Edit `backend/.env` and update the database credentials:
   ```env
   DATABASE_URL=mysql+pymysql://your_user:your_password@localhost:3306/diagnosis_db?charset=utf8mb4
   ```

2. **Install Python dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **Run the initialization script**:
   ```bash
   python backend/init_db.py
   ```
   
   The script will:
   - Create the `diagnosis_db` database if it doesn't exist
   - Create the `patients` and `visits` tables
   - Verify the setup was successful

## Database Schema

### Patients Table

Stores comprehensive medical profiles for registered patients.

```sql
CREATE TABLE patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    age INT,
    gender VARCHAR(50),
    blood_type VARCHAR(10),
    allergies TEXT,
    chronic_conditions TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

**Fields:**
- `id`: Unique patient identifier (auto-increment)
- `name`: Patient name (required, max 255 characters)
- `age`: Patient age in years
- `gender`: Patient gender
- `blood_type`: Blood type (A+, A-, B+, B-, AB+, AB-, O+, O-)
- `allergies`: Known allergies (unlimited length TEXT field)
- `chronic_conditions`: Chronic medical conditions (unlimited length TEXT field)
- `created_at`: Registration timestamp

**Indexes:**
- Primary key on `id`
- Index on `created_at` for efficient date-based queries

### Visits Table

Stores diagnosis sessions and AI-generated assessments.

```sql
CREATE TABLE visits (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    symptoms TEXT NOT NULL,
    raw_assessment LONGTEXT,
    possible_conditions TEXT,
    red_flags TEXT,
    recommendation TEXT,
    urgency VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    INDEX idx_patient_id (patient_id),
    INDEX idx_visit_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

**Fields:**
- `id`: Unique visit identifier (auto-increment)
- `patient_id`: Reference to patient (foreign key with CASCADE delete)
- `symptoms`: Patient's symptom description (required, TEXT field)
- `raw_assessment`: Complete AI assessment text (LONGTEXT for unlimited length)
- `possible_conditions`: JSON string of possible diagnoses
- `red_flags`: JSON string of critical symptoms
- `recommendation`: AI-generated recommendations (TEXT field)
- `urgency`: Urgency level (immediate, within 24h, schedule appointment, monitor at home)
- `created_at`: Visit timestamp

**Indexes:**
- Primary key on `id`
- Foreign key on `patient_id` with CASCADE delete
- Index on `patient_id` for efficient patient history queries
- Index on `created_at` for date-based sorting

**Relationships:**
- Each visit belongs to one patient
- Deleting a patient cascades to delete all their visits

## Connection Configuration

The application uses SQLAlchemy with the following configuration:

```python
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Validate connections before use
    echo=False,          # Disable SQL logging in production
    connect_args={
        "charset": "utf8mb4"  # Unicode support
    }
)
```

**Key features:**
- **pool_pre_ping=True**: Automatically validates connections before use, preventing stale connection errors
- **utf8mb4 charset**: Supports all Unicode characters including emoji and non-Latin scripts
- **Connection pooling**: Reuses database connections for better performance

## Troubleshooting

### Connection Refused

**Error**: `Can't connect to MySQL server on 'localhost'`

**Solutions**:
1. Verify MySQL is running:
   ```bash
   sudo systemctl status mysql
   ```
2. Check MySQL is listening on port 3306:
   ```bash
   netstat -an | grep 3306
   ```

### Access Denied

**Error**: `Access denied for user 'user'@'localhost'`

**Solutions**:
1. Verify credentials in `.env` file are correct
2. Grant necessary permissions:
   ```sql
   GRANT ALL PRIVILEGES ON diagnosis_db.* TO 'your_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

### Database Already Exists

If you need to reset the database:

```sql
DROP DATABASE IF EXISTS diagnosis_db;
```

Then re-run the initialization script.

### Character Set Issues

**Error**: Unicode characters not displaying correctly

**Solutions**:
1. Verify database charset:
   ```sql
   SELECT DEFAULT_CHARACTER_SET_NAME, DEFAULT_COLLATION_NAME
   FROM information_schema.SCHEMATA
   WHERE SCHEMA_NAME = 'diagnosis_db';
   ```
   Should return: `utf8mb4` and `utf8mb4_unicode_ci`

2. Verify table charset:
   ```sql
   SELECT TABLE_NAME, TABLE_COLLATION
   FROM information_schema.TABLES
   WHERE TABLE_SCHEMA = 'diagnosis_db';
   ```

## Testing the Setup

After initialization, test the database connection:

```bash
cd backend
python -c "from database import engine; print('✓ Database connection successful' if engine.connect() else '✗ Connection failed')"
```

Or start the FastAPI server and check the health endpoint:

```bash
uvicorn main:app --reload
```

Then visit: http://localhost:8000/health

Expected response:
```json
{
  "status": "healthy",
  "database": "connected"
}
```

## Maintenance

### Backup Database

```bash
mysqldump -u root -p diagnosis_db > backup_$(date +%Y%m%d).sql
```

### Restore Database

```bash
mysql -u root -p diagnosis_db < backup_20240101.sql
```

### View Database Statistics

```sql
USE diagnosis_db;

-- Count patients
SELECT COUNT(*) as total_patients FROM patients;

-- Count visits
SELECT COUNT(*) as total_visits FROM visits;

-- Recent visits
SELECT p.name, v.created_at, v.urgency
FROM visits v
JOIN patients p ON v.patient_id = p.id
ORDER BY v.created_at DESC
LIMIT 10;
```

## Security Recommendations

1. **Use strong passwords** for database users
2. **Limit user permissions** to only what's needed:
   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE ON diagnosis_db.* TO 'app_user'@'localhost';
   ```
3. **Never commit** `.env` file with real credentials to version control
4. **Use environment variables** in production, not `.env` files
5. **Enable SSL/TLS** for database connections in production
6. **Regular backups** of patient data
7. **Monitor database logs** for suspicious activity

## Next Steps

After database setup:

1. Start the backend server:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

2. Verify the API is working:
   - Health check: http://localhost:8000/health
   - API docs: http://localhost:8000/docs

3. Start the frontend development server:
   ```bash
   cd frontend
   npm run dev
   ```

4. Access the application at: http://localhost:5173
