"""Run once to seed a few demo HCPs: `python seed_data.py`"""
from app.database import SessionLocal, Base, engine
from app import models

Base.metadata.create_all(bind=engine)
db = SessionLocal()

demo_hcps = [
    {"name": "Dr. Smith", "specialty": "Oncology", "hospital": "City General Hospital"},
    {"name": "Dr. Sharma", "specialty": "Cardiology", "hospital": "Ruby Hall Clinic, Pune"},
    {"name": "Dr. Patel", "specialty": "Endocrinology", "hospital": "Apollo Hospital"},
]

for h in demo_hcps:
    exists = db.query(models.HCP).filter(models.HCP.name == h["name"]).first()
    if not exists:
        db.add(models.HCP(**h))

db.commit()
db.close()
print("Seed data inserted.")
