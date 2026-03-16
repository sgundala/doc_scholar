from __future__ import annotations

import streamlit as st

from book_rag.ui.api_client import ApiClient


def render_app() -> None:
    st.set_page_config(page_title="Book RAG", layout="wide")
    st.title("Book RAG")

    api_base_url = st.sidebar.text_input("API Base URL", value="http://127.0.0.1:8000")
    client = ApiClient(api_base_url)
    runtime_status = client.safe_get_runtime_status()
    packages = client.list_packages()

    st.sidebar.header("Runtime")
    llm_provider = runtime_status.get("llm_provider", "unknown")
    langsmith_enabled = runtime_status.get("langsmith_enabled", False)
    runtime_error = runtime_status.get("error")
    if runtime_error:
        st.sidebar.error(f"API status unavailable: {runtime_error}")
    if llm_provider == "groq":
        st.sidebar.success("Groq answer generation enabled")
    else:
        st.sidebar.warning("Local answer generation fallback active")
    if langsmith_enabled:
        project_name = runtime_status.get("langsmith_project") or "configured"
        st.sidebar.success(f"LangSmith tracing enabled: {project_name}")
    else:
        st.sidebar.info("LangSmith tracing disabled")

    st.sidebar.header("Packages")
    package_options = {f"{pkg['name']} ({pkg['status']})": pkg["id"] for pkg in packages}
    selected_label = st.sidebar.selectbox("Existing packages", [""] + list(package_options.keys()))

    st.header("Create Package")
    package_name = st.text_input("Package name")
    if st.button("Create package") and package_name:
        package = client.create_package(package_name)
        st.session_state["package_id"] = package["id"]
        st.success(f"Created package {package['id']}")

    package_id = package_options.get(selected_label, st.session_state.get("package_id", ""))
    package_id = st.text_input("Package ID", value=package_id)

    if package_id:
        st.subheader("Package Status")
        package_detail = client.safe_get_package(package_id)
        if package_detail is not None:
            st.json(package_detail)
        else:
            st.warning("Package not found yet. Pick an existing package or enter a full package ID.")

    st.header("Upload PDFs")
    uploads = st.file_uploader("PDF files", type=["pdf"], accept_multiple_files=True)
    if st.button("Upload files") and package_id and uploads:
        files = [(uploaded.name, uploaded.getvalue(), uploaded.type or "application/pdf") for uploaded in uploads]
        result = client.upload_documents(package_id, files)
        st.write(result)

    if st.button("Process package") and package_id:
        result = client.process_package(package_id)
        st.success(f"Package processed: {result['status']}")
        st.json(result)

    st.header("Ask Questions")
    question = st.text_area("Question")
    if st.button("Ask") and package_id and question:
        answer = client.safe_ask_question(package_id, question)
        if answer.get("error"):
            st.error(f"Question failed: {answer['error']}")
        elif answer.get("answer"):
            st.write(answer["answer"])
            st.json(answer)
        else:
            st.warning("No answer returned.")


if __name__ == "__main__":
    render_app()
