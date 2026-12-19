"""Demo app: ask a question about three Indian Acts and see the answer with its sources.

    streamlit run src/app.py

Run it from the project root. For answers, set the LLM environment variables first
(LLM_PROVIDER, LLM_URL, LLM_API_KEY, LLM_MODEL). Without them, tick "Show sources only".
"""
import os
import time

import streamlit as st

from chunk import DOC_TITLES
from rag import NOT_FOUND, Retriever, build_prompt, call_llm
from rerank import DEFAULT_MODEL, RerankRetriever

INDEX = os.environ.get("RAG_INDEX", "data/index")
EXAMPLES = [
    "What is the time limit to file a consumer complaint?",
    "Do I have to give a reason when I ask for information under the RTI Act?",
    "What is the punishment for cheating by pretending to be someone else online?",
    "Which commission hears a consumer claim worth Rs 5 crore?",
    "What is the penalty for drunk driving?",
]

st.set_page_config(page_title="Indian Law Q&A (RAG)", page_icon="⚖️", layout="wide")


@st.cache_resource(show_spinner="Loading search index and models...")
def load(use_rerank):
    base = Retriever(INDEX)
    return RerankRetriever(base, DEFAULT_MODEL, 20) if use_rerank else base


st.title("⚖️ Indian Law Q&A")
st.caption("Answers come only from three Acts: the Consumer Protection Act 2019, the "
           "Information Technology Act 2000 and the Right to Information Act 2005. "
           "This is a student project, not legal advice.")

with st.sidebar:
    st.header("Settings")
    use_rerank = st.checkbox("Re-rank results (cross-encoder)", value=True,
                             help="Re-orders the top 20 candidates; slower but ranked the right section first more often in my tests.")
    k = st.slider("Passages given to the model", 3, 10, 5)
    sources_only = st.checkbox("Show sources only (no LLM call)", value=False)
    st.markdown("---")
    st.markdown("**How it works**  \n1. Your question is turned into numbers (embedding model).  \n"
                "2. The closest section chunks are found (FAISS).  \n3. Optionally re-ordered by a re-ranker.  \n"
                "4. An LLM answers using only those passages, or says it cannot find the answer.")

example = st.selectbox("Try an example", ["(type your own below)"] + EXAMPLES)
default = "" if example.startswith("(") else example
with st.form("ask"):
    question = st.text_input("Your question", value=default)
    go = st.form_submit_button("Ask")

if go and question.strip():
    try:
        retriever = load(use_rerank)
        t0 = time.time()
        hits = retriever.retrieve(question.strip(), k)
        t_search = time.time() - t0
    except Exception as e:
        st.error(f"Search failed: {e}")
        st.stop()

    if not sources_only:
        try:
            t1 = time.time()
            with st.spinner("Writing the answer..."):
                text = call_llm(build_prompt(question.strip(), hits))
            t_llm = time.time() - t1
            if NOT_FOUND.lower() in text.lower():
                st.warning(text)
            else:
                st.subheader("Answer")
                st.markdown(text)
            st.caption(f"search {t_search:.1f}s · answer {t_llm:.1f}s · model: {os.environ.get('LLM_MODEL', 'not set')}")
        except Exception as e:
            st.error(f"The answer step failed ({str(e)[:150]}). Check your LLM settings, or tick 'Show sources only'.")
    else:
        st.caption(f"search {t_search:.1f}s")

    st.subheader("Sources")
    st.caption("The passages the model was given, best first. Check the answer against them.")
    for i, h in enumerate(hits, 1):
        label = f"{i}. {DOC_TITLES.get(h['doc'], h['doc'])} — Section {h['section']}: {h['title'][:70]} (PDF page {h['page']})"
        with st.expander(label, expanded=(i == 1)):
            st.write(h["text"])
            st.caption(f"score {h['score']:.3f}")
elif go:
    st.info("Type a question first.")

st.markdown("---")
st.caption("Limitations: only three Acts; tables and footnotes are imperfectly extracted; "
           "multi-part questions are the weakest case; answers can be incomplete. Always check the cited section.")