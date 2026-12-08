from .database import Base, engine, SessionLocal
from .models import User, Complaint, PublicAsset
from .security import hash_password
Base.metadata.create_all(bind=engine)
db=SessionLocal()
def user(name,email,password,role):
    u=db.query(User).filter_by(email=email).first()
    if not u:
        u=User(name=name,email=email,password_hash=hash_password(password),role=role); db.add(u); db.flush()
    return u
admin=user("Demo Administrator","admin@gramgrid.demo","DemoAdmin123!","ADMIN")
worker=user("Demo Field Worker","worker1@gramgrid.demo","DemoWorker123!","WORKER")
user("Demo Villager","villager@gramgrid.demo","DemoVillager123!","VILLAGER")
if not db.query(Complaint).first():
    db.add(Complaint(complaint_code="GG-DEMO-001",title="Waste near community area",description="Sample complaint for demonstration.",category="GARBAGE",location_text="Demo Village, Main Street",status="NEW",citizen_id=admin.id,is_demo=True))
if not db.query(PublicAsset).first():
    for i,(name,cat) in enumerate([("Streetlight 01","STREETLIGHT"),("Public Tap 01","WATER"),("Drain 01","DRAINAGE"),("Waste Bin 01","WASTE_BIN"),("Public Toilet 01","TOILET"),("Village Road 01","ROAD"),("Community Hall","BUILDING"),("Water Tank 01","WATER_TANK"),("Streetlight 02","STREETLIGHT"),("Pond Asset 01","WATER_BODY")],1):
        db.add(PublicAsset(asset_code=f"DEMO-ASSET-{i:02}",name=name,category=cat,location_text="DEMO DATA - location not surveyed",is_demo=True))
db.commit(); db.close()
print("Demo seed complete.")
