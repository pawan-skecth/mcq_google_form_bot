import streamlit as st
import re
from google_services.google_form import create_form, add_questions_to_form
from generators.groq_generator import generate_questions
from utils.parser import parse_questions

st.set_page_config(page_title="AI Exam System Generator", page_icon="📝", layout="centered")

st.title("📝 AI Exam System Generator")
st.write("Generate custom, fully auto-graded Google Form quizzes in seconds using AI.")

# User Input text area
user_input = st.text_area(
    "Enter your question request:",
    placeholder="e.g., generate 10 mcq and 5 short answer questions on Python advanced decorators"
)

if st.button("Generate Google Form", type="primary"):
    if not user_input.strip():
        st.warning("Please enter a prompt first!")
    else:
        # Fallback initial counts
        mcq_count = 3
        short_count = 3

        # Use your regular expressions to capture the counts
        mcq_match = re.search(r'(\d+)\s*(?:points?|questions?|items?)?\s*mcq', user_input.lower())
        if mcq_match:
            mcq_count = int(mcq_match.group(1))
        elif "mcq" in user_input.lower():
            mcq_count = 3

        short_match = re.search(r'(\d+)\s*(?:points?|questions?|items?)?\s*short', user_input.lower())
        if short_match:
            short_count = int(short_match.group(1))
        elif "short" in user_input.lower():
            short_count = 3

        prompt = f"""
Return ONLY valid JSON.

CRITICAL REQUIREMENT: You must generate EXACTLY the requested number of items.
- Generate exactly {mcq_count} MCQ items.
- Generate exactly {short_count} SHORT answer items.

Format:
{{
  "mcq": [
    {{
      "question": "Question text here",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "Exact matching option text string"
    }}
  ],
  "short": [
    {{
      "question": "Short answer question text here",
      "answer_variations": [
        "Primary answer",
        "lowercase variation",
        "UPPERCASE variation",
        "Slightly alternate abbreviation or syntax variation",
        "Common structural variation"
      ]
    }}
  ]
}}

Topic and instructions: {user_input}
"""

        with st.status("Processing request...", expanded=True) as status:
            st.write("🤖 Contacting Groq LLM to generate questions...")
            result_text = generate_questions(prompt)
            
            st.write("🔍 Parsing questions into structure...")
            data = parse_questions(result_text)
            
            mcqs_found = len(data.get('mcq', []))
            shorts_found = len(data.get('short', []))
            st.write(f"✅ Found {mcqs_found} MCQs and {shorts_found} Short Answer questions.")
            
            st.write("🚀 Creating Google Form and configuring quiz settings...")
            form_id, editor, student = create_form()
            
            st.write("✍️ Injecting questions and alternate answer keys...")
            add_questions_to_form(form_id, data)
            
            status.update(label="Form Created Successfully!", state="complete", expanded=False)

        # Output interactive success messages and links
        st.success("🎉 Your Automated Quiz is Ready!")
        
        col1, col2 = st.columns(2)
        with col1:
            st.link_button("📂 Open Teacher Editor", editor, use_container_width=True)
        with col2:
            st.link_button("✏️ Open Student View", student, use_container_width=True)