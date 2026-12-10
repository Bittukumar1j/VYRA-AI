import streamlit as st
import time
import textwrap

from dotenv import load_dotenv

from app.utils.audio_processor import process_input
from app.core.transcribe import transcribe_all
from app.core.summarize import summarize, generate_title
from app.core.extractor import (
    extract_action_items,
    extract_key_decisions,
    extract_questions
)
from app.core.rag_engine import build_rag_chain, ask_question


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="VYRA AI | Video Intelligence",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv()


# ============================================================
# SESSION STATE
# ============================================================

DEFAULT_STATE = {
    "result": None,
    "chat_history": [],
    "pipeline_done": False,
    "pipeline_steps": {},
    "processing": False
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# HTML HELPER - FIXED
# ============================================================

def render_html(content):
    if not content:
        return

    st.html(
        textwrap.dedent(content).strip()
    )


# ============================================================
# PREMIUM DESIGN SYSTEM
# ============================================================

render_html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #070A12;
    --surface: #101625;
    --surface-2: #151E30;
    --surface-3: #1B2940;

    --border: rgba(148,163,184,.15);

    --purple: #8B5CF6;
    --purple-light: #B69CFF;

    --cyan: #35D7E8;
    --green: #34D399;

    --text: #F8FAFC;
    --muted: #94A3B8;
}

/* ================= GLOBAL ================= */

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    color: var(--text);

    background:
        radial-gradient(
            ellipse at 75% 0%,
            rgba(124,58,237,.15),
            transparent 34%
        ),
        radial-gradient(
            ellipse at 5% 75%,
            rgba(14,165,233,.08),
            transparent 30%
        ),
        var(--bg);
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;

    pointer-events: none;
    z-index: 0;

    opacity: .13;

    background-image:
        linear-gradient(
            rgba(148,163,184,.08) 1px,
            transparent 1px
        ),
        linear-gradient(
            90deg,
            rgba(148,163,184,.08) 1px,
            transparent 1px
        );

    background-size: 46px 46px;

    mask-image: linear-gradient(
        to bottom,
        black,
        transparent 82%
    );
}

.block-container {
    max-width: 1500px;

    padding-top: 2.2rem;
    padding-bottom: 4rem;

    position: relative;
    z-index: 1;
}

#MainMenu,
footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: rgba(7,10,18,.72);
}


/* ================= TYPOGRAPHY ================= */

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--text) !important;
    letter-spacing: -.5px;
}

[data-testid="stMarkdownContainer"] p {
    color: #C5D0DF;
    line-height: 1.75;
}

label,
[data-testid="stWidgetLabel"] p {
    color: #DCE5F2 !important;
    font-weight: 600 !important;
}


/* ================= SIDEBAR ================= */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #0D1423 0%,
        #090E19 100%
    );

    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.6rem;
}

.brand-wrap {
    padding: 8px 2px 23px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 23px;
}

.brand-logo {
    font-family: 'Space Grotesk', sans-serif;

    font-size: 2.15rem;
    line-height: 1;

    font-weight: 800;
    letter-spacing: -1.8px;

    background: linear-gradient(
        110deg,
        #C4B5FD 5%,
        #8B5CF6 48%,
        #4DE1EA 100%
    );

    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.brand-subtitle {
    color: #8FA2BE;

    font-size: .65rem;
    letter-spacing: 3.4px;

    text-transform: uppercase;

    margin-top: 9px;
    font-weight: 700;
}

.sidebar-label {
    color: #91A4C0;

    font-size: .68rem;
    text-transform: uppercase;
    letter-spacing: 2px;

    font-weight: 800;

    margin: 25px 0 11px;
}

.sidebar-note {
    background: linear-gradient(
        145deg,
        rgba(139,92,246,.13),
        rgba(53,215,232,.05)
    );

    border: 1px solid rgba(167,139,250,.2);
    border-radius: 14px;

    padding: 15px;
}

.sidebar-note-title {
    color: #C4B5FD;
    font-size: .72rem;
    font-weight: 800;
    letter-spacing: 1.3px;
}

.sidebar-note-copy {
    color: #9EADC2;
    font-size: .76rem;
    line-height: 1.65;
    margin-top: 7px;
}


/* ================= INPUTS ================= */

.stTextInput input,
.stTextArea textarea,
[data-baseweb="select"] > div {

    background: #131D2E !important;
    color: #F8FAFC !important;

    border: 1px solid rgba(148,163,184,.22) !important;

    border-radius: 11px !important;
}

.stTextInput input {
    min-height: 48px;
}

.stTextInput input:focus,
.stTextArea textarea:focus {

    border-color: #9B7BFA !important;

    box-shadow:
        0 0 0 3px rgba(139,92,246,.14) !important;
}

[data-baseweb="select"] * {
    color: #F8FAFC !important;
}


/* ================= BUTTONS ================= */

.stButton > button,
.stDownloadButton > button {

    width: 100%;
    min-height: 46px;

    border: 1px solid rgba(196,181,253,.25);
    border-radius: 11px;

    color: white;
    font-weight: 700;

    background: linear-gradient(
        105deg,
        #7C3AED 0%,
        #635BEB 55%,
        #4269D9 100%
    );

    box-shadow:
        0 8px 25px rgba(99,91,235,.18);

    transition: all .25s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {

    color: white;

    border-color: rgba(196,181,253,.75);

    transform: translateY(-3px);

    filter: brightness(1.12);

    box-shadow:
        0 12px 30px rgba(99,91,235,.32);
}

.stButton > button:active {
    transform: scale(.985);
}


/* ================= HERO ================= */

.hero {

    position: relative;
    overflow: hidden;

    min-height: 300px;

    padding: 30px 34px 35px;
    margin-bottom: 28px;

    border: 1px solid rgba(167,139,250,.18);
    border-radius: 24px;

    background:
        radial-gradient(
            circle at 85% 45%,
            rgba(124,58,237,.19),
            transparent 28%
        ),
        linear-gradient(
            120deg,
            rgba(17,25,43,.96),
            rgba(10,16,29,.94)
        );

    box-shadow:
        0 24px 80px rgba(0,0,0,.22);
}

.hero::before {

    content: "";

    position: absolute;

    width: 420px;
    height: 420px;

    right: -120px;
    top: -190px;

    border-radius: 50%;

    border: 1px solid rgba(167,139,250,.16);

    box-shadow:
        0 0 0 28px rgba(167,139,250,.025),
        0 0 0 58px rgba(167,139,250,.02);

    animation: orbit 24s linear infinite;
}

.hero-tag {

    display: inline-flex;
    align-items: center;
    gap: 8px;

    padding: 8px 13px;

    border: 1px solid rgba(167,139,250,.28);
    border-radius: 30px;

    color: #D2C4FF;

    background: rgba(139,92,246,.12);

    font-size: .69rem;
    letter-spacing: 1.5px;

    font-weight: 800;
    text-transform: uppercase;
}

.hero-title {

    position: relative;
    z-index: 1;

    margin-top: 22px;

    font-family: 'Space Grotesk', sans-serif;

    font-size: clamp(2.6rem, 5.3vw, 4.65rem);

    line-height: 1.02;

    font-weight: 700;
    letter-spacing: -3px;

    color: white;
}

.hero-title span {

    background: linear-gradient(
        100deg,
        #C4B5FD,
        #8B5CF6 48%,
        #5DE1E9
    );

    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-description {

    position: relative;
    z-index: 1;

    max-width: 650px;

    margin-top: 17px;

    color: #A7B5C9;

    font-size: .96rem;
    line-height: 1.85;
}


/* ================= ANIMATED ORB ================= */

.hero-orb {

    position: absolute;

    right: 10%;
    top: 65px;

    width: 135px;
    height: 135px;

    border-radius: 50%;

    background: radial-gradient(
        circle at 32% 28%,
        #E5D9FF 0%,
        #A78BFA 17%,
        #7C3AED 48%,
        #312E81 78%
    );

    box-shadow:
        0 0 35px rgba(139,92,246,.55),
        0 0 100px rgba(139,92,246,.23);

    animation:
        float 5s ease-in-out infinite,
        glow 4s ease-in-out infinite;
}

.hero-orb::before,
.hero-orb::after {

    content: "";

    position: absolute;
    inset: -17px;

    border: 1px solid rgba(196,181,253,.38);
    border-radius: 50%;
}

.hero-orb::after {

    inset: -33px;

    border-color: rgba(53,215,232,.2);

    animation: orbit 15s linear infinite;
}

@keyframes float {

    0%, 100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-15px);
    }
}

@keyframes orbit {

    from {
        transform: rotate(0deg);
    }

    to {
        transform: rotate(360deg);
    }
}

@keyframes glow {

    0%, 100% {
        filter: brightness(1);
    }

    50% {
        filter: brightness(1.2);
    }
}


/* ================= FEATURE CARDS ================= */

.feature-card {

    position: relative;
    overflow: hidden;

    height: 100%;
    min-height: 170px;

    padding: 21px 19px;

    border-radius: 17px;
    border: 1px solid var(--border);

    background: linear-gradient(
        145deg,
        rgba(25,36,57,.96),
        rgba(13,20,34,.98)
    );

    transition: all .28s ease;
}

.feature-card::before {

    content: "";

    position: absolute;

    width: 120px;
    height: 120px;

    right: -65px;
    top: -65px;

    border-radius: 50%;

    background: rgba(139,92,246,.14);

    transition: transform .35s ease;
}

.feature-card:hover {

    transform: translateY(-7px);

    border-color: rgba(167,139,250,.52);

    box-shadow:
        0 18px 38px rgba(0,0,0,.24);
}

.feature-card:hover::before {
    transform: scale(2.1);
}

.feature-icon {
    position: relative;
    font-size: 1.65rem;
    margin-bottom: 15px;
}

.feature-title {

    position: relative;

    color: #F8FAFC;

    font-size: .91rem;
    font-weight: 800;
}

.feature-desc {

    position: relative;

    color: #94A3B8;

    font-size: .76rem;
    margin-top: 7px;

    line-height: 1.6;
}


/* ================= SECTION HEADINGS ================= */

.section-heading {

    font-family: 'Space Grotesk', sans-serif;

    color: #F8FAFC;

    font-size: 1.45rem;
    font-weight: 700;

    margin-bottom: 4px;
}

.section-description {

    color: #91A0B5;

    font-size: .84rem;

    margin-bottom: 18px;
}


/* ================= RESULT CARDS ================= */

.result-card {

    height: 100%;

    padding: 23px;

    border: 1px solid var(--border);
    border-radius: 17px;

    background: linear-gradient(
        145deg,
        #172238,
        #101827
    );

    transition: all .25s ease;
}

.result-card:hover {

    border-color: rgba(167,139,250,.38);

    transform: translateY(-2px);
}

.result-card-title {

    color: #B9A4FF;

    font-size: .7rem;
    font-weight: 800;

    letter-spacing: 1.7px;
    text-transform: uppercase;

    margin-bottom: 13px;
}

.result-title {

    color: #F8FAFC;

    font-family: 'Space Grotesk', sans-serif;

    font-size: 1.55rem;
    font-weight: 700;

    line-height: 1.35;
}


/* ================= BADGES ================= */

.badge {

    display: inline-block;

    padding: 6px 10px;

    border-radius: 20px;

    font-size: .65rem;
    font-weight: 800;

    letter-spacing: 1px;
}

.badge-purple {

    color: #D3C5FF;

    background: rgba(139,92,246,.14);

    border: 1px solid rgba(167,139,250,.25);
}

.badge-green {

    color: #6EE7B7;

    background: rgba(52,211,153,.1);

    border: 1px solid rgba(52,211,153,.24);
}


/* ================= PIPELINE STATUS ================= */

.status-card {

    display: flex;
    align-items: center;

    gap: 10px;

    padding: 11px 12px;

    margin-bottom: 8px;

    border: 1px solid var(--border);
    border-radius: 10px;

    background: rgba(21,30,48,.78);
}

.status-dot {

    width: 8px;
    height: 8px;

    border-radius: 50%;

    flex-shrink: 0;
}

.dot-active {

    background: #A78BFA;

    box-shadow: 0 0 12px #A78BFA;

    animation: pulse 1.2s infinite;
}

.dot-done {

    background: #34D399;

    box-shadow: 0 0 9px rgba(52,211,153,.55);
}

.dot-pending {
    background: #475569;
}

@keyframes pulse {

    50% {
        opacity: .35;
        transform: scale(.72);
    }
}


/* ================= PROGRESS ================= */

.stProgress > div > div > div {

    background: linear-gradient(
        90deg,
        #8B5CF6,
        #35D7E8
    );
}

[data-testid="stStatusWidget"] {

    background: #121B2B;

    border: 1px solid var(--border);

    border-radius: 13px;
}


/* ================= TABS ================= */

.stTabs [data-baseweb="tab-list"] {

    gap: 7px;

    padding: 6px;

    border: 1px solid var(--border);
    border-radius: 13px;

    background: #101827;
}

.stTabs [data-baseweb="tab"] {

    border-radius: 9px;

    color: #A8B5C8;

    font-weight: 700;

    padding: 10px 15px;
}

.stTabs [aria-selected="true"] {

    color: white !important;

    background: linear-gradient(
        110deg,
        #49318A,
        #293B78
    ) !important;
}

.stTabs [data-baseweb="tab-highlight"] {
    background: transparent;
}


/* ================= CONTAINERS ================= */

[data-testid="stExpander"],
[data-testid="stVerticalBlockBorderWrapper"] {

    border-color: var(--border) !important;

    border-radius: 13px !important;
}


/* ================= CHAT ================= */

[data-testid="stChatMessage"] {

    background: #151F31;

    border: 1px solid var(--border);

    border-radius: 14px;

    padding: 14px;

    margin-bottom: 10px;
}

[data-testid="stChatInput"] {

    background: #151F31;

    border: 1px solid rgba(167,139,250,.35);

    border-radius: 14px;
}

[data-testid="stChatInput"] textarea {
    color: white !important;
}


/* ================= DIVIDER ================= */

hr {

    border-color: var(--border) !important;

    margin: 26px 0 !important;
}


/* ================= EMPTY STATE ================= */

.empty-icon {

    display: inline-flex;

    align-items: center;
    justify-content: center;

    width: 76px;
    height: 76px;

    border-radius: 22px;

    font-size: 2.2rem;

    background: rgba(139,92,246,.15);

    border: 1px solid rgba(167,139,250,.25);

    box-shadow:
        0 0 35px rgba(139,92,246,.15);

    animation: float 4s ease-in-out infinite;
}


/* ================= FOOTER ================= */

.footer {

    text-align: center;

    color: #64748B;

    font-size: .72rem;
    line-height: 1.9;

    padding: 32px 0 10px;

    letter-spacing: .7px;
}


/* ================= SCROLLBAR ================= */

::-webkit-scrollbar {
    width: 7px;
    height: 7px;
}

::-webkit-scrollbar-track {
    background: #080C15;
}

::-webkit-scrollbar-thumb {

    background: #334155;

    border-radius: 10px;
}

::-webkit-scrollbar-thumb:hover {
    background: #8B5CF6;
}


/* ================= RESPONSIVE ================= */

@media (max-width: 900px) {

    .hero-orb {
        opacity: .22;
        right: -15px;
    }

    .hero-title {
        font-size: 2.8rem;
        letter-spacing: -1.8px;
    }
}

@media (max-width: 640px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        padding: 25px 21px;
        min-height: 280px;
    }

    .hero-title {
        font-size: 2.45rem;
    }

    .hero-orb {
        width: 90px;
        height: 90px;
        top: 20px;
    }
}

</style>
""")


# ============================================================
# HELPER FUNCTIONS
# ============================================================

PIPELINE = [
    ("audio", "Audio Processing", "🎧"),
    ("transcript", "Transcription", "📝"),
    ("title", "Title Generation", "✨"),
    ("summary", "AI Summarization", "📋"),
    ("extract", "Information Extraction", "🔍"),
    ("rag", "RAG Knowledge Engine", "🧠"),
]


def update_step(key, state):
    st.session_state.pipeline_steps[key] = state


def render_pipeline_status():

    for key, label, icon in PIPELINE:

        state = st.session_state.pipeline_steps.get(
            key,
            "pending"
        )

        if state == "active":
            dot = "dot-active"
            status = "Processing"

        elif state == "done":
            dot = "dot-done"
            status = "Completed"

        else:
            dot = "dot-pending"
            status = "Waiting"

        render_html(f"""
        <div class="status-card">

            <div class="status-dot {dot}"></div>

            <div style="
                flex:1;
                color:#E2E8F0;
                font-weight:600;
                font-size:.78rem;
            ">
                {icon} {label}
            </div>

            <div style="
                font-size:.67rem;
                color:#94A3B8;
            ">
                {status}
            </div>

        </div>
        """)


def render_result_card(title, content, icon):

    render_html(f"""
    <div class="result-card">

        <div class="result-card-title">
            {icon} &nbsp; {title}
        </div>

    </div>
    """)

    st.write(content)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    render_html("""
    <div class="brand-wrap">

        <div class="brand-logo">
            VYRA AI.
        </div>

        <div class="brand-subtitle">
            Video Intelligence
        </div>

    </div>
    """)

    render_html("""
    <div class="sidebar-label">
        01 / Media Source
    </div>
    """)

    source = st.text_input(
        "Video URL or file path",
        placeholder="Paste YouTube URL or local file path",
        help="Enter a YouTube URL or a valid local video/audio file path."
    )

    render_html("""
    <div class="sidebar-label">
        02 / Preferences
    </div>
    """)

    language = st.selectbox(
        "Transcript Language",
        ["english", "hinglish"],
        index=0
    )

    st.markdown("<br>", unsafe_allow_html=True)

    run_btn = st.button(
        "✦  Generate Intelligence",
        use_container_width=True
    )

    st.markdown("---")

    render_html("""
    <div class="sidebar-label">
        Pipeline Overview
    </div>
    """)

    if st.session_state.pipeline_steps:

        render_pipeline_status()

    else:

        st.caption(
            "Your analysis pipeline will appear here."
        )

    st.markdown("---")

    render_html("""
    <div class="sidebar-note">

        <div class="sidebar-note-title">
            ✦ POWERED BY AI
        </div>

        <div class="sidebar-note-copy">
            Transform long videos into searchable,
            structured meeting intelligence with
            transcription, summaries and contextual
            AI retrieval.
        </div>

    </div>
    """)


# ============================================================
# MAIN HERO
# ============================================================

render_html("""
<div class="hero">

    <div class="hero-orb"></div>

    <div class="hero-tag">
        ✦ &nbsp; Intelligent Video Workspace
    </div>

    <div class="hero-title">
        Your Meetings.<br>
        <span>Decoded by AI.</span>
    </div>

    <div class="hero-description">
        Turn long videos and meetings into meaningful insights.
        Generate summaries, discover decisions, extract action items
        and ask questions using AI-powered retrieval.
    </div>

</div>
""")


# ============================================================
# FEATURE OVERVIEW
# ============================================================

feature_columns = st.columns(4, gap="medium")

features = [
    (
        "🎧",
        "Smart Transcription",
        "Convert audio into searchable text."
    ),
    (
        "📋",
        "AI Summarization",
        "Understand long meetings faster."
    ),
    (
        "🎯",
        "Action Extraction",
        "Discover tasks and key decisions."
    ),
    (
        "🧠",
        "Contextual AI Chat",
        "Ask questions about your meeting."
    ),
]

for col, feature in zip(feature_columns, features):

    with col:

        icon, title, description = feature

        render_html(f"""
        <div class="feature-card">

            <div class="feature-icon">
                {icon}
            </div>

            <div class="feature-title">
                {title}
            </div>

            <div class="feature-desc">
                {description}
            </div>

        </div>
        """)

st.markdown("<br>", unsafe_allow_html=True)


# ============================================================
# RUN ANALYSIS PIPELINE
# BACKEND LOGIC UNCHANGED
# ============================================================

if run_btn:

    if not source.strip():

        st.error(
            "Please enter a YouTube URL or local file path."
        )

    else:

        st.session_state.pipeline_done = False
        st.session_state.result = None
        st.session_state.chat_history = []
        st.session_state.pipeline_steps = {}
        st.session_state.processing = True

        progress = st.progress(0)
        status_text = st.empty()

        try:

            with st.status(
                "Initializing AI intelligence pipeline...",
                expanded=True
            ) as pipeline_status:

                # STEP 1: AUDIO PROCESSING

                update_step("audio", "active")

                status_text.info(
                    "🎧 Processing audio source..."
                )

                chunks = process_input(source)

                update_step("audio", "done")

                progress.progress(15)

                st.write(
                    "✓ Audio processing completed"
                )


                # STEP 2: TRANSCRIPTION

                update_step("transcript", "active")

                status_text.info(
                    "📝 Transcribing audio..."
                )

                transcript = transcribe_all(
                    chunks,
                    language
                )

                update_step("transcript", "done")

                progress.progress(35)

                st.write(
                    "✓ Transcription completed"
                )


                # STEP 3: TITLE

                update_step("title", "active")

                status_text.info(
                    "✨ Generating meeting title..."
                )

                title = generate_title(transcript)

                update_step("title", "done")

                progress.progress(45)

                st.write(
                    "✓ Title generated"
                )


                # STEP 4: SUMMARY

                update_step("summary", "active")

                status_text.info(
                    "📋 Generating AI summary..."
                )

                summary = summarize(transcript)

                update_step("summary", "done")

                progress.progress(65)

                st.write(
                    "✓ Summary generated"
                )


                # STEP 5: INFORMATION EXTRACTION

                update_step("extract", "active")

                status_text.info(
                    "🔍 Extracting meeting intelligence..."
                )

                action_items = extract_action_items(
                    transcript
                )

                decisions = extract_key_decisions(
                    transcript
                )

                questions = extract_questions(
                    transcript
                )

                update_step("extract", "done")

                progress.progress(85)

                st.write(
                    "✓ Information extraction completed"
                )


                # STEP 6: RAG

                update_step("rag", "active")

                status_text.info(
                    "🧠 Building contextual knowledge engine..."
                )

                rag_chain = build_rag_chain(transcript)

                update_step("rag", "done")

                progress.progress(100)

                st.write(
                    "✓ RAG engine initialized"
                )

                pipeline_status.update(
                    label="Analysis completed successfully!",
                    state="complete",
                    expanded=False
                )


            # SAVE RESULTS

            st.session_state.result = {

                "title": title,

                "transcript": transcript,

                "summary": summary,

                "action_items": action_items,

                "key_decisions": decisions,

                "open_questions": questions,

                "rag_chain": rag_chain,

            }

            st.session_state.pipeline_done = True

            st.session_state.processing = False

            status_text.success(
                "Your meeting intelligence is ready!"
            )

            time.sleep(0.5)

            st.rerun()


        except Exception as e:

            st.session_state.processing = False

            for key, _, _ in PIPELINE:

                if st.session_state.pipeline_steps.get(key) == "active":

                    update_step(key, "pending")

            st.error(
                f"Pipeline failed: {str(e)}"
            )

            st.exception(e)


# ============================================================
# RESULTS DASHBOARD
# ============================================================

if st.session_state.result:

    result = st.session_state.result

    st.markdown("---")

    render_html("""
    <div class="section-heading">
        Analysis Dashboard
    </div>

    <div class="section-description">
        Your meeting intelligence, organized in one workspace.
    </div>
    """)


    # SESSION TITLE

    render_html(f"""
    <div class="result-card">

        <div class="result-card-title">
            ✦ &nbsp; MEETING OVERVIEW
        </div>

        <div class="result-title">
            {result['title']}
        </div>

        <div style="margin-top:14px">

            <span class="badge badge-green">
                ✓ &nbsp; ANALYSIS COMPLETED
            </span>

        </div>

    </div>
    """)

    st.markdown("<br>", unsafe_allow_html=True)


    # ========================================================
    # RESULT TABS
    # ========================================================

    tab_summary, tab_actions, tab_transcript = st.tabs(
        [
            "📋  Summary",
            "🎯  Meeting Intelligence",
            "📝  Transcript"
        ]
    )


    # ========================================================
    # SUMMARY TAB
    # ========================================================

    with tab_summary:

        render_html("""
        <div class="section-heading">
            Executive Summary
        </div>

        <div class="section-description">
            AI-generated overview of your meeting.
        </div>
        """)

        with st.container(border=True):

            st.markdown(
                result["summary"]
            )


    # ========================================================
    # ACTIONS TAB
    # ========================================================

    with tab_actions:

        render_html("""
        <div class="section-heading">
            Meeting Intelligence
        </div>

        <div class="section-description">
            Important information extracted from your transcript.
        </div>
        """)

        col1, col2 = st.columns(
            2,
            gap="medium"
        )

        with col1:

            with st.container(border=True):

                st.markdown(
                    "### ✅ Action Items"
                )

                st.write(
                    result["action_items"]
                )


            with st.container(border=True):

                st.markdown(
                    "### 🔑 Key Decisions"
                )

                st.write(
                    result["key_decisions"]
                )


        with col2:

            with st.container(border=True):

                st.markdown(
                    "### ❓ Open Questions"
                )

                st.write(
                    result["open_questions"]
                )


    # ========================================================
    # TRANSCRIPT TAB
    # ========================================================

    with tab_transcript:

        render_html("""
        <div class="section-heading">
            Full Transcript
        </div>

        <div class="section-description">
            Complete transcription of your uploaded media.
        </div>
        """)

        st.text_area(
            "Transcript",
            value=result["transcript"],
            height=450,
            disabled=True,
            label_visibility="collapsed"
        )

        st.download_button(
            label="⬇ Download Transcript",
            data=result["transcript"],
            file_name="meeting_transcript.txt",
            mime="text/plain"
        )


    # ========================================================
    # AI CHAT
    # ========================================================

    st.markdown("---")

    render_html("""
    <div class="section-heading">
        🧠 Chat with Your Meeting
    </div>

    <div class="section-description">
        Ask questions and get answers grounded in your meeting transcript.
    </div>
    """)


    # CHAT HISTORY

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.markdown(
                message["content"]
            )


    # CHAT INPUT

    user_input = st.chat_input(
        "Ask something about your meeting..."
    )

    if user_input:

        st.session_state.chat_history.append(
            {
                "role": "user",
                "content": user_input
            }
        )

        with st.chat_message("user"):

            st.markdown(user_input)

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching meeting context..."
            ):

                try:

                    answer = ask_question(
                        result["rag_chain"],
                        user_input
                    )

                    st.markdown(answer)

                    st.session_state.chat_history.append(
                        {
                            "role": "assistant",
                            "content": answer
                        }
                    )

                except Exception as e:

                    st.error(
                        f"Unable to generate answer: {str(e)}"
                    )

        st.rerun()


    # CLEAR CHAT

    if st.session_state.chat_history:

        if st.button(
            "🗑 Clear Conversation",
            type="secondary"
        ):

            st.session_state.chat_history = []

            st.rerun()


# ============================================================
# EMPTY STATE
# ============================================================

else:

    st.markdown("---")

    render_html("""
    <div style="
        position:relative;
        overflow:hidden;
        padding:58px 25px;
        text-align:center;

        border:1px solid rgba(167,139,250,.2);
        border-radius:22px;

        background:
            radial-gradient(
                circle at 50% 0%,
                rgba(139,92,246,.15),
                transparent 45%
            ),
            linear-gradient(
                145deg,
                #172238,
                #0E1625
            );

        box-shadow:
            0 20px 65px rgba(0,0,0,.18);
    ">

        <div class="empty-icon">
            ✦
        </div>

        <div style="
            font-family:'Space Grotesk',sans-serif;
            font-size:clamp(1.35rem,3vw,1.9rem);
            font-weight:700;
            color:#F8FAFC;
            margin:22px 0 10px;
        ">
            Ready to unlock your meeting insights?
        </div>

        <div style="
            max-width:560px;
            margin:auto;
            color:#9AAAC0;
            font-size:.9rem;
            line-height:1.9;
        ">
            Add your YouTube video URL or local media file
            from the sidebar and let AI transform your
            content into summaries, decisions and searchable knowledge.
        </div>

        <div style="margin-top:24px">

            <span class="badge badge-purple">
                ✦ AI POWERED
            </span>

            &nbsp;&nbsp;

            <span class="badge badge-green">
                ✓ RAG ENABLED
            </span>

        </div>

    </div>
    """)


# ============================================================
# FOOTER
# ============================================================

render_html("""
<div class="footer">

    <span style="
        color:#B9A4FF;
        font-weight:800;
    ">
        VYRA AI
    </span>

    &nbsp;·&nbsp;

    INTELLIGENT VIDEO WORKSPACE

    <br>

    Built with Streamlit, LangChain &amp; Mistral AI

</div>
""")