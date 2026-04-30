import streamlit as st
import pandas as pd
import re
from io import BytesIO

st.set_page_config(page_title="PI Builder Hierarchy Generator", layout="wide")

st.title("PI Builder Hierarchy Automation Tool")
st.write("Upload a CSV or Excel file and convert hierarchy into PI Builder format.")

# ------------------------------------------------------------
# Function: Remove numbering like 1 , 1.1 , 01 etc.
# ------------------------------------------------------------
def clean_name(text):
    text = str(text).strip()
    text = re.sub(r'^\d+(\.\d+)*\s*', '', text)
    return text.strip()


# ------------------------------------------------------------
# Function: Convert selected hierarchy columns to PI Builder
# ------------------------------------------------------------
def convert_to_pi_builder(df, hierarchy_cols):

    rows = []
    seen = set()

    for _, row in df.iterrows():

        levels = []
        for col in hierarchy_cols:
            value = row[col]

            if pd.notna(value):
                levels.append(clean_name(value))

        for i in range(len(levels)):

            name = levels[i]

            if i == 0:
                parent = ""
            else:
                parent = "\\".join(levels[:i])

            key = (parent, name)

            if key in seen:
                continue

            seen.add(key)

            rows.append([
                "",
                parent,
                name,
                "Element",
                ""
            ])

    final_df = pd.DataFrame(
        rows,
        columns=["Selected(x)", "Parent", "Name", "ObjectType", "Error"]
    )

    return final_df


# ------------------------------------------------------------
# File Upload
# ------------------------------------------------------------
uploaded_file = st.file_uploader(
    "Upload Excel or CSV file",
    type=["xlsx", "csv"]
)

if uploaded_file:

    file_type = uploaded_file.name.split(".")[-1]

    # ------------------------------
    # CSV File Handling
    # ------------------------------
    if file_type == "csv":

        df = pd.read_csv(uploaded_file)

    # ------------------------------
    # Excel File Handling
    # ------------------------------
    else:

        excel_file = pd.ExcelFile(uploaded_file)

        sheet_name = st.selectbox(
            "Select Sheet",
            excel_file.sheet_names
        )

        df = pd.read_excel(excel_file, sheet_name=sheet_name)


    st.subheader("Uploaded Data Preview")
    st.dataframe(df, use_container_width=True)


    # --------------------------------------------------------
    # Select hierarchy columns
    # --------------------------------------------------------
    hierarchy_columns = st.multiselect(
        "Select Hierarchy Columns (Top → Bottom)",
        df.columns.tolist()
    )

    if hierarchy_columns:

        if st.button("Generate PI Builder File"):

            result_df = convert_to_pi_builder(df, hierarchy_columns)

            st.subheader("PI Builder Preview")
            st.dataframe(result_df, use_container_width=True)


            # ------------------------------------------------
            # Export file
            # ------------------------------------------------
            output = BytesIO()

            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                result_df.to_excel(writer, index=False)

            st.download_button(
                label="Download PI Builder File",
                data=output.getvalue(),
                file_name="PI_Builder_Output.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )


# ------------------------------------------------------------
# Footer
# ------------------------------------------------------------
st.markdown(
    """
    <hr style="margin-top:50px">
    <center>
    Built by <b>Murli</b> ❤️ <br>
    Internal PI Builder Automation Tool for Employees
    </center>
    """,
    unsafe_allow_html=True
)