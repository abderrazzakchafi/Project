from fastapi import FastAPI, APIRouter, HTTPException, Query
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, date, timedelta
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Pydantic models for Habit Tracker
class HabitCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    color: str = "#6366f1"  # Default indigo color
    icon: str = "star"  # Default icon
    frequency: str = "daily"  # daily, weekly, custom
    category: Optional[str] = "general"
    target_days: Optional[List[int]] = [0, 1, 2, 3, 4, 5, 6]  # Days of week (0=Sunday)
    active: bool = True

class Habit(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = ""
    color: str = "#6366f1"
    icon: str = "star"
    frequency: str = "daily"
    category: Optional[str] = "general"
    target_days: Optional[List[int]] = [0, 1, 2, 3, 4, 5, 6]
    active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class HabitEntryCreate(BaseModel):
    habit_id: str
    date: str  # YYYY-MM-DD format
    completed: bool = True

class HabitEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    habit_id: str
    date: str  # YYYY-MM-DD format
    completed: bool = True
    completed_at: datetime = Field(default_factory=datetime.utcnow)

class CategoryCreate(BaseModel):
    name: str
    color: str = "#6366f1"
    icon: str = "folder"

class Category(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    color: str = "#6366f1"
    icon: str = "folder"
    created_at: datetime = Field(default_factory=datetime.utcnow)

class HabitStats(BaseModel):
    habit_id: str
    current_streak: int = 0
    longest_streak: int = 0
    total_completed: int = 0
    completion_rate: float = 0.0
    last_completed: Optional[str] = None

# Helper function to convert ObjectId to string
def serialize_doc(doc):
    if doc is None:
        return None
    if "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc

# Habit endpoints
@api_router.post("/habits", response_model=Habit)
async def create_habit(habit_data: HabitCreate):
    habit = Habit(**habit_data.dict())
    result = await db.habits.insert_one(habit.dict())
    return habit

@api_router.get("/habits", response_model=List[Habit])
async def get_habits(active_only: bool = Query(True)):
    query = {"active": True} if active_only else {}
    habits = await db.habits.find(query).to_list(1000)
    return [Habit(**serialize_doc(habit)) for habit in habits]

@api_router.get("/habits/{habit_id}", response_model=Habit)
async def get_habit(habit_id: str):
    habit = await db.habits.find_one({"id": habit_id})
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    return Habit(**serialize_doc(habit))

@api_router.put("/habits/{habit_id}", response_model=Habit)
async def update_habit(habit_id: str, habit_update: HabitCreate):
    update_data = habit_update.dict()
    update_data["updated_at"] = datetime.utcnow()
    
    result = await db.habits.update_one(
        {"id": habit_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Habit not found")
    
    updated_habit = await db.habits.find_one({"id": habit_id})
    return Habit(**serialize_doc(updated_habit))

@api_router.delete("/habits/{habit_id}")
async def delete_habit(habit_id: str):
    result = await db.habits.update_one(
        {"id": habit_id},
        {"$set": {"active": False, "updated_at": datetime.utcnow()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Habit not found")
    
    return {"message": "Habit deleted successfully"}

# Habit Entry endpoints
@api_router.post("/habit-entries", response_model=HabitEntry)
async def create_habit_entry(entry_data: HabitEntryCreate):
    # Check if entry already exists for this habit and date
    existing_entry = await db.habit_entries.find_one({
        "habit_id": entry_data.habit_id,
        "date": entry_data.date
    })
    
    if existing_entry:
        # Update existing entry
        result = await db.habit_entries.update_one(
            {"id": existing_entry["id"]},
            {"$set": {"completed": entry_data.completed, "completed_at": datetime.utcnow()}}
        )
        updated_entry = await db.habit_entries.find_one({"id": existing_entry["id"]})
        return HabitEntry(**serialize_doc(updated_entry))
    else:
        # Create new entry
        entry = HabitEntry(**entry_data.dict())
        result = await db.habit_entries.insert_one(entry.dict())
        return entry

@api_router.get("/habit-entries", response_model=List[HabitEntry])
async def get_habit_entries(
    habit_id: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    query = {}
    if habit_id:
        query["habit_id"] = habit_id
    if start_date and end_date:
        query["date"] = {"$gte": start_date, "$lte": end_date}
    elif start_date:
        query["date"] = {"$gte": start_date}
    elif end_date:
        query["date"] = {"$lte": end_date}
    
    entries = await db.habit_entries.find(query).to_list(1000)
    return [HabitEntry(**serialize_doc(entry)) for entry in entries]

@api_router.get("/habit-entries/{date}", response_model=List[HabitEntry])
async def get_entries_by_date(date: str):
    entries = await db.habit_entries.find({"date": date}).to_list(1000)
    return [HabitEntry(**serialize_doc(entry)) for entry in entries]

# Habit Statistics endpoints
@api_router.get("/habits/{habit_id}/stats", response_model=HabitStats)
async def get_habit_stats(habit_id: str):
    # Get all entries for this habit
    entries = await db.habit_entries.find({"habit_id": habit_id}).to_list(1000)
    completed_entries = [entry for entry in entries if entry["completed"]]
    
    if not completed_entries:
        return HabitStats(habit_id=habit_id)
    
    # Sort by date
    completed_entries.sort(key=lambda x: x["date"])
    
    # Calculate current streak and longest streak
    current_streak = 0
    longest_streak = 0
    temp_streak = 0
    
    # Get today's date string
    today = datetime.now().strftime("%Y-%m-%d")
    
    # Calculate streaks
    for i, entry in enumerate(completed_entries):
        if i == 0:
            temp_streak = 1
        else:
            prev_date = datetime.strptime(completed_entries[i-1]["date"], "%Y-%m-%d")
            curr_date = datetime.strptime(entry["date"], "%Y-%m-%d")
            
            if (curr_date - prev_date).days == 1:
                temp_streak += 1
            else:
                temp_streak = 1
        
        longest_streak = max(longest_streak, temp_streak)
        
        # Check if this is part of current streak (ending today or yesterday)
        if entry["date"] == today or entry["date"] == (datetime.now().date() - datetime.timedelta(days=1)).strftime("%Y-%m-%d"):
            current_streak = temp_streak
    
    # Calculate completion rate (last 30 days)
    thirty_days_ago = (datetime.now().date() - datetime.timedelta(days=30)).strftime("%Y-%m-%d")
    recent_entries = [entry for entry in entries if entry["date"] >= thirty_days_ago]
    total_days = min(30, len(recent_entries))
    completed_days = len([entry for entry in recent_entries if entry["completed"]])
    completion_rate = (completed_days / total_days * 100) if total_days > 0 else 0
    
    return HabitStats(
        habit_id=habit_id,
        current_streak=current_streak,
        longest_streak=longest_streak,
        total_completed=len(completed_entries),
        completion_rate=round(completion_rate, 1),
        last_completed=completed_entries[-1]["date"] if completed_entries else None
    )

# Category endpoints
@api_router.post("/categories", response_model=Category)
async def create_category(category_data: CategoryCreate):
    category = Category(**category_data.dict())
    result = await db.categories.insert_one(category.dict())
    return category

@api_router.get("/categories", response_model=List[Category])
async def get_categories():
    categories = await db.categories.find().to_list(1000)
    return [Category(**serialize_doc(category)) for category in categories]

# Dashboard endpoint
@api_router.get("/dashboard")
async def get_dashboard_data():
    today = datetime.now().strftime("%Y-%m-%d")
    
    # Get active habits
    habits = await db.habits.find({"active": True}).to_list(1000)
    
    # Get today's entries
    today_entries = await db.habit_entries.find({"date": today}).to_list(1000)
    today_entries_dict = {entry["habit_id"]: entry for entry in today_entries}
    
    # Combine habits with their completion status for today
    habits_with_status = []
    for habit in habits:
        habit_data = serialize_doc(habit)
        entry = today_entries_dict.get(habit["id"])
        habit_data["completed_today"] = entry["completed"] if entry else False
        habit_data["entry_id"] = entry["id"] if entry else None
        habits_with_status.append(habit_data)
    
    # Calculate overall stats
    total_habits = len(habits)
    completed_today = len([h for h in habits_with_status if h["completed_today"]])
    completion_percentage = (completed_today / total_habits * 100) if total_habits > 0 else 0
    
    return {
        "habits": habits_with_status,
        "stats": {
            "total_habits": total_habits,
            "completed_today": completed_today,
            "completion_percentage": round(completion_percentage, 1)
        },
        "date": today
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()