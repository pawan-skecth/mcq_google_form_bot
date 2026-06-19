import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize the Groq client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def generate_questions(prompt: str) -> str:
    """
    Generates structured quiz questions using Groq LLM in strict JSON format.
    """
    system_prompt = """
You are an expert question generator.

RULES:
- You must ONLY return valid JSON. No conversational text, no markdown formatting (like ```json), just the JSON object.
- Follow the user's requested subject, number of questions, and difficulty level strictly.

FORMAT EXPECTED:
{
  "mcq": [
    {
      "question": "The question text here",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "The exact correct option string matching one of the options"
    }
  ],
  "short": [
    {
      "question": "The short answer question text here"
    }
  ]
}

If the user only asks for MCQ, leave the "short" array empty [].
If the user only asks for SHORT, leave the "mcq" array empty [].
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            # Enforce JSON mode so the model strictly structures its output as JSON
            response_format={"type": "json_object"}
        )

        return response.choices[0].message.content

    except Exception as e:
        print(f"Error during Groq generation: {e}")
        # Return empty arrays in expected format to prevent app.py from crashing completely
        return '{"mcq": [], "short": []}'