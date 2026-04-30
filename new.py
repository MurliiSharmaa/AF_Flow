import streamlit as st
import pandas as pd
import re
from io import BytesIO

st.set_page_config(page_title="PI Builder Automation Tool", layout="wide")

st.title("PI Builder Hierarchy Automation Tool")
st.write("Upload CSV or Excel files and automatically generate PI Builder hierarchy.")

# ---------------------------------------------------
# Remove numbering like 1 , 1.1 , 01 etc.
# ---------------------------------------------------
def clean_name(text):
    text = str(text).strip()
    text = re.sub(r'^\d+(\.\d+)*\s*', '', text)
    return text.strip()

# ---------------------------------------------------
# Convert hierarchy into PI Builder structure
# ---------------------------------------------------
def convert_to_pi_builder(df, hierarchy_cols, template_col=None):

    rows = []
    seen = set()
    leaf_nodes = set()

    for _, row in df.iterrows():

        levels = []

        for col in hierarchy_cols:
            value = row[col]

            if pd.notna(value):
                levels.append(clean_name(value))

        # detect leaf node
        if levels:
            leaf_nodes.add(( "\\".join(levels[:-1]), levels[-1] ))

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

            template_value = ""
            if template_col and pd.notna(row[template_col]):
                template_value = row[template_col]

            rows.append([
                "",
                parent,
                name,
                "Element",
                template_value,
                ""
            ])

    result = pd.DataFrame(
        rows,
        columns=["Selected(x)", "Parent", "Name", "ObjectType", "Template", "Error"]
    )

    # mark leaf nodes with x
    for i in range(len(result)):
        parent = result.loc[i, "Parent"]
        name = result.loc[i, "Name"]

        if (parent, name) in leaf_nodes:
            result.loc[i, "Selected(x)"] = "x"

    return result


# ---------------------------------------------------
# Upload file
# ---------------------------------------------------
uploaded_file = st.file_uploader(
    "Upload Excel or CSV file",
    type=["xlsx", "csv"]
)

if uploaded_file:

    file_type = uploaded_file.name.split(".")[-1]

    # CSV
    if file_type == "csv":

        df = pd.read_csv(uploaded_file)

    # Excel
    else:

        excel = pd.ExcelFile(uploaded_file)

        sheet_name = st.selectbox(
            "Select Sheet",
            excel.sheet_names
        )

        df = pd.read_excel(excel, sheet_name=sheet_name)

    st.subheader("Uploaded Data")
    st.dataframe(df, use_container_width=True)

    # ---------------------------------------------------
    # Select hierarchy columns
    # ---------------------------------------------------
    hierarchy_columns = st.multiselect(
        "Select Hierarchy Columns (Top → Bottom)",
        df.columns.tolist()
    )

    # ---------------------------------------------------
    # Optional template column
    # ---------------------------------------------------
    template_column = st.selectbox(
        "Optional Template Column",
        ["None"] + df.columns.tolist()
    )

    if template_column == "None":
        template_column = None

    if hierarchy_columns:

        if st.button("Generate PI Builder File"):

            result_df = convert_to_pi_builder(
                df,
                hierarchy_columns,
                template_column
            )

            st.subheader("PI Builder Preview")
            st.dataframe(result_df, use_container_width=True)

            # export
            output = BytesIO()

            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                result_df.to_excel(writer, index=False)

            st.download_button(
                label="Download PI Builder File",
                data=output.getvalue(),
                file_name="PI_Builder_Output.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

# ---------------------------------------------------
# Footer
# ---------------------------------------------------
st.markdown(
    """
    <hr style="margin-top:50px">
    <center>
    Built by <b>Murli Sharma</b> ❤️ <br>
    Internal PI Builder Automation Tool for Employees
    </center>
    """,
    unsafe_allow_html=True
)