from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import Trial, db

trial_bp = Blueprint('trial_bp', __name__)

@trial_bp.route('/add_trial', methods=['GET', 'POST'])
def add_trial():
    if request.method == 'POST':
        title = request.form['title']
        condition = request.form['condition']
        eligibility_criteria = request.form['eligibility_criteria']
        trial = Trial(title=title, condition=condition, eligibility_criteria=eligibility_criteria)
        db.session.add(trial)
        db.session.commit()
        flash('Trial added successfully')
        return redirect(url_for('trial_bp.trials'))
    return render_template('add_trial.html')

@trial_bp.route('/trials')
def trials():
    trials = Trial.query.all()
    return render_template('trials.html', trials=trials)
