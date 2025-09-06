import os, threading, time, random
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from models import db, Vehicle, Shipment

app = Flask(__name__)
app.secret_key = "secret"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///planetpath.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()
    if Vehicle.query.count() == 0:
        v1 = Vehicle(name="Truck 1", vehicle_type="Truck", license_plate="J-1001", last_lat=31.9631, last_lng=35.9300, status="enroute")
        v2 = Vehicle(name="Van 2", vehicle_type="Van", license_plate="J-2002", last_lat=31.9390, last_lng=35.9050, status="idle")
        db.session.add_all([v1, v2])
        db.session.commit()

@app.route("/")
def index():
    vehicles = Vehicle.query.all()
    shipments = Shipment.query.all()
    return render_template("index.html", vehicles=vehicles, shipments=shipments)

@app.route("/api/vehicles")
def api_vehicles():
    return jsonify([{
        "id": v.id,
        "name": v.name,
        "type": v.vehicle_type,
        "plate": v.license_plate,
        "lat": v.last_lat,
        "lng": v.last_lng,
        "status": v.status
    } for v in Vehicle.query.all()])

def jitter_positions():
    with app.app_context():
        while True:
            for v in Vehicle.query.all():
                if v.last_lat is None: v.last_lat = 31.95
                if v.last_lng is None: v.last_lng = 35.91
                v.last_lat += random.uniform(-0.002, 0.002)
                v.last_lng += random.uniform(-0.002, 0.002)
            db.session.commit()
            time.sleep(5)

threading.Thread(target=jitter_positions, daemon=True).start()


from flask import flash

@app.route("/schedule", methods=["GET","POST"])
def schedule():
    vehicles = Vehicle.query.all()
    shipments = Shipment.query.all()
    if request.method=="POST":
        try:
            vehicle_id = int(request.form.get("vehicle"))
            destination = request.form.get("destination")
            shipment_time = datetime.fromisoformat(request.form.get("shipment_time"))
            if not destination:
                flash("Destination is required","danger")
                return redirect(url_for("schedule"))
            shipment = Shipment(vehicle_id=vehicle_id, destination=destination, shipment_time=shipment_time, status="Scheduled")
            db.session.add(shipment)
            db.session.commit()
            flash("Shipment scheduled successfully!","success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error: {str(e)}","danger")
    return render_template("schedule.html", vehicles=vehicles, shipments=shipments)

@app.route("/report")
def report():
    shipments = Shipment.query.all()
    return render_template("report.html", shipments=shipments)

@app.route("/vehicles", methods=["GET","POST"])
def vehicles_admin():
    vehicles = Vehicle.query.all()
    if request.method=="POST":
        try:
            v = Vehicle(
                name=request.form.get("name"),
                vehicle_type=request.form.get("vehicle_type"),
                license_plate=request.form.get("license_plate"),
                last_lat=float(request.form.get("last_lat") or 31.95),
                last_lng=float(request.form.get("last_lng") or 35.91),
                status="idle"
            )
            db.session.add(v)
            db.session.commit()
            flash("Vehicle added successfully!","success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error: {str(e)}","danger")
    return render_template("vehicles_admin.html", vehicles=vehicles)


if __name__ == "__main__":
    app.run(debug=True)
