from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    pdf_filename = db.Column(db.String(200), nullable=False)
    medical_text = db.Column(db.Text, nullable=False)

    def __repr__(self):
        return f'<Patient {self.name}>'

class Trial(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)  # Increased length for NCT ID
    condition = db.Column(db.String(100), nullable=False)
    eligibility_criteria = db.Column(db.Text, nullable=False)
    embedding_vector = db.Column(db.Text, nullable=True)  # Store precomputed embedding as JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Trial {self.title}>'
