# Expanded Medical Knowledge Base for Clinical Trial Matching
# Contains comprehensive medical terminology across multiple conditions

MEDICAL_KNOWLEDGE = {
    'diabetes': {
        'keywords': ['diabetes', 'diabetic', 'type 2 diabetes', 'type 1 diabetes', 'diabetes mellitus', 'insulin', 'glucose', 'blood sugar', 'hyperglycemia', 'hypoglycemia'],
        'measurements': ['hba1c', 'hemoglobin a1c', 'fasting glucose', 'postprandial glucose', 'random glucose', 'oral glucose tolerance test', 'c-peptide'],
        'complications': ['retinopathy', 'nephropathy', 'neuropathy', 'cardiovascular disease', 'stroke', 'heart attack', 'diabetic foot', 'diabetic ketoacidosis'],
        'treatments': ['metformin', 'insulin', 'glipizide', 'sitagliptin', 'empagliflozin', 'lifestyle modification', 'sglt2 inhibitors', 'dpp4 inhibitors', 'glp1 agonists'],
        'symptoms': ['polyuria', 'polydipsia', 'polyphagia', 'fatigue', 'blurred vision', 'numbness', 'tingling'],
        'weight': 1.0
    },
    
    'hypertension': {
        'keywords': ['hypertension', 'high blood pressure', 'htn', 'elevated blood pressure', 'essential hypertension', 'secondary hypertension'],
        'measurements': ['systolic', 'diastolic', 'mmhg', 'blood pressure', 'bp', 'ambulatory blood pressure', 'home blood pressure'],
        'complications': ['stroke', 'heart failure', 'kidney disease', 'coronary artery disease', 'aortic aneurysm', 'peripheral artery disease'],
        'treatments': ['ace inhibitors', 'beta blockers', 'calcium channel blockers', 'diuretics', 'losartan', 'amlodipine', 'hydrochlorothiazide', 'lisinopril'],
        'symptoms': ['headache', 'dizziness', 'nosebleeds', 'shortness of breath', 'chest pain'],
        'weight': 0.9
    },
    
    'asthma': {
        'keywords': ['asthma', 'bronchial asthma', 'wheezing', 'shortness of breath', 'sob', 'reactive airway disease'],
        'measurements': ['fev1', 'forced expiratory volume', 'peak flow', 'spirometry', 'fvc', 'methacholine challenge'],
        'complications': ['exacerbation', 'hospitalization', 'respiratory failure', 'status asthmaticus'],
        'treatments': ['albuterol', 'fluticasone', 'montelukast', 'omalizumab', 'inhaled corticosteroids', 'bronchodilators', 'leukotriene modifiers'],
        'symptoms': ['cough', 'chest tightness', 'wheezing', 'dyspnea', 'nocturnal symptoms'],
        'weight': 0.8
    },
    
    'depression': {
        'keywords': ['depression', 'depressive disorder', 'major depression', 'mdd', 'mood disorder', 'clinical depression'],
        'measurements': ['ham-d', 'beck depression inventory', 'phq-9', 'madrs', 'hamilton depression scale'],
        'symptoms': ['sadness', 'anhedonia', 'insomnia', 'fatigue', 'suicidal ideation', 'guilt', 'worthlessness', 'concentration problems'],
        'treatments': ['ssri', 'snri', 'citalopram', 'sertraline', 'escitalopram', 'cognitive behavioral therapy', 'psychotherapy', 'electroconvulsive therapy'],
        'weight': 0.7
    },
    
    'arthritis': {
        'keywords': ['arthritis', 'rheumatoid arthritis', 'ra', 'osteoarthritis', 'oa', 'joint pain', 'joint inflammation'],
        'measurements': ['das28', 'disease activity score', 'rheumatoid factor', 'anti-ccp', 'esr', 'crp', 'x-ray', 'mri'],
        'symptoms': ['joint swelling', 'morning stiffness', 'fatigue', 'fever', 'joint deformity', 'limited range of motion'],
        'treatments': ['dmard', 'methotrexate', 'hydroxychloroquine', 'sulfasalazine', 'biologics', 'nsaids', 'prednisone', 'tnf inhibitors'],
        'weight': 0.8
    },
    
    'cancer': {
        'keywords': ['cancer', 'carcinoma', 'tumor', 'malignant', 'oncology', 'chemotherapy', 'radiation', 'neoplasm'],
        'types': ['breast cancer', 'lung cancer', 'prostate cancer', 'colon cancer', 'leukemia', 'lymphoma', 'melanoma', 'pancreatic cancer'],
        'stages': ['stage i', 'stage ii', 'stage iii', 'stage iv', 'metastatic', 'localized', 'regional', 'advanced'],
        'treatments': ['surgery', 'radiation therapy', 'chemotherapy', 'immunotherapy', 'targeted therapy', 'hormone therapy', 'palliative care'],
        'measurements': ['tumor size', 'lymph nodes', 'metastasis', 'tnm staging', 'biopsy', 'imaging', 'biomarkers'],
        'weight': 0.9
    },
    
    'cardiovascular': {
        'keywords': ['cardiovascular', 'heart disease', 'coronary artery disease', 'cad', 'myocardial infarction', 'mi', 'heart attack'],
        'measurements': ['cholesterol', 'ldl', 'hdl', 'triglycerides', 'lipid profile', 'ecg', 'ekg', 'stress test', 'echocardiogram'],
        'symptoms': ['chest pain', 'angina', 'shortness of breath', 'palpitations', 'edema', 'fatigue'],
        'treatments': ['statins', 'aspirin', 'beta blockers', 'ace inhibitors', 'stents', 'bypass surgery', 'anticoagulants'],
        'weight': 0.9
    },
    
    'obesity': {
        'keywords': ['obesity', 'overweight', 'bmi', 'body mass index', 'adiposity', 'excess weight'],
        'measurements': ['bmi', 'body mass index', 'waist circumference', 'body fat percentage', 'weight', 'height'],
        'complications': ['diabetes', 'hypertension', 'sleep apnea', 'fatty liver', 'joint problems', 'heart disease'],
        'treatments': ['diet', 'exercise', 'bariatric surgery', 'weight loss medication', 'lifestyle modification', 'nutritional counseling'],
        'symptoms': ['fatigue', 'shortness of breath', 'joint pain', 'excessive sweating', 'skin folds'],
        'weight': 0.8
    },
    
    'kidney_disease': {
        'keywords': ['kidney disease', 'renal disease', 'ckd', 'chronic kidney disease', 'renal failure', 'nephropathy'],
        'measurements': ['egfr', 'estimated glomerular filtration rate', 'creatinine', 'bun', 'urine albumin', 'proteinuria', 'gfr'],
        'stages': ['stage 1', 'stage 2', 'stage 3', 'stage 4', 'stage 5', 'end-stage renal disease', 'esrd'],
        'symptoms': ['edema', 'fatigue', 'nausea', 'itching', 'muscle cramps', 'changes in urination'],
        'treatments': ['dialysis', 'kidney transplant', 'ace inhibitors', 'diuretics', 'phosphate binders', 'erythropoietin'],
        'weight': 0.8
    },
    
    'neurological': {
        'keywords': ['neurological', 'neurology', 'nervous system', 'brain', 'spinal cord', 'neuropathy'],
        'disorders': ['alzheimer', 'parkinson', 'multiple sclerosis', 'epilepsy', 'migraine', 'stroke', 'brain injury'],
        'measurements': ['eeg', 'mri', 'ct scan', 'lumbar puncture', 'neurological exam', 'cognitive testing'],
        'symptoms': ['headache', 'seizure', 'tremor', 'memory loss', 'weakness', 'numbness', 'balance problems'],
        'treatments': ['anticonvulsants', 'dopamine agonists', 'immunomodulators', 'physical therapy', 'occupational therapy'],
        'weight': 0.8
    },
    
    'mental_health': {
        'keywords': ['mental health', 'psychiatric', 'psychology', 'anxiety', 'bipolar', 'schizophrenia', 'ptsd'],
        'disorders': ['anxiety disorder', 'panic disorder', 'obsessive compulsive disorder', 'ocd', 'post-traumatic stress disorder'],
        'measurements': ['gad-7', 'phq-9', 'bdi', 'bais', 'panss', 'ymrs', 'clinical interview'],
        'symptoms': ['anxiety', 'panic', 'obsessions', 'compulsions', 'flashbacks', 'mood swings', 'psychosis'],
        'treatments': ['antidepressants', 'antipsychotics', 'anxiolytics', 'mood stabilizers', 'psychotherapy', 'cognitive behavioral therapy'],
        'weight': 0.7
    },
    
    'respiratory': {
        'keywords': ['respiratory', 'pulmonary', 'lung', 'breathing', 'respiration'],
        'disorders': ['copd', 'chronic obstructive pulmonary disease', 'pulmonary fibrosis', 'sleep apnea', 'pneumonia'],
        'measurements': ['pulmonary function tests', 'oxygen saturation', 'spirometry', 'arterial blood gas', 'chest x-ray'],
        'symptoms': ['cough', 'shortness of breath', 'wheezing', 'chest pain', 'sputum', 'cyanosis'],
        'treatments': ['oxygen therapy', 'inhalers', 'bronchodilators', 'corticosteroids', 'pulmonary rehabilitation'],
        'weight': 0.8
    },
    
    'covid_recovery': {
        'keywords': ['covid', 'covid-19', 'coronavirus', 'long covid', 'post-covid', 'covid recovery'],
        'symptoms': ['fatigue', 'brain fog', 'shortness of breath', 'chest pain', 'loss of taste', 'loss of smell'],
        'complications': ['blood clots', 'lung damage', 'heart problems', 'kidney damage', 'neurological issues'],
        'treatments': ['rehabilitation', 'physical therapy', 'cognitive therapy', 'respiratory therapy', 'medication'],
        'measurements': ['antibody tests', 'pcr test', 'ct scan', 'lung function', 'cognitive assessment'],
        'weight': 0.7
    },
    
    'alzheimer': {
        'keywords': ['alzheimer', 'dementia', 'cognitive decline', 'memory loss', 'neurodegeneration'],
        'measurements': ['mmse', 'mini-mental state examination', 'cognitive assessment', 'brain imaging', 'amyloid pet', 'csf biomarkers'],
        'symptoms': ['memory loss', 'confusion', 'disorientation', 'language problems', 'poor judgment', 'behavioral changes'],
        'treatments': ['cholinesterase inhibitors', 'memantine', 'cognitive therapy', 'behavioral therapy', 'supportive care'],
        'weight': 0.8
    }
}

# Enhanced medical keywords list for better matching
MEDICAL_KEYWORDS = [
    'diabetes', 'diabetic', 'type 2 diabetes', 'type 1 diabetes', 'diabetes mellitus', 'insulin', 'glucose', 'blood sugar', 'hyperglycemia', 'hypoglycemia',
    'hypertension', 'high blood pressure', 'htn', 'elevated blood pressure', 'essential hypertension', 'blood pressure', 'bp',
    'arthritis', 'rheumatoid arthritis', 'ra', 'osteoarthritis', 'oa', 'joint pain', 'joint inflammation', 'inflammation',
    'asthma', 'bronchial asthma', 'wheezing', 'shortness of breath', 'sob', 'reactive airway disease',
    'glucose', 'blood sugar', 'fasting glucose', 'postprandial glucose', 'random glucose',
    'blood pressure', 'bp', 'systolic', 'diastolic', 'mmhg',
    'cholesterol', 'ldl', 'hdl', 'triglycerides', 'lipid profile',
    'cancer', 'carcinoma', 'tumor', 'malignant', 'oncology', 'chemotherapy', 'radiation', 'neoplasm',
    'insulin', 'metformin', 'glipizide', 'sitagliptin', 'empagliflozin', 'sglt2 inhibitors', 'dpp4 inhibitors', 'glp1 agonists',
    'inflammation', 'joint pain', 'morning stiffness', 'fatigue', 'fever', 'joint deformity',
    'cardiovascular', 'heart disease', 'coronary artery disease', 'cad', 'myocardial infarction', 'mi', 'heart attack',
    'depression', 'depressive disorder', 'major depression', 'mdd', 'mood disorder', 'clinical depression',
    'anxiety', 'anxiety disorder', 'panic disorder', 'obsessive compulsive disorder', 'ocd', 'post-traumatic stress disorder',
    'obesity', 'overweight', 'bmi', 'body mass index', 'adiposity', 'excess weight',
    'kidney disease', 'renal disease', 'ckd', 'chronic kidney disease', 'renal failure', 'nephropathy',
    'neurological', 'neurology', 'nervous system', 'brain', 'spinal cord', 'neuropathy'
]

def get_all_medical_keywords():
    """Extract all medical keywords from the knowledge base."""
    all_keywords = set(MEDICAL_KEYWORDS)
    
    # Add keywords from knowledge base
    for condition, knowledge in MEDICAL_KNOWLEDGE.items():
        for category, terms in knowledge.items():
            if category != 'weight':
                all_keywords.update([term.lower() for term in terms])
    
    return list(all_keywords)

def get_condition_keywords(condition):
    """Get all keywords for a specific medical condition."""
    if condition not in MEDICAL_KNOWLEDGE:
        return []
    
    keywords = set()
    for category, terms in MEDICAL_KNOWLEDGE[condition].items():
        if category != 'weight':
            keywords.update([term.lower() for term in terms])
    return list(keywords)

def get_condition_weight(condition):
    """Get the weight for a specific medical condition."""
    return MEDICAL_KNOWLEDGE.get(condition, {}).get('weight', 0.5)
