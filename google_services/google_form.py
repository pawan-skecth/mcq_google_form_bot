import time
from googleapiclient.discovery import build
from google_services.auth import authenticate


# =========================
# CREATE FORM
# =========================
def create_form():
    creds = authenticate()
    service = build("forms", "v1", credentials=creds)

    form = {
        "info": {
            "title": "AI Exam System"
        }
    }

    result = service.forms().create(body=form).execute()
    form_id = result["formId"]

    time.sleep(1.5)

    try:
        service.forms().batchUpdate(
            formId=form_id,
            body={
                "requests": [
                    {
                        "updateFormInfo": {
                            "info": {
                                "description": "Enter valid Name and Batch before starting the exam. Total marks are tracked automatically."
                            },
                            "updateMask": "description"
                        }
                    },
                    {
                        "updateSettings": {
                            "settings": {
                                "quizSettings": {
                                    "isQuiz": True
                                },
                                "emailCollectionType": "RESPONDER_INPUT"
                            },
                            "updateMask": "quizSettings.isQuiz,emailCollectionType"
                        }
                    }
                ]
            }
        ).execute()
    except Exception as e:
        print(f"Retrying settings application due to transient server response: {e}")
        time.sleep(2)
        service.forms().batchUpdate(
            formId=form_id,
            body={
                "requests": [
                    {
                        "updateFormInfo": {
                            "info": {
                                "description": "Enter valid Name and Batch before starting the exam. Total marks are tracked automatically."
                            },
                            "updateMask": "description"
                        }
                    },
                    {
                        "updateSettings": {
                            "settings": {
                                "quizSettings": {
                                    "isQuiz": True
                                },
                                "emailCollectionType": "RESPONDER_INPUT"
                            },
                            "updateMask": "quizSettings.isQuiz,emailCollectionType"
                        }
                    }
                ]
            }
        ).execute()

    editor_link = f"https://docs.google.com/forms/d/{form_id}/edit"
    student_link = f"https://docs.google.com/forms/d/e/{form_id}/viewform"

    print("\nForm created successfully!")
    print("EDITOR:", editor_link)
    print("STUDENT:", student_link)

    return form_id, editor_link, student_link


# =========================
# ADD QUESTIONS
# =========================
def add_questions_to_form(form_id, data):
    creds = authenticate()
    service = build("forms", "v1", credentials=creds)

    requests = []
    index = 0

    # =========================
    # NAME
    # =========================
    requests.append({
        "createItem": {
            "item": {
                "title": "Name",
                "questionItem": {
                    "question": {
                        "required": True,
                        "textQuestion": {
                            "paragraph": False
                        }
                    }
                }
            },
            "location": {"index": index}
        }
    })
    index += 1

    # =========================
    # BATCH
    # =========================
    requests.append({
        "createItem": {
            "item": {
                "title": "Batch",
                "questionItem": {
                    "question": {
                        "required": True,
                        "textQuestion": {
                            "paragraph": False
                        }
                    }
                }
            },
            "location": {"index": index}
        }
    })
    index += 1

    # =========================
    # MCQ SECTION
    # =========================
    if data.get("mcq"):
        requests.append({
            "createItem": {
                "item": {
                    "title": "MCQ SECTION (Each = 1 Mark)",
                    "pageBreakItem": {}
                },
                "location": {"index": index}
            }
        })
        index += 1

        for mcq in data.get("mcq", []):
            options = mcq.get("options", [])
            raw_answer = str(mcq.get("answer", "")).strip()

            final_answer = None

            if raw_answer in options:
                final_answer = raw_answer
            else:
                clean_ans = raw_answer.replace(".", "").strip().upper()
                letter_mapping = {"A": 0, "B": 1, "C": 2, "D": 3}
                
                if clean_ans in letter_mapping and letter_mapping[clean_ans] < len(options):
                    final_answer = options[letter_mapping[clean_ans]]
                else:
                    for option in options:
                        if raw_answer.lower() in option.lower() or option.lower() in raw_answer.lower():
                            final_answer = option
                            break
            
            if not final_answer and options:
                final_answer = options[0]

            requests.append({
                "createItem": {
                    "item": {
                        "title": mcq['question'],
                        "questionItem": {
                            "question": {
                                "required": True,
                                "choiceQuestion": {
                                    "type": "RADIO",
                                    "options": [{"value": o} for o in options],
                                    "shuffle": False
                                },
                                "grading": {
                                    "pointValue": 1,
                                    "correctAnswers": {
                                        "answers": [{"value": final_answer}]
                                    }
                                }
                            }
                        }
                    },
                    "location": {"index": index}
                }
            })
            index += 1

    # =========================
    # SHORT SECTION
    # =========================
    if data.get("short"):
        requests.append({
            "createItem": {
                "item": {
                    "title": "SHORT ANSWER SECTION",
                    "pageBreakItem": {}
                },
                "location": {"index": index}
            }
        })
        index += 1

        # =========================
        # SHORT QUESTIONS WITH MULTIPLE CORRECT ANSWER VARIATIONS
        # =========================
        for short in data.get("short", []):
            # Extract list of variations from json object data safely
            variations = short.get("answer_variations", [])
            
            # Fallback if field is parsed completely empty or wrong shape
            if not variations:
                fallback_single_ans = short.get("answer", "To be graded manually.")
                variations = [fallback_single_ans]

            # Build structural answers schema required by Google API
            # Formatted into list structures matching: [{"value": "variant1"}, {"value": "variant2"}]
            google_answers_list = [{"value": str(v).strip()} for v in variations]

            requests.append({
                "createItem": {
                    "item": {
                        "title": short["question"],
                        "questionItem": {
                            "question": {
                                "required": True,
                                "textQuestion": {
                                    "paragraph": False
                                },
                                "grading": {
                                    "pointValue": 1,
                                    "correctAnswers": {
                                        "answers": google_answers_list
                                    }
                                }
                            }
                        }
                    },
                    "location": {"index": index}
                }
            })
            index += 1

    # =========================
    # EXECUTE ALL
    # =========================
    if requests:
        service.forms().batchUpdate(
            formId=form_id,
            body={"requests": requests}
        ).execute()

    print("\nAll questions added successfully!")