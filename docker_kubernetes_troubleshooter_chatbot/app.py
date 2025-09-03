import streamlit as st
from create_llm import load_vector_store, load_llm, define_prompt_template, build_qa_chain

def main():
    st.set_page_config(
        page_title="OpsAssist",
        page_icon="🐳",
        layout="wide"
    )

    # Custom background and button colors
    st.markdown("""
        <style>
        .main {
            background-color: #f0f4f8;
        }
        .stButton>button {
            background-color: #007BFF;
            color: white;
        }
        </style>
    """, unsafe_allow_html=True)

    st.title("OpsAssist 🐳")
    st.subheader("Your AI Docker & Kubernetes Troubleshooting Assistant")
    st.write("Paste container logs or error messages. OpsAssist provides detailed explanations and step-by-step solutions.")

    # Sidebar for environment selection
    env = st.sidebar.selectbox("Select Environment", ["Docker", "Kubernetes", "Hybrid"])
    st.sidebar.info("Tip: Always check logs before applying suggested commands.")

    # ----------------------------------
    # Load resources
    # ----------------------------------
    @st.cache_resource
    def get_vector_store():
        return load_vector_store()

    @st.cache_resource
    def get_llm():
        return load_llm()

    vectorstore = get_vector_store()
    llm = get_llm()
    if not vectorstore or not llm:
        st.error("Failed to load critical resources.")
        st.stop()

    prompt_template = define_prompt_template()

    @st.cache_resource
    def get_qa_chain():
        return build_qa_chain(llm=llm, vector_store=vectorstore, prompt_template=prompt_template)

    qa_chain = get_qa_chain()

    if "messages" not in st.session_state:
        st.session_state["messages"] = []

    # Display previous messages
    for msg in st.session_state["messages"]:
        if msg["role"] == "assistant":
            st.chat_message("assistant").markdown(msg["content"])
        else:
            st.chat_message("user").markdown(msg["content"])

    # User input
    user_input = st.chat_input("Paste your Docker/Kubernetes error here:")
    if user_input:
        st.chat_message("user").markdown(user_input)
        st.session_state["messages"].append({"role": "user", "content": user_input})

        try:
            with st.spinner("Fetching answer..."):
                response = qa_chain.invoke({"query": user_input})
            answer = response["result"]
            sources = response.get("source_documents", [])

            if sources:
                sources_text = "\n".join([f"- {doc.metadata.get('source', 'Unknown')}" for doc in sources])
                full_answer = f"**Answer:**\n{answer}\n\n<details><summary>Sources</summary>\n{sources_text}\n</details>"
            else:
                full_answer = f"**Answer:**\n{answer}"

            # Highlight code blocks (commands/YAML) in blue
            st.chat_message("assistant").markdown(full_answer, unsafe_allow_html=True)
            st.session_state["messages"].append({"role": "assistant", "content": full_answer})

        except Exception as e:
            st.error(f"Error querying OpsAssist: {e}")


if __name__ == "__main__":
    main()