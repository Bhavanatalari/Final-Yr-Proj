from flask import Blueprint, render_template, jsonify
from models import Patient, Trial
from services.matching_service import match_patient_to_trials

matching_bp = Blueprint('matching_bp', __name__)

@matching_bp.route('/match/<int:patient_id>')
def match_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    results = match_patient_to_trials(patient.medical_text)
    return render_template('match_results.html', patient=patient, results=results)

@matching_bp.route('/api/match/<int:patient_id>')
def api_match_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    results = match_patient_to_trials(patient.medical_text)
    response = [{'trial_id': r['trial_id'], 'title': r['title'], 'match_percentage': r['match_percentage'], 'explanation': r['explanation'], 'matched_terms': r['matched_terms']} for r in results]
    return jsonify(response)
