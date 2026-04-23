#!/usr/bin/env python3
"""
Clinical Trials Auto-Importer
Automatically imports real clinical trials from ClinicalTrials.gov API
and stores them in the database.
"""

import requests
import json
import time
from datetime import datetime
from models import Trial, db
from app import create_app

class ClinicalTrialsImporter:
    def __init__(self):
        self.base_url = "https://clinicaltrials.gov/api/v2/studies"
        self.app = create_app()
        
    def fetch_trials(self, limit=1000):
        """
        Fetch clinical trials from ClinicalTrials.gov API
        
        Args:
            limit: Maximum number of trials to fetch (500-1000)
        
        Returns:
            List of trial dictionaries
        """
        trials = []
        page_size = 50  # API limit per request
        total_fetched = 0
        
        # Build query parameters
        params = {
            "format": "json",
            "pageSize": page_size,
            "fields": "NCTId,Condition,BriefTitle,EligibilityCriteria,BriefSummary"
        }
        
        print(f"Fetching up to {limit} clinical trials from ClinicalTrials.gov...")
        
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
                        trials.append(trial_data)
                        total_fetched += 1
                        
                        if total_fetched % 100 == 0:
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
            
            # Extract basic information
            nct_id = identification_module.get('nctId', '')
            title = identification_module.get('briefTitle', '')
            
            # Extract conditions
            conditions = []
            condition_module = protocol_section.get('conditionsModule', {})
            if 'conditionList' in condition_module:
                conditions = [cond.get('name', '') for cond in condition_module['conditionList']]
            
            # Extract eligibility criteria
            eligibility_criteria = ""
            eligibility_module = protocol_section.get('eligibilityModule', {})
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
            
            # Use brief summary if eligibility criteria is missing
            if not eligibility_criteria and brief_summary:
                eligibility_criteria = brief_summary
            
            # Skip if essential fields are missing
            if not nct_id or not title:
                return None
            
            # Create trial data dictionary
            trial_data = {
                'nct_id': nct_id,
                'title': title,
                'conditions': conditions,
                'eligibility_criteria': eligibility_criteria,
                'brief_summary': brief_summary,
                'created_at': datetime.utcnow()
            }
            
            return trial_data
            
        except Exception as e:
            print(f"Error extracting trial data: {e}")
            return None
    
    def save_trials_to_database(self, trials):
        """
        Save fetched trials to the database with duplicate prevention
        
        Args:
            trials: List of trial dictionaries
        """
        with self.app.app_context():
            try:
                # Get existing NCT IDs to prevent duplicates
                existing_trials = Trial.query.all()
                existing_nct_ids = set()
                
                # Try to extract NCT ID from existing trial titles (if stored in title)
                for trial in existing_trials:
                    # Check if title contains NCT ID
                    title = trial.title or ""
                    if "NCT" in title:
                        # Extract NCT ID from title
                        import re
                        nct_match = re.search(r'NCT\d+', title)
                        if nct_match:
                            existing_nct_ids.add(nct_match.group())
                
                print(f"Found {len(existing_nct_ids)} existing trials in database")
                
                # Add new trials
                new_trials_count = 0
                skipped_count = 0
                
                for trial_data in trials:
                    nct_id = trial_data.get('nct_id', '')
                    
                    # Skip if already exists
                    if nct_id in existing_nct_ids:
                        skipped_count += 1
                        continue
                    
                    # Create new trial
                    title = trial_data['title']
                    
                    # Add NCT ID to title for identification
                    if nct_id and nct_id not in title:
                        title = f"{title} (NCT: {nct_id})"
                    
                    # Combine conditions into eligibility criteria for storage
                    conditions_str = ", ".join(trial_data.get('conditions', []))
                    combined_eligibility = trial_data['eligibility_criteria']
                    
                    if conditions_str:
                        combined_eligibility = f"Conditions: {conditions_str}. {combined_eligibility}"
                    
                    # Generate embedding for the trial
                    from services.embedding_service import generate_embedding, embedding_to_json
                    embedding = generate_embedding(combined_eligibility)
                    embedding_json = embedding_to_json(embedding) if embedding is not None else None
                    
                    trial = Trial(
                        title=title,
                        eligibility_criteria=combined_eligibility,
                        embedding_vector=embedding_json,
                        created_at=trial_data['created_at']
                    )
                    db.session.add(trial)
                    new_trials_count += 1
                    
                    # Commit in batches to avoid memory issues
                    if new_trials_count % 50 == 0:
                        db.session.commit()
                        print(f"Saved {new_trials_count} new trials...")
                
                # Final commit
                db.session.commit()
                
                print(f"Successfully saved {new_trials_count} new trials to database")
                print(f"Skipped {skipped_count} duplicate trials")
                
            except Exception as e:
                db.session.rollback()
                print(f"Error saving trials to database: {e}")
                raise

def main():
    """Main function to fetch and save clinical trials"""
    importer = ClinicalTrialsImporter()
    
    # Fetch trials (aim for 500-1000)
    print("Starting clinical trials import...")
    trials = importer.fetch_trials(limit=800)
    
    if trials:
        # Save to database
        importer.save_trials_to_database(trials)
        print("\nClinical trials import completed successfully!")
        print(f"Total trials processed: {len(trials)}")
    else:
        print("No trials were fetched.")
    
    print("\nYou can now run the Flask application to test the matching system.")

if __name__ == "__main__":
    main()
