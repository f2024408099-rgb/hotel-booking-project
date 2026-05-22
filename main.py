from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from dotenv import load_dotenv
from database import get_collection
from models import Booking
from jinja2 import Environment, FileSystemLoader

load_dotenv()

app = FastAPI()

# Get absolute paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates_dir = os.path.join(BASE_DIR, "templates")
static_dir = os.path.join(BASE_DIR, "static")

# Create Jinja2 environment with caching disabled
env = Environment(
    loader=FileSystemLoader(templates_dir),
    auto_reload=True,
    enable_async=True
)
env.cache = {}  # Disable cache
templates = Jinja2Templates(env=env)

# Mount static files
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def show_form(request: Request):
    """Display the booking form"""
    # FIXED: Placed request as the first argument
    return templates.TemplateResponse(request, "index.html")

@app.post("/book")
async def create_booking(
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    check_in: str = Form(...),
    check_out: str = Form(...),
    room_type: str = Form(...),
    num_guests: int = Form(...),
    special_requests: str = Form("")
):
    """Receive form data and save to MongoDB"""
    booking = Booking(
        full_name=full_name,
        email=email,
        phone=phone,
        check_in=check_in,
        check_out=check_out,
        room_type=room_type,
        num_guests=num_guests,
        special_requests=special_requests
    )
    booking_dict = booking.dict()
    collection = get_collection()
    result = await collection.insert_one(booking_dict)
    if not result.inserted_id:
        raise HTTPException(status_code=500, detail="Booking failed")
    return RedirectResponse(url="/", status_code=303)