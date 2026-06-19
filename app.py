import json
import os
import re
import webbrowser
import streamlit as st
from generators.groq_generator import generate_questions
from google_services.google_form import add_questions_to_form, create_form
from utils.parser import parse_questions

# Set up the web page title and styling
st.set_page_config(page_title="AI Quiz Form Generator", page_icon="📝")
st.title("📝 AI Quiz Form Generator")
st.write(
    "Enter your prompt below to generate a Google Form Quiz automatically."
)

# Text input box on the website interface
user_input = st.text_input(
    "Enter your question request:",
    placeholder="e.g., generate 10 mcq on Python loops",
)

if st.button("Generate Quiz Form"):
    if not user_input.strip():
        st.warning("Please enter a valid request first!")
    else:
        with st.spinner("Processing counts and generating questions..."):
            # 1. Start counts at 0
            mcq_count = 0
            short_count = 0

            # 2. Extract counts cleanly using regex matchers
            mcq_match = re.search(
                r"(\d+)\s*(?:points?|questions?|items?)?\s*mcq",
                user_input.lower(),
            )
            if mcq_match:
                mcq_count = int(mcq_match.group(1))
            elif "mcq" in user_input.lower():
                mcq_count = 5

            short_match = re.search(
                r"(\d+)\s*(?:points?|questions?|items?)?\s*short",
                user_input.lower(),
            )
            if short_match:
                short_count = int(short_match.group(1))
            elif "short" in user_input.lower():
                short_count = 3

            # Global absolute fallback
            if mcq_count == 0 and short_count == 0:
                mcq_count = 5
                short_count = 3

            # 3. Dynamic rules configuration
            rules = []
            if mcq_count > 0:
                rules.append(f"- Generate EXACTLY {mcq_count} MCQ items.")
            else:
                rules.append(
                    "- Do NOT generate any MCQ questions. Leave 'mcq' as []."
                )

            if short_count > 0:
                rules.append(
                    f"- Generate EXACTLY {short_count} SHORT answer items."
                )
            else:
                rules.append(
                    "- Do NOT generate any SHORT answer questions. Leave 'short' as []."
                )

            rules_text = "\n".join(rules)

            prompt = f"""
Return ONLY valid JSON.

CRITICAL REQUIREMENT: You must follow these counts strictly:
{rules_text}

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

            # Run backend generators
            result_text = generate_questions(prompt)
            data = parse_questions(result_text)

            st.info(
                f"Parsed {len(data.get('mcq', []))} MCQs and {len(data.get('short', []))} Short Answers successfully."
            )

            # Create form and add questions
            form_id, editor, student = create_form()
            add_questions_to_form(form_id, data)

            # Success presentation block on the web page
            st.success("🎉 Your Google Form has been generated successfully!")

            st.markdown(f"### 🔗 Access Links")
            st.markdown(
                f"👉 **[Open Form Editor (For You)]({editor})** *(Do not share this link with students)*"
            )
            st.markdown(
                f"👉 **[Live Student Quiz Link (Share with Friends)]({student})**"
            )