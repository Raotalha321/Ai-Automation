"""
Database models and connection setup for AI Test Automation Platform
Using PostgreSQL with SQLAlchemy ORM
"""
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, ForeignKey, Boolean, LargeBinary, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import enum
import os

# Database URL from environment variable or default
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/ai_test_platform"
)

# Create engine
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Enums
class TestStatus(enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"


class FileType(enum.Enum):
    PYTHON = "python"
    JSON = "json"
    XML = "xml"
    SCREENSHOT = "screenshot"
    VIDEO = "video"
    OTHER = "other"


# Models
class Project(Base):
    """Project/Application under test"""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text)
    platform = Column(String(50))  # android, ios, web
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    test_cases = relationship("TestCase", back_populates="project", cascade="all, delete-orphan")
    test_runs = relationship("TestRun", back_populates="project", cascade="all, delete-orphan")
    files = relationship("ProjectFile", back_populates="project", cascade="all, delete-orphan")


class TestCase(Base):
    """Individual test case"""
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    instructions = Column(Text)  # AI-generated or manual instructions
    test_type = Column(String(50))  # functional, ui, integration, etc.
    priority = Column(Integer, default=1)  # 1=high, 2=medium, 3=low
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="test_cases")
    executions = relationship("TestExecution", back_populates="test_case", cascade="all, delete-orphan")
    test_steps = relationship("TestStep", back_populates="test_case", cascade="all, delete-orphan")


class TestStep(Base):
    """Steps within a test case"""
    __tablename__ = "test_steps"

    id = Column(Integer, primary_key=True, index=True)
    test_case_id = Column(Integer, ForeignKey("test_cases.id"), nullable=False)
    step_number = Column(Integer, nullable=False)
    action = Column(String(100))  # click, type, wait, verify, etc.
    target = Column(String(500))  # element locator
    value = Column(String(500))  # input value or expected value
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    test_case = relationship("TestCase", back_populates="test_steps")


class TestRun(Base):
    """A test run session (can contain multiple test executions)"""
    __tablename__ = "test_runs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String(255))
    environment = Column(String(100))  # dev, staging, production
    device_info = Column(Text)  # JSON string with device details
    status = Column(Enum(TestStatus), default=TestStatus.PENDING)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    duration = Column(Float)  # in seconds
    total_tests = Column(Integer, default=0)
    passed_tests = Column(Integer, default=0)
    failed_tests = Column(Integer, default=0)
    skipped_tests = Column(Integer, default=0)

    # Relationships
    project = relationship("Project", back_populates="test_runs")
    executions = relationship("TestExecution", back_populates="test_run", cascade="all, delete-orphan")


class TestExecution(Base):
    """Individual test case execution within a test run"""
    __tablename__ = "test_executions"

    id = Column(Integer, primary_key=True, index=True)
    test_run_id = Column(Integer, ForeignKey("test_runs.id"), nullable=False)
    test_case_id = Column(Integer, ForeignKey("test_cases.id"), nullable=False)
    status = Column(Enum(TestStatus), default=TestStatus.PENDING)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    duration = Column(Float)  # in seconds
    error_message = Column(Text)
    stack_trace = Column(Text)
    screenshot_path = Column(String(500))
    video_path = Column(String(500))

    # Relationships
    test_run = relationship("TestRun", back_populates="executions")
    test_case = relationship("TestCase", back_populates="executions")
    logs = relationship("TestLog", back_populates="execution", cascade="all, delete-orphan")


class TestLog(Base):
    """Detailed logs for test execution"""
    __tablename__ = "test_logs"

    id = Column(Integer, primary_key=True, index=True)
    execution_id = Column(Integer, ForeignKey("test_executions.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    level = Column(String(20))  # INFO, WARNING, ERROR, DEBUG
    message = Column(Text)

    # Relationships
    execution = relationship("TestExecution", back_populates="logs")


class ProjectFile(Base):
    """Files associated with projects (test scripts, screenshots, videos, etc.)"""
    __tablename__ = "project_files"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_type = Column(Enum(FileType))
    file_path = Column(String(500))  # relative or full path
    file_size = Column(Integer)  # in bytes
    mime_type = Column(String(100))
    description = Column(Text)
    content = Column(LargeBinary)  # for storing small files directly in DB
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="files")


class AITestFlow(Base):
    """AI-generated test flows"""
    __tablename__ = "ai_test_flows"

    id = Column(Integer, primary_key=True, index=True)
    flow_id = Column(String(100), unique=True, index=True)  # UUID
    project_id = Column(Integer, ForeignKey("projects.id"))
    name = Column(String(255), nullable=False)
    instructions = Column(Text)  # User's natural language instructions
    generated_code = Column(Text)  # AI-generated test code
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Database functions
def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database - create all tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created successfully!")


def drop_db():
    """Drop all tables - USE WITH CAUTION!"""
    print("WARNING: Dropping all database tables...")
    Base.metadata.drop_all(bind=engine)
    print("✓ All tables dropped!")


if __name__ == "__main__":
    # Initialize database
    init_db()
