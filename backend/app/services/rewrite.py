import os
from dotenv import load_dotenv
from groq import Groq
from app.services.similarity import calculate_similarity
from app.services.grammar import check_grammar

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def rewrite_text(user_input):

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

            # Cleaning layer
            if "(Note:" in output:
                output = output.split("(Note:")[0].strip()

            output = output.strip('"').strip()

            return output

        # -------- PASS 1 (Normal Rewrite) --------
        prompt_1 = f"""
Rewrite the text below.

Rules:
- Preserve meaning exactly.
- Preserve all facts and technical terms.
- Improve natural flow and sentence rhythm.
- Return ONLY the rewritten text.

Text:
\"\"\"
{user_input}
\"\"\"
"""

        output_text_1 = generate(prompt_1, temperature=0.7)
        similarity_1 = calculate_similarity(user_input, output_text_1)

        best_output = output_text_1
        best_similarity = similarity_1

        # -------- PASS 2 (Conservative Rewrite if similarity low) --------
        if similarity_1 < 0.85:

            prompt_2 = f"""
Rewrite the text conservatively.

Rules:
- Strictly preserve meaning.
- Minimize structural changes.
- Do NOT alter key phrases.
- Return ONLY the rewritten text.

Text:
\"\"\"
{user_input}
\"\"\"
"""

            output_text_2 = generate(prompt_2, temperature=0.5)
            similarity_2 = calculate_similarity(user_input, output_text_2)

            # Choose better version
            if similarity_2 > similarity_1:
                best_output = output_text_2
                best_similarity = similarity_2

        # -------- FINAL OUTPUT --------
        final_output = best_output
        final_similarity = best_similarity

        grammar_result = check_grammar(final_output)

        if final_similarity >= 0.90:
            confidence = "High meaning preservation"
        elif final_similarity >= 0.85:
            confidence = "Good meaning preservation"
        else:
            confidence = "Moderate meaning shift"

        return {
            "success": True,
            "humanized_text": final_output,
            "similarity_score": final_similarity,
            "meaning_confidence": confidence,
            "grammar": grammar_result
        }

    except Exception as e:
        return {
            "error": "Groq API error",
            "details": str(e)
        }
