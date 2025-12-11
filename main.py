import os
import shutil
import uuid
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, init_db, PortfolioItem, User

# Initialize FastAPI app
app = FastAPI(title="SIDERAL ESTUDIO API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory if it doesn't exist
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Mount static files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


# ========================================
# Pydantic Models
# ========================================

class PortfolioItemCreate(BaseModel):
    title: str
    category: str
    category_label: str
    image: str
    description: Optional[str] = ""
    panoramic: Optional[bool] = False


class PortfolioItemUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    category_label: Optional[str] = None
    image: Optional[str] = None
    description: Optional[str] = None
    panoramic: Optional[bool] = None


class PortfolioItemResponse(BaseModel):
    id: int
    title: str
    category: str
    categoryLabel: str
    image: str
    description: str
    panoramic: bool

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    success: bool
    message: str
    username: Optional[str] = None


# ========================================
# API Endpoints
# ========================================

@app.get("/api/portfolio", response_model=list[PortfolioItemResponse])
def get_portfolio_items(db: Session = Depends(get_db)):
    """Get all portfolio items"""
    items = db.query(PortfolioItem).all()
    return [
        PortfolioItemResponse(
            id=item.id,
            title=item.title,
            category=item.category,
            categoryLabel=item.category_label,
            image=item.image,
            description=item.description or "",
            panoramic=item.panoramic or False
        )
        for item in items
    ]


@app.get("/api/portfolio/{item_id}", response_model=PortfolioItemResponse)
def get_portfolio_item(item_id: int, db: Session = Depends(get_db)):
    """Get a single portfolio item by ID"""
    item = db.query(PortfolioItem).filter(PortfolioItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return PortfolioItemResponse(
        id=item.id,
        title=item.title,
        category=item.category,
        categoryLabel=item.category_label,
        image=item.image,
        description=item.description or "",
        panoramic=item.panoramic or False
    )


@app.post("/api/portfolio", response_model=PortfolioItemResponse)
def create_portfolio_item(item: PortfolioItemCreate, db: Session = Depends(get_db)):
    """Create a new portfolio item"""
    db_item = PortfolioItem(
        title=item.title,
        category=item.category,
        category_label=item.category_label,
        image=item.image,
        description=item.description or "",
        panoramic=item.panoramic or False
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return PortfolioItemResponse(
        id=db_item.id,
        title=db_item.title,
        category=db_item.category,
        categoryLabel=db_item.category_label,
        image=db_item.image,
        description=db_item.description or "",
        panoramic=db_item.panoramic or False
    )


@app.put("/api/portfolio/{item_id}", response_model=PortfolioItemResponse)
def update_portfolio_item(item_id: int, item: PortfolioItemUpdate, db: Session = Depends(get_db)):
    """Update an existing portfolio item"""
    db_item = db.query(PortfolioItem).filter(PortfolioItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    if item.title is not None:
        db_item.title = item.title
    if item.category is not None:
        db_item.category = item.category
    if item.category_label is not None:
        db_item.category_label = item.category_label
    if item.image is not None:
        db_item.image = item.image
    if item.description is not None:
        db_item.description = item.description
    if item.panoramic is not None:
        db_item.panoramic = item.panoramic
    
    db.commit()
    db.refresh(db_item)
    return PortfolioItemResponse(
        id=db_item.id,
        title=db_item.title,
        category=db_item.category,
        categoryLabel=db_item.category_label,
        image=db_item.image,
        description=db_item.description or "",
        panoramic=db_item.panoramic or False
    )


@app.delete("/api/portfolio/{item_id}")
def delete_portfolio_item(item_id: int, db: Session = Depends(get_db)):
    """Delete a portfolio item"""
    db_item = db.query(PortfolioItem).filter(PortfolioItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    db.delete(db_item)
    db.commit()
    return {"success": True, "message": "Item deleted"}


@app.post("/api/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate admin user"""
    user = db.query(User).filter(
        User.username == request.username,
        User.password == request.password
    ).first()
    
    if user:
        return LoginResponse(success=True, message="Login successful", username=user.username)
    else:
        return LoginResponse(success=False, message="Invalid credentials")


@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...)):
    """Upload an image file"""
    # Generate unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Return the URL path
    return {"success": True, "url": f"/uploads/{unique_filename}"}


# ========================================
# Static File Serving
# ========================================

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    """Serve the main index.html"""
    return FileResponse("index.html")


@app.get("/admin", response_class=HTMLResponse)
@app.get("/admin/", response_class=HTMLResponse)
async def serve_admin():
    """Serve the admin panel"""
    return FileResponse("admin/index.html")


# Serve other static files (images, etc.)
@app.get("/{filename:path}")
async def serve_static(filename: str):
    """Serve static files"""
    # Check if file exists
    if os.path.isfile(filename):
        return FileResponse(filename)
    # Check in admin folder
    admin_path = os.path.join("admin", filename)
    if os.path.isfile(admin_path):
        return FileResponse(admin_path)
    raise HTTPException(status_code=404, detail="File not found")


# ========================================
# Startup Event
# ========================================

@app.on_event("startup")
def startup_event():
    """Initialize database on startup"""
    init_db()
    print("=" * 50)
    print("SIDERAL ESTUDIO - Server Started")
    print("=" * 50)
    print("Main page:  http://localhost:8000")
    print("Admin:      http://localhost:8000/admin")
    print("API docs:   http://localhost:8000/docs")
    print("=" * 50)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
