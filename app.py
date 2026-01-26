import streamlit as st
from dotenv import load_dotenv
import os

BACKEND_URL = os.getenv("BACKEND_URL")
# ---------- Theme State ----------

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False


# =====================================================
# App Configuration
# =====================================================
st.set_page_config(
    page_title="AI Legal Assistant",
    layout="wide"
)
# ---------- Top Right Theme Toggle ----------
toggle_col = st.columns([8, 1])[1]

with toggle_col:
    st.session_state.dark_mode = st.toggle(
        "🌙 Dark",
        value=st.session_state.dark_mode
    )

# =====================================================
# Session State
# =====================================================
if "mode" not in st.session_state:
    st.session_state.mode = "qa"

# =====================================================
# Sidebar
# =====================================================
def apply_theme(dark: bool):
    if dark:
        st.markdown(
            """
            <style>
            /* -------- Dark Theme -------- */
            .stApp {
                background-color: #0b1220;
                color: #e5e7eb;
            }

            h1, h2, h3 {
                color: #f8fafc;
            }

            /* Inputs */
            input, textarea {
                background-color: #020617 !important;
                color: #e5e7eb !important;
                border: 1px solid #334155 !important;
            }

            /* Buttons */
            button {
                background-color: #1e293b !important;
                color: #f8fafc !important;
                border-radius: 8px !important;
                border: none !important;
            }

            button:hover {
                background-color: #334155 !important;
            }

            /* Expanders */
            .streamlit-expanderHeader {
                background-color: #020617 !important;
                border-radius: 8px !important;
                color: #f8fafc !important;
            }

            /* Info / Warning / Error */
            .stAlert {
                border-radius: 8px;
            }

            /* Sidebar */
            section[data-testid="stSidebar"] {
                background-color: #020617;
            }
            </style>
            """,
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            """
            <style>
            /* -------- Light Theme -------- */
            .stApp {
                background-color: #f8fafc;
                color: #0f172a;
            }

            h1, h2, h3 {
                color: #020617;
            }

            input, textarea {
                background-color: #ffffff !important;
                color: #020617 !important;
                border: 1px solid #cbd5f5 !important;
            }

            button {
                background-color: #2563eb !important;
                color: #ffffff !important;
                border-radius: 8px !important;
                border: none !important;
            }

            button:hover {
                background-color: #1d4ed8 !important;
            }

            .streamlit-expanderHeader {
                background-color: #eef2ff !important;
                border-radius: 8px !important;
                color: #020617 !important;
            }

            section[data-testid="stSidebar"] {
                background-color: #eef2ff;
            }
            </style>
            """,
            unsafe_allow_html=True
        )


st.sidebar.title("⚖️ AI Legal Assistant")


mode = st.sidebar.radio(
    "Choose Feature",
    ["🔍 Legal Q&A", "📄 Document Risk Analysis"]
)

st.session_state.mode = mode
apply_theme(st.session_state.dark_mode)

st.sidebar.markdown("---")
st.sidebar.caption("GenAI + RAG based Legal Assistant")

# =====================================================
# Mock Backend Functions
# (Replace these with real API calls later)
# =====================================================
import requests

def call_legal_qa_backend(question: str):
    """
    Calls the FastAPI backend Legal Q&A endpoint
    and returns the structured legal response.
    """

    url = f"{BACKEND_URL}/qa"

    payload = {
        "question": question
    }

    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        return response.json()

    except requests.exceptions.Timeout:
        return {
            "Legal_Issue_Identified": None,
            "Applicable_Laws": [],
            "Legal_Explanation": "The request timed out while contacting the backend.",
            "Procedure": None,
            "Evidence": None,
            "Conclusion": "Unable to fetch response at this time."
        }

    except requests.exceptions.RequestException as e:
        return {
            "Legal_Issue_Identified": None,
            "Applicable_Laws": [],
            "Legal_Explanation": f"Backend error: {str(e)}",
            "Procedure": None,
            "Evidence": None,
            "Conclusion": "An error occurred while processing the request."
        }




import requests

def call_document_analysis_backend(uploaded_file):
    """
    Calls backend document analysis API
    and returns risk analysis result.
    """

    url = f"{BACKEND_URL}/analyze"

    files = {
        "file": (uploaded_file.name, uploaded_file, uploaded_file.type)
    }

    try:
        response = requests.post(url, files=files)
        response.raise_for_status()
        return response.json()

    except requests.exceptions.Timeout:
        return {
            "risk_level": "Unknown",
            "issues": [
                {
                    "summary": "Request Timeout",
                    "description": "The backend did not respond in time.",
                    "affected_parties": []
                }
            ]
        }

    except requests.exceptions.RequestException as e:
        return {
            "risk_level": "Error",
            "issues": [
                {
                    "summary": "Backend Error",
                    "description": str(e),
                    "affected_parties": []
                }
            ]
        }


# =====================================================
# MAIN UI
# =====================================================

# -------------------------
# FEATURE 1: LEGAL Q&A
# -------------------------
if st.session_state.mode == "🔍 Legal Q&A":
    st.header("🔍 Legal Question Answering")
    st.info(
        "Ask a legal question. Answers are generated strictly from the legal knowledge "
        "stored in the system."
    )

    question = st.text_input(
        "Enter your legal question",
        placeholder="e.g. What is criminal breach of trust?"
    )

    if st.button("Get Answer", use_container_width=True):
        if not question.strip():
            st.warning("Please enter a valid legal question.")
        else:
            with st.spinner("Searching legal knowledge base..."):
                response = call_legal_qa_backend(question)

            st.subheader("📌 Legal Issue")
            st.write(response["Legal_Issue_Identified"] or "—")

            st.subheader("📚 Applicable Laws")
            for law in response["Applicable_Laws"]:
                st.info(f"{law['act']} – {law['provision']}\n{law['context']}")

            st.subheader("⚖️ Legal Explanation")
            st.write(response["Legal_Explanation"])

            if response.get("Procedure"):
                with st.expander("📑 Procedure"):
                    st.write(response["Procedure"])

            if response.get("Evidence"):
                with st.expander("🧾 Evidence"):
                    st.write(response["Evidence"])

            st.subheader("✅ Conclusion")
            st.success(response["Conclusion"])

            # st.subheader("📚 Sources Used")
            # for src in response["sources"]:
            #     st.info(f"{src['act']} – Section {src['section']}")

# -------------------------
# FEATURE 2: DOCUMENT RISK ANALYSIS
# -------------------------
elif st.session_state.mode == "📄 Document Risk Analysis":
    st.header("📄 Legal Document Risk Analysis")
    st.info(
        "Upload a legal document (PDF or DOCX). The system will identify potential "
        "legal issues and assess overall risk."
    )

    uploaded_file = st.file_uploader(
        "Upload Legal Document",
        type=["pdf", "docx"],
        help="Only PDF and DOCX files are supported"
    )

    analyze_clicked = False

    if uploaded_file:
        file_size_kb = round(uploaded_file.size / 1024, 2)

        st.success(
            f"Uploaded: {uploaded_file.name} ({file_size_kb} KB)"
        )

        analyze_clicked = st.button(
            "Analyze Document",
            use_container_width=True
        )

    if uploaded_file and analyze_clicked:
        with st.spinner("Analyzing document for legal risks..."):
            result = call_document_analysis_backend(uploaded_file)

        st.divider()

        # ---- Risk Level ----
        # ---- Risk Level ----
        st.subheader("📊 Overall Risk Assessment")

        risk_priority = {"High": 3, "Medium": 2, "Low": 1, "Fact-dependent": 2}

        overall_risk = max(
            (item["overall_risk_level"] for item in result),
            key=lambda r: risk_priority.get(r, 0)
        )

        if overall_risk == "High":
            st.error("🚨 High Risk Document")
        elif overall_risk == "Medium":
            st.warning("⚠️ Medium Risk Document")
        elif overall_risk == "Fact-dependent":
            st.info("🟡 Fact-Dependent Risk Document")
        else:
            st.success("✅ Low Risk Document")


        # ---- Risk Explanation ----
        st.subheader("⚠️ Identified Legal Issues")

        for idx, risk in enumerate(result, start=1):
            with st.expander(f"{idx}. Risk Level: {risk['overall_risk_level']}"):
                st.write(risk["legal_explanation"])
                st.write(
                    "**Affected Parties:**",
                    ", ".join(risk["affected_parties"])
                )
