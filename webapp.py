import streamlit as st
from google import genai

client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)
    
import time

def ask_gemini(prompt):
    models = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]

    for model in models:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt
                )
                return response.text

            except Exception as e:
                if "503" in str(e):
                    time.sleep(5)
                else:
                    raise

    raise Exception(
        "Gemini is temporarily busy. Please try again later."
    )

    return response.text
st.set_page_config(
    page_title="EduGenius",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #f4f7fb;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1 {
    color: #173b68;
}

h2, h3 {
    color: #24558a;
}

div.stButton > button {
    background-color: #24558a;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 0.5rem 1rem;
}

div.stButton > button:hover {
    background-color: #173b68;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #e8f0fa;
}

</style>
""", unsafe_allow_html=True)
st.title("🎓 EduGenius")

st.write("Welcome! Your personal learning assistant is here to help.")

st.divider()

menu = st.sidebar.selectbox(
    "Choose a feature",
    ["Home", "Ask a Question", "Generate Short Notes", "Practice Quiz","AI Flashcards","Learning Weakness Detector","Tamil + English AI Tutor","Image-Based Learning","AI Learning Progress Tracker"
    ]
    
)
if "selected_feature" in st.session_state:
    st.session_state["feature_menu"] = st.session_state.pop(
        "selected_feature"
    )
    st.rerun()
if menu == "Home":
    st.title("🎓 EduGenius ")

    st.markdown(
        "### Your personal AI-powered learning companion"
    )

    st.write(
        "Learn concepts, generate study notes, and test your knowledge "
        "using your AI learning assistant."
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("🤖 **Ask AI**\n\nGet explanations for your questions.")

    with col2:
        st.info("📝 **Smart Notes**\n\nGenerate notes on different topics.")

    with col3:
        st.info("🧠 **Practice Quiz**\n\nCreate quizzes and check your score.")

    st.divider()

    st.subheader("🚀 Start Learning")

    st.write(
        "Choose a feature from the sidebar to begin your learning session."
    )
    
elif menu == "Ask a Question":
    st.subheader("💬 Ask Your AI Learning Assistant")

    question = st.text_input("Enter your question")

    if st.button("Get Answer", key="ask_gemini"):
        if question:
            with st.spinner("EduGenius is thinking..."):
                try:
                    answer = ask_gemini(question)
                    st.success("Answer")
                    st.write(answer)
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.warning("Please enter your question.")


elif menu == "Generate Short Notes":
    st.subheader("📝 AI Short-Notes Generator")

    topic = st.text_input(
        "Enter a topic",
        placeholder="Example: Photosynthesis"
    )

    if st.button("Generate Notes", key="generate_gemini_notes"):
        if topic.strip():
            with st.spinner("AI is preparing your notes..."):
                try:
                    prompt = (
                        "You are a student learning assistant. "
                        "Create clear, accurate, easy-to-understand "
                        "short notes for students. Include a definition, "
                        "important points, examples, and a short summary. "
                        "Use headings and bullet points.\n\n"
                        f"Generate short study notes on: {topic}"
                    )

                    notes = ask_gemini(prompt)

                    st.markdown("### 📚 Your Study Notes")
                    st.markdown(notes)

                    st.download_button(
                        label="📥 Download Notes",
                        data=notes,
                        file_name=f"{topic.replace(' ', '_')}_notes.txt",
                        mime="text/plain",
                        key="download_gemini_notes"
                    )

                except Exception as e:
                    st.error(f"Unable to generate notes: {e}")
        else:
            st.warning("Please enter a topic first.")


elif menu == "Practice Quiz":
    import json

    st.subheader("🧠 AI-Generated Practice Quiz")
    st.write("Enter a topic and let AI create your quiz!")
    if "quiz_history" not in st.session_state:
        st.session_state["quiz_history"] = []
    subject = st.selectbox(
        "📚 Choose a subject",
        [
            "Computer Science",
            "General Science",
            "Mathematics",
            "Social Studies",
            "English",
            "History"
        ],
        key="quiz_subject"
    )

    topic = st.text_input(
        "📝 Enter a topic",
        placeholder="Example: Photosynthesis",
        key="quiz_topic_input"
    )

    number = st.selectbox(
        "Number of questions",
        [5, 10],
        key="quiz_number"
    )

    if st.button("Generate Quiz", key="generate_ai_quiz"):
        if not topic.strip():
            st.warning("Please enter a topic.")
        else:
            with st.spinner("AI is creating your quiz..."):
                try:
                    prompt = f"""
                    Create exactly {number} multiple-choice questions
                    for students.

                    Subject: {subject}
                    Topic: {topic}

                    Return only valid JSON in this format:
                    {{
                        "questions": [
                            {{
                                "question": "Question text",
                                "options": [
                                    "Option A",
                                    "Option B",
                                    "Option C",
                                    "Option D"
                                ],
                                "answer": "Exact correct option"
                            }}
                        ]
                    }}

                    Rules:
                    - Include exactly four options per question.
                    - Make only one option correct.
                    - The answer must exactly match one option.
                    - Do not include explanations.
                    """

                    response = ask_gemini(prompt)

                    # Remove possible Markdown formatting
                    clean_response = response.strip()
                    if clean_response.startswith("```"):
                        clean_response = clean_response.split("\n", 1)[1]
                        clean_response = clean_response.rsplit("```", 1)[0]

                    data = json.loads(clean_response)
                    questions = data["questions"]

                    if (
                        len(questions) != number
                        or any(
                            not q.get("question")
                            or len(q.get("options", [])) != 4
                            or q.get("answer") not in q.get("options", [])
                            for q in questions
                        )
                    ):
                        st.error("Invalid quiz generated. Please try again.")
                    else:
                        st.session_state["ai_quiz"] = questions
                        st.session_state["quiz_topic"] = topic
                        st.session_state["generated_quiz_subject"] = subject
                        st.session_state["quiz_recorded"] = False
                        st.session_state.pop("quiz_score", None)
                        st.rerun()

                except Exception as e:
                    st.error(f"Could not generate the quiz: {e}")

    questions = st.session_state.get("ai_quiz", [])

    if questions:
        st.divider()
        st.subheader(
            f"📚 Quiz: {st.session_state['quiz_topic']}"
        )

        with st.form("ai_quiz_form"):
            answers = []

            for i, q in enumerate(questions):
                st.write(
                    f"**Question {i + 1}: {q['question']}**"
                )

                selected = st.radio(
                    "Choose your answer:",
                    q["options"],
                    index=None,
                    key=f"ai_quiz_answer_{i}"
                )

                answers.append(selected)

            submitted = st.form_submit_button("Submit Quiz")

        if submitted:
            if any(answer is None for answer in answers):
                st.warning("Please answer every question.")
            else:
                score = sum(
                    answers[i] == questions[i]["answer"]
                    for i in range(len(questions))
                )
                                st.session_state["quiz_score"] = score

                if not st.session_state.get("quiz_recorded", False):
                    percentage = score / len(questions) * 100

                    st.session_state["quiz_history"].append({
                        "Subject": st.session_state["generated_quiz_subject"],
                        "Topic": st.session_state["quiz_topic"],
                        "Score": score,
                        "Total": len(questions),
                        "Percentage": round(percentage, 2)
                    })

                    st.session_state["quiz_recorded"] = True

        if "quiz_score" in st.session_state:
            score = st.session_state["quiz_score"]

            st.success(
                f"Your score: {score} out of {len(questions)}"
            )

            percentage = score / len(questions) * 100
            st.write(f"**Percentage: {percentage:.0f}%**")

            with st.expander("Check correct answers"):
                for i, q in enumerate(questions):
                    st.write(f"**Question {i + 1}:** {q['question']}")
                    st.write(f"Correct answer: {q['answer']}")

            if st.button("Try Another Quiz", key="try_another_quiz"):
                st.session_state.pop("ai_quiz", None)
                st.session_state.pop("quiz_topic", None)
                st.session_state.pop("quiz_score", None)

                for i in range(len(questions)):
                    st.session_state.pop(
                        f"ai_quiz_answer_{i}", None
                    )

                st.rerun()

elif menu == "AI Flashcards":

    st.title("🗂️ AI Flashcards Generator")

    st.write("Enter a topic to generate question-and-answer flashcards.")

    topic = st.text_input(
        "Enter your topic",
        placeholder="Example: Photosynthesis",
        key="flashcard_topic"
    )

    if st.button("Generate Flashcards", key="generate_flashcards"):

        if topic.strip():

            prompt = f"""
            Create 8 educational flashcards about {topic}.

            Return only valid JSON in this format:
            [
                {{"question": "Question here", "answer": "Answer here"}}
            ]

            Keep questions clear and answers short.
            """

            try:
                with st.spinner("Creating your flashcards..."):

                    response = ask_gemini(prompt)
                    import json

                    flashcards = json.loads(response)

                st.session_state["flashcards"] = flashcards
                st.session_state["flashcard_index"] = 0

            except Exception as e:
                st.error(f"Unable to generate flashcards: {e}")

        else:
            st.warning("Please enter a topic first.")

    if "flashcards" in st.session_state:

        flashcards = st.session_state["flashcards"]
        index = st.session_state["flashcard_index"]

       
        if flashcards:

            import random

            if st.button("🔀 Shuffle Flashcards", key="shuffle_flashcards"):
                random.shuffle(st.session_state["flashcards"])
                st.session_state["flashcard_index"] = 0
                st.rerun()

            st.subheader(
                f"Flashcard {index + 1} of {len(flashcards)}"
            )


            st.info(flashcards[index]["question"])

            show_answer = st.toggle(
                "Show Answer",
                key=f"show_answer_{index}"
            )

            if show_answer:
                st.success(flashcards[index]["answer"])

            col1, col2 = st.columns(2)

            
            with col1:
                if st.button("⬅ Previous", key="previous_flashcard"):
                    st.session_state["flashcard_index"] = max(0, index - 1)
                    st.session_state["show_flashcard_answer"] = False
                    st.rerun()

            with col2:
                if st.button("Next ➡", key="next_flashcard"):
                    st.session_state["flashcard_index"] = min(
                        len(flashcards) - 1, index + 1
                    )
                    st.session_state["show_flashcard_answer"] = False
                    st.rerun()

elif menu == "Learning Weakness Detector":

    st.title("🧠 AI Learning Weakness Detector")

    st.write(
        "Enter your quiz results to identify topics "
        "that may need more revision."
    )

    st.info(
        "Your results are used to recommend revision topics, "
        "not to judge your ability."
    )

    number_of_topics = st.number_input(
        "How many topics do you want to analyse?",
        min_value=1,
        max_value=10,
        value=3,
        step=1
    )

    with st.form("weakness_detector_form"):

        results = []

        for i in range(int(number_of_topics)):

            st.subheader(f"Topic {i + 1}")

            topic = st.text_input(
                "Topic name",
                key=f"weak_topic_{i}",
                placeholder="Example: Photosynthesis"
            )

            total = st.number_input(
                "Total quiz questions",
                min_value=1,
                max_value=100,
                value=5,
                key=f"weak_total_{i}"
            )

            correct = st.number_input(
                "Correct answers",
                min_value=0,
                max_value=100,
                value=2,
                key=f"weak_correct_{i}"
            )

            results.append({
                "topic": topic,
                "total": total,
                "correct": correct
            })

        analyse = st.form_submit_button("Analyse My Results")

    if analyse:

        valid_results = True

        for result in results:
            if not result["topic"].strip():
                st.warning("Please enter a name for every topic.")
                valid_results = False
                break

            if result["correct"] > result["total"]:
                st.warning(
                    f"For {result['topic']}, correct answers "
                    "cannot exceed total questions."
                )
                valid_results = False
                break

        if valid_results:

            st.subheader("📊 Your Learning Analysis")

            weak_topics = []

            for result in results:

                percentage = (
                    result["correct"] / result["total"]
                ) * 100

                st.write(f"### 📚 {result['topic']}")
                st.progress(int(percentage))
                st.write(
                    f"Score: {result['correct']}/"
                    f"{result['total']} ({percentage:.0f}%)"
                )

                if percentage < 50:
                    st.error("🔴 Recommended: Review the basics.")
                    weak_topics.append(result["topic"])

                elif percentage < 75:
                    st.warning("🟡 Recommended: Revise this topic.")
                    weak_topics.append(result["topic"])

                else:
                    st.success(
                        "🟢 Good result! Continue practising "
                        "to maintain your understanding."
                    )

            st.divider()
            st.subheader("🎯 Recommended Next Steps")

            if weak_topics:

                st.write(
                    "Spend extra revision time on these topics:"
                )

                for topic in weak_topics:
                    st.write(f"- 📖 {topic}")

                st.info(
                    "Next, use Generate Short Notes to revise "
                    "these topics and Practice Quiz to test "
                    "your understanding again."
                )

            else:
                st.success(
                    "All analysed topics scored 75% or higher. "
                    "Try a more challenging quiz to continue learning."
                )
                

elif menu == "Tamil + English AI Tutor":

    st.header("🗣️ Tamil + English AI Tutor")
    st.write("Learn difficult topics with simple explanations and examples.")

    topic = st.text_input("Enter the topic you want to learn:")

    language = st.selectbox(
        "Choose your language:",
        ["English", "Tamil", "Both Tamil and English"],
        key="tutor_language"
    )

    if st.button("Teach Me", key="tutor_button"):

        if topic.strip():

            with st.spinner("Preparing your lesson..."):

                prompt = f"""
                You are a friendly student tutor.
                Teach the topic: {topic}

                Language: {language}

                Explain in simple words.
                Give a clear definition, important points,
                and two easy examples.

                If Tamil is selected, explain in Tamil.
                If English is selected, explain in English.
                If both are selected, explain in both languages.
                """

                try:
                    response = ask_gemini(prompt)

                    st.subheader("📚 Your Lesson")
                    st.write(response)

                except Exception as e:
                    st.error(f"AI Tutor error: {e}")

        else:
            st.warning("Please enter a topic first.")


elif menu == "Image-Based Learning":
    st.header("📸 Image-Based Learning")
    st.write("Upload a textbook image and let AI explain it.")

    uploaded_image = st.file_uploader(
        "Upload a textbook image",
        type=["png", "jpg", "jpeg"],
        key="vision_learning_image"
    )

    language = st.selectbox(
        "Explanation language",
        ["English", "Tamil"],
        key="vision_image_language"
    )

    question = st.text_input(
        "What would you like to understand about this image?",
        key="vision_image_question"
    )

    if uploaded_image is not None:
        st.image(uploaded_image, caption="Your uploaded image")

        if st.button("🔍 Explain Image with AI", key="explain_image"):
            with st.spinner("AI is analysing your image..."):
                try:
                    prompt = f"""
                    Explain this textbook image in {language}.
                    Student's question: {question if question else "Explain the main ideas in this image."}
                    Use simple language and examples.
                    If the image contains text, explain its important points.
                    """

                    response = ollama.chat(
                        model="llama3.2-vision",
                        messages=[
                            {
                                "role": "user",
                                "content": prompt,
                                "images": [uploaded_image.getvalue()]
                            }
                        ]
                    )

                    st.subheader("📖 AI Explanation")
                    st.write(response["message"]["content"])

                except Exception as e:
                    st.error(f"Unable to explain the image: {e}")
elif menu == "AI Learning Progress Tracker":

    st.subheader("📊 AI Learning Progress Tracker")

    st.write("Track your learning progress and quiz performance!")

    st.info("Your learning progress will appear here.")

                   
