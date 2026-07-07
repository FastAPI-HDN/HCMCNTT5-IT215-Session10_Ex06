from fastapi import FastAPI, status, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel

DATABASE_URL = "mysql+pymysql://root:Dnam14012006!@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ShipmentModel(Base):
    __tablename__ = "shipments"
    id = Column(Integer, primary_key=True)
    tracking_number = Column(String(50), unique=True, nullable=False)
    status = Column(String(50), default="PREPARING")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ShipmentCreateSchema(BaseModel):
    tracking_number: str

app = FastAPI(title="Ecommerce Shipment Management API")
Base.metadata.create_all(bind=engine)

@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(payload: ShipmentCreateSchema, db: Session = Depends(get_db)):
    try:
        existing_shipment = db.query(ShipmentModel).filter(
            ShipmentModel.tracking_number == payload.tracking_number
        ).first()

        if existing_shipment:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mã vận đơn này đã được khởi tạo trước đó"
            )

        new_shipment = ShipmentModel(tracking_number=payload.tracking_number)
        db.add(new_shipment)
        db.commit()
        db.refresh(new_shipment)
        
        return {
            "id": new_shipment.id,
            "tracking_number": new_shipment.tracking_number,
            "status": new_shipment.status
        }
        
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi hệ thống nội bộ xảy ra khi xử lý dữ liệu"
        )

@app.get("/shipments", status_code=status.HTTP_200_OK)
def get_all_shipments(db: Session = Depends(get_db)):
    shipments = db.query(ShipmentModel).all()
    return shipments