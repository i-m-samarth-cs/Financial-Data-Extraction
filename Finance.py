import streamlit as st
import openai
import json
import pandas as pd # Import pandas for tabular display

# Set the page configuration for a wider layout and a nice title
st.set_page_config(
    page_title="AI Finance Assistant",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for a more attractive and themed look
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
        color: #e0e0e0; /* Light gray text */
    }

    .stApp {
        background-color: #1a1a2e; /* Dark blue background */
        color: #e0e0e0;
    }

    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: #2a2a4a; /* Slightly lighter dark blue for input fields */
        color: #e0e0e0;
        border: 1px solid #4a4a6e; /* Border for input fields */
        border-radius: 8px; /* Rounded corners */
        padding: 10px 15px;
    }

    .stButton>button {
        background-color: #0f3460; /* Darker blue for button */
        color: white;
        border-radius: 8px;
        border: none;
        padding: 10px 20px;
        font-weight: 600;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }

    .stButton>button:hover {
        background-color: #164a8a; /* Lighter blue on hover */
        box-shadow: 0 6px 8px rgba(0, 0, 0, 0.2);
    }

    .stJson {
        background-color: #2a2a4a; /* Background for JSON output */
        border-radius: 8px;
        padding: 15px;
        border: 1px solid #4a4a6e;
    }

    .stAlert {
        border-radius: 8px;
    }

    h1, h2, h3, h4, h5, h6 {
        color: #e94560; /* Reddish accent for headers */
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- OpenAI API Key Configuration ---
# Initialize openai.api_key
openai.api_key = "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"

# Option 1: Try to get API key from Streamlit secrets (recommended for deployment)
try:
    if "OPENAI_API_KEY" in st.secrets:
        openai.api_key = st.secrets["OPENAI_API_KEY"]
except Exception:
    # This catch is for cases where st.secrets might not be fully initialized or accessible
    pass

# Option 2: Allow user to input API key via text input if not found in secrets
api_key_input = st.sidebar.text_input(
    "Enter your OpenAI API Key",
    type="password",
    help="You can get your API key from platform.openai.com. If provided here, it overrides the key from secrets.toml for this session."
)

if api_key_input:
    openai.api_key = api_key_input

# Display a warning if API key is still not set
if not openai.api_key:
    st.warning("Please enter your OpenAI API key in the sidebar or ensure it's set in `secrets.toml`.")
    st.info("Example `secrets.toml` content:\n```\nOPENAI_API_KEY=\"your_openai_api_key_here\"\n```")


# --- Prompt Definition ---
def prompt_text():
    return '''Please retrieve company name, revenue, net income and earnings per share (a.k.a. EPS)
    from the following news article. If you can't find the information from this article
    then return "". Do not make things up.
    Then retrieve a stock symbol corresponding to that company. For this you can use
    your general knowledge (it doesn't have to be from this article). Always return your
    response as a valid JSON string. The format of that string should be this,
    {
        "Company Name": "Walmart",
        "Stock Symbol": "WMT",
        "Revenue": "12.34 million",
        "Net Income": "34.78 million",
        "EPS": "2.1 $"
    }
    News Article:
    ============

    '''

# --- Finance Assistant Function ---
def finance_assistant(article_text):
    if not openai.api_key:
        return {"error": "OpenAI API key is not set. Please provide it."}

    prompt = prompt_text() + article_text
    try:
        # Using openai.ChatCompletion.create for compatibility with older OpenAI library versions (pre-1.0.0)
        # If you are using openai library version 1.0.0 or newer, you would use:
        # response = openai.chat.completions.create(
        #     model="gpt-4o-mini",
        #     messages=[{"role": "user", "content": prompt}],
        #     temperature=0,
        #     response_format={"type": "json_object"}
        # )
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            # response_format is not directly supported in older versions of create,
            # but the prompt explicitly asks for JSON, so the model should still return it.
            # If using openai>=1.0.0, use response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        return json.loads(content) # Parse the JSON string
    except openai.APIError as e:
        st.error(f"OpenAI API Error: {e}")
        return {"error": f"API Error: {e}"}
    except json.JSONDecodeError:
        st.error("Failed to decode JSON response from OpenAI. The model might not have returned valid JSON.")
        return {"error": "Invalid JSON response from model."}
    except Exception as e:
        st.error(f"An unexpected error occurred: {e}")
        return {"error": f"An unexpected error occurred: {e}"}

# --- Streamlit App Layout ---
st.title("📊 AI-Powered Finance News Extractor")
st.markdown("Extract key financial data and stock symbols from news articles using **OpenAI's GPT-4o-mini**.")

st.subheader("Paste your News Article Below:")
news_article = st.text_area(
    "News Article Text",
    height=300,
    placeholder="Paste your financial news article here...",
    value='''Walmart reported a 10% increase in revenue to $12.34 million in the latest quarter.
The company's net income was $34.78 million, up from $30.56 million in the same period last year.
EPS was $2.1, a 5% increase from the previous quarter.
'''
)

if st.button("Extract Financial Data"):
    if news_article:
        with st.spinner("Extracting data... Please wait."):
            result = finance_assistant(news_article)
            if "error" not in result:
                st.subheader("Extracted Financial Information:")
                # Convert the dictionary to a pandas DataFrame for tabular display
                df = pd.DataFrame([result])
                st.dataframe(df) # Display the DataFrame as a table
            else:
                # Error message is already displayed by finance_assistant
                pass
    else:
        st.warning("Please enter a news article to extract data.")

st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #888;">
        Built with ❤️ using Streamlit and OpenAI
    </div>
    """,
    unsafe_allow_html=True
)
