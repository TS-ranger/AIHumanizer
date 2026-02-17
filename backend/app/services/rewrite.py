import os
from dotenv import load_dotenv
from groq import Groq
from app.services.similarity import calculate_similarity
from app.services.grammar import check_grammar
from app.services.burstiness import calculate_burstiness

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def rewrite_text(user_input, mode="academic"):

    try:
        # -------- Helper Generator Function --------
        def generate(prompt_text, temperature=0.7):
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a professional editor."},
                    {"role": "user", "content": prompt_text}
                ],
                temperature=temperature,
            )

            output = response.choices[0].message.content.strip()

            if "(Note:" in output:
                output = output.split("(Note:")[0].strip()

            return output.strip('"').strip()

        # -------- MODE CONFIGURATION --------
        if mode == "academic":
            similarity_threshold = 0.92
            temperature_main = 0.6

            prompt_1 = f"""
Rewrite the text below.

Rules:
- Preserve meaning exactly.
- Preserve all facts and technical terms.
- Maintain a formal academic tone.
- Improve clarity and coherence.
- Return ONLY the rewritten text.

Text:
\"\"\"
{user_input}
\"\"\"
"""

        elif mode == "natural":
            similarity_threshold = 0.85
            temperature_main = 0.85

            prompt_1 = f"""
Rewrite the text so it reads naturally human-written.

Strict Guidelines:
- Vary sentence length noticeably.
- Mix short and long sentences.
- Avoid uniform structure.
- Improve flow and rhythm.
- Maintain original meaning EXACTLY.
- Do NOT introduce new examples.
- Do NOT add contextual expansion.
- Do NOT elaborate beyond original scope.
- Only restructure and rephrase.
- Return ONLY the rewritten text.

Text:
\"\"\"
{user_input}
\"\"\"
"""

        else:
            return {"error": "Invalid mode selected. Choose 'academic' or 'natural'."}

        # -------- PASS 1 --------
        output_1 = generate(prompt_1, temperature=temperature_main)
        similarity_1 = calculate_similarity(user_input, output_1)

        best_output = output_1
        best_similarity = similarity_1

        # -------- PASS 2: Meaning Recovery --------
        if similarity_1 < similarity_threshold:

            conservative_prompt = f"""
Rewrite the text conservatively.

Strict Rules:
- Preserve original meaning precisely.
- Do NOT replace key terms unnecessarily.
- Keep core sentence structure similar.
- Do NOT alter facts.
- Return ONLY the rewritten text.

Text:
\"\"\"
{user_input}
\"\"\"
"""

            output_2 = generate(conservative_prompt, temperature=0.5)
            similarity_2 = calculate_similarity(user_input, output_2)

            if similarity_2 > similarity_1:
                best_output = output_2
                best_similarity = similarity_2

        final_output = best_output
        final_similarity = best_similarity

        # -------- BURSTINESS CONTROL (Natural Mode Only) --------
        burstiness_score = calculate_burstiness(final_output)

        if mode == "natural":

            MIN_BURSTINESS = 4
            MAX_BURSTINESS = 15

            # Too uniform → increase variation
            if burstiness_score < MIN_BURSTINESS:

                variation_prompt = f"""
Rewrite the text with stronger variation in sentence length.

- Include both short and long sentences.
- Avoid repetitive structure.
- Maintain original meaning exactly.
- Do NOT add new information.
- Return ONLY the rewritten text.

Text:
\"\"\"
{user_input}
\"\"\"
"""

                varied_output = generate(variation_prompt, temperature=0.9)
                varied_similarity = calculate_similarity(user_input, varied_output)
                varied_burstiness = calculate_burstiness(varied_output)

                if varied_similarity >= 0.85:
                    final_output = varied_output
                    final_similarity = varied_similarity
                    burstiness_score = varied_burstiness

            # Too erratic → smooth it
            elif burstiness_score > MAX_BURSTINESS:

                smooth_prompt = f"""
Rewrite the text with moderate sentence variation.

- Maintain natural rhythm.
- Avoid excessive fragmentation.
- Keep meaning unchanged.
- Do NOT add new information.
- Return ONLY the rewritten text.

Text:
\"\"\"
{user_input}
\"\"\"
"""

                smooth_output = generate(smooth_prompt, temperature=0.75)
                smooth_similarity = calculate_similarity(user_input, smooth_output)
                smooth_burstiness = calculate_burstiness(smooth_output)

                if smooth_similarity >= 0.85:
                    final_output = smooth_output
                    final_similarity = smooth_similarity
                    burstiness_score = smooth_burstiness

        # -------- GRAMMAR CHECK --------
        grammar_result = check_grammar(final_output)

        # -------- Meaning Confidence --------
        if final_similarity >= 0.90:
            confidence = "High meaning preservation"
        elif final_similarity >= 0.85:
            confidence = "Good meaning preservation"
        else:
            confidence = "Moderate meaning shift"

        return {
            "success": True,
            "mode": mode,
            "humanized_text": final_output,
            "similarity_score": final_similarity,
            "meaning_confidence": confidence,
            "burstiness_score": burstiness_score,
            "grammar": grammar_result
        }

    except Exception as e:
        return {
            "error": "Groq API error",
            "details": str(e)
        }
