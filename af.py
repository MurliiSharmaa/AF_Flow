import streamlit as st
import pandas as pd
import re
from io import BytesIO

st.set_page_config(page_title="PI Builder Clean Converter", layout="wide")
st.title("🔄 Excel to Clean PI Builder Converter")

st.markdown("Upload a hierarchy Excel file. Numbers will be removed and duplicate hierarchy will not repeat.")

# ----------------------------------------------------------
# FUNCTION: REMOVE NUMBERING FROM TEXT
# ----------------------------------------------------------
def clean_name(text):
    text = str(text).strip()

    # Remove patterns like: 1 , 1. , 1.1 , 01 , 1.1.1 etc
    text = re.sub(r'^\d+(\.\d+)*\s*', '', text)

    return text.strip()


# ----------------------------------------------------------
# FUNCTION: CONVERT TO PI BUILDER FORMAT
# ----------------------------------------------------------
def convert_to_pi_builder(df):

    rows = []
    seen = set()   # to avoid repeating hierarchy

    for _, row in df.iterrows():

        levels = [clean_name(x) for x in row if pd.notna(x)]

        for i in range(len(levels)):

            name = levels[i]

            if i == 0:
                parent = ""
            else:
                parent = "\\".join(levels[:i])

            unique_key = (parent, name)

            # Skip if already added
            if unique_key in seen:
                continue

            seen.add(unique_key)

            rows.append([
                "",              # Selected(x)
                parent,          # Parent
                name,            # Name
                "Element",       # ObjectType
                ""               # Error
            ])

    final_df = pd.DataFrame(
        rows,
        columns=["Selected(x)", "Parent", "Name", "ObjectType", "Error"]
    )

    return final_df


# ----------------------------------------------------------
# FILE UPLOAD
# ----------------------------------------------------------
uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx"])

if uploaded_file:

    try:
        df_input = pd.read_excel(uploaded_file, engine="openpyxl")
    except:
        st.error("Unable to read file. Please re-save as .xlsx and upload again.")
        st.stop()

    st.subheader("📄 Uploaded File Preview")
    st.dataframe(df_input, use_container_width=True)

    if st.button("Convert to Clean PI Builder File"):

        pi_df = convert_to_pi_builder(df_input)

        st.subheader("✅ Converted PI Builder Preview")
        st.dataframe(pi_df, use_container_width=True)

        # Export file
        output = BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            pi_df.to_excel(writer, index=False)

        st.download_button(
            label="⬇ Download Clean PI Builder File",
            data=output.getvalue(),
            file_name="PI_Builder_Clean.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )