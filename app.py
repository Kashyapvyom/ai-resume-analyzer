from flask import Flask, render_template, request
import google.generativeai as genai
import PyPDF2
from io import BytesIO
import os

app = Flask(__name__)

# 🔑 Use environment variable (recommended)
genai.configure(api_key=os.getenv("AIzaSyDtFjGHgVlHGpLb_YGf0jrvq5t9IamdVVU"))

model = genai.GenerativeModel("gemini-pro")


from io import BytesIO

def extract_text(file):
    try:
        file_bytes = file.read()              # read file safely
        pdf_stream = BytesIO(file_bytes)      # convert to stream

        pdf_reader = PyPDF2.PdfReader(pdf_stream)   # ✅ FIXED LINE
        text = ""

        for page in pdf_reader.pages:
            text += page.extract_text() or ""

        if text.strip() == "":
            return "ERROR_NO_TEXT"

        return text

    except Exception as e:
        print("PDF ERROR:", e)
        return "ERROR_PDF"

# 🧠 AI Analysis
def analyze_resume(resume_text):
    prompt = f"""
    You are an expert HR.

    Analyze this resume and provide:

    1. Resume Score (out of 100)
    2. Skills found
    3. Strengths
    4. Weaknesses
    5. Suggestions for improvement

    Resume:
    {resume_text}
    """

    response = model.generate_content(prompt)
    return response.text


@app.route('/', methods=['GET', 'POST'])
def index():
    result = None

    if request.method == 'POST':

        file = request.files.get('resume')   # ✅ DEFINE HERE

        if not file:
            result = "❌ No file uploaded."

        else:
            file.seek(0)   # ✅ now file is defined
            text = extract_text(file)

            if text == "ERROR_PDF":
                result = "❌ Invalid or corrupted PDF."

            elif text == "ERROR_NO_TEXT":
                result = "❌ No readable text (scanned PDF)."

            else:
                result = analyze_resume(text)

    return render_template('index.html', result=result)


if __name__ == '__main__':
    app.run(debug=True)