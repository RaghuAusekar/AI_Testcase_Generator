import streamlit as st
import pandas as pd

from agents.supervisor_agent import run_supervisor
from utils.file_loader import extract_text_from_uploaded_file
from utils.export_utils import (
    convert_to_csv,
    convert_to_excel,
    convert_to_json
)

st.set_page_config(
    page_title="AI Test Case Generator",
    page_icon="🧪",
    layout="wide"
)

st.title("AI-Powered Requirement to Test Case Generator")

st.write(
    "This application uses a multi-agent supervisor workflow to generate "
    "positive, negative, boundary and edge test cases from requirements. "
    "The final test cases can be downloaded as CSV, Excel or JSON."
)

with st.sidebar:

    st.header("Configuration")

    uploaded_files = st.file_uploader(
        "Upload SRS / BRD / Requirement Document",
        type=["txt", "md", "pdf", "docx"],
        accept_multiple_files=True
    )

    st.info("Supported formats: TXT, MD, PDF, DOCX")

    show_raw_sections = st.checkbox(
        "Show Agent Intermediate Outputs",
        value=True
    )

    show_debug_output = st.checkbox(
        "Show Debug JSON",
        value=False
    )

    generate_button = st.button(
        "Generate Test Cases",
        use_container_width=True
    )

sample_requirement = """
As a bank customer, I want to transfer funds between my savings account and a registered beneficiary account,
so that I can make secure online payments.

Acceptance Criteria:
1. User must be logged in successfully.
2. User should select a valid source account.
3. User should select a valid registered beneficiary account.
4. User should enter transfer amount.
5. Transfer amount should not exceed available balance.
6. OTP verification is required before completing the transfer.
7. Transaction should be completed after successful OTP validation.
8. Transaction details should be visible in transaction history.
"""

requirement_text = st.text_area(
    "Enter User Story / Requirement",
    value=sample_requirement,
    height=220
)


def create_safe_dataframe(data):

    if not data:
        return pd.DataFrame()

    cleaned_data = []

    for row in data:
        if isinstance(row, dict):
            cleaned_data.append(row)

    if not cleaned_data:
        return pd.DataFrame()

    df = pd.DataFrame(cleaned_data)

    df.fillna("", inplace=True)

    for column in df.columns:
        df[column] = df[column].apply(
            lambda value:
            "\n".join(map(str, value))
            if isinstance(value, list)
            else str(value)
            if value is not None
            else ""
        )

    return df.astype(str)


if generate_button:

    if not requirement_text.strip():
        st.error("Please enter a requirement before generating test cases.")

    else:

        uploaded_document_text = ""

        if uploaded_files:
            for uploaded_file in uploaded_files:
                uploaded_document_text += (
                    extract_text_from_uploaded_file(uploaded_file)
                    + "\n\n"
                )

        with st.spinner(
            "Supervisor agent is coordinating all QA agents..."
        ):
            final_state = run_supervisor(
                requirement_text=requirement_text,
                uploaded_document_text=uploaded_document_text
            )

        st.success("Test cases generated successfully.")

        analysis = final_state.get("analysis", {})
        rag_context = final_state.get("rag_context", "")
        scenarios = final_state.get("scenarios", [])

        positive_cases = final_state.get("positive_cases", [])
        negative_cases = final_state.get("negative_cases", [])
        boundary_cases = final_state.get("boundary_cases", [])
        edge_cases = final_state.get("edge_cases", [])

        st.write("Positive Cases :", len(positive_cases))
        st.write("Negative Cases :", len(negative_cases))
        st.write("Boundary Cases :", len(boundary_cases))
        st.write("Edge Cases :", len(edge_cases))

        if show_raw_sections:

            st.subheader("1. Requirement Analysis")
            st.json(analysis)

            st.subheader("2. RAG Retrieved Context")

            if rag_context:
                st.write(rag_context)
            else:
                st.info(
                    "No uploaded document context found."
                )

            st.subheader("3. Functional Scenarios")

            if scenarios:
                st.json(scenarios)
            else:
                st.info("No scenarios generated.")

        if show_debug_output:
            st.subheader("Debug Output")
            st.json(final_state)

        st.subheader("4. Generated Test Cases by Category")

        tab1, tab2, tab3, tab4, tab5 = st.tabs(
            [
                "Positive Test Cases",
                "Negative Test Cases",
                "Boundary Test Cases",
                "Edge Test Cases",
                "Final Combined Output"
            ]
        )

        with tab1:

            positive_df = create_safe_dataframe(
                positive_cases
            )

            if not positive_df.empty:
                st.dataframe(
                    positive_df,
                    use_container_width=True
                )
            else:
                st.warning(
                    "No positive test cases generated."
                )

        with tab2:

            negative_df = create_safe_dataframe(
                negative_cases
            )

            if not negative_df.empty:
                st.dataframe(
                    negative_df,
                    use_container_width=True
                )
            else:
                st.warning(
                    "No negative test cases generated."
                )

        with tab3:

            boundary_df = create_safe_dataframe(
                boundary_cases
            )

            if not boundary_df.empty:
                st.dataframe(
                    boundary_df,
                    use_container_width=True
                )
            else:
                st.warning(
                    "No boundary test cases generated."
                )

        with tab4:

            edge_df = create_safe_dataframe(
                edge_cases
            )

            if not edge_df.empty:
                st.dataframe(
                    edge_df,
                    use_container_width=True
                )
            else:
                st.warning(
                    "No edge test cases generated."
                )

        with tab5:

            st.write(
                "Final output containing ALL generated test cases."
            )

            all_cases = []

            for case in positive_cases:
                if isinstance(case, dict):
                    all_cases.append(case)

            for case in negative_cases:
                if isinstance(case, dict):
                    all_cases.append(case)

            for case in boundary_cases:
                if isinstance(case, dict):
                    all_cases.append(case)

            for case in edge_cases:
                if isinstance(case, dict):
                    all_cases.append(case)

            st.success(
                f"Total Downloadable Test Cases: {len(all_cases)}"
            )

            final_df = create_safe_dataframe(
                all_cases
            )

            if not final_df.empty:

                st.dataframe(
                    final_df,
                    use_container_width=True
                )

                csv_data = convert_to_csv(final_df)
                excel_data = convert_to_excel(final_df)
                json_data = convert_to_json(all_cases)

                st.subheader("Download Test Cases")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.download_button(
                        "Download CSV",
                        csv_data,
                        "generated_test_cases.csv",
                        "text/csv",
                        use_container_width=True
                    )

                with col2:
                    st.download_button(
                        "Download Excel",
                        excel_data,
                        "generated_test_cases.xlsx",
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )

                with col3:
                    st.download_button(
                        "Download JSON",
                        json_data,
                        "generated_test_cases.json",
                        "application/json",
                        use_container_width=True
                    )

            else:
                st.warning(
                    "No test cases generated."
                )