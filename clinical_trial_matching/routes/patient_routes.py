from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename
from models import Patient, db
from services.pdf_service import extract_text_from_pdf
import os

patient_bp = Blueprint('patient_bp', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@patient_bp.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        name = request.form.get('name')
        file = request.files.get('ehr_pdf')

        if not name or not file or file.filename == '':
            flash('Please provide a patient name and select a PDF file.', 'danger')
            return redirect(request.url)

        if not allowed_file(file.filename):
            flash('Only PDF files are allowed.', 'danger')
            return redirect(request.url)

        filename = secure_filename(file.filename)
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        text = extract_text_from_pdf(filepath)
        if not text:
            flash('Could not extract text from the PDF. Please ensure it contains readable text.', 'danger')
            os.remove(filepath)  # Clean up the uploaded file
            return redirect(request.url)

        patient = Patient(name=name, pdf_filename=filename, medical_text=text)
        db.session.add(patient)
        db.session.commit()

        flash('Patient added successfully!', 'success')
        return redirect(url_for('patient_bp.patients'))

    return render_template('add_patient.html')

@patient_bp.route('/patients')
def patients():
    patients = Patient.query.all()
    return render_template('patients.html', patients=patients)

@patient_bp.route('/<int:patient_id>/delete', methods=['POST'])
def delete_patient(patient_id):
    """
    Delete a patient from the database and optionally remove uploaded PDF file.
    """
    try:
        patient = Patient.query.get_or_404(patient_id)
        
        # Get patient name for flash message
        patient_name = patient.name
        
        # Delete patient from database (this will automatically handle the file removal
        # if you want to implement file cleanup, you can add it here)
        db.session.delete(patient)
        db.session.commit()
        
        flash(f"Patient '{patient_name}' deleted successfully", "success")
        
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting patient: {str(e)}", "danger")
    
    return redirect(url_for('patient_bp.patients'))
