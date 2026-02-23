import os
from fpdf import FPDF


def _safe_text(text):
    """Make text safe for PDF output by handling encoding issues."""
    if not text:
        return ""
    return str(text).encode("latin-1", "replace").decode("latin-1")


class ReportPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "Farzan Fan Andish Farda", new_x="LMARGIN", new_y="NEXT", align="C")
        self.set_font("Helvetica", "", 10)
        self.cell(0, 6, "Resume Analysis Report", new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(4)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title):
        self.set_font("Helvetica", "B", 12)
        self.set_fill_color(230, 235, 245)
        self.cell(0, 8, _safe_text(title), new_x="LMARGIN", new_y="NEXT", fill=True)
        self.ln(2)

    def section_body(self, text):
        self.set_font("Helvetica", "", 10)
        self.multi_cell(0, 5, _safe_text(text))
        self.ln(2)

    def key_value(self, key, value):
        self.set_font("Helvetica", "B", 10)
        self.cell(50, 6, _safe_text(key) + ":")
        self.set_font("Helvetica", "", 10)
        self.cell(0, 6, _safe_text(str(value)), new_x="LMARGIN", new_y="NEXT")

    def bullet_list(self, items):
        self.set_font("Helvetica", "", 10)
        for item in items:
            safe = _safe_text(item)
            self.cell(6, 5, "-")
            self.multi_cell(0, 5, safe)


def generate_analysis_report(job_data, resume_data, analysis, questions=None):
    pdf = ReportPDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    # Candidate info
    personal = resume_data.get("personal_info", {})
    candidate_name = personal.get("name", "Unknown Candidate")
    pdf.section_title(f"Candidate: {candidate_name}")
    if personal.get("email"):
        pdf.key_value("Email", personal["email"])
    if personal.get("phone"):
        pdf.key_value("Phone", personal["phone"])
    if personal.get("location"):
        pdf.key_value("Location", personal["location"])
    pdf.ln(4)

    # Job info
    job_title = job_data.get("enhanced_title", job_data.get("title", ""))
    pdf.section_title(f"Position: {job_title}")
    if job_data.get("summary"):
        pdf.section_body(job_data["summary"])
    pdf.ln(2)

    # Scores
    pdf.section_title("Matching Scores")
    pdf.key_value("Overall Score", f"{analysis.get('overall_score', 'N/A')}%")
    pdf.key_value("Technical Skills", f"{analysis.get('technical_score', 'N/A')}%")
    pdf.key_value("Experience", f"{analysis.get('experience_score', 'N/A')}%")
    pdf.key_value("Cultural Fit", f"{analysis.get('cultural_score', 'N/A')}%")
    rec = analysis.get("recommendation", "N/A")
    pdf.key_value("Recommendation", rec)
    pdf.ln(4)

    # Summary
    pdf.section_title("Executive Summary")
    pdf.section_body(analysis.get("summary", ""))

    # Technical Analysis
    pdf.section_title("Technical Analysis")
    pdf.section_body(analysis.get("technical_analysis", ""))

    # Experience Analysis
    pdf.section_title("Experience Analysis")
    pdf.section_body(analysis.get("experience_analysis", ""))

    # Cultural Fit
    pdf.section_title("Cultural Fit Analysis")
    pdf.section_body(analysis.get("cultural_analysis", ""))

    # Growth Potential
    pdf.section_title("Growth Potential")
    pdf.section_body(analysis.get("growth_potential", ""))

    # Strengths
    if analysis.get("strengths"):
        pdf.section_title("Key Strengths")
        pdf.bullet_list(analysis["strengths"])
        pdf.ln(2)

    # Concerns
    if analysis.get("concerns"):
        pdf.section_title("Concerns")
        pdf.bullet_list(analysis["concerns"])
        pdf.ln(2)

    # Skill Gaps
    if analysis.get("skill_gaps"):
        pdf.section_title("Skill Gaps")
        pdf.bullet_list(analysis["skill_gaps"])
        pdf.ln(2)

    # Transferable Skills
    if analysis.get("transferable_skills"):
        pdf.section_title("Transferable Skills")
        pdf.bullet_list(analysis["transferable_skills"])
        pdf.ln(2)

    # Interview Questions
    if questions and questions.get("questions"):
        pdf.add_page()
        pdf.section_title("Recommended Interview Questions")
        for i, q in enumerate(questions["questions"], 1):
            pdf.set_font("Helvetica", "B", 10)
            qtype = q.get("type", "general").capitalize()
            pdf.multi_cell(0, 5, _safe_text(f"{i}. [{qtype}] {q['question']}"))
            pdf.set_font("Helvetica", "I", 9)
            pdf.multi_cell(0, 5, _safe_text(f"   Purpose: {q.get('purpose', '')}"))
            pdf.set_font("Helvetica", "", 9)
            pdf.multi_cell(0, 5, _safe_text(f"   Rubric: {q.get('evaluation_rubric', '')}"))
            if q.get("follow_ups"):
                pdf.set_font("Helvetica", "", 9)
                for fu in q["follow_ups"]:
                    pdf.multi_cell(0, 5, _safe_text(f"     - Follow-up: {fu}"))
            pdf.ln(2)

        if questions.get("interview_tips"):
            pdf.section_title("Interview Tips")
            pdf.section_body(questions["interview_tips"])

    # Generate safe filename
    safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in candidate_name).strip()
    safe_name = safe_name.replace(' ', '_') or "unknown"
    output_path = os.path.join(
        os.path.dirname(__file__), "..", "uploads",
        f"report_{safe_name}.pdf"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.output(output_path)
    return output_path
