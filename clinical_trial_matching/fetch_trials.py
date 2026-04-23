#!/usr/bin/env python3
"""
Clinical Trials Fetcher
Imports real clinical trials from ClinicalTrials.gov API
"""

import requests
import json
import time
from datetime import datetime
from models import Trial, db
from app import create_app

class ClinicalTrialsFetcher:
    def __init__(self):
        self.base_url = "https://clinicaltrials.gov/api/v2/studies"
        self.app = create_app()
        
    def fetch_trials(self, limit=500, conditions=None):
        """
        Fetch clinical trials from ClinicalTrials.gov API
        
        Args:
            limit: Maximum number of trials to fetch
            conditions: List of conditions to filter by (optional)
        
        Returns:
            List of trial dictionaries
        """
        trials = []
        page_size = 50  # API limit per request
        total_fetched = 0
        
        # Build query parameters - simplified without filtering
        params = {
            "format": "json",
            "pageSize": page_size,
            "fields": "NCTId,Condition,BriefTitle,EligibilityCriteria,BriefSummary"
        }
        
        print(f"Fetching up to {limit} clinical trials...")
        
        while total_fetched < limit:
            try:
                # Make API request
                response = requests.get(self.base_url, params=params, timeout=30)
                response.raise_for_status()
                
                data = response.json()
                
                if 'studies' not in data or not data['studies']:
                    print("No more studies found.")
                    break
                
                # Process each study
                for study in data['studies']:
                    if total_fetched >= limit:
                        break
                    
                    trial_data = self.extract_trial_data(study)
                    if trial_data:
                        # Filter by conditions if provided
                        if conditions:
                            trial_conditions = [c.lower() for c in trial_data.get('conditions', [])]
                            condition_matches = any(
                                any(cond.lower() in trial_cond for trial_cond in trial_conditions)
                                for cond in conditions
                            )
                            if not condition_matches:
                                continue
                        
                        trials.append(trial_data)
                        total_fetched += 1
                        
                        if total_fetched % 50 == 0:
                            print(f"Fetched {total_fetched} trials...")
                
                # Check if there are more pages
                if 'nextPageToken' not in data:
                    break
                    
                params['pageToken'] = data['nextPageToken']
                
                # Rate limiting - wait between requests
                time.sleep(0.1)
                
            except requests.exceptions.RequestException as e:
                print(f"Error fetching trials: {e}")
                break
            except json.JSONDecodeError as e:
                print(f"Error parsing JSON response: {e}")
                break
            except Exception as e:
                print(f"Unexpected error: {e}")
                break
        
        print(f"Successfully fetched {len(trials)} clinical trials")
        return trials
    
    def extract_trial_data(self, study):
        """
        Extract relevant data from a study object
        
        Args:
            study: Study object from API response
            
        Returns:
            Dictionary with trial data or None if extraction fails
        """
        try:
            protocol_section = study.get('protocolSection', {})
            identification_module = protocol_section.get('identificationModule', {})
            status_module = protocol_section.get('statusModule', {})
            design_module = protocol_section.get('designModule', {})
            eligibility_module = protocol_section.get('eligibilityModule', {})
            
            # Extract basic information
            nct_id = identification_module.get('nctId', '')
            title = identification_module.get('briefTitle', '')
            status = status_module.get('studyStatus', {}).get('statusText', '')
            
            # Extract conditions
            conditions = []
            condition_module = protocol_section.get('conditionsModule', {})
            if 'conditionList' in condition_module:
                conditions = [cond.get('name', '') for cond in condition_module['conditionList']]
            
            # Extract eligibility criteria
            eligibility_criteria = ""
            if 'eligibilityCriteria' in eligibility_module:
                criteria_text = eligibility_module['eligibilityCriteria']
                if isinstance(criteria_text, list):
                    eligibility_criteria = " ".join(criteria_text)
                else:
                    eligibility_criteria = str(criteria_text)
            
            # Extract brief summary
            brief_summary = ""
            if 'briefSummaryModule' in protocol_section:
                brief_summary = protocol_section['briefSummaryModule'].get('text', '')
            
            # Skip if essential fields are missing
            if not nct_id or not title or not eligibility_criteria:
                return None
            
            # Create trial data dictionary
            trial_data = {
                'nct_id': nct_id,
                'title': title,
                'conditions': conditions,
                'eligibility_criteria': eligibility_criteria,
                'brief_summary': brief_summary,
                'status': status,
                'created_at': datetime.utcnow()
            }
            
            return trial_data
            
        except Exception as e:
            print(f"Error extracting trial data: {e}")
            return None
    
    def save_trials_to_database(self, trials):
        """
        Save fetched trials to the database
        
        Args:
            trials: List of trial dictionaries
        """
        with self.app.app_context():
            try:
                # Clear existing trials (optional - comment out if you want to keep them)
                print("Clearing existing trials from database...")
                Trial.query.delete()
                db.session.commit()
                
                # Add new trials
                print(f"Saving {len(trials)} trials to database...")
                
                for i, trial_data in enumerate(trials):
                    trial = Trial(
                        title=trial_data['title'],
                        eligibility_criteria=trial_data['eligibility_criteria'],
                        created_at=trial_data['created_at']
                    )
                    db.session.add(trial)
                    
                    # Commit in batches to avoid memory issues
                    if (i + 1) % 50 == 0:
                        db.session.commit()
                        print(f"Saved {i + 1} trials...")
                
                # Final commit
                db.session.commit()
                print(f"Successfully saved {len(trials)} trials to database")
                
            except Exception as e:
                db.session.rollback()
                print(f"Error saving trials to database: {e}")
                raise

def main():
    """Main function to fetch and save clinical trials"""
    fetcher = ClinicalTrialsFetcher()
    
    # Define conditions to focus on (optional - remove for all trials)
    target_conditions = [
        "Diabetes",
        "Hypertension", 
        "Cancer",
        "Arthritis",
        "Asthma",
        "Depression",
        "Obesity",
        "Heart Disease",
        "Kidney Disease",
        "Neurological"
    ]
    
    # Fetch trials
    print("Starting clinical trials fetch...")
    trials = fetcher.fetch_trials(limit=300, conditions=target_conditions)
    
    if trials:
        # Save to database
        fetcher.save_trials_to_database(trials)
        print("Clinical trials import completed successfully!")
    else:
        print("No trials were fetched.")

if __name__ == "__main__":
    main()
