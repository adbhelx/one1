from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import jwt
from passlib.context import CryptContext
from fastapi.responses import StreamingResponse
from pdf_utils import create_student_report_pdf, create_class_report_pdf

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI()
api_router = APIRouter(prefix="/api")

security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    email: EmailStr
    full_name: str
    role: str
    password_hash: str = ""
    parent_id: Optional[str] = None
    children_ids: List[str] = []
    class_id: Optional[str] = None
    is_class_leader: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    full_name: str
    password: str
    role: str
    class_id: Optional[str] = None

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    token: str
    user: Dict[str, Any]

class Student(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    full_name: str
    class_id: str
    parent_id: str
    enrollment_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "active"

class Class(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    grade_level: str
    teacher_id: str
    year: str

class Subject(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    class_id: str
    teacher_id: str

class Attendance(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_id: str
    class_id: str
    subject_id: str
    date: str
    status: str
    submitted_by: str
    is_confirmed: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AttendanceCreate(BaseModel):
    student_id: str
    class_id: str
    subject_id: str
    date: str
    status: str

class Grade(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_id: str
    subject_id: str
    assignment_name: str
    score: float
    max_score: float
    date: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class GradeCreate(BaseModel):
    student_id: str
    subject_id: str
    assignment_name: str
    score: float
    max_score: float
    date: str

class Assignment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    subject_id: str
    class_id: str
    due_date: str
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AssignmentCreate(BaseModel):
    title: str
    description: str
    subject_id: str
    class_id: str
    due_date: str

class AssignmentSubmission(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    assignment_id: str
    student_id: str
    submitted_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "submitted"

class Notification(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    title: str
    message: str
    type: str
    is_read: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class NotificationCreate(BaseModel):
    user_id: str
    title: str
    message: str
    type: str

class Invoice(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_id: str
    amount: float
    description: str
    due_date: str
    status: str = "pending"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class InvoiceCreate(BaseModel):
    student_id: str
    amount: float
    description: str
    due_date: str

class Payment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    invoice_id: str
    amount: float
    payment_date: str
    payment_method: str
    receipt_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PaymentCreate(BaseModel):
    invoice_id: str
    amount: float
    payment_date: str
    payment_method: str
    receipt_url: Optional[str] = None

class Behavior(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_id: str
    type: str  # "positive", "negative_minor", "negative_major"
    title: str
    description: str
    recorded_by: str
    date: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BehaviorCreate(BaseModel):
    student_id: str
    type: str
    title: str
    description: str
    date: str

class Alert(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_id: str
    type: str  # "absence", "grade", "late", "homework"
    severity: str  # "low", "medium", "high"
    message: str
    is_resolved: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Event(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    event_type: str  # "exam", "holiday", "meeting", "assignment"
    date: str
    class_id: Optional[str] = None
    subject_id: Optional[str] = None
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class EventCreate(BaseModel):
    title: str
    description: str
    event_type: str
    date: str
    class_id: Optional[str] = None
    subject_id: Optional[str] = None

class Announcement(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    content: str
    target_role: str  # "all", "parent", "teacher", "student"
    priority: str  # "low", "medium", "high"
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AnnouncementCreate(BaseModel):
    title: str
    content: str
    target_role: str
    priority: str

class Message(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    from_user_id: str
    to_user_id: str
    subject: str
    content: str
    is_read: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MessageCreate(BaseModel):
    to_user_id: str
    subject: str
    content: str

class Schedule(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    class_id: str
    subject_id: str
    day_of_week: str
    start_time: str
    end_time: str

class ScheduleCreate(BaseModel):
    class_id: str
    subject_id: str
    day_of_week: str
    start_time: str
    end_time: str

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token منتهي الصلاحية")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Token غير صالح")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = verify_token(token)
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="مستخدم غير مصرح")
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    return user

@api_router.post("/auth/register", response_model=User)
async def register(user_data: UserCreate):
    existing = await db.users.find_one({"username": user_data.username}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="اسم المستخدم موجود بالفعل")
    
    hashed_password = pwd_context.hash(user_data.password)
    user_dict = user_data.model_dump()
    user_dict.pop('password')
    
    user = User(**user_dict, password_hash=hashed_password)
    doc = user.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.users.insert_one(doc)
    user.password_hash = ""
    return user

@api_router.post("/auth/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    user = await db.users.find_one({"username": login_data.username}, {"_id": 0})
    if not user or not pwd_context.verify(login_data.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="اسم المستخدم أو كلمة المرور غير صحيحة")
    
    token = create_access_token({"user_id": user['id'], "role": user['role']})
    user.pop('password_hash', None)
    
    return LoginResponse(token=token, user=user)

@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    current_user.pop('password_hash', None)
    return current_user

@api_router.get("/students", response_model=List[Student])
async def get_students(current_user: dict = Depends(get_current_user)):
    students = await db.students.find({}, {"_id": 0}).to_list(1000)
    return students

@api_router.get("/students/{student_id}")
async def get_student(student_id: str, current_user: dict = Depends(get_current_user)):
    student = await db.students.find_one({"id": student_id}, {"_id": 0})
    if not student:
        raise HTTPException(status_code=404, detail="الطالب غير موجود")
    return student

@api_router.get("/parent/{parent_id}/children")
async def get_parent_children(parent_id: str, current_user: dict = Depends(get_current_user)):
    students = await db.students.find({"parent_id": parent_id}, {"_id": 0}).to_list(100)
    return students

@api_router.get("/student/{student_id}/dashboard")
async def get_student_dashboard(student_id: str, current_user: dict = Depends(get_current_user)):
    student = await db.students.find_one({"id": student_id}, {"_id": 0})
    if not student:
        raise HTTPException(status_code=404, detail="الطالب غير موجود")
    
    attendance_records = await db.attendance.find({"student_id": student_id}, {"_id": 0}).to_list(1000)
    grades = await db.grades.find({"student_id": student_id}, {"_id": 0}).to_list(1000)
    assignments = await db.assignments.find({"class_id": student['class_id']}, {"_id": 0}).to_list(100)
    submissions = await db.assignment_submissions.find({"student_id": student_id}, {"_id": 0}).to_list(100)
    
    total_days = len(set([a['date'] for a in attendance_records]))
    present_days = len([a for a in attendance_records if a['status'] == 'present'])
    absent_days = len([a for a in attendance_records if a['status'] == 'absent'])
    late_days = len([a for a in attendance_records if a['status'] == 'late'])
    
    attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 100
    
    total_assignments = len(assignments)
    completed_assignments = len(submissions)
    assignment_completion = (completed_assignments / total_assignments * 100) if total_assignments > 0 else 0
    
    total_score = sum([g['score'] for g in grades])
    max_total = sum([g['max_score'] for g in grades])
    average_grade = (total_score / max_total * 100) if max_total > 0 else 0
    
    # Calculate class average for comparison
    class_students = await db.students.find({"class_id": student['class_id']}, {"_id": 0}).to_list(1000)
    class_grades_total = 0
    class_students_with_grades = 0
    
    for cls_student in class_students:
        cls_grades = await db.grades.find({"student_id": cls_student['id']}, {"_id": 0}).to_list(100)
        if cls_grades:
            cls_total = sum([g['score'] for g in cls_grades])
            cls_max = sum([g['max_score'] for g in cls_grades])
            if cls_max > 0:
                class_grades_total += (cls_total / cls_max * 100)
                class_students_with_grades += 1
    
    class_average = (class_grades_total / class_students_with_grades) if class_students_with_grades > 0 else 0
    
    # Get monthly performance trend (last 6 months)
    from datetime import datetime, timedelta
    monthly_performance = []
    for i in range(5, -1, -1):
        month_start = (datetime.now() - timedelta(days=30*i)).strftime("%Y-%m")
        month_grades = [g for g in grades if g['date'].startswith(month_start)]
        if month_grades:
            month_score = sum([g['score'] for g in month_grades])
            month_max = sum([g['max_score'] for g in month_grades])
            month_avg = (month_score / month_max * 100) if month_max > 0 else 0
            monthly_performance.append({
                "month": month_start,
                "average": round(month_avg, 1)
            })
    
    # Get behaviors
    behaviors = await db.behaviors.find({"student_id": student_id}, {"_id": 0}).sort("created_at", -1).to_list(10)
    
    # Get alerts
    alerts = await db.alerts.find({"student_id": student_id, "is_resolved": False}, {"_id": 0}).sort("created_at", -1).to_list(10)
    
    status = "متفوق"
    status_color = "green"
    if average_grade < 60 or attendance_percentage < 80 or assignment_completion < 50:
        status = "في خطر"
        status_color = "red"
    elif average_grade < 75 or attendance_percentage < 90:
        status = "يحتاج اهتمام"
        status_color = "orange"
    elif average_grade < 85:
        status = "يسير على الطريق الصحيح"
        status_color = "blue"
    
    return {
        "student": student,
        "attendance": {
            "percentage": round(attendance_percentage, 1),
            "total_days": total_days,
            "present": present_days,
            "absent": absent_days,
            "late": late_days
        },
        "academic": {
            "average_grade": round(average_grade, 1),
            "total_grades": len(grades),
            "grades": grades,
            "monthly_performance": monthly_performance
        },
        "assignments": {
            "total": total_assignments,
            "completed": completed_assignments,
            "completion_rate": round(assignment_completion, 1),
            "pending": total_assignments - completed_assignments
        },
        "class_comparison": {
            "student_average": round(average_grade, 1),
            "class_average": round(class_average, 1),
            "difference": round(average_grade - class_average, 1)
        },
        "behaviors": behaviors,
        "alerts": alerts,
        "status": {
            "label": status,
            "color": status_color
        }
    }

@api_router.post("/attendance", response_model=Attendance)
async def create_attendance(attendance_data: AttendanceCreate, current_user: dict = Depends(get_current_user)):
    attendance = Attendance(**attendance_data.model_dump(), submitted_by=current_user['id'])
    doc = attendance.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.attendance.insert_one(doc)
    return attendance

@api_router.get("/attendance/class/{class_id}")
async def get_class_attendance(class_id: str, date: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    query = {"class_id": class_id}
    if date:
        query["date"] = date
    attendance = await db.attendance.find(query, {"_id": 0}).to_list(1000)
    return attendance

@api_router.put("/attendance/{attendance_id}/confirm")
async def confirm_attendance(attendance_id: str, current_user: dict = Depends(get_current_user)):
    result = await db.attendance.update_one(
        {"id": attendance_id},
        {"$set": {"is_confirmed": True}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="سجل الحضور غير موجود")
    return {"message": "تم تأكيد الحضور"}

@api_router.post("/grades", response_model=Grade)
async def create_grade(grade_data: GradeCreate, current_user: dict = Depends(get_current_user)):
    grade = Grade(**grade_data.model_dump())
    doc = grade.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.grades.insert_one(doc)
    return grade

@api_router.get("/grades/student/{student_id}")
async def get_student_grades(student_id: str, current_user: dict = Depends(get_current_user)):
    grades = await db.grades.find({"student_id": student_id}, {"_id": 0}).to_list(1000)
    return grades

@api_router.post("/assignments", response_model=Assignment)
async def create_assignment(assignment_data: AssignmentCreate, current_user: dict = Depends(get_current_user)):
    assignment = Assignment(**assignment_data.model_dump(), created_by=current_user['id'])
    doc = assignment.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.assignments.insert_one(doc)
    return assignment

@api_router.get("/assignments/class/{class_id}")
async def get_class_assignments(class_id: str, current_user: dict = Depends(get_current_user)):
    assignments = await db.assignments.find({"class_id": class_id}, {"_id": 0}).to_list(1000)
    return assignments

@api_router.post("/assignments/{assignment_id}/submit")
async def submit_assignment(assignment_id: str, current_user: dict = Depends(get_current_user)):
    submission = AssignmentSubmission(assignment_id=assignment_id, student_id=current_user['id'])
    doc = submission.model_dump()
    doc['submitted_at'] = doc['submitted_at'].isoformat()
    await db.assignment_submissions.insert_one(doc)
    return submission

@api_router.get("/notifications/user/{user_id}")
async def get_user_notifications(user_id: str, current_user: dict = Depends(get_current_user)):
    notifications = await db.notifications.find({"user_id": user_id}, {"_id": 0}).sort("created_at", -1).to_list(100)
    return notifications

@api_router.post("/notifications", response_model=Notification)
async def create_notification(notification_data: NotificationCreate):
    notification = Notification(**notification_data.model_dump())
    doc = notification.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.notifications.insert_one(doc)
    return notification

@api_router.put("/notifications/{notification_id}/read")
async def mark_notification_read(notification_id: str, current_user: dict = Depends(get_current_user)):
    result = await db.notifications.update_one(
        {"id": notification_id},
        {"$set": {"is_read": True}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="الإشعار غير موجود")
    return {"message": "تم وضع علامة مقروء"}

@api_router.get("/invoices/student/{student_id}")
async def get_student_invoices(student_id: str, current_user: dict = Depends(get_current_user)):
    invoices = await db.invoices.find({"student_id": student_id}, {"_id": 0}).to_list(1000)
    return invoices

@api_router.post("/invoices", response_model=Invoice)
async def create_invoice(invoice_data: InvoiceCreate):
    invoice = Invoice(**invoice_data.model_dump())
    doc = invoice.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.invoices.insert_one(doc)
    return invoice

@api_router.get("/messages/user/{user_id}")
async def get_user_messages(user_id: str, current_user: dict = Depends(get_current_user)):
    messages = await db.messages.find(
        {"$or": [{"from_user_id": user_id}, {"to_user_id": user_id}]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(100)
    return messages

@api_router.post("/messages", response_model=Message)
async def create_message(message_data: MessageCreate, current_user: dict = Depends(get_current_user)):
    message = Message(**message_data.model_dump(), from_user_id=current_user['id'])
    doc = message.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.messages.insert_one(doc)
    return message

@api_router.get("/schedule/class/{class_id}")
async def get_class_schedule(class_id: str, current_user: dict = Depends(get_current_user)):
    schedules = await db.schedules.find({"class_id": class_id}, {"_id": 0}).to_list(1000)
    return schedules

@api_router.get("/teacher/dashboard")
async def get_teacher_dashboard(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'teacher':
        raise HTTPException(status_code=403, detail="غير مصرح")
    
    classes = await db.classes.find({"teacher_id": current_user['id']}, {"_id": 0}).to_list(100)
    subjects = await db.subjects.find({"teacher_id": current_user['id']}, {"_id": 0}).to_list(100)
    
    return {
        "classes": classes,
        "subjects": subjects
    }

@api_router.get("/admin/dashboard")
async def get_admin_dashboard(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    
    total_students = await db.students.count_documents({})
    total_teachers = await db.users.count_documents({"role": "teacher"})
    total_classes = await db.classes.count_documents({})
    
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    today_attendance = await db.attendance.find({"date": today}, {"_id": 0}).to_list(10000)
    
    present_count = len([a for a in today_attendance if a['status'] == 'present'])
    total_records = len(today_attendance)
    attendance_rate = (present_count / total_records * 100) if total_records > 0 else 0
    
    return {
        "total_students": total_students,
        "total_teachers": total_teachers,
        "total_classes": total_classes,
        "today_attendance_rate": round(attendance_rate, 1)
    }

@api_router.post("/seed-data")
async def seed_data():
    await db.users.delete_many({})
    await db.students.delete_many({})
    await db.classes.delete_many({})
    await db.subjects.delete_many({})
    await db.attendance.delete_many({})
    await db.grades.delete_many({})
    await db.assignments.delete_many({})
    await db.assignment_submissions.delete_many({})
    await db.notifications.delete_many({})
    await db.invoices.delete_many({})
    await db.messages.delete_many({})
    await db.schedules.delete_many({})
    
    admin_user = User(
        username="admin",
        email="admin@school.com",
        full_name="مدير المدرسة",
        role="admin",
        password_hash=pwd_context.hash("admin123")
    )
    
    teacher1 = User(
        username="teacher1",
        email="teacher1@school.com",
        full_name="أحمد المعلم",
        role="teacher",
        password_hash=pwd_context.hash("teacher123")
    )
    
    parent1 = User(
        username="parent1",
        email="parent1@school.com",
        full_name="محمد ولي الأمر",
        role="parent",
        password_hash=pwd_context.hash("parent123")
    )
    
    class1 = Class(
        name="الصف الأول أ",
        grade_level="الصف الأول",
        teacher_id=teacher1.id,
        year="2024-2025"
    )
    
    student1 = Student(
        user_id=str(uuid.uuid4()),
        full_name="سالم محمد",
        class_id=class1.id,
        parent_id=parent1.id
    )
    
    student1_user = User(
        username="salem",
        email="salem@school.com",
        full_name="سالم محمد",
        role="student",
        password_hash=pwd_context.hash("student123"),
        class_id=class1.id,
        parent_id=parent1.id,
        is_class_leader=True
    )
    
    subject1 = Subject(
        name="الرياضيات",
        class_id=class1.id,
        teacher_id=teacher1.id
    )
    
    for i in range(10):
        date = (datetime.now(timezone.utc) - timedelta(days=i)).strftime("%Y-%m-%d")
        status = "present" if i < 8 else "absent"
        attendance = Attendance(
            student_id=student1.id,
            class_id=class1.id,
            subject_id=subject1.id,
            date=date,
            status=status,
            submitted_by=teacher1.id,
            is_confirmed=True
        )
        doc = attendance.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        await db.attendance.insert_one(doc)
    
    for i in range(5):
        grade = Grade(
            student_id=student1.id,
            subject_id=subject1.id,
            assignment_name=f"الواجب {i+1}",
            score=80 + i * 2,
            max_score=100,
            date=(datetime.now(timezone.utc) - timedelta(days=i*3)).strftime("%Y-%m-%d")
        )
        doc = grade.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        await db.grades.insert_one(doc)
    
    assignment1 = Assignment(
        title="حل تمارين الجبر",
        description="حل التمارين من صفحة 45 إلى 50",
        subject_id=subject1.id,
        class_id=class1.id,
        due_date=(datetime.now(timezone.utc) + timedelta(days=2)).strftime("%Y-%m-%d"),
        created_by=teacher1.id
    )
    
    invoice1 = Invoice(
        student_id=student1.id,
        amount=1500.0,
        description="رسوم الفصل الدراسي الأول",
        due_date=(datetime.now(timezone.utc) + timedelta(days=30)).strftime("%Y-%m-%d"),
        status="pending"
    )
    
    schedule1 = Schedule(
        class_id=class1.id,
        subject_id=subject1.id,
        day_of_week="الأحد",
        start_time="08:00",
        end_time="09:00"
    )
    
    for user in [admin_user, teacher1, parent1, student1_user]:
        doc = user.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        await db.users.insert_one(doc)
    
    for item in [class1, student1, subject1, assignment1, invoice1, schedule1]:
        doc = item.model_dump()
        if 'created_at' in doc:
            doc['created_at'] = doc['created_at'].isoformat()
        if 'enrollment_date' in doc:
            doc['enrollment_date'] = doc['enrollment_date'].isoformat()
        
        collection_name = type(item).__name__.lower() + 's'
        await db[collection_name].insert_one(doc)
    
    return {"message": "تم إضافة البيانات التجريبية بنجاح"}

# ============= Behavior APIs =============
@api_router.post("/behaviors", response_model=Behavior)
async def create_behavior(behavior_data: BehaviorCreate, current_user: dict = Depends(get_current_user)):
    behavior = Behavior(**behavior_data.model_dump(), recorded_by=current_user['id'])
    doc = behavior.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.behaviors.insert_one(doc)
    return behavior

@api_router.get("/behaviors/student/{student_id}")
async def get_student_behaviors(student_id: str, current_user: dict = Depends(get_current_user)):
    behaviors = await db.behaviors.find({"student_id": student_id}, {"_id": 0}).sort("created_at", -1).to_list(1000)
    return behaviors

# ============= Alert APIs =============
@api_router.get("/alerts/student/{student_id}")
async def get_student_alerts(student_id: str, current_user: dict = Depends(get_current_user)):
    alerts = await db.alerts.find({"student_id": student_id}, {"_id": 0}).sort("created_at", -1).to_list(1000)
    return alerts

@api_router.put("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str, current_user: dict = Depends(get_current_user)):
    result = await db.alerts.update_one(
        {"id": alert_id},
        {"$set": {"is_resolved": True}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="التنبيه غير موجود")
    return {"message": "تم حل التنبيه"}

@api_router.post("/alerts/check/{student_id}")
async def check_and_create_alerts(student_id: str):
    """Check student data and create alerts based on rules"""
    student = await db.students.find_one({"id": student_id}, {"_id": 0})
    if not student:
        return {"message": "Student not found"}
    
    alerts_created = []
    
    # Rule 1: Check absences (3+ days)
    attendance_records = await db.attendance.find({"student_id": student_id}, {"_id": 0}).to_list(1000)
    recent_absences = [a for a in attendance_records if a['status'] == 'absent']
    if len(recent_absences) >= 3:
        alert = Alert(
            student_id=student_id,
            type="absence",
            severity="high",
            message=f"الطالب غاب {len(recent_absences)} أيام"
        )
        doc = alert.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        await db.alerts.insert_one(doc)
        alerts_created.append("absence")
    
    # Rule 2: Check grades (< 60)
    grades = await db.grades.find({"student_id": student_id}, {"_id": 0}).to_list(1000)
    if grades:
        avg = sum([g['score']/g['max_score'] for g in grades]) / len(grades) * 100
        if avg < 60:
            alert = Alert(
                student_id=student_id,
                type="grade",
                severity="high",
                message=f"معدل الطالب منخفض: {round(avg, 1)}%"
            )
            doc = alert.model_dump()
            doc['created_at'] = doc['created_at'].isoformat()
            await db.alerts.insert_one(doc)
            alerts_created.append("grade")
    
    # Rule 3: Check late arrivals
    late_records = [a for a in attendance_records if a['status'] == 'late']
    if len(late_records) >= 3:
        alert = Alert(
            student_id=student_id,
            type="late",
            severity="medium",
            message=f"الطالب تأخر {len(late_records)} مرات"
        )
        doc = alert.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        await db.alerts.insert_one(doc)
        alerts_created.append("late")
    
    # Rule 4: Check homework completion (< 50%)
    assignments = await db.assignments.find({"class_id": student.get('class_id')}, {"_id": 0}).to_list(100)
    submissions = await db.assignment_submissions.find({"student_id": student_id}, {"_id": 0}).to_list(100)
    if len(assignments) > 0:
        completion = len(submissions) / len(assignments) * 100
        if completion < 50:
            alert = Alert(
                student_id=student_id,
                type="homework",
                severity="medium",
                message=f"نسبة إنجاز الواجبات: {round(completion, 1)}%"
            )
            doc = alert.model_dump()
            doc['created_at'] = doc['created_at'].isoformat()
            await db.alerts.insert_one(doc)
            alerts_created.append("homework")
    
    return {"message": f"تم فحص التنبيهات", "alerts_created": alerts_created}

# ============= Event/Calendar APIs =============
@api_router.post("/events", response_model=Event)
async def create_event(event_data: EventCreate, current_user: dict = Depends(get_current_user)):
    event = Event(**event_data.model_dump(), created_by=current_user['id'])
    doc = event.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.events.insert_one(doc)
    return event

@api_router.get("/events")
async def get_events(class_id: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    query = {}
    if class_id:
        query["$or"] = [{"class_id": class_id}, {"class_id": None}]
    events = await db.events.find(query, {"_id": 0}).sort("date", 1).to_list(1000)
    return events

@api_router.delete("/events/{event_id}")
async def delete_event(event_id: str, current_user: dict = Depends(get_current_user)):
    result = await db.events.delete_one({"id": event_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="الحدث غير موجود")
    return {"message": "تم حذف الحدث"}

# ============= Announcement APIs =============
@api_router.post("/announcements", response_model=Announcement)
async def create_announcement(announcement_data: AnnouncementCreate, current_user: dict = Depends(get_current_user)):
    announcement = Announcement(**announcement_data.model_dump(), created_by=current_user['id'])
    doc = announcement.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.announcements.insert_one(doc)
    
    # Create notifications for target users
    target_users = []
    if announcement_data.target_role == "all":
        target_users = await db.users.find({}, {"_id": 0, "id": 1}).to_list(10000)
    else:
        target_users = await db.users.find({"role": announcement_data.target_role}, {"_id": 0, "id": 1}).to_list(10000)
    
    for user in target_users:
        notification = Notification(
            user_id=user['id'],
            title=announcement_data.title,
            message=announcement_data.content,
            type="announcement"
        )
        notif_doc = notification.model_dump()
        notif_doc['created_at'] = notif_doc['created_at'].isoformat()
        await db.notifications.insert_one(notif_doc)
    
    return announcement

@api_router.get("/announcements")
async def get_announcements(current_user: dict = Depends(get_current_user)):
    query = {"$or": [{"target_role": "all"}, {"target_role": current_user['role']}]}
    announcements = await db.announcements.find(query, {"_id": 0}).sort("created_at", -1).to_list(100)
    return announcements

@api_router.delete("/announcements/{announcement_id}")
async def delete_announcement(announcement_id: str, current_user: dict = Depends(get_current_user)):
    result = await db.announcements.delete_one({"id": announcement_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="الإعلان غير موجود")
    return {"message": "تم حذف الإعلان"}

# ============= Payment APIs =============
@api_router.post("/payments", response_model=Payment)
async def create_payment(payment_data: PaymentCreate):
    payment = Payment(**payment_data.model_dump())
    doc = payment.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.payments.insert_one(doc)
    
    # Update invoice status to paid
    await db.invoices.update_one(
        {"id": payment_data.invoice_id},
        {"$set": {"status": "paid"}}
    )
    
    return payment

@api_router.get("/payments/invoice/{invoice_id}")
async def get_invoice_payments(invoice_id: str, current_user: dict = Depends(get_current_user)):
    payments = await db.payments.find({"invoice_id": invoice_id}, {"_id": 0}).to_list(100)
    return payments

# ============= Admin Management APIs =============
@api_router.post("/admin/students", response_model=Student)
async def create_student_admin(student_data: Student, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    doc = student_data.model_dump()
    doc['enrollment_date'] = doc['enrollment_date'].isoformat()
    await db.students.insert_one(doc)
    return student_data

@api_router.put("/admin/students/{student_id}")
async def update_student_admin(student_id: str, student_data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    result = await db.students.update_one({"id": student_id}, {"$set": student_data})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="الطالب غير موجود")
    return {"message": "تم تحديث بيانات الطالب"}

@api_router.delete("/admin/students/{student_id}")
async def delete_student_admin(student_id: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    result = await db.students.delete_one({"id": student_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="الطالب غير موجود")
    return {"message": "تم حذف الطالب"}

@api_router.get("/admin/teachers")
async def get_teachers_admin(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    teachers = await db.users.find({"role": "teacher"}, {"_id": 0}).to_list(1000)
    return teachers

@api_router.put("/admin/teachers/{teacher_id}")
async def update_teacher_admin(teacher_id: str, teacher_data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    result = await db.users.update_one({"id": teacher_id, "role": "teacher"}, {"$set": teacher_data})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="المعلم غير موجود")
    return {"message": "تم تحديث بيانات المعلم"}

@api_router.delete("/admin/teachers/{teacher_id}")
async def delete_teacher_admin(teacher_id: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    result = await db.users.delete_one({"id": teacher_id, "role": "teacher"})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="المعلم غير موجود")
    return {"message": "تم حذف المعلم"}

@api_router.post("/admin/classes", response_model=Class)
async def create_class_admin(class_data: Class, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    doc = class_data.model_dump()
    await db.classes.insert_one(doc)
    return class_data

@api_router.get("/admin/classes")
async def get_classes_admin(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    classes = await db.classes.find({}, {"_id": 0}).to_list(1000)
    return classes

@api_router.put("/admin/classes/{class_id}")
async def update_class_admin(class_id: str, class_data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    result = await db.classes.update_one({"id": class_id}, {"$set": class_data})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="الفصل غير موجود")
    return {"message": "تم تحديث بيانات الفصل"}

@api_router.delete("/admin/classes/{class_id}")
async def delete_class_admin(class_id: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="غير مصرح")
    result = await db.classes.delete_one({"id": class_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="الفصل غير موجود")
    return {"message": "تم حذف الفصل"}

@api_router.get("/teacher/students")
async def get_teacher_students(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'teacher':
        raise HTTPException(status_code=403, detail="غير مصرح")
    
    # Get teacher's classes
    classes = await db.classes.find({"teacher_id": current_user['id']}, {"_id": 0}).to_list(100)
    class_ids = [c['id'] for c in classes]
    
    # Get students in those classes
    students = await db.students.find({"class_id": {"$in": class_ids}}, {"_id": 0}).to_list(1000)
    
    # Enrich with performance data
    for student in students:
        # Get grades
        grades = await db.grades.find({"student_id": student['id']}, {"_id": 0}).to_list(100)
        if grades:
            avg = sum([g['score']/g['max_score'] for g in grades]) / len(grades) * 100
            student['average_grade'] = round(avg, 1)
        else:
            student['average_grade'] = 0
        
        # Get attendance
        attendance = await db.attendance.find({"student_id": student['id']}, {"_id": 0}).to_list(100)
        if attendance:
            present = len([a for a in attendance if a['status'] == 'present'])
            student['attendance_rate'] = round(present / len(attendance) * 100, 1)
        else:
            student['attendance_rate'] = 100
        
        # Get alerts
        alerts = await db.alerts.find({"student_id": student['id'], "is_resolved": False}, {"_id": 0}).to_list(10)
        student['active_alerts'] = len(alerts)
    
    return students

# ============= PDF Report APIs =============
@api_router.get("/reports/student/{student_id}/pdf")
async def generate_student_pdf_report(student_id: str, current_user: dict = Depends(get_current_user)):
    """Generate comprehensive PDF report for a student"""
    # Get student data
    student = await db.students.find_one({"id": student_id}, {"_id": 0})
    if not student:
        raise HTTPException(status_code=404, detail="الطالب غير موجود")
    
    # Get dashboard data
    attendance_records = await db.attendance.find({"student_id": student_id}, {"_id": 0}).to_list(1000)
    grades = await db.grades.find({"student_id": student_id}, {"_id": 0}).to_list(1000)
    assignments = await db.assignments.find({"class_id": student['class_id']}, {"_id": 0}).to_list(100)
    submissions = await db.assignment_submissions.find({"student_id": student_id}, {"_id": 0}).to_list(100)
    
    total_days = len(set([a['date'] for a in attendance_records])) if attendance_records else 0
    present_days = len([a for a in attendance_records if a['status'] == 'present'])
    absent_days = len([a for a in attendance_records if a['status'] == 'absent'])
    late_days = len([a for a in attendance_records if a['status'] == 'late'])
    
    attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 100
    
    total_score = sum([g['score'] for g in grades]) if grades else 0
    max_total = sum([g['max_score'] for g in grades]) if grades else 0
    average_grade = (total_score / max_total * 100) if max_total > 0 else 0
    
    total_assignments = len(assignments)
    completed_assignments = len(submissions)
    assignment_completion = (completed_assignments / total_assignments * 100) if total_assignments > 0 else 0
    
    dashboard_data = {
        "student": student,
        "attendance": {
            "percentage": round(attendance_percentage, 1),
            "total_days": total_days,
            "present": present_days,
            "absent": absent_days,
            "late": late_days
        },
        "academic": {
            "average_grade": round(average_grade, 1),
            "total_grades": len(grades),
            "grades": grades
        },
        "assignments": {
            "total": total_assignments,
            "completed": completed_assignments,
            "completion_rate": round(assignment_completion, 1)
        }
    }
    
    # Get behaviors and alerts
    behaviors = await db.behaviors.find({"student_id": student_id}, {"_id": 0}).sort("created_at", -1).to_list(10)
    alerts = await db.alerts.find({"student_id": student_id, "is_resolved": False}, {"_id": 0}).to_list(10)
    
    # Generate PDF
    pdf_buffer = create_student_report_pdf(student, dashboard_data, behaviors, alerts)
    
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=student_report_{student_id}.pdf"}
    )

@api_router.get("/reports/class/{class_id}/pdf")
async def generate_class_pdf_report(class_id: str, current_user: dict = Depends(get_current_user)):
    """Generate class performance report PDF"""
    # Get class info
    class_info = await db.classes.find_one({"id": class_id}, {"_id": 0})
    if not class_info:
        raise HTTPException(status_code=404, detail="الفصل غير موجود")
    
    # Get students in class
    students = await db.students.find({"class_id": class_id}, {"_id": 0}).to_list(1000)
    
    # Enrich with performance data
    for student in students:
        grades = await db.grades.find({"student_id": student['id']}, {"_id": 0}).to_list(100)
        if grades:
            avg = sum([g['score']/g['max_score'] for g in grades]) / len(grades) * 100
            student['average_grade'] = round(avg, 1)
        else:
            student['average_grade'] = 0
        
        attendance = await db.attendance.find({"student_id": student['id']}, {"_id": 0}).to_list(100)
        if attendance:
            present = len([a for a in attendance if a['status'] == 'present'])
            student['attendance_rate'] = round(present / len(attendance) * 100, 1)
        else:
            student['attendance_rate'] = 100
        
        alerts = await db.alerts.find({"student_id": student['id'], "is_resolved": False}, {"_id": 0}).to_list(10)
        student['active_alerts'] = len(alerts)
    
    # Generate PDF
    pdf_buffer = create_class_report_pdf(class_info, students)
    
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=class_report_{class_id}.pdf"}
    )

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()