"""
CRUD operations for the AI Test Automation Platform
"""
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import uuid

from database import (
    Project, TestCase, TestStep, TestRun, TestExecution,
    TestLog, ProjectFile, AITestFlow, TestStatus
)


# ==================== PROJECT OPERATIONS ====================

def create_project(db: Session, name: str, description: str = None, platform: str = None) -> Project:
    """Create a new project"""
    project = Project(
        name=name,
        description=description,
        platform=platform
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def get_project(db: Session, project_id: int) -> Optional[Project]:
    """Get project by ID"""
    return db.query(Project).filter(Project.id == project_id).first()


def get_project_by_name(db: Session, name: str) -> Optional[Project]:
    """Get project by name"""
    return db.query(Project).filter(Project.name == name).first()


def get_all_projects(db: Session, skip: int = 0, limit: int = 100) -> List[Project]:
    """Get all projects with pagination"""
    return db.query(Project).offset(skip).limit(limit).all()


def update_project(db: Session, project_id: int, **kwargs) -> Optional[Project]:
    """Update project details"""
    project = get_project(db, project_id)
    if project:
        for key, value in kwargs.items():
            if hasattr(project, key):
                setattr(project, key, value)
        project.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(project)
    return project


def delete_project(db: Session, project_id: int) -> bool:
    """Delete a project"""
    project = get_project(db, project_id)
    if project:
        db.delete(project)
        db.commit()
        return True
    return False


# ==================== TEST CASE OPERATIONS ====================

def create_test_case(
    db: Session,
    project_id: int,
    name: str,
    description: str = None,
    instructions: str = None,
    test_type: str = None,
    priority: int = 1
) -> TestCase:
    """Create a new test case"""
    test_case = TestCase(
        project_id=project_id,
        name=name,
        description=description,
        instructions=instructions,
        test_type=test_type,
        priority=priority
    )
    db.add(test_case)
    db.commit()
    db.refresh(test_case)
    return test_case


def get_test_case(db: Session, test_case_id: int) -> Optional[TestCase]:
    """Get test case by ID"""
    return db.query(TestCase).filter(TestCase.id == test_case_id).first()


def get_project_test_cases(db: Session, project_id: int, active_only: bool = True) -> List[TestCase]:
    """Get all test cases for a project"""
    query = db.query(TestCase).filter(TestCase.project_id == project_id)
    if active_only:
        query = query.filter(TestCase.is_active == True)
    return query.all()


def update_test_case(db: Session, test_case_id: int, **kwargs) -> Optional[TestCase]:
    """Update test case"""
    test_case = get_test_case(db, test_case_id)
    if test_case:
        for key, value in kwargs.items():
            if hasattr(test_case, key):
                setattr(test_case, key, value)
        test_case.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(test_case)
    return test_case


def delete_test_case(db: Session, test_case_id: int) -> bool:
    """Delete a test case"""
    test_case = get_test_case(db, test_case_id)
    if test_case:
        db.delete(test_case)
        db.commit()
        return True
    return False


# ==================== TEST STEP OPERATIONS ====================

def add_test_step(
    db: Session,
    test_case_id: int,
    step_number: int,
    action: str,
    target: str = None,
    value: str = None,
    description: str = None
) -> TestStep:
    """Add a step to a test case"""
    step = TestStep(
        test_case_id=test_case_id,
        step_number=step_number,
        action=action,
        target=target,
        value=value,
        description=description
    )
    db.add(step)
    db.commit()
    db.refresh(step)
    return step


def get_test_steps(db: Session, test_case_id: int) -> List[TestStep]:
    """Get all steps for a test case"""
    return db.query(TestStep).filter(
        TestStep.test_case_id == test_case_id
    ).order_by(TestStep.step_number).all()


# ==================== TEST RUN OPERATIONS ====================

def create_test_run(
    db: Session,
    project_id: int,
    name: str = None,
    environment: str = "dev",
    device_info: str = None
) -> TestRun:
    """Create a new test run"""
    test_run = TestRun(
        project_id=project_id,
        name=name or f"Test Run {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}",
        environment=environment,
        device_info=device_info,
        status=TestStatus.PENDING
    )
    db.add(test_run)
    db.commit()
    db.refresh(test_run)
    return test_run


def get_test_run(db: Session, run_id: int) -> Optional[TestRun]:
    """Get test run by ID"""
    return db.query(TestRun).filter(TestRun.id == run_id).first()


def get_project_test_runs(db: Session, project_id: int, limit: int = 50) -> List[TestRun]:
    """Get test runs for a project"""
    return db.query(TestRun).filter(
        TestRun.project_id == project_id
    ).order_by(TestRun.started_at.desc()).limit(limit).all()


def update_test_run_status(
    db: Session,
    run_id: int,
    status: TestStatus,
    completed_at: datetime = None,
    duration: float = None
) -> Optional[TestRun]:
    """Update test run status"""
    test_run = get_test_run(db, run_id)
    if test_run:
        test_run.status = status
        if completed_at:
            test_run.completed_at = completed_at
        if duration:
            test_run.duration = duration

        # Count test results
        executions = db.query(TestExecution).filter(TestExecution.test_run_id == run_id).all()
        test_run.total_tests = len(executions)
        test_run.passed_tests = sum(1 for e in executions if e.status == TestStatus.PASSED)
        test_run.failed_tests = sum(1 for e in executions if e.status == TestStatus.FAILED)
        test_run.skipped_tests = sum(1 for e in executions if e.status == TestStatus.SKIPPED)

        db.commit()
        db.refresh(test_run)
    return test_run


# ==================== TEST EXECUTION OPERATIONS ====================

def create_test_execution(
    db: Session,
    test_run_id: int,
    test_case_id: int
) -> TestExecution:
    """Create a test execution record"""
    execution = TestExecution(
        test_run_id=test_run_id,
        test_case_id=test_case_id,
        status=TestStatus.PENDING
    )
    db.add(execution)
    db.commit()
    db.refresh(execution)
    return execution


def update_test_execution(
    db: Session,
    execution_id: int,
    status: TestStatus,
    completed_at: datetime = None,
    duration: float = None,
    error_message: str = None,
    stack_trace: str = None,
    screenshot_path: str = None,
    video_path: str = None
) -> Optional[TestExecution]:
    """Update test execution"""
    execution = db.query(TestExecution).filter(TestExecution.id == execution_id).first()
    if execution:
        execution.status = status
        if completed_at:
            execution.completed_at = completed_at
        if duration is not None:
            execution.duration = duration
        if error_message:
            execution.error_message = error_message
        if stack_trace:
            execution.stack_trace = stack_trace
        if screenshot_path:
            execution.screenshot_path = screenshot_path
        if video_path:
            execution.video_path = video_path

        db.commit()
        db.refresh(execution)
    return execution


# ==================== TEST LOG OPERATIONS ====================

def add_test_log(
    db: Session,
    execution_id: int,
    level: str,
    message: str
) -> TestLog:
    """Add a log entry for test execution"""
    log = TestLog(
        execution_id=execution_id,
        level=level,
        message=message
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def get_execution_logs(db: Session, execution_id: int) -> List[TestLog]:
    """Get all logs for a test execution"""
    return db.query(TestLog).filter(
        TestLog.execution_id == execution_id
    ).order_by(TestLog.timestamp).all()


# ==================== FILE OPERATIONS ====================

def save_project_file(
    db: Session,
    project_id: int,
    filename: str,
    file_path: str = None,
    file_type: str = None,
    content: bytes = None,
    mime_type: str = None,
    description: str = None
) -> ProjectFile:
    """Save a file associated with a project"""
    file_obj = ProjectFile(
        project_id=project_id,
        filename=filename,
        file_path=file_path,
        file_type=file_type,
        content=content,
        file_size=len(content) if content else 0,
        mime_type=mime_type,
        description=description
    )
    db.add(file_obj)
    db.commit()
    db.refresh(file_obj)
    return file_obj


def get_project_files(db: Session, project_id: int) -> List[ProjectFile]:
    """Get all files for a project"""
    return db.query(ProjectFile).filter(ProjectFile.project_id == project_id).all()


# ==================== AI FLOW OPERATIONS ====================

def create_ai_flow(
    db: Session,
    name: str,
    instructions: str,
    project_id: int = None,
    generated_code: str = None
) -> AITestFlow:
    """Create an AI test flow"""
    flow = AITestFlow(
        flow_id=str(uuid.uuid4()),
        project_id=project_id,
        name=name,
        instructions=instructions,
        generated_code=generated_code,
        status="pending"
    )
    db.add(flow)
    db.commit()
    db.refresh(flow)
    return flow


def get_ai_flow(db: Session, flow_id: str) -> Optional[AITestFlow]:
    """Get AI flow by flow_id"""
    return db.query(AITestFlow).filter(AITestFlow.flow_id == flow_id).first()


def update_ai_flow(db: Session, flow_id: str, **kwargs) -> Optional[AITestFlow]:
    """Update AI flow"""
    flow = get_ai_flow(db, flow_id)
    if flow:
        for key, value in kwargs.items():
            if hasattr(flow, key):
                setattr(flow, key, value)
        flow.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(flow)
    return flow
