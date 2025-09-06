from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Vehicle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    vehicle_type = db.Column(db.String(50))
    license_plate = db.Column(db.String(30))
    last_lat = db.Column(db.Float)
    last_lng = db.Column(db.Float)
    status = db.Column(db.String(20), default="idle")
    last_seen = db.Column(db.DateTime)
    shipments = db.relationship("Shipment", back_populates="vehicle")

class Shipment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicle.id"), nullable=False)
    destination = db.Column(db.String(200), nullable=False)
    shipment_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    status = db.Column(db.String(30), default="Scheduled")
    vehicle = db.relationship("Vehicle", back_populates="shipments")
