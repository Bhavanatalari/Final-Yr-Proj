#!/usr/bin/env python3
"""
Precompute Trial Embeddings
Generates and stores embeddings for all existing trials in the database
"""

import numpy as np
from models import Trial, db
from services.embedding_service import generate_embedding, embedding_to_json
from app import create_app

def generate_all_trial_embeddings():
    """Generate embeddings for all trials in the database"""
    app = create_app()
    
    with app.app_context():
        try:
            # Get all trials without embeddings
            trials = Trial.query.filter(Trial.embedding_vector.is_(None)).all()
            
            if not trials:
                print("All trials already have embeddings!")
                return
            
            print(f"Generating embeddings for {len(trials)} trials...")
            
            updated_count = 0
            for trial in trials:
                try:
                    # Generate embedding for eligibility criteria
                    embedding = generate_embedding(trial.eligibility_criteria)
                    
                    if embedding is not None:
                        # Convert to JSON for storage
                        embedding_json = embedding_to_json(embedding)
                        trial.embedding_vector = embedding_json
                        updated_count += 1
                        
                        # Commit in batches
                        if updated_count % 50 == 0:
                            db.session.commit()
                            print(f"Generated embeddings for {updated_count} trials...")
                    
                except Exception as e:
                    print(f"Error generating embedding for trial {trial.id}: {e}")
                    continue
            
            # Final commit
            db.session.commit()
            print(f"Successfully generated embeddings for {updated_count} trials!")
            
        except Exception as e:
            db.session.rollback()
            print(f"Error generating trial embeddings: {e}")
            raise

def main():
    """Main function to generate all trial embeddings"""
    print("Starting trial embedding generation...")
    generate_all_trial_embeddings()
    print("Trial embedding generation completed!")

if __name__ == "__main__":
    main()
