"""
AI Reasoning Service for Clinical Trial Matching
Provides AI-based reasoning for patient-trial eligibility matching
"""

from services.medical_knowledge_base import MEDICAL_KNOWLEDGE, get_all_medical_keywords
import re
import json
import time

class AIReasoningService:
    """
    AI-based reasoning service for clinical trial matching.
    Uses rule-based AI reasoning to evaluate patient-trial eligibility.
    """

    def __init__(self):
        """Initialize the AI reasoning service."""
        self.medical_keywords = get_all_medical_keywords()
        self.timeout_seconds = 30  # Timeout for AI reasoning

    def evaluate_trial_eligibility(self, patient_text, trial_criteria, trial_title=""):
        """
        Evaluate if a patient is eligible for a clinical trial using AI reasoning.

        Args:
            patient_text (str): Patient's medical record text
            trial_criteria (str): Trial eligibility criteria
            trial_title (str, optional): Trial title for context

        Returns:
            dict: {
                "match_percentage": float,
                "matched_conditions": list,
                "reasoning": str,
                "confidence": str
            }
        """
        try:
            start_time = time.time()

            # Extract medical information from patient text
            patient_info = self._extract_patient_info(patient_text)

            # Extract trial requirements from criteria
            trial_requirements = self._extract_trial_requirements(trial_criteria)

            # Perform AI reasoning evaluation
            evaluation = self._perform_ai_reasoning(patient_info, trial_requirements, trial_title)

            # Ensure we don't exceed timeout
            if time.time() - start_time > self.timeout_seconds:
                return self._create_fallback_response("AI reasoning timeout")

            return evaluation

        except Exception as e:
            print(f"Error in AI reasoning: {e}")
            return self._create_fallback_response(f"AI reasoning error: {str(e)}")

    def _extract_patient_info(self, patient_text):
        """
        Extract structured medical information from patient text.

        Returns:
            dict: Patient medical information
        """
        patient_lower = patient_text.lower()

        # Extract conditions
        conditions = []
        for condition, knowledge in MEDICAL_KNOWLEDGE.items():
            condition_found = False
            for category, terms in knowledge.items():
                if category != 'weight':
                    for term in terms:
                        if term.lower() in patient_lower:
                            conditions.append(condition)
                            condition_found = True
                            break
                    if condition_found:
                        break

        # Extract age
        age_match = re.search(r'age[:\s]*(\d+)', patient_lower)
        age = int(age_match.group(1)) if age_match else None

        # Extract measurements
        measurements = {}
        measurement_patterns = {
            'hba1c': r'hba1c[:\s]*(\d+\.?\d*)',
            'glucose': r'glucose[:\s]*(\d+)',
            'bmi': r'bmi[:\s]*(\d+\.?\d*)',
            'bp': r'blood pressure[:\s]*(\d+)/(\d+)',
            'egfr': r'egfr[:\s]*(\d+)',
            'cholesterol': r'cholesterol[:\s]*(\d+)',
        }

        for measure, pattern in measurement_patterns.items():
            match = re.search(pattern, patient_lower)
            if match:
                if measure == 'bp':
                    measurements[measure] = f"{match.group(1)}/{match.group(2)}"
                else:
                    measurements[measure] = float(match.group(1))

        return {
            'conditions': list(set(conditions)),
            'age': age,
            'measurements': measurements,
            'raw_text': patient_text[:1000]  # Limit for processing
        }

    def _extract_trial_requirements(self, trial_criteria):
        """
        Extract structured requirements from trial eligibility criteria.

        Returns:
            dict: Trial requirements
        """
        criteria_lower = trial_criteria.lower()

        # Extract age range
        age_range = None
        age_match = re.search(r'age[:\s]*(\d+)[\-\s]*(\d+)', criteria_lower)
        if age_match:
            age_range = (int(age_match.group(1)), int(age_match.group(2)))

        # Extract required conditions
        required_conditions = []
        excluded_conditions = []

        for condition, knowledge in MEDICAL_KNOWLEDGE.items():
            # Check for inclusion
            for category, terms in knowledge.items():
                if category != 'weight':
                    for term in terms:
                        if term.lower() in criteria_lower:
                            # Check if it's an exclusion
                            if 'no ' in criteria_lower or 'not' in criteria_lower or 'without' in criteria_lower:
                                excluded_conditions.append(condition)
                            else:
                                required_conditions.append(condition)
                            break

        # Extract measurement requirements
        measurements = {}
        measure_reqs = {
            'hba1c': r'hba1c[:\s]*(?:between|>|>=|<|<=)?[:\s]*(\d+\.?\d*)[\-\s]*(\d+\.?\d*)?',
            'glucose': r'glucose[:\s]*(?:between|>|>=|<|<=)?[:\s]*(\d+)[\-\s]*(\d+)?',
            'bmi': r'bmi[:\s]*(?:between|>|>=|<|<=)?[:\s]*(\d+\.?\d*)[\-\s]*(\d+\.?\d*)?',
            'egfr': r'egfr[:\s]*(?:>|>=|<|<=)?[:\s]*(\d+)',
        }

        for measure, pattern in measure_reqs.items():
            match = re.search(pattern, criteria_lower)
            if match:
                measurements[measure] = match.groups()

        return {
            'age_range': age_range,
            'required_conditions': list(set(required_conditions)),
            'excluded_conditions': list(set(excluded_conditions)),
            'measurements': measurements,
            'raw_criteria': trial_criteria[:1000]
        }

    def _perform_ai_reasoning(self, patient_info, trial_requirements, trial_title):
        """
        Perform AI reasoning to evaluate patient-trial match.

        Returns:
            dict: AI evaluation results
        """
        score = 0.0
        max_score = 100.0
        matched_conditions = []
        reasoning_parts = []

        # Age compatibility (20 points)
        if trial_requirements['age_range'] and patient_info['age']:
            min_age, max_age = trial_requirements['age_range']
            if min_age <= patient_info['age'] <= max_age:
                score += 20
                reasoning_parts.append(f"Age {patient_info['age']} is within required range {min_age}-{max_age}")
            else:
                reasoning_parts.append(f"Age {patient_info['age']} is outside required range {min_age}-{max_age}")
        elif trial_requirements['age_range'] is None:
            score += 20  # No age restriction
            reasoning_parts.append("No specific age requirements")

        # Condition matching (40 points)
        patient_conditions = set(patient_info['conditions'])
        required_conditions = set(trial_requirements['required_conditions'])
        excluded_conditions = set(trial_requirements['excluded_conditions'])

        # Check for required conditions
        if required_conditions:
            matching_required = patient_conditions.intersection(required_conditions)
            if matching_required:
                matched_conditions.extend(list(matching_required))
                condition_score = min(40, 40 * len(matching_required) / len(required_conditions))
                score += condition_score
                reasoning_parts.append(f"Matches {len(matching_required)} of {len(required_conditions)} required conditions: {', '.join(matching_required)}")
            else:
                reasoning_parts.append("Does not match any required conditions")
        else:
            score += 40  # No specific conditions required
            reasoning_parts.append("No specific medical conditions required")

        # Check for excluded conditions
        if excluded_conditions:
            conflicting_conditions = patient_conditions.intersection(excluded_conditions)
            if conflicting_conditions:
                score = max(0, score - 50)  # Heavy penalty for exclusions
                reasoning_parts.append(f"Has excluded conditions: {', '.join(conflicting_conditions)}")
            else:
                reasoning_parts.append("No excluded conditions present")

        # Measurement compatibility (20 points)
        measurement_matches = 0
        total_measurements = len(trial_requirements['measurements'])

        if total_measurements > 0:
            for measure, req_values in trial_requirements['measurements'].items():
                if measure in patient_info['measurements']:
                    # Simple check - could be made more sophisticated
                    measurement_matches += 1
                    reasoning_parts.append(f"Has required measurement: {measure}")
                else:
                    reasoning_parts.append(f"Missing required measurement: {measure}")

            if measurement_matches > 0:
                score += min(20, 20 * measurement_matches / total_measurements)
        else:
            score += 20  # No specific measurements required
            reasoning_parts.append("No specific measurements required")

        # Additional reasoning based on text similarity (20 points)
        text_similarity = self._calculate_text_similarity(
            patient_info['raw_text'],
            trial_requirements['raw_criteria']
        )
        score += 20 * text_similarity
        reasoning_parts.append(".1%")

        # Ensure score is within bounds
        final_score = max(0, min(100, score))

        # Determine confidence level
        if final_score >= 80:
            confidence = "High Match"
        elif final_score >= 60:
            confidence = "Moderate Match"
        elif final_score >= 40:
            confidence = "Low Match"
        else:
            confidence = "Very Low Match"

        reasoning = " ".join(reasoning_parts)

        return {
            "match_percentage": round(final_score, 2),
            "matched_conditions": matched_conditions,
            "reasoning": reasoning,
            "confidence": confidence
        }

    def _calculate_text_similarity(self, text1, text2):
        """
        Calculate simple text similarity for AI reasoning.

        Returns:
            float: Similarity score 0-1
        """
        if not text1 or not text2:
            return 0.0

        # Simple word overlap similarity
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        if not union:
            return 0.0

        return len(intersection) / len(union)

    def _create_fallback_response(self, reason):
        """
        Create a fallback response when AI reasoning fails.

        Returns:
            dict: Fallback evaluation
        """
        return {
            "match_percentage": 50.0,  # Neutral score
            "matched_conditions": [],
            "reasoning": f"AI reasoning unavailable: {reason}. Using neutral evaluation.",
            "confidence": "Unknown"
        }

# Global AI reasoning service instance
ai_reasoning_service = AIReasoningService()

def get_ai_reasoning_service():
    """Get the global AI reasoning service instance."""
    return ai_reasoning_service
