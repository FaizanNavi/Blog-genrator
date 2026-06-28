import streamlit as st
import requests

st.set_page_config(page_title="AI Blog Generator v2", page_icon="📝", layout="wide")
st.title("📝 AI Blog Generator v2")
st.markdown("6-agent pipeline: **Research → Outline → Write → Edit → SEO → Fact-Check** with auto-rewrite loop.")

BACKEND = "http://127.0.0.1:8004"

with st.sidebar:
    st.header("⚙️ Pipeline Stages")
    st.markdown("""
1. 🔍 **Research** — Gathers facts & stats
2. 📋 **Outline** — Creates structure
3. ✍️ **Write** — Full 1200-2000 word draft
4. ✏️ **Edit** — Polish grammar & flow
5. 🔎 **SEO** — Title, meta desc, keywords
6. ✅ **Fact-Check** — Score 1-10, rewrite if < 7
    """)
    st.info("Max 3 rewrite cycles to ensure quality.")
    st.divider()
    st.header("💡 Example Topics")
    examples = [
        "How AI agents are changing software development",
        "The future of quantum computing in 2025",
        "Climate tech startups disrupting clean energy",
        "Why Python dominates data science",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True, key=ex):
            st.session_state.prefill = ex

if "messages" not in st.session_state:
    st.session_state.messages = []
if "prefill" not in st.session_state:
    st.session_state.prefill = ""

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "meta" in msg:
            with st.expander("📊 Generation Details"):
                st.json(msg["meta"])

prompt = st.chat_input("Enter a blog topic...")
if st.session_state.prefill and not prompt:
    prompt = st.session_state.prefill
    st.session_state.prefill = ""

if prompt:
    st.chat_message("user").markdown(f"**Topic:** {prompt}")
    st.session_state.messages.append({"role": "user", "content": f"**Topic:** {prompt}"})
    try:
        with st.spinner("🤖 6 agents working... (takes 30-90 seconds)"):
            res = requests.post(f"{BACKEND}/generate", json={"topic": prompt}, timeout=180)
        if res.status_code == 200:
            data = res.json()
            post = data.get("blog_post", "")
            seo = data.get("seo", {})
            score = data.get("quality_score")
            iters = data.get("iterations", 0)
            meta = {"quality_score": f"{score}/10", "rewrites": iters, "seo": seo}
            with st.chat_message("assistant"):
                st.markdown(post)
                with st.expander("📊 Generation Details"):
                    col1, col2 = st.columns(2)
                    col1.metric("Quality Score", f"{score}/10")
                    col2.metric("Rewrite Cycles", iters)
                    st.write("**SEO Metadata:**")
                    st.json(seo)
            st.session_state.messages.append({"role": "assistant", "content": post, "meta": meta})
        else:
            st.error(f"Backend error {res.status_code}: {res.text}")
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to backend. Is `uvicorn app.main:app --port 8004` running?")
    except Exception as e:
        st.error(f"Error: {e}")
