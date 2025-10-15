import os
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import parse_obj_as
from models import StudentData
from generator import build_resume_prompt, call_llm, render_resume_html
import asyncio
import pdfkit

THIS_DIR = os.path.dirname(__file__)
templates = Jinja2Templates(directory=os.path.join(THIS_DIR, "templates"))
app = FastAPI(title="AI Resume & Portfolio Builder")

# Add nl2br filter
def nl2br(value):
    return value.replace("\n", "<br/>")
templates.env.filters['nl2br'] = nl2br

# mount static for CSS if needed
app.mount("/static", StaticFiles(directory=os.path.join(THIS_DIR, "static")), name="static")

@app.post("/generate", response_class=HTMLResponse)
async def generate_resume(student: StudentData):
    """
    Accepts JSON StudentData, calls the LLM to generate summary/project bullets/cover-letter,
    renders HTML resume, and returns it. Also writes out resume.html and optionally resume.pdf.
    """
    student_dict = student.dict()
    prompt = build_resume_prompt(student_dict)
    generated = await call_llm(prompt)

    # load template file
    with open(os.path.join(THIS_DIR, "templates", "resume.html"), "r", encoding="utf-8") as f:
        template_str = f.read()

    html = render_resume_html(student_dict, generated, template_str)

    # Save HTML
    out_html_path = os.path.join(THIS_DIR, "outputs")
    os.makedirs(out_html_path, exist_ok=True)
    html_file = os.path.join(out_html_path, f"{student.full_name.replace(' ', '_')}_resume.html")
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)

    # Try to generate PDF (best-effort)
    pdf_file = os.path.join(out_html_path, f"{student.full_name.replace(' ', '_')}_resume.pdf")
    try:
        # pdfkit using wkhtmltopdf must be installed on the machine
        pdfkit.from_file(html_file, pdf_file)
    except Exception as e:
        # PDF generation failed, continue and just return HTML
        print("PDF generation failed:", e)
        pdf_file = None

    # Return HTML to browser
    return HTMLResponse(content=html, status_code=200)

@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse("resume.html", {"request": request, "student": {
        "full_name":"Your Name",
        "email":"you@example.com",
        "phone":"1234567890",
        "location":"City, Country",
        "summary":"",
        "skills":["Python","Machine Learning"],
        "tools":["TensorFlow","PyTorch"],
        "projects":[],
        "education":[]
    }, "summary":"", "projects_section":"", "cover_letter":""})
