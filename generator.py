import os
import httpx
import asyncio
from typing import Dict, Any, List
from jinja2 import Template

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Replace this with your organization/endpoint if not OpenAI
OPENAI_CHAT_COMPLETIONS_URL = "https://api.openai.com/v1/chat/completions"

async def call_llm(prompt: str, system: str = "You are an expert career coach and resume writer.", model: str = "gpt-4o-mini") -> str:
    """
    Simple wrapper using OpenAI-compatible chat completions.
    Replace URL, headers, or payload for other providers.
    """
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 800,
        "temperature": 0.2
    }
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.post(OPENAI_CHAT_COMPLETIONS_URL, json=payload, headers=headers)
        r.raise_for_status()
        data = r.json()
        # adapt to provider's shape; OpenAI returns choices[0].message.content
        return data["choices"][0]["message"]["content"].strip()

def build_resume_prompt(student: Dict[str, Any]) -> str:
    """
    Create a prompt asking the LLM to produce bullet points for projects/experiences and a short tailored summary.
    """
    prompt = f"""
You are an expert resume writer. Given the student's information below, create:
1) A 2-3 sentence professional summary tailored to target roles: {', '.join(student['target_roles'])}.
2) For each project, produce 3 crisp achievement-oriented bullet points using strong action verbs and quantifying results if possible.
3) A short 4-6 sentence cover letter tailored to {', '.join(student['target_roles'])} with emphasis on strengths and fit.

Student data:
Name: {student['full_name']}
Email: {student.get('email')}
Phone: {student.get('phone') or 'N/A'}
Location: {student.get('location') or 'N/A'}
Skills: {', '.join(student.get('skills', []))}
Tools: {', '.join(student.get('tools', []))}
Education: {', '.join([edu['degree'] + ' @ ' + edu['institute'] for edu in student.get('education', [])])}
Projects:
"""
    for p in student.get("projects", []):
        prompt += f"- {p['title']}: {p['description']} (tech: {', '.join(p.get('technologies', []))})\n"

    prompt += "\nOutput format:\n### SUMMARY\n<summary>\n\n### PROJECTS\n- <Project Title>\n  - bullet1\n  - bullet2\n  - bullet3\n\n### COVER LETTER\n<cover letter>\n\nBe concise, professional, and use industry-standard resume language."
    return prompt

def render_resume_html(student: Dict[str, Any], generated_text: str, template_str: str) -> str:
    """
    Parse generated_text minimally to insert into template. For production use, parse more robustly or return structured LLM output.
    """
    # A small extraction: split sections by headings
    parts = {"SUMMARY": "", "PROJECTS": "", "COVER LETTER": ""}
    current = None
    for line in generated_text.splitlines():
        line = line.strip()
        if line.upper().startswith("### SUMMARY"):
            current = "SUMMARY"
            continue
        if line.upper().startswith("### PROJECTS"):
            current = "PROJECTS"
            continue
        if line.upper().startswith("### COVER LETTER"):
            current = "COVER LETTER"
            continue
        if current:
            parts[current] += line + "\n"

    template = Template(template_str)
    return template.render(student=student, summary=parts["SUMMARY"].strip(),
                           projects_section=parts["PROJECTS"].strip(),
                           cover_letter=parts["COVER LETTER"].strip())
