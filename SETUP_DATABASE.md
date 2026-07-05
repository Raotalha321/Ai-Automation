# Database Setup Guide

## PostgreSQL Database for AI Test Automation Platform

This guide will help you set up PostgreSQL database for storing test cases, test runs, results, and project files.

---

## 1. Install PostgreSQL

### Windows:
1. Download PostgreSQL installer from: https://www.postgresql.org/download/windows/
2. Run the installer (recommended version: 14.x or higher)
3. During installation:
   - Set password for `postgres` user (remember this!)
   - Default port: `5432`
   - Install pgAdmin (GUI tool) - optional but recommended

### macOS:
```bash
brew install postgresql@14
brew services start postgresql@14
```

### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

---

## 2. Create Database

### Option A: Using psql command line
```bash
# Login as postgres user
psql -U postgres

# Create database
CREATE DATABASE ai_test_platform;

# Create user (optional, for security)
CREATE USER test_admin WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE ai_test_platform TO test_admin;

# Exit
\q
```

### Option B: Using pgAdmin (GUI)
1. Open pgAdmin
2. Right-click on "Databases" → "Create" → "Database"
3. Name: `ai_test_platform`
4. Click "Save"

---

## 3. Configure Environment Variables

Create a `.env` file in the `ai_platform` directory:

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` and update with your database credentials:
```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/ai_test_platform
```

**Connection String Format:**
```
postgresql://[username]:[password]@[host]:[port]/[database_name]
```

Example configurations:
- Local default: `postgresql://postgres:postgres@localhost:5432/ai_test_platform`
- Custom user: `postgresql://test_admin:mypassword@localhost:5432/ai_test_platform`
- Remote server: `postgresql://user:pass@192.168.1.100:5432/ai_test_platform`

---

## 4. Install Python Dependencies

```bash
cd ai_platform/backend
pip install -r requirements.txt
```

This installs:
- `sqlalchemy` - ORM for database operations
- `psycopg2-binary` - PostgreSQL adapter
- `fastapi` - Web framework
- `alembic` - Database migrations (optional)

---

## 5. Initialize Database Tables

Run the initialization script:

```bash
cd backend
python init_db.py
```

This will create all the tables:
- `projects` - Store test projects/applications
- `test_cases` - Individual test cases
- `test_steps` - Steps within test cases
- `test_runs` - Test execution sessions
- `test_executions` - Individual test results
- `test_logs` - Detailed execution logs
- `project_files` - Screenshots, videos, test scripts
- `ai_test_flows` - AI-generated test flows

---

## 6. Verify Setup

```bash
# Check if tables were created
psql -U postgres -d ai_test_platform -c "\dt"
```

You should see all 8 tables listed.

---

## Database Schema Overview

### Projects
- Stores information about applications under test
- Each project can have multiple test cases and test runs

### Test Cases
- Individual test scenarios
- Contains instructions, test type, priority
- Can be AI-generated or manually created

### Test Steps
- Granular steps within a test case
- Actions: click, type, wait, verify, etc.

### Test Runs
- Execution sessions containing multiple test executions
- Tracks overall status, duration, pass/fail counts

### Test Executions
- Individual test case execution within a run
- Stores results, screenshots, videos, error details

### Test Logs
- Detailed logs for debugging
- Timestamps and log levels (INFO, ERROR, etc.)

### Project Files
- Store test scripts, screenshots, videos
- Can store content in DB or reference file paths

### AI Test Flows
- AI-generated test flows from natural language
- Stores instructions and generated code

---

## Common Operations

### Connect to Database
```bash
psql -U postgres -d ai_test_platform
```

### List Tables
```sql
\dt
```

### View Table Structure
```sql
\d projects
\d test_cases
```

### Query Data
```sql
SELECT * FROM projects;
SELECT * FROM test_runs ORDER BY started_at DESC LIMIT 10;
```

### Backup Database
```bash
pg_dump -U postgres ai_test_platform > backup.sql
```

### Restore Database
```bash
psql -U postgres -d ai_test_platform < backup.sql
```

---

## Troubleshooting

### Cannot connect to database
1. Check if PostgreSQL is running:
   ```bash
   # Windows
   services.msc  # Look for postgresql-x64-14
   
   # macOS/Linux
   sudo systemctl status postgresql
   ```

2. Verify connection details in `.env` file
3. Check firewall settings (port 5432)

### Permission denied
```bash
# Grant permissions
psql -U postgres
GRANT ALL PRIVILEGES ON DATABASE ai_test_platform TO postgres;
```

### Password authentication failed
- Check username/password in DATABASE_URL
- Reset postgres password if needed

### Port already in use
- Default PostgreSQL port is 5432
- Change in `postgresql.conf` if needed

---

## Migration to Production

For production deployment:

1. **Use environment-specific credentials:**
   ```env
   DATABASE_URL=postgresql://prod_user:strong_password@prod-server:5432/ai_test_platform
   ```

2. **Enable SSL:**
   ```env
   DATABASE_URL=postgresql://user:pass@host:5432/db?sslmode=require
   ```

3. **Use connection pooling** (already configured in SQLAlchemy)

4. **Set up regular backups:**
   ```bash
   # Daily backup cron job
   0 2 * * * pg_dump -U postgres ai_test_platform > /backups/db_$(date +\%Y\%m\%d).sql
   ```

5. **Monitor database performance:**
   - Use pgAdmin or other monitoring tools
   - Set up alerts for connection limits, disk space

---

## Next Steps

1. ✓ Database is set up
2. Update your backend API to use the database (see `database.py` and `crud.py`)
3. Run the FastAPI server: `python main.py`
4. Start creating test projects and test cases!

---

## Support

For issues or questions:
- PostgreSQL Docs: https://www.postgresql.org/docs/
- SQLAlchemy Docs: https://docs.sqlalchemy.org/
- Project Issues: [Your issue tracker]
