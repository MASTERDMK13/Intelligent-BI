import streamlit as st
import pandas as pd
import plotly.express as px
from fpdf import FPDF
from datetime import datetime
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_community.utilities.sql_database import SQLDatabase
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate

# --- 1. PAGE CONFIG ---
st.set_page_config(page_title="Intelligent BI", layout="wide", page_icon="◈")

# --- 2. STYLING ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&family=Syne:wght@700;800&display=swap');

    /* ── Base ── */
    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'DM Sans', sans-serif;
        background-color: #080a0f;
        color: #c9d1e0;
    }

    [data-testid="stAppViewBlockContainer"] {
        background-color: #080a0f;
        padding-top: 0 !important;
    }

    /* Fine grid overlay on main area */
    [data-testid="stMain"] {
        background-image:
            linear-gradient(rgba(255,255,255,0.018) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,0.018) 1px, transparent 1px);
        background-size: 48px 48px;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background-color: #05070b !important;
        border-right: 1px solid rgba(255,255,255,0.06) !important;
        padding: 0 !important;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding: 0 !important;
    }

    /* ── Sidebar: brand strip ── */
    .brand-strip {
        padding: 28px 24px 20px 24px;
        border-bottom: 1px solid rgba(255,255,255,0.06);
        margin-bottom: 4px;
    }
    .brand-wordmark {
        font-family: 'Syne', sans-serif;
        font-size: 1.25rem;
        font-weight: 800;
        letter-spacing: -0.5px;
        color: #ffffff;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .brand-icon {
        width: 28px;
        height: 28px;
        background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%);
        border-radius: 7px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.85rem;
        flex-shrink: 0;
    }
    .brand-tagline {
        font-size: 0.68rem;
        color: #3b82f6;
        letter-spacing: 2.5px;
        text-transform: uppercase;
        font-weight: 500;
        margin-top: 4px;
        padding-left: 38px;
    }

    /* ── Sidebar: section labels ── */
    .sidebar-section-label {
        font-size: 0.62rem;
        letter-spacing: 2.5px;
        text-transform: uppercase;
        color: #3a4150;
        font-weight: 600;
        padding: 20px 24px 8px 24px;
    }

    /* ── Sidebar: DB status pill ── */
    .db-status {
        display: flex;
        align-items: center;
        gap: 8px;
        background: rgba(16, 185, 129, 0.08);
        border: 1px solid rgba(16, 185, 129, 0.2);
        border-radius: 8px;
        padding: 10px 14px;
        margin: 0 16px 8px 16px;
        font-size: 0.78rem;
        color: #6ee7b7;
        font-family: 'DM Mono', monospace;
    }
    .db-status-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #10b981;
        box-shadow: 0 0 6px #10b981;
        flex-shrink: 0;
        animation: pulse-dot 2s ease-in-out infinite;
    }
    @keyframes pulse-dot {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.4; }
    }
    .db-status-name {
        flex: 1;
    }
    .db-status-schema {
        color: #3a5240;
        font-size: 0.68rem;
    }

    /* ── Sidebar: selectbox / inputs ── */
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stToggle label {
        font-size: 0.72rem !important;
        letter-spacing: 1.5px !important;
        text-transform: uppercase !important;
        color: #3a4150 !important;
        font-weight: 600 !important;
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
        background-color: #0d1017 !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 8px !important;
        color: #c9d1e0 !important;
        font-size: 0.85rem !important;
    }

    /* ── Primary button (New Project) ── */
    div.stButton > button[kind="primary"] {
        background: transparent !important;
        color: #c9d1e0 !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
        border-radius: 8px !important;
        font-size: 0.8rem !important;
        font-weight: 500 !important;
        letter-spacing: 0.5px !important;
        padding: 10px 16px !important;
        transition: all 0.2s ease !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background: rgba(59, 130, 246, 0.1) !important;
        border-color: rgba(59, 130, 246, 0.4) !important;
        color: #93c5fd !important;
    }

    /* ── Download button ── */
    [data-testid="stDownloadButton"] > button {
        background: rgba(59, 130, 246, 0.12) !important;
        color: #93c5fd !important;
        border: 1px solid rgba(59, 130, 246, 0.3) !important;
        border-radius: 8px !important;
        font-size: 0.78rem !important;
        font-weight: 500 !important;
    }

    /* ── Main: hero header ── */
    .hero-container {
        padding: 64px 0 48px 0;
        text-align: center;
        position: relative;
    }
    .hero-eyebrow {
        font-size: 0.7rem;
        letter-spacing: 3px;
        text-transform: uppercase;
        color: #3b82f6;
        font-weight: 600;
        margin-bottom: 20px;
        font-family: 'DM Mono', monospace;
    }
    .hero-title {
        font-family: 'Syne', sans-serif;
        font-size: 3.8rem;
        font-weight: 800;
        letter-spacing: -2.5px;
        line-height: 1.02;
        color: #f0f4ff;
        margin-bottom: 16px;
    }
    .hero-title span {
        background: linear-gradient(135deg, #3b82f6, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-subtitle {
        color: #3a4150;
        font-size: 1rem;
        font-weight: 400;
        letter-spacing: -0.2px;
        margin-bottom: 0;
    }
    .hero-divider {
        width: 1px;
        height: 40px;
        background: linear-gradient(to bottom, transparent, rgba(59,130,246,0.4), transparent);
        margin: 24px auto 0 auto;
    }

    /* ── Empty state prompt chips ── */
    .chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        justify-content: center;
        margin-top: 32px;
        margin-bottom: 8px;
    }
    .chip {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 100px;
        padding: 8px 18px;
        font-size: 0.78rem;
        color: #6b7a94;
        cursor: pointer;
        transition: all 0.15s ease;
        font-family: 'DM Mono', monospace;
    }

    /* ── Chat messages ── */
    .stChatMessage {
        background-color: rgba(12, 14, 20, 0.7) !important;
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255,255,255,0.06) !important;
        border-radius: 12px !important;
        padding: 20px !important;
        margin-bottom: 12px !important;
    }

    /* user message slight accent */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        border-color: rgba(59, 130, 246, 0.15) !important;
        background-color: rgba(59, 130, 246, 0.04) !important;
    }

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] {
        border: 1px solid rgba(255,255,255,0.06) !important;
        border-radius: 10px !important;
        overflow: hidden;
    }

    /* ── Code block (SQL debug) ── */
    .stCode {
        border: 1px solid rgba(59,130,246,0.2) !important;
        border-radius: 8px !important;
        background: rgba(59,130,246,0.05) !important;
    }

    /* ── Status widget ── */
    [data-testid="stStatus"] {
        background: rgba(12, 14, 20, 0.8) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 10px !important;
        font-family: 'DM Mono', monospace !important;
        font-size: 0.8rem !important;
    }

    /* ── Chat input ── */
    [data-testid="stChatInput"] {
        background: rgba(10, 12, 18, 0.9) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 12px !important;
        backdrop-filter: blur(16px);
    }
    [data-testid="stChatInput"] textarea {
        font-family: 'DM Sans', sans-serif !important;
        font-size: 0.9rem !important;
        color: #c9d1e0 !important;
        background: transparent !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #2e3849 !important;
    }

    /* ── Divider ── */
    hr {
        border-color: rgba(255,255,255,0.06) !important;
        margin: 12px 0 !important;
    }

    /* ── Toggle ── */
    [data-testid="stToggle"] {
        font-size: 0.75rem !important;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 4px; height: 4px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.08); border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(59,130,246,0.4); }

    /* ── Summary markdown ── */
    .summary-card {
        background: rgba(59, 130, 246, 0.05);
        border-left: 2px solid #3b82f6;
        border-radius: 0 8px 8px 0;
        padding: 14px 18px;
        margin-top: 12px;
        font-size: 0.88rem;
        line-height: 1.65;
        color: #8fa3c0;
    }

    </style>
    """, unsafe_allow_html=True)


# --- 3. KEYS & STATE ---
KEYS = {
    "Google Gemini": "Inster_Your_API_KEY",
    "Groq (Llama 3)": "Inster_Your_API_KEY",
    "Hugging Face": "Inster_Your_API_KEY"
}

if "messages" not in st.session_state:
    st.session_state.messages = []

# --- 4. UTILITIES ---
def generate_pdf(messages):
    pdf = FPDF()
    pdf.add_page()
    
    # Header
    pdf.set_font('Arial', 'B', 14) # Using 'B' for Bold
    pdf.cell(190, 10, txt="Intelligent BI - Analysis Report", ln=True, align='C')
    pdf.set_font("Arial", '', 9)
    pdf.cell(190, 8, txt=f"Generated: {datetime.now().strftime('%d %b %Y, %H:%M')}", ln=True, align='C')
    pdf.ln(10)
    
    # Body
    for msg in messages:
        # Skip if content is None
        if not msg.get('content'):
            continue
            
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(190, 8, txt=f"{msg['role'].upper()}:", ln=True)
        pdf.set_font("Arial", '', 10)
        
        # Safe content truncation
        content = str(msg['content'])
        pdf.multi_cell(190, 8, txt=content)
        pdf.ln(4)
    
    # Return binary data as string for Streamlit download
    return pdf.output(dest='S')

# --- 5. SIDEBAR ---
with st.sidebar:
    st.markdown('<div class="brand-container"><h2 style="color:#f1f5f9; letter-spacing:-1px; font-weight:700;">◈ Intelligent BI</h2><p style="color:#f1f5f9; font-size:0.7rem; letter-spacing:2px; text-transform:uppercase; margin-top:-8px;">Intelligence Layer</p></div>', unsafe_allow_html=True)

    st.markdown('<p style="font-size:0.68rem; letter-spacing:2px; text-transform:uppercase; color:#f1f5f9; margin-bottom:6px;">Engine</p>', unsafe_allow_html=True)
    provider = st.selectbox("Intelligence Engine", list(KEYS.keys()), label_visibility="collapsed")

    st.divider()

    st.markdown('<p style="font-size:0.68rem; letter-spacing:2px; text-transform:uppercase; color:#f1f5f9; margin-bottom:6px;">Workspace</p>', unsafe_allow_html=True)
    if st.button("＋  New Session", use_container_width=True, type="primary"):
        st.session_state.messages = []
        st.rerun()

    if st.session_state.messages:
        q_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
        st.markdown(f'<p style="font-size:0.65rem; color:#f1f5f9; text-align:center; margin-top:8px; font-family:monospace;">{q_count} QUER{"Y" if q_count == 1 else "IES"} THIS SESSION</p>', unsafe_allow_html=True)

    st.markdown("<div style='min-height:30vh'></div>", unsafe_allow_html=True)
    st.divider()

    st.markdown('<p style="font-size:0.68rem; letter-spacing:2px; text-transform:uppercase; color:#f1f5f9; margin-bottom:6px;">Options</p>', unsafe_allow_html=True)
    show_sql = st.toggle("Show generated SQL", value=False)

    st.markdown('<p style="font-size:0.68rem; letter-spacing:2px; text-transform:uppercase; color:#f1f5f9; margin-bottom:6px; margin-top:12px;">Export</p>', unsafe_allow_html=True)
    if st.session_state.messages:
        pdf_output = generate_pdf(st.session_state.messages)
        st.download_button(
            label="↓  Download Report (PDF)",
            data=bytes(pdf_output),
            file_name=f"IntelligentBI_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

# --- 6. DB & LLM ---
@st.cache_resource
def init_db():
    db_user, db_password, db_host, db_name = "Your_Name", "Your_Password", "localhost", "classicmodels"
    return SQLDatabase.from_uri(f"mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}")

db = init_db()

def load_llm():
    key = KEYS[provider]
    if provider == "Google Gemini":
        return ChatGoogleGenerativeAI(model="gemini-3-flash-preview", google_api_key=key)
    elif provider == "Groq (Llama 3)":
        return ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=key)
    elif provider == "Hugging Face":
        endpoint = HuggingFaceEndpoint(repo_id="mistralai/Mistral-7B-Instruct-v0.3", huggingfacehub_api_token=key)
        return ChatHuggingFace(llm=endpoint)
    return None

llm = load_llm()

# --- 7. MAIN UI ---
if not st.session_state.messages:
    st.markdown("""
        <div class="hero-container">
            <div class="hero-eyebrow">◈ &nbsp; Intelligent BI &nbsp; ◈</div>
            <h1 class="main-title">Your data,<br><span>Answered instantly.</span></h1>
            <p class="sub-title">Ask a question in plain English. Get SQL, charts, and insight — in seconds.</p>
            <div class="hero-divider"></div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:34px'></div>", unsafe_allow_html=True)

    chips = [
        "Top 10 products by revenue",
        "Monthly orders this year",
        "Customers by country",
        "Overdue payments",
        "Sales rep performance",
    ]
    cols = st.columns(len(chips), gap="small")
    for col, chip in zip(cols, chips):
        with col:
            if st.button(chip, use_container_width=True, key=f"chip_{chip}"):
                st.session_state["prefill"] = chip
                st.rerun()

# Chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            if "df" in message and message["df"] is not None and not message["df"].empty:
                st.dataframe(message["df"], use_container_width=True, hide_index=True)
            if "fig" in message and message["fig"] is not None:
                st.plotly_chart(message["fig"], use_container_width=True)
            if message.get("content"):
                st.markdown(message["content"])
            if show_sql and "sql" in message:
                st.code(message["sql"], language="sql")
        else:
            st.markdown(message["content"])

# --- 8. CHAT INPUT (with chip prefill) ---
prefill = st.session_state.pop("prefill", None)
if prompt := (prefill or st.chat_input("Ask about sales, customers, products, orders…")):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.status("Running analysis…", expanded=False) as status:
                sql_prompt = ChatPromptTemplate.from_messages([
                    ("system", "You are a MySQL expert. Return ONLY raw SQL for the following schema: {schema}. Do not include markdown, explanations, or any text other than the query itself."),
                    ("human", "{input}")
                ])
                sql_chain = sql_prompt | llm | StrOutputParser()

                raw_sql = sql_chain.invoke({"schema": db.get_table_info(), "input": prompt})
                clean_sql = raw_sql.replace("```sql", "").replace("```", "").strip()
                if "SELECT" in clean_sql.upper():
                    clean_sql = clean_sql[clean_sql.upper().find("SELECT"):]

                df_result = pd.read_sql(clean_sql, db._engine.connect())

                fig = None
                if not df_result.empty and len(df_result.columns) >= 2:
                    num_cols = df_result.select_dtypes(include=['number']).columns
                    cat_cols = df_result.select_dtypes(exclude=['number']).columns
                    
                    if len(num_cols) > 0 and len(cat_cols) > 0:
                        # --- MODIFICATION START ---
                        if "pie" in prompt.lower() or "distribution" in prompt.lower():
                            fig = px.pie(
                                df_result, 
                                values=num_cols[0], 
                                names=cat_cols[0], 
                                template="plotly_dark",
                                hole=0.3
                            )
                        else:
                            # Keep your existing Bar chart logic here
                            fig = px.bar(
                                df_result, x=cat_cols[0], y=num_cols[0],
                                template="plotly_dark",
                                color_discrete_sequence=['#3b82f6']
                            )
                        # --- MODIFICATION END ---
                        
                        fig.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font=dict(family='Inter', color='#475569', size=11),
                            margin=dict(l=0, r=0, t=24, b=0),
                        )
                        fig.update_traces(marker_line_width=0, opacity=0.85)

                status.update(label="Analysis complete", state="complete")

            if show_sql:
                st.code(clean_sql, language="sql")

            if not df_result.empty:
                st.dataframe(df_result, use_container_width=True, hide_index=True)

            if fig:
                st.plotly_chart(fig, use_container_width=True)

            summary_prompt = PromptTemplate.from_template(
                "Provide a brief 2-sentence business insight about this result: {d}"
            )
            summary = (summary_prompt | llm | StrOutputParser()).invoke({"d": df_result.head().to_string()})
            st.markdown(summary)

            st.session_state.messages.append({
                "role": "assistant",
                "content": summary,
                "df": df_result,
                "fig": fig,
                "sql": clean_sql
            })

        except Exception as e:
            st.error(f"Analysis error: {e}")