import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
import pymupdf
from zipfile import ZipFile
from typing import TypedDict, Annotated, Optional
import docx
import pandas as pd


st.set_page_config(page_title="📄 Resumes to CSV 𝄜",
                   page_icon='📄 -> 𝄜',
                   layout='centered')

# st.markdown("""
# <h1 style="text-align:center;">📄 Resume to CSV Extraction  𝄜</h1>
# <p style="text-align:center; font-size:18px;">
# Upload a bulk of Resumes as a Zip File to Extract Data from them and Download as a CSV File.
# </p>
# """, unsafe_allow_html=True)

st.markdown("""
<style>

/* ---- App Background ---- */
.stApp {
    background: linear-gradient(160deg, #0f0f10 0%, #1a1b1e 60%, #121316 100%);
    color: #e6e6e6;
    font-family: "Inter", sans-serif;
}

/* ---- Remove Streamlit Default Padding ---- */
.block-container {
    padding-top: 3rem;
}

/* ---- Main Heading ---- */
.main-title {
    font-size: 2.4rem;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-align: center;
    color: #f2f2f2;
}

/* ---- Subtitle ---- */
.subtitle {
    margin-top: 0.5rem;
    font-size: 0.95rem;
    text-align: center;
    color: #a1a1aa;
}

/* ---- Upload Section ---- */
.upload-wrapper {
    margin-top: 3rem;
    background: rgba(255, 255, 255, 0.03);
    border: 1px dashed rgba(255, 255, 255, 0.12);
    border-radius: 10px;
    padding: 30px;
}

/* ---- File uploader text ---- */
label {
    color: #d4d4d8 !important;
    font-size: 0.9rem;
}

/* ---- Buttons ---- */
.stButton > button {
    background-color: #27272a;
    color: #f4f4f5;
    border-radius: 8px;
    padding: 0.6rem 1.4rem;
    border: 1px solid #3f3f46;
    font-size: 0.9rem;
    transition: all 0.2s ease-in-out;
}

.stButton > button:hover {
    background-color: #3f3f46;
    border-color: #52525b;
}

/* ---- Success / Info ---- */
.stAlert {
    background-color: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    color: #e5e7eb;
}

</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">📄 Resume to CSV Extraction  𝄜</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Upload zipped resumes, extract structured data, and download a clean CSV.</div>',
    unsafe_allow_html=True
)

st.markdown('<div class="upload-wrapper">', unsafe_allow_html=True)

zip_file = st.file_uploader(
    "Upload ZIP file containing resumes",
    type=["zip"],
    help="Maximum size: 200MB"
)

st.markdown('</div>', unsafe_allow_html=True)

load_dotenv()

os.environ["GOOGLE_API_KEY"] = os.getenv("gemini")

class ResumeExtract(TypedDict):
    Name:Annotated[str, "Return the Name mentioned in the Resume text."]
    Email:Annotated[str, "Return the EmailID of the person in the resume text if there is no Email Provided then return NA"]
    Phone_Number:Annotated[int, "Return the 10 digit Phone Number given in the Resume Text"]
    Summary:Annotated[str, "Give an Brief 10 to 20 words summary of the Resume text given."]
    Skills:Annotated[list[str], "Mention the Skills Given in the Resume Text."]
    Experience:Optional[int]
    Links:Annotated[list[str], 'If any Social or professional Media links are available in the text return me those links.']

model = ChatGoogleGenerativeAI(
                                model='gemini-2.5-flash-lite',
                                temperature=0.4
                               )

final_model = model.with_structured_output(ResumeExtract)

results = []

with st.spinner("😎 🔥Processing resumes..."):
    if zip_file:
        name = zip_file.name.lower()

        if name.endswith('zip'):
            resumes = ZipFile(zip_file)

            # st.write(type(resumes))

            resumes.extractall(path=r"C:\karthik\Environments\Resume_to_CSV\resume_csv\resume_files")

        else:
            raise "Please Upload the Resumes in a Zip Format!!!"
        
        resume_text = ''
        
        for each in os.listdir(path=r"C:\Karthik\Environments\Resume_to_CSV\resume_csv\resume_files"):
            ends = each.lower()

            response = ""

            if ends.endswith('.pdf'):
                pdf = pymupdf.open(filename=r"C:\Karthik\Environments\Resume_to_CSV\resume_csv\resume_files\{}".format(each))

                for page in pdf:
                    resume_text+= page.get_text()
                    response = final_model.invoke(resume_text)
                    # st.write(response)
            
                    results.append(response)

            elif ends.endswith('.docx'):
                doc = docx.Document(docx=r"C:\Karthik\Environments\Resume_to_CSV\resume_csv\resume_files\{}".format(each))
                resume_text = "\n".join(p.text for p in doc.paragraphs)
                response = final_model.invoke(resume_text)
                # st.write(resume_text)

                results.append(response)

        df = pd.DataFrame(results)

        data = st.dataframe(df)

        csv = df.to_csv()

        st.success("🎉 CSV file generated!")

        st.download_button(data=csv,
                            label='Click to Download the CSV File',
                            file_name="Data.csv",
                            mime = 'text/csv'
                            )