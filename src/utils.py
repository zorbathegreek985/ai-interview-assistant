import PyPDF2
import io

def extract_text_from_pdf(pdf_file):
    """Extracts text from an uploaded PDF file."""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""

def calculate_average_scores(evaluations):
    """Calculates average scores from a list of evaluations."""
    if not evaluations:
        return {}
    
    keys = ["relevance", "completeness", "clarity", "correctness", "confidence"]
    averages = {key: 0 for key in keys}
    
    for eval_dict in evaluations:
        for key in keys:
            averages[key] += eval_dict.get(key, 0)
            
    num_evals = len(evaluations)
    for key in averages:
        averages[key] = round(averages[key] / num_evals, 2)
        
    return averages
