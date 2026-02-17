import re
import statistics

def calculate_burstiness(text):

    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]

    if len(sentences) < 2:
        return 0.0

    lengths = [len(sentence.split()) for sentence in sentences]

    # Standard deviation of sentence length
    burstiness_score = statistics.stdev(lengths)

    return round(burstiness_score, 4)
