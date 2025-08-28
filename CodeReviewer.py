import streamlit as st
import google.generativeai as genai
import os
import time
import dotenv

# Load environment variables from .env file
dotenv.load_dotenv()

# --- Configuration ---
# To run this, you must have your Google API key in an environment variable
# named GOOGLE_API_KEY.
# You can get an API key from https://aistudio.google.com/app/apikey
try:
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
except KeyError:
    st.error("Please set the GOOGLE_API_KEY environment variable to run this app.")
    st.stop()

# --- Helper Functions ---
def get_gemini_review(code: str):
    """
    Calls the Gemini API to get a code review.
    Implements a simple retry mechanism.
    """
    system_prompt = """
    You are an expert AI code reviewer. Your task is to analyze the provided code snippet and offer a concise, insightful, and constructive review.

    Instructions:
    1.  **Identify Key Issues:** Focus on critical aspects such as potential bugs, performance bottlenecks, security vulnerabilities, and deviations from best practices.
    2.  **Provide Actionable Feedback:** For each issue, explain why it's a problem and suggest a clear, specific improvement. Include corrected code snippets where helpful.
    3.  **Maintain a Positive Tone:** Frame your feedback constructively to guide the user toward better coding practices.
    4.  **Be Concise:** Keep the review focused and to the point. Use clear headings or bullet points to structure your feedback for readability.
    5.  **Summarize:** Conclude with a brief summary of the code's strengths and the most important areas for improvement.
    """
    user_query = f"Please review the following code:\n\n```\n{code}\n```"

    model = genai.GenerativeModel(
        model_name='gemini-1.5-flash',
        system_instruction=system_prompt
    )
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = model.generate_content(user_query)
            return response.text
        except Exception as e:
            st.warning(f"API call failed on attempt {attempt + 1}: {e}. Retrying...")
            time.sleep(2 ** attempt) # Exponential backoff
    
    st.error("Failed to get a response from the AI model after multiple attempts.")
    return None


# --- Streamlit UI ---

# Set page configuration
st.set_page_config(
    page_title="AI Code Reviewer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS for a more modern look
st.markdown("""
<style>
    .stApp {
        background-color: #0f172a;
        color: #e2e8f0;
    }
    .stTextArea textarea {
        font-family: 'Fira Code', 'Courier New', Courier, monospace;
        background-color: #1e293b;
        color: #e2e8f0;
        border: 1px solid #334155;
        height: 400px;
    }
    .stButton>button {
        background-image: linear-gradient(to right, #4f46e5, #7c3aed, #db2777);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 0.5rem;
        font-weight: 600;
        transition: all 0.2s ease-in-out;
    }
    .stButton>button:hover {
        filter: brightness(1.2);
        transform: scale(1.05);
    }
    .stButton>button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }
    h1 {
        background: -webkit-linear-gradient(45deg, #8b5cf6, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)


# --- Main Application Logic ---

# Initialize session state
if 'review' not in st.session_state:
    st.session_state.review = ""
if 'code' not in st.session_state:
    st.session_state.code = ""
if 'running' not in st.session_state:
    st.session_state.running = False


# Header
st.title("🤖 AI Code Reviewer")
st.markdown("<p style='color: #94a3b8;'>Get instant, intelligent feedback on your code with the power of GenAI.</p>", unsafe_allow_html=True)
st.markdown("---")


# Main layout with two columns
col1, col2 = st.columns(2, gap="large")

with col1:
    st.subheader("Your Code")
    code_input = st.text_area(
        "Paste your code here...", 
        key="code",
        height=400,
        label_visibility="collapsed"
    )
    
    if st.button("Review Code", use_container_width=True, disabled=st.session_state.running):
        if not code_input.strip():
            st.warning("Please enter some code to review.")
        else:
            st.session_state.running = True
            st.session_state.review = "" # Clear previous review
            st.rerun() # Rerun to show spinner

with col2:
    st.subheader("AI Feedback")
    
    review_placeholder = st.empty()
    
    if st.session_state.running:
        with st.spinner("Analyzing your code..."):
            review_text = get_gemini_review(st.session_state.code)
            if review_text:
                st.session_state.review = review_text
            st.session_state.running = False
            st.rerun() # Rerun to display the result
    
    if st.session_state.review:
        review_placeholder.markdown(st.session_state.review)
    else:
        review_placeholder.info("Your code review will appear here.")

