import os
import json
import traceback

from dotenv import load_dotenv
load_dotenv()

from flask import (
    Flask, render_template, request, jsonify, send_file, redirect, url_for
)
from werkzeug.utils import secure_filename

from services.llm_service import (
    enhance_job_description, analyze_candidate, generate_interview_questions
)
from services.pdf_service import extract_text_from_pdf, parse_resume_with_llm
from services.pdf_export import generate_analysis_report
from services import data_store

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_UPLOAD_SIZE_MB", "16")) * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# --- Pages ---

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/jobs")
def jobs_page():
    return render_template("jobs.html")


@app.route("/analyze/<job_id>")
def analyze_page(job_id):
    job = data_store.get_job(job_id)
    if not job:
        return redirect(url_for("jobs_page"))
    return render_template("analyze.html", job=job)


@app.route("/results/<analysis_id>")
def results_page(analysis_id):
    analysis = data_store.get_analysis(analysis_id)
    if not analysis:
        return redirect(url_for("jobs_page"))
    return render_template("results.html", analysis=analysis)


# --- API: Jobs ---

@app.route("/api/jobs", methods=["GET"])
def api_get_jobs():
    return jsonify(data_store.get_all_jobs())


@app.route("/api/jobs/<job_id>", methods=["GET"])
def api_get_job(job_id):
    job = data_store.get_job(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    return jsonify(job)


@app.route("/api/jobs", methods=["POST"])
def api_create_job():
    payload = request.get_json()
    if not payload:
        return jsonify({"error": "No data provided"}), 400
    title = payload.get("title", "").strip()
    description = payload.get("description", "").strip()
    qualifications = payload.get("qualifications", "").strip()
    if not title:
        return jsonify({"error": "Job title is required"}), 400
    job_data = {
        "title": title,
        "description": description,
        "qualifications": qualifications,
        "status": "draft",
    }
    job_id = data_store.save_job(job_data)
    return jsonify({"id": job_id, "message": "Job created"})


@app.route("/api/jobs/<job_id>/enhance", methods=["POST"])
def api_enhance_job(job_id):
    job = data_store.get_job(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    try:
        enhanced = enhance_job_description(
            job["title"], job.get("description", ""), job.get("qualifications", "")
        )
        job["enhanced"] = enhanced
        job["status"] = "enhanced"
        data_store.update_job(job_id, job)
        return jsonify({"enhanced": enhanced, "message": "Job description enhanced"})
    except json.JSONDecodeError:
        return jsonify({"error": "Failed to parse LLM response. Please try again."}), 502
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/jobs/<job_id>/finalize", methods=["POST"])
def api_finalize_job(job_id):
    job = data_store.get_job(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    payload = request.get_json()
    if payload and payload.get("enhanced"):
        job["enhanced"] = payload["enhanced"]
    job["status"] = "active"
    data_store.update_job(job_id, job)
    return jsonify({"message": "Job finalized and active"})


@app.route("/api/jobs/<job_id>", methods=["DELETE"])
def api_delete_job(job_id):
    if data_store.delete_job(job_id):
        return jsonify({"message": "Job deleted"})
    return jsonify({"error": "Job not found"}), 404


# --- API: Resume Upload & Analysis ---

@app.route("/api/upload-resume", methods=["POST"])
def api_upload_resume():
    if "resume" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files["resume"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are allowed"}), 400
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)
    try:
        raw_text = extract_text_from_pdf(filepath)
        if not raw_text.strip():
            return jsonify({"error": "Could not extract text from PDF. The file may be scanned or image-based."}), 400
        resume_data = parse_resume_with_llm(raw_text)
        return jsonify({
            "raw_text": raw_text[:2000],
            "parsed": resume_data,
            "filename": filename,
        })
    except json.JSONDecodeError:
        return jsonify({"error": "Failed to parse resume structure. Please try again."}), 502
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


# --- API: Matching Analysis ---

@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    payload = request.get_json()
    if not payload:
        return jsonify({"error": "No data provided"}), 400
    job_id = payload.get("job_id")
    resume_data = payload.get("resume_data")
    if not job_id or not resume_data:
        return jsonify({"error": "job_id and resume_data are required"}), 400
    job = data_store.get_job(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404

    job_for_analysis = job.get("enhanced", {
        "title": job.get("title", ""),
        "description": job.get("description", ""),
        "qualifications": job.get("qualifications", ""),
    })

    try:
        analysis = analyze_candidate(job_for_analysis, resume_data)
        # Save the full analysis
        record = {
            "job_id": job_id,
            "job_title": job.get("enhanced", {}).get("enhanced_title", job.get("title", "")),
            "candidate_name": resume_data.get("personal_info", {}).get("name", "Unknown"),
            "resume_data": resume_data,
            "analysis": analysis,
        }
        analysis_id = data_store.save_analysis(record)
        analysis["analysis_id"] = analysis_id
        return jsonify(analysis)
    except json.JSONDecodeError:
        return jsonify({"error": "Failed to parse analysis. Please try again."}), 502
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# --- API: Interview Questions ---

@app.route("/api/interview-questions", methods=["POST"])
def api_interview_questions():
    payload = request.get_json()
    if not payload:
        return jsonify({"error": "No data provided"}), 400
    analysis_id = payload.get("analysis_id")
    if not analysis_id:
        return jsonify({"error": "analysis_id is required"}), 400
    record = data_store.get_analysis(analysis_id)
    if not record:
        return jsonify({"error": "Analysis not found"}), 404

    job = data_store.get_job(record["job_id"])
    job_data = job.get("enhanced", {}) if job else {}
    resume_data = record.get("resume_data", {})
    analysis_data = record.get("analysis", {})

    try:
        questions = generate_interview_questions(job_data, resume_data, analysis_data)
        # Update record with questions
        record["questions"] = questions
        data_store.save_analysis(record)
        return jsonify(questions)
    except json.JSONDecodeError:
        return jsonify({"error": "Failed to parse questions. Please try again."}), 502
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# --- API: Export PDF ---

@app.route("/api/export/<analysis_id>", methods=["GET"])
def api_export(analysis_id):
    record = data_store.get_analysis(analysis_id)
    if not record:
        return jsonify({"error": "Analysis not found"}), 404

    job = data_store.get_job(record["job_id"])
    job_data = job.get("enhanced", {}) if job else {}

    try:
        path = generate_analysis_report(
            job_data,
            record.get("resume_data", {}),
            record.get("analysis", {}),
            record.get("questions"),
        )
        return send_file(path, as_attachment=True, download_name=os.path.basename(path))
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# --- API: Analyses ---

@app.route("/api/analyses", methods=["GET"])
def api_get_analyses():
    job_id = request.args.get("job_id")
    if job_id:
        analyses = data_store.get_analyses_for_job(job_id)
    else:
        analyses = data_store.get_all_analyses()
    # Sort by created_at descending
    analyses.sort(key=lambda a: a.get("created_at", ""), reverse=True)
    return jsonify(analyses)


@app.route("/api/analyses/<analysis_id>", methods=["GET"])
def api_get_analysis(analysis_id):
    analysis = data_store.get_analysis(analysis_id)
    if not analysis:
        return jsonify({"error": "Analysis not found"}), 404
    return jsonify(analysis)


@app.route("/api/analyses/<analysis_id>", methods=["DELETE"])
def api_delete_analysis(analysis_id):
    if data_store.delete_analysis(analysis_id):
        return jsonify({"message": "Analysis deleted"})
    return jsonify({"error": "Analysis not found"}), 404


# --- API: Company Context ---

@app.route("/api/company-context", methods=["GET"])
def api_company_context():
    path = os.path.join(os.path.dirname(__file__), "data", "company_context.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return jsonify(json.load(f))
    except FileNotFoundError:
        return jsonify({"error": "Company context file not found"}), 404


# --- API: Dashboard Stats ---

@app.route("/api/stats", methods=["GET"])
def api_stats():
    jobs = data_store.get_all_jobs()
    analyses = data_store.get_all_analyses()
    active_jobs = [j for j in jobs if j.get("status") == "active"]
    proceed_count = sum(
        1 for a in analyses if a.get("analysis", {}).get("recommendation") == "PROCEED"
    )
    return jsonify({
        "total_jobs": len(jobs),
        "active_jobs": len(active_jobs),
        "total_analyses": len(analyses),
        "recommended": proceed_count,
    })


# --- Error Handlers ---

@app.errorhandler(413)
def too_large(e):
    max_mb = int(os.getenv("MAX_UPLOAD_SIZE_MB", "16"))
    return jsonify({"error": f"File too large. Maximum size is {max_mb}MB."}), 413


@app.errorhandler(404)
def not_found(e):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Endpoint not found"}), 404
    return redirect(url_for("index"))


if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    print(f"\n  Resume Analyzer running at http://{host}:{port}")
    print(f"  Access from other devices: http://<your-ip>:{port}\n")
    app.run(host=host, port=port, debug=debug)
