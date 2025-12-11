from sqlalchemy import create_engine, Column, Integer, String, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database configuration
SQLALCHEMY_DATABASE_URL = "sqlite:///./portfolio.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class PortfolioItem(Base):
    __tablename__ = "portfolio_items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False)
    category_label = Column(String(100), nullable=False)
    image = Column(String(500), nullable=False)
    description = Column(Text, default="")
    panoramic = Column(Boolean, default=False)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)  # In production, use hashed passwords


def init_db():
    """Initialize database with tables and default data"""
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Check if data already exists
    if db.query(PortfolioItem).count() == 0:
        # Add default portfolio items
        default_items = [
            PortfolioItem(
                title="Residencia Horizonte",
                category="exterior",
                category_label="Render Exterior",
                image="residencia-horizonte.jpg",
                description="",
                panoramic=False
            ),
            PortfolioItem(
                title="Torre Capitalinas",
                category="exterior",
                category_label="Render Exterior",
                image="torre-capitalinas.jpg",
                description="",
                panoramic=False
            ),
            PortfolioItem(
                title="Loft Urbano",
                category="interior",
                category_label="Render Interior",
                image="https://images.unsplash.com/photo-1600573472591-ee6981cf35b6?w=1920&q=80",
                description="",
                panoramic=True
            ),
            PortfolioItem(
                title="Casa del Lago",
                category="nocturno",
                category_label="Render Nocturno",
                image="https://images.unsplash.com/photo-1613490493576-7fde63acd811?w=1200&q=80",
                description="",
                panoramic=False
            ),
            PortfolioItem(
                title="Torre Cristal",
                category="corporativo",
                category_label="Render Corporativo",
                image="https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?w=1200&q=80",
                description="",
                panoramic=False
            ),
            PortfolioItem(
                title="Penthouse Skyline",
                category="interior",
                category_label="Render Interior",
                image="https://images.unsplash.com/photo-1600607687644-c7171b42498f?w=1920&q=80",
                description="",
                panoramic=True
            ),
            PortfolioItem(
                title="Villa Bosque",
                category="exterior",
                category_label="Render Exterior",
                image="https://images.unsplash.com/photo-1512917774080-9991f1c4c750?w=1200&q=80",
                description="",
                panoramic=False
            ),
            PortfolioItem(
                title="Cocina Gourmet",
                category="interior",
                category_label="Render Interior",
                image="https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?w=1200&q=80",
                description="",
                panoramic=False
            ),
        ]
        
        for item in default_items:
            db.add(item)
        
        db.commit()
    
    # Check if admin user exists
    if db.query(User).filter(User.username == "martin").first() is None:
        admin_user = User(username="martin", password="bokita")
        db.add(admin_user)
        db.commit()
    
    db.close()


def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
