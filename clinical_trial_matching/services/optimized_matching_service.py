"""
Optimized Clinical Trial Matching Service
Uses precomputed embeddings and vectorized similarity search for fast matching
"""

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from services.embedding_service import generate_embedding, json_to_embedding
from services.medical_knowledge_base import MEDICAL_KNOWLEDGE, get_all_medical_keywords
from services.ai_reasoning_service import get_ai_reasoning_service
import re

# Global cache for trial embeddings
TRIAL_EMBEDDINGS_CACHE = None
TRIAL_DATA_CACHE = None

def load_trial_embeddings():
    """
    Load all trial embeddings into memory for fast similarity search
    """
    global TRIAL_EMBEDDINGS_CACHE, TRIAL_DATA_CACHE
    
    # Import here to avoid circular import
    from models import Trial
    
    try:
        # Load all trials with embeddings
        trials = Trial.query.filter(Trial.embedding_vector.isnot(None)).all()
        
        if not trials:
            print("No trials with embeddings found!")
            return False
        
        # Extract embeddings and trial data
        embeddings = []
        trial_data = []
        
        for trial in trials:
            try:
                # Convert stored JSON back to numpy array
                embedding = json_to_embedding(trial.embedding_vector)
                if embedding is not None:
                    embeddings.append(embedding)
                    trial_data.append({
                        'id': trial.id,
                        'title': trial.title,
                        'criteria': trial.eligibility_criteria
                    })
            except Exception as e:
                print(f"Error loading embedding for trial {trial.id}: {e}")
                continue
        
        if embeddings:
            # Convert to numpy array for fast vectorized operations
            TRIAL_EMBEDDINGS_CACHE = np.array(embeddings)
            TRIAL_DATA_CACHE = trial_data
            print(f"Loaded {len(embeddings)} trial embeddings into memory")
            return True
        else:
            print("No valid embeddings found!")
            return False
            
    except Exception as e:
        print(f"Error loading trial embeddings: {e}")
        return False

def preprocess_text(text):
    """
    Improved text preprocessing for better embedding quality.
    """
    if not text:
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove extra whitespace and normalize spacing
    text = re.sub(r'\s+', ' ', text)
    
    # Remove duplicate sentences
    sentences = text.split('. ')
    unique_sentences = []
    seen = set()
    
    for sentence in sentences:
        sentence = sentence.strip()
        if sentence and sentence not in seen:
            unique_sentences.append(sentence)
            seen.add(sentence)
    
    # Rejoin text
    text = '. '.join(unique_sentences)
    
    # Limit to first 2000 characters
    if len(text) > 2000:
        text = text[:2000]
        # Try to end at a sentence boundary
        last_period = text.rfind('.')
        if last_period > 1500:  # Ensure we still have substantial text
            text = text[:last_period + 1]
    
    return text.strip()

def extract_medical_terms(text):
    """
    Extract medical terms from text using enhanced medical keywords.
    """
    if not text:
        return []
    
    text_lower = text.lower()
    medical_terms = set()
    
    # Get all medical keywords
    all_keywords = get_all_medical_keywords()
    
    for keyword in all_keywords:
        if keyword.lower() in text_lower:
            medical_terms.add(keyword)
    
    return list(medical_terms)

def calculate_keyword_overlap_score(patient_text, trial_criteria):
    """
    Calculate keyword overlap score between patient text and trial criteria.
    """
    if not patient_text or not trial_criteria:
        return 0.0
    
    patient_lower = patient_text.lower()
    trial_lower = trial_criteria.lower()
    
    # Extract medical keywords from both texts
    patient_terms = set(extract_medical_terms(patient_text))
    trial_terms = set(extract_medical_terms(trial_criteria))
    
    # Calculate overlap ratio with boost for better matches
    overlap = patient_terms.intersection(trial_terms)
    if not trial_terms:
        return 0.0
    
    # Boost the score based on overlap percentage
    overlap_ratio = len(overlap) / len(trial_terms)
    
    # Apply a multiplier to increase scores for better matches
    if overlap_ratio >= 0.5:
        return min(1.0, overlap_ratio * 1.5)
    elif overlap_ratio >= 0.3:
        return min(1.0, overlap_ratio * 1.2)
    else:
        return overlap_ratio

def calculate_condition_match_boost(patient_text, trial_criteria):
    """
    Calculate condition matching boost between patient and trial.
    """
    if not patient_text or not trial_criteria:
        return 0.0
    
    patient_lower = patient_text.lower()
    trial_lower = trial_criteria.lower()
    
    # Check for major conditions in patient text (expanded list)
    major_conditions = [
        'diabetes', 'diabetic', 'type 2 diabetes', 'type 1 diabetes',
        'hypertension', 'high blood pressure', 'blood pressure', 'htn',
        'arthritis', 'rheumatoid arthritis', 'osteoarthritis', 'joint pain', 'inflammation',
        'asthma', 'bronchial asthma', 'wheezing', 'shortness of breath',
        'cancer', 'carcinoma', 'tumor', 'malignant', 'oncology',
        'cardiovascular', 'heart disease', 'coronary artery', 'heart attack', 'stroke',
        'depression', 'depressive disorder', 'major depression', 'anxiety',
        'obesity', 'overweight', 'bmi', 'weight',
        'kidney disease', 'renal disease', 'ckd', 'kidney failure',
        'neurological', 'neuropathy', 'nerve', 'brain'
    ]
    
    boost_count = 0
    for condition in major_conditions:
        if condition in patient_lower and condition in trial_lower:
            boost_count += 1
    
    # Return cumulative boost (0.1 per condition match)
    return min(0.3, boost_count * 0.1)  # Cap at 0.3 to prevent overboosting

def calculate_improved_hybrid_score(patient_text, trial_criteria, embedding_similarity):
    """
    Calculate improved hybrid score combining semantic similarity, keyword overlap, and condition matching.
    """
    # Calculate keyword overlap score
    keyword_overlap = calculate_keyword_overlap_score(patient_text, trial_criteria)
    
    # Calculate condition match boost (increase from 0.1 to 0.2)
    condition_boost = calculate_condition_match_boost(patient_text, trial_criteria) * 2.0
    
    # Apply hybrid formula with updated weights for better matching
    final_score = (0.50 * embedding_similarity) + (0.30 * keyword_overlap) + condition_boost
    
    # Ensure score is within bounds
    return max(0.0, min(1.0, final_score))

def get_overlapping_keywords(patient_text, trial_criteria, max_keywords=10):
    """
    Get overlapping medical keywords between patient and trial.
    """
    patient_terms = set(extract_medical_terms(patient_text))
    trial_terms = set(extract_medical_terms(trial_criteria))
    
    overlap = list(patient_terms.intersection(trial_terms))
    return overlap[:max_keywords]

def match_patient_to_trials_optimized(patient_text, threshold=0.30):
    """
    Optimized AI matching function using precomputed embeddings and vectorized similarity search.
    
    This function is much faster than the original because:
    1. Uses precomputed trial embeddings (no repeated embedding generation)
    2. Uses vectorized cosine similarity (instant similarity calculation)
    3. Only generates patient embedding once
    
    Returns top 10 trials sorted by final match percentage.
    """
    global TRIAL_EMBEDDINGS_CACHE, TRIAL_DATA_CACHE
    
    # Load embeddings if not already loaded
    if TRIAL_EMBEDDINGS_CACHE is None or TRIAL_DATA_CACHE is None:
        if not load_trial_embeddings():
            return []
    
    if not patient_text or len(TRIAL_DATA_CACHE) == 0:
        return []
    
    try:
        # Preprocess patient text
        processed_patient_text = preprocess_text(patient_text)
        
        # Generate patient embedding (only once!)
        patient_embedding = generate_embedding(processed_patient_text)
        
        if patient_embedding is None:
            return []
        
        # Vectorized cosine similarity calculation - this is the key optimization!
        # Computes similarity with ALL trials instantly using matrix operations
        patient_embedding_reshaped = patient_embedding.reshape(1, -1)
        similarities = cosine_similarity(patient_embedding_reshaped, TRIAL_EMBEDDINGS_CACHE)[0]
        
        # Get top candidates based on similarity
        top_indices = np.argsort(similarities)[::-1][:50]  # Get top 50 for hybrid scoring
        
        final_results = []
        
        for idx in top_indices:
            similarity_score = similarities[idx]
            
            # Apply threshold
            if similarity_score < threshold:
                continue
            
            trial_data = TRIAL_DATA_CACHE[idx]
            
            # Calculate improved hybrid score
            improved_score = calculate_improved_hybrid_score(
                processed_patient_text, 
                trial_data['criteria'], 
                similarity_score
            )
            
            # Apply final threshold
            if improved_score >= threshold:
                match_percentage = round(improved_score * 100, 2)
                
                # Calculate match level
                if match_percentage >= 80:
                    match_level = "High Match"
                elif match_percentage >= 60:
                    match_level = "Moderate Match"
                elif match_percentage >= 45:
                    match_level = "Low Match"
                else:
                    match_level = "Very Low Match"
                
                # Get comprehensive matched terms
                all_matched_terms = get_overlapping_keywords(processed_patient_text, trial_data['criteria'], 10)
                
                # Build simplified explanation
                explanation = f"Patient medical record contains conditions that match trial eligibility criteria."
                
                final_results.append({
                    'trial_id': trial_data['id'],
                    'title': trial_data['title'],
                    'match_percentage': match_percentage,
                    'match_level': match_level,
                    'matched_terms': all_matched_terms,
                    'explanation': explanation,
                    '_final_score': improved_score  # For sorting
                })
                
                # Stop if we have enough results
                if len(final_results) >= 10:
                    break
        
        # Sort by final score (descending) and return top 10
        final_results.sort(key=lambda x: x['_final_score'], reverse=True)
        
        # Remove internal sorting key and return top 10
        for item in final_results[:10]:
            del item['_final_score']
        
        return final_results[:10]
        
    except Exception as e:
        print(f"Error in optimized matching: {e}")
        return []
