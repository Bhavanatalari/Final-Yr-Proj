from flask import Flask, render_template
from models import db
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # Register blueprints first
    from routes.patient_routes import patient_bp
    from routes.matching_routes import matching_bp
    from routes.trial_routes import trial_bp
    
    app.register_blueprint(patient_bp)
    app.register_blueprint(matching_bp)
    app.register_blueprint(trial_bp)

    @app.route('/')
    def index():
        return render_template('dashboard.html')

    with app.app_context():
        db.create_all()
        # Add expanded trial data if none exists
        from models import Trial
        from services.trial_database import get_expanded_trials
        
        if Trial.query.count() == 0:
            expanded_trials = get_expanded_trials()
            trial_objects = []
            
            for trial_data in expanded_trials:
                trial = Trial(
                    title=trial_data['title'],
                    condition=trial_data.get('condition', 'General'),
                    eligibility_criteria=trial_data['eligibility_criteria']
                )
                trial_objects.append(trial)
            
            db.session.add_all(trial_objects)
            db.session.commit()
            print(f"Added {len(expanded_trials)} trials to database")
        
        # Load trial embeddings for optimized matching
        from services.optimized_matching_service import load_trial_embeddings
        load_trial_embeddings()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
