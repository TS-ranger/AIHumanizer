from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer('all-MiniLM-L6-v2')

def calculate_similarity(original_text, rewritten_text):
    
    embeddings = model.encode([original_text, rewritten_text])
    
    similarity_score = cosine_similarity(
        [embeddings[0]],
        [embeddings[1]]
    )[0][0]
    
    return round(float(similarity_score), 4)
