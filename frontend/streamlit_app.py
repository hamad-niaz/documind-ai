import html
import re

import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="DocMind", page_icon="📄", layout="centered")

st.markdown(
    """
<style>
footer {visibility: hidden;}
.block-container {padding-top: 2.2rem; max-width: 820px;}
.hero h1 {font-size: 2rem; margin: 0; letter-spacing: -0.5px;}
.hero p {color: #6B7280; margin: 0.2rem 0 1.2rem 0;}
.cite {display: inline-block; background: #EEF2FF; color: #4F46E5; border-radius: 6px;
       padding: 0 6px; font-size: 0.78rem; font-weight: 600; margin: 0 1px;}
.src {border: 1px solid #E5E7EB; border-radius: 12px; padding: 0.7rem 0.9rem;
      margin-bottom: 0.6rem; background: #FFFFFF;}
.src-head {display: flex; justify-content: space-between; font-size: 0.9rem;
           font-weight: 600; color: #1F2430;}
.src-page {color: #6B7280; font-weight: 500;}
.src-text {color: #4B5563; font-size: 0.85rem; margin-top: 0.4rem; line-height: 1.45;}
.bar {height: 4px; background: #EEF0F4; border-radius: 4px; margin-top: 0.6rem;}
.bar > div {height: 4px; background: #4F46E5; border-radius: 4px;}
.pill {display: inline-block; font-size: 0.8rem; padding: 2px 10px; border-radius: 999px;}
.ok {background: #DCFCE7; color: #166534;}
.bad {background: #FEE2E2; color: #991B1B;}
.doc {font-size: 0.88rem; padding: 3px 0; color: #374151;}
</style>
""",
    unsafe_allow_html=True,
)


def api_online() -> bool:
    try:
        return requests.get(f"{API_URL}/health", timeout=3).ok
    except requests.exceptions.RequestException:
        return False


def list_documents() -> list[str]:
    try:
        r = requests.get(f"{API_URL}/documents", timeout=3)
        return r.json().get("documents", []) if r.ok else []
    except requests.exceptions.RequestException:
        return []


def ask_api(question: str, k: int):
    try:
        r = requests.post(
            f"{API_URL}/ask", json={"question": question, "k": k}, timeout=120
        )
    except requests.exceptions.ConnectionError:
        return None, "Cannot reach the API. Is uvicorn running?"
    except requests.exceptions.Timeout:
        return None, "The request timed out. Please try again."
    if not r.ok:
        try:
            return None, r.json().get("detail", "Something went wrong")
        except ValueError:
            return None, "Something went wrong"
    return r.json(), None


def add_cite_badges(text: str) -> str:
    return re.sub(r"\[(\d+)\]", r'<span class="cite">\1</span>', text)


def cited_sources(sources: list[dict], answer: str) -> list[dict]:
    cited = {int(n) for n in re.findall(r"\[(\d+)\]", answer)}
    return [s for s in sources if s["id"] in cited]


def render_sources(shown: list[dict]) -> None:
    if not shown:
        return
    with st.expander(f"Sources ({len(shown)})"):
        for s in shown:
            pct = int(max(0.0, min(s["score"], 1.0)) * 100)
            snippet = html.escape(s["snippet"])
            card = (
                f'<div class="src"><div class="src-head">'
                f'<span>[{s["id"]}] {html.escape(s["source"])}</span>'
                f'<span class="src-page">page {s["page"]}</span></div>'
                f'<div class="src-text">{snippet}...</div>'
                f'<div class="bar"><div style="width:{pct}%"></div></div></div>'
            )
            st.markdown(card, unsafe_allow_html=True)


# ---------------- state ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- sidebar ----------------
with st.sidebar:
    st.markdown("### 📄 DocMind")
    online = api_online()
    if online:
        st.markdown('<span class="pill ok">API connected</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="pill bad">API offline</span>', unsafe_allow_html=True)
        st.caption("Start it with: uvicorn api.main:app --reload")

    st.divider()
    st.markdown("**Add a document**")
    file = st.file_uploader("PDF, TXT or DOCX", type=["pdf", "txt", "docx"],
                            label_visibility="collapsed")
    if file and st.button("Add to index", use_container_width=True):
        with st.spinner("Processing and indexing..."):
            try:
                r = requests.post(
                    f"{API_URL}/upload",
                    files={"file": (file.name, file.getvalue())},
                    timeout=600,
                )
                if r.ok:
                    st.success(f"Indexed {r.json()['total_chunks']} chunks")
                else:
                    st.error(r.json().get("detail", "Upload failed"))
            except requests.exceptions.RequestException:
                st.error("Cannot reach the API.")

    docs = list_documents()
    if docs:
        st.markdown("**Indexed documents**")
        for d in docs:
            st.markdown(f'<div class="doc">📎 {html.escape(d)}</div>', unsafe_allow_html=True)

    st.divider()
    k = st.slider("Chunks to retrieve", 2, 8, 5)
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ---------------- main ----------------
st.markdown(
    '<div class="hero"><h1>DocMind</h1>'
    "<p>Ask questions about your documents. Every answer comes with its sources.</p></div>",
    unsafe_allow_html=True,
)

pending = None
if not st.session_state.messages:
    st.caption("Try one of these, or type your own question below.")
    examples = [
        "Summarize the main points of the document",
        "What are the key findings?",
        "What limitations are mentioned?",
    ]
    cols = st.columns(len(examples))
    for col, text in zip(cols, examples):
        if col.button(text, use_container_width=True):
            pending = text

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant":
            st.markdown(add_cite_badges(msg["content"]), unsafe_allow_html=True)
            render_sources(msg.get("sources", []))
        else:
            st.markdown(msg["content"])

prompt = st.chat_input("Ask something about your documents...") or pending

if prompt:
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Searching and thinking..."):
            data, error = ask_api(prompt, k)
        if error:
            st.error(error)
        else:
            shown = cited_sources(data["sources"], data["answer"])
            st.markdown(add_cite_badges(data["answer"]), unsafe_allow_html=True)
            render_sources(shown)
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.session_state.messages.append(
                {"role": "assistant", "content": data["answer"], "sources": shown}
            )