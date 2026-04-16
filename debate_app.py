import streamlit as st
import requests
import json
import re
import time

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="DebateForge",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS  (Claude-inspired dark theme)
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Root Variables ── */
:root {
  --bg-base:        #0c0c0f;
  --bg-surface:     #13131a;
  --bg-card:        #1a1a24;
  --bg-hover:       #22222f;
  --border:         rgba(255,255,255,0.07);
  --border-accent:  rgba(139,92,246,0.4);
  --text-primary:   #e8e8f0;
  --text-secondary: #9191a8;
  --text-muted:     #55556a;
  --accent-purple:  #8b5cf6;
  --accent-blue:    #3b82f6;
  --accent-amber:   #f59e0b;
  --accent-rose:    #f43f5e;
  --accent-emerald: #10b981;
  --char-a:         #a78bfa;   /* violet  – Character A */
  --char-b:         #38bdf8;   /* sky     – Character B */
  --radius:         14px;
  --radius-sm:      8px;
  --shadow:         0 4px 24px rgba(0,0,0,0.4);
  --shadow-lg:      0 8px 48px rgba(0,0,0,0.6);
}

/* ── Global Reset ── */
html, body, [class*="css"] {
  font-family: 'Sora', sans-serif !important;
  background-color: var(--bg-base) !important;
  color: var(--text-primary) !important;
}

/* ── Hide default Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
.block-container {
  padding: 1.5rem 2rem 4rem !important;
  max-width: 960px !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
  background: var(--bg-surface) !important;
  border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] .stMarkdown h3 {
  color: var(--text-secondary);
  font-size: 0.7rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  margin-bottom: 0.4rem;
  margin-top: 1.4rem;
}
[data-testid="stSidebar"] .block-container {
  padding: 1.5rem 1.2rem !important;
}

/* ── Sliders ── */
[data-testid="stSlider"] > div > div > div {
  background: linear-gradient(90deg, var(--accent-purple), var(--accent-blue)) !important;
}
[data-testid="stSlider"] [data-baseweb="slider"] {
  background: var(--bg-hover) !important;
}

/* ── Select boxes ── */
[data-baseweb="select"] > div {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--text-primary) !important;
}
[data-baseweb="popover"] {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
}

/* ── Text inputs ── */
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--text-primary) !important;
  font-family: 'Sora', sans-serif !important;
}
[data-baseweb="input"] input:focus,
[data-baseweb="textarea"] textarea:focus {
  border-color: var(--accent-purple) !important;
  box-shadow: 0 0 0 3px rgba(139,92,246,0.15) !important;
}

/* ── Number input ── */
[data-testid="stNumberInput"] input {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  color: var(--text-primary) !important;
}

/* ── Buttons ── */
.stButton > button {
  background: linear-gradient(135deg, var(--accent-purple) 0%, #6d28d9 100%) !important;
  color: #fff !important;
  border: none !important;
  border-radius: var(--radius) !important;
  font-family: 'Sora', sans-serif !important;
  font-weight: 600 !important;
  font-size: 0.95rem !important;
  padding: 0.65rem 2rem !important;
  transition: all 0.2s ease !important;
  box-shadow: 0 4px 18px rgba(139,92,246,0.35) !important;
  width: 100%;
}
.stButton > button:hover {
  transform: translateY(-1px) !important;
  box-shadow: 0 6px 28px rgba(139,92,246,0.5) !important;
  filter: brightness(1.1) !important;
}
.stButton > button:active {
  transform: translateY(0px) !important;
}

/* ── Divider ── */
hr {
  border: none !important;
  border-top: 1px solid var(--border) !important;
  margin: 1.2rem 0 !important;
}

/* ── Radio ── */
[data-testid="stRadio"] label {
  color: var(--text-secondary) !important;
}
[data-testid="stRadio"] [data-baseweb="radio"] div {
  background: var(--accent-purple) !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "deepseek-r1:14b"

DEBATE_STYLES = {
    "⚡ Heated":       "aggressive and confrontational",
    "🤝 Friendly":    "warm, respectful, and collegial",
    "🎓 Academic":    "formal, evidence-based, and scholarly",
    "💼 Professional": "corporate, measured, and diplomatic",
    "🌀 Philosophical": "deep, abstract, Socratic",
    "😂 Comedic":     "witty, sarcastic, and humorous",
    "🔥 Street":      "blunt, casual, raw street-talk",
}

CHAR_A_ICON = """
<svg width="36" height="36" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="ga" x1="0" y1="0" x2="36" y2="36" gradientUnits="userSpaceOnUse">
      <stop stop-color="#a78bfa"/>
      <stop offset="1" stop-color="#7c3aed"/>
    </linearGradient>
  </defs>
  <rect width="36" height="36" rx="10" fill="url(#ga)"/>
  <text x="18" y="24" text-anchor="middle" font-size="17" font-weight="700"
        font-family="Sora,sans-serif" fill="white">A</text>
</svg>
"""

CHAR_B_ICON = """
<svg width="36" height="36" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="gb" x1="0" y1="0" x2="36" y2="36" gradientUnits="userSpaceOnUse">
      <stop stop-color="#38bdf8"/>
      <stop offset="1" stop-color="#0369a1"/>
    </linearGradient>
  </defs>
  <rect width="36" height="36" rx="10" fill="url(#gb)"/>
  <text x="18" y="24" text-anchor="middle" font-size="17" font-weight="700"
        font-family="Sora,sans-serif" fill="white">B</text>
</svg>
"""

THINK_ICON = """
<svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M9 18h6M10 22h4M12 2C6.48 2 2 6.48 2 12c0 3.1 1.42 5.86 3.64 7.72L6 21h12l.36-1.28C20.58 17.86 22 15.1 22 12c0-5.52-4.48-10-10-10z"
        stroke="#8b5cf6" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
def build_prompt(topic: str, style: str, char_limit: int,
                 name_a: str, name_b: str) -> str:
    return f"""You are a creative screenplay writer.

Generate a debate screenplay between two characters named {name_a} and {name_b} on the topic: "{topic}".

Debate style: {style}

Rules:
- Strictly alternate turns: {name_a} speaks first, then {name_b}, then {name_a}, etc.
- Each character's line must NOT exceed {char_limit} characters.
- Format EVERY line exactly like this:
  {name_a}: <dialogue>
  {name_b}: <dialogue>
- Include at least 6 exchanges (12 lines total).
- Make the debate engaging, dramatic, and true to the style.
- End with a powerful closing statement from each character.
- Do NOT include stage directions, narration, or any other text outside the character lines.
- Output ONLY the debate lines. Nothing else."""


def stream_ollama(prompt: str, temperature: float):
    """Generator that yields text chunks from Ollama streaming API."""
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
        "options": {"temperature": temperature},
    }
    try:
        with requests.post(OLLAMA_URL, json=payload, stream=True, timeout=120) as resp:
            resp.raise_for_status()
            for raw_line in resp.iter_lines():
                if raw_line:
                    try:
                        chunk = json.loads(raw_line)
                        delta = chunk.get("message", {}).get("content", "")
                        if delta:
                            yield delta
                        if chunk.get("done"):
                            break
                    except json.JSONDecodeError:
                        continue
    except requests.exceptions.ConnectionError:
        yield "\n\n[ERROR] Cannot connect to Ollama. Make sure it's running (`ollama serve`).\n"
    except Exception as e:
        yield f"\n\n[ERROR] {e}\n"


def parse_think_and_debate(raw: str):
    """Separate <think>…</think> from the actual debate lines."""
    think_match = re.search(r"<think>(.*?)</think>", raw, re.DOTALL)
    thinking = think_match.group(1).strip() if think_match else ""
    debate = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
    return thinking, debate


def parse_debate_lines(debate_text: str, name_a: str, name_b: str):
    """Return list of (speaker, line) tuples."""
    lines = []
    for raw_line in debate_text.splitlines():
        raw_line = raw_line.strip()
        if not raw_line:
            continue
        if raw_line.startswith(f"{name_a}:"):
            lines.append(("A", raw_line[len(name_a)+1:].strip()))
        elif raw_line.startswith(f"{name_b}:"):
            lines.append(("B", raw_line[len(name_b)+1:].strip()))
    return lines


def debate_line_html(speaker: str, text: str, name_a: str, name_b: str) -> str:
    """Render a single debate line as a styled chat bubble."""
    if speaker == "A":
        icon = CHAR_A_ICON
        name = name_a
        color = "#a78bfa"
        bg = "rgba(139,92,246,0.08)"
        align = "flex-start"
        border_side = "border-left: 3px solid #a78bfa;"
    else:
        icon = CHAR_B_ICON
        name = name_b
        color = "#38bdf8"
        bg = "rgba(56,189,248,0.08)"
        align = "flex-end"
        border_side = "border-right: 3px solid #38bdf8;"

    return f"""
<div style="display:flex; justify-content:{align}; margin-bottom:1.1rem; animation: fadeSlide 0.4s ease;">
  <div style="max-width:78%; display:flex; flex-direction:{'row' if speaker=='A' else 'row-reverse'}; gap:12px; align-items:flex-start;">
    <div style="flex-shrink:0; margin-top:2px;">{icon}</div>
    <div style="background:{bg}; border-radius:14px; padding:0.85rem 1.1rem;
                {border_side}
                box-shadow:0 2px 12px rgba(0,0,0,0.25);">
      <div style="font-size:0.7rem; font-weight:600; color:{color};
                  letter-spacing:0.06em; text-transform:uppercase; margin-bottom:0.35rem;">
        {name}
      </div>
      <div style="font-size:0.92rem; line-height:1.65; color:#d8d8e8;">{text}</div>
    </div>
  </div>
</div>
"""


def thinking_block_html(thinking_text: str) -> str:
    """Collapsible thinking section."""
    # Escape for HTML
    escaped = thinking_text.replace("<", "&lt;").replace(">", "&gt;")
    return f"""
<details style="margin-bottom:1.5rem; background:rgba(139,92,246,0.05);
               border:1px solid rgba(139,92,246,0.2); border-radius:12px; overflow:hidden;">
  <summary style="cursor:pointer; padding:0.8rem 1.1rem; display:flex; align-items:center;
                  gap:8px; color:#9191a8; font-size:0.82rem; font-weight:600;
                  letter-spacing:0.04em; text-transform:uppercase; list-style:none;
                  user-select:none; transition:background 0.2s;">
    {THINK_ICON}
    &nbsp;Model Reasoning
    <span style="margin-left:auto; font-size:0.75rem; color:#55556a;">▼ expand</span>
  </summary>
  <div style="padding:1rem 1.2rem; border-top:1px solid rgba(139,92,246,0.15);
              font-family:'JetBrains Mono',monospace; font-size:0.78rem;
              color:#6e6e8a; line-height:1.7; white-space:pre-wrap;">{escaped}</div>
</details>
"""


def header_html(name_a: str, name_b: str, topic: str, style_label: str) -> str:
    return f"""
<style>
@keyframes fadeSlide {{
  from {{ opacity:0; transform:translateY(12px); }}
  to   {{ opacity:1; transform:translateY(0); }}
}}
@keyframes shimmer {{
  0%  {{ background-position:0% 50%; }}
  50% {{ background-position:100% 50%; }}
  100%{{ background-position:0% 50%; }}
}}
</style>

<div style="margin-bottom:2rem; animation:fadeSlide 0.5s ease;">
  <!-- Topic banner -->
  <div style="background:linear-gradient(135deg,rgba(139,92,246,0.15),rgba(59,130,246,0.15));
              border:1px solid rgba(139,92,246,0.25); border-radius:16px;
              padding:1.4rem 1.8rem; margin-bottom:1.2rem; text-align:center;">
    <div style="font-size:0.68rem; color:#8b5cf6; letter-spacing:0.14em;
                text-transform:uppercase; font-weight:700; margin-bottom:0.4rem;">Topic</div>
    <div style="font-size:1.35rem; font-weight:700; color:#e8e8f0; line-height:1.3;">
      {topic}
    </div>
    <div style="margin-top:0.5rem; font-size:0.78rem; color:#9191a8;">{style_label} debate</div>
  </div>

  <!-- VS row -->
  <div style="display:flex; align-items:center; justify-content:center; gap:1.2rem;">
    <div style="display:flex; align-items:center; gap:10px; background:rgba(167,139,250,0.08);
                border:1px solid rgba(167,139,250,0.2); border-radius:50px;
                padding:0.5rem 1.1rem;">
      {CHAR_A_ICON}
      <span style="font-weight:600; color:#a78bfa;">{name_a}</span>
    </div>
    <div style="font-size:1.1rem; font-weight:800; color:#55556a; letter-spacing:0.05em;">VS</div>
    <div style="display:flex; align-items:center; gap:10px; background:rgba(56,189,248,0.08);
                border:1px solid rgba(56,189,248,0.2); border-radius:50px;
                padding:0.5rem 1.1rem;">
      {CHAR_B_ICON}
      <span style="font-weight:600; color:#38bdf8;">{name_b}</span>
    </div>
  </div>
</div>
"""


def page_title_html() -> str:
    return """
<div style="text-align:center; margin-bottom:2.5rem; padding-top:0.5rem;">
  <div style="display:inline-flex; align-items:center; gap:0.6rem;
              background:linear-gradient(135deg,rgba(139,92,246,0.12),rgba(59,130,246,0.12));
              border:1px solid rgba(139,92,246,0.2); border-radius:50px;
              padding:0.35rem 1rem; margin-bottom:1rem;">
    <span style="font-size:0.75rem; color:#8b5cf6; font-weight:600; letter-spacing:0.1em;">
      ⚔️ POWERED BY DEEPSEEK R1
    </span>
  </div>
  <h1 style="font-size:2.6rem; font-weight:800; margin:0; background:linear-gradient(135deg,#a78bfa,#38bdf8);
             -webkit-background-clip:text; -webkit-text-fill-color:transparent;
             background-clip:text; letter-spacing:-0.02em; line-height:1.1;">
    DebateForge
  </h1>
  <p style="color:#55556a; font-size:0.9rem; margin-top:0.6rem; font-weight:400;">
    Generate AI-powered debate screenplays on any topic
  </p>
</div>
"""


# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
<div style="display:flex; align-items:center; gap:10px; margin-bottom:1.5rem;">
  <span style="font-size:1.6rem;">⚔️</span>
  <div>
    <div style="font-weight:700; font-size:1rem; color:#e8e8f0;">DebateForge</div>
    <div style="font-size:0.7rem; color:#55556a;">DeepSeek R1 · Ollama</div>
  </div>
</div>
<hr/>
""", unsafe_allow_html=True)

    st.markdown("### 🎭 Characters")
    name_a = st.text_input("Character A", value="Alex", placeholder="e.g. Alex")
    name_b = st.text_input("Character B", value="Blake", placeholder="e.g. Blake")

    st.markdown("### 🎨 Debate Style")
    style_key = st.selectbox(
        "Choose tone",
        list(DEBATE_STYLES.keys()),
        index=0,
        label_visibility="collapsed",
    )
    style_desc = DEBATE_STYLES[style_key]

    st.markdown("### 🌡️ Temperature")
    temperature = st.slider(
        "Controls creativity / randomness",
        min_value=0.0, max_value=2.0, value=0.8, step=0.05,
        label_visibility="collapsed",
    )
    temp_label = "🧊 Focused" if temperature < 0.5 else ("🔥 Creative" if temperature > 1.2 else "✨ Balanced")
    st.caption(f"{temp_label} — {temperature:.2f}")

    st.markdown("### 📝 Character Limit")
    char_limit = st.number_input(
        "Max characters per line",
        min_value=60, max_value=600, value=220, step=20,
        label_visibility="collapsed",
    )
    st.caption(f"Each line ≤ {char_limit} chars")

    st.markdown("### ⚙️ Options")
    show_thinking = st.toggle("Show model reasoning", value=True)
    stream_output = st.toggle("Stream output live", value=True)

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown(
        "<div style='font-size:0.68rem;color:#33334a;text-align:center;'>Model: deepseek-r1:16b<br/>via Ollama localhost:11434</div>",
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
#  MAIN AREA
# ─────────────────────────────────────────────
st.markdown(page_title_html(), unsafe_allow_html=True)

# Topic input
topic = st.text_input(
    "Enter debate topic",
    placeholder="e.g. AI will replace human creativity...",
    label_visibility="collapsed",
)

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    generate = st.button("⚡ Generate Debate", use_container_width=True)

st.markdown("<div style='margin-bottom:0.5rem'></div>", unsafe_allow_html=True)

# ── Error / status area ──
status_area = st.empty()

# ─────────────────────────────────────────────
#  GENERATION LOGIC
# ─────────────────────────────────────────────
if generate:
    if not topic.strip():
        status_area.error("Please enter a debate topic first.")
    else:
        # Build prompt
        prompt = build_prompt(topic.strip(), style_desc, char_limit, name_a, name_b)

        # Collect full response (streaming or not)
        raw_response = ""

        if stream_output:
            with st.spinner("🧠 DeepSeek is thinking..."):
                streaming_box = st.empty()
                for chunk in stream_ollama(prompt, temperature):
                    raw_response += chunk
                    # Live preview (raw)
                    streaming_box.markdown(
                        f"""<div style='background:var(--bg-card,#1a1a24);
                                        border:1px solid rgba(255,255,255,0.07);
                                        border-radius:12px; padding:1rem 1.2rem;
                                        font-family:JetBrains Mono,monospace;
                                        font-size:0.78rem; color:#6e6e8a;
                                        white-space:pre-wrap; max-height:220px;
                                        overflow-y:auto;'>{raw_response[-800:]}</div>""",
                        unsafe_allow_html=True,
                    )
                streaming_box.empty()
        else:
            with st.spinner("🧠 DeepSeek is thinking..."):
                for chunk in stream_ollama(prompt, temperature):
                    raw_response += chunk

        # ── Parse response ──
        thinking, debate_text = parse_think_and_debate(raw_response)
        debate_lines = parse_debate_lines(debate_text, name_a, name_b)

        # ── Render ──
        st.markdown(header_html(name_a, name_b, topic.strip(), style_key), unsafe_allow_html=True)

        if thinking and show_thinking:
            st.markdown(thinking_block_html(thinking), unsafe_allow_html=True)

        if debate_lines:
            bubbles_html = ""
            for speaker, text in debate_lines:
                bubbles_html += debate_line_html(speaker, text, name_a, name_b)
            st.markdown(f"""
<div style="background:rgba(255,255,255,0.015); border:1px solid rgba(255,255,255,0.06);
            border-radius:20px; padding:1.5rem 1.2rem;">
  {bubbles_html}
</div>
""", unsafe_allow_html=True)

            # ── Stats bar ──
            total_chars = sum(len(t) for _, t in debate_lines)
            exchanges = len(debate_lines) // 2
            st.markdown(f"""
<div style="display:flex; gap:1.2rem; margin-top:1.2rem; flex-wrap:wrap;">
  <div style="flex:1; background:rgba(139,92,246,0.06); border:1px solid rgba(139,92,246,0.15);
              border-radius:10px; padding:0.7rem 1rem; text-align:center;">
    <div style="font-size:1.2rem; font-weight:700; color:#a78bfa;">{len(debate_lines)}</div>
    <div style="font-size:0.7rem; color:#55556a; text-transform:uppercase; letter-spacing:0.08em;">Lines</div>
  </div>
  <div style="flex:1; background:rgba(56,189,248,0.06); border:1px solid rgba(56,189,248,0.15);
              border-radius:10px; padding:0.7rem 1rem; text-align:center;">
    <div style="font-size:1.2rem; font-weight:700; color:#38bdf8;">{exchanges}</div>
    <div style="font-size:0.7rem; color:#55556a; text-transform:uppercase; letter-spacing:0.08em;">Exchanges</div>
  </div>
  <div style="flex:1; background:rgba(16,185,129,0.06); border:1px solid rgba(16,185,129,0.15);
              border-radius:10px; padding:0.7rem 1rem; text-align:center;">
    <div style="font-size:1.2rem; font-weight:700; color:#10b981;">{total_chars:,}</div>
    <div style="font-size:0.7rem; color:#55556a; text-transform:uppercase; letter-spacing:0.08em;">Characters</div>
  </div>
  <div style="flex:1; background:rgba(245,158,11,0.06); border:1px solid rgba(245,158,11,0.15);
              border-radius:10px; padding:0.7rem 1rem; text-align:center;">
    <div style="font-size:1.2rem; font-weight:700; color:#f59e0b;">{style_key.split()[0]}</div>
    <div style="font-size:0.7rem; color:#55556a; text-transform:uppercase; letter-spacing:0.08em;">Style</div>
  </div>
</div>
""", unsafe_allow_html=True)

            # ── Download ──
            plain_text = "\n".join(
                f"{name_a if s == 'A' else name_b}: {t}" for s, t in debate_lines
            )
            st.download_button(
                label="⬇️  Download Screenplay (.txt)",
                data=plain_text,
                file_name=f"debate_{topic[:30].replace(' ','_')}.txt",
                mime="text/plain",
            )
        else:
            st.warning("Could not parse debate lines. Raw model output:")
            st.code(debate_text or raw_response, language=None)
