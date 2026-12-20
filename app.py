from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
import uuid

from werkzeug.utils import secure_filename

from database import create_database
from utils.hashing import calculate_hash
from utils.text_extractor import extract_text
from utils.document_analyzer import analyze_document
from utils.timeline_builder import build_timeline
from utils.clue_correlator import correlate_evidence
from utils.contradiction_hunter import find_potential_contradictions


# --------------------------------------------------
# FLASK CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)
app.template_folder = "templates"

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "nyaydrishti-local-development"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "txt", "docx"}


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

def get_db():

    conn = sqlite3.connect(
        os.path.join(BASE_DIR, "evidence.db")
    )

    conn.row_factory = sqlite3.Row

    return conn


create_database()


# --------------------------------------------------
# FILE VALIDATION
# --------------------------------------------------

def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():

    return render_template("index.html")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

@app.route("/dashboard")
def dashboard():

    conn = get_db()

    evidence = conn.execute(
        "SELECT * FROM evidence ORDER BY id DESC"
    ).fetchall()

    evidence_records = conn.execute(
        "SELECT evidence_id, extracted_text FROM evidence"
    ).fetchall()

    conn.close()

    total_evidence = len(evidence_records)

    correlation_results = correlate_evidence(evidence_records)
    total_connections = len(correlation_results)

    contradiction_results = find_potential_contradictions(
        evidence_records
    )

    total_conflicts = len(contradiction_results)

    return render_template(
        "dashboard.html",
        evidence=evidence,
        total_evidence=total_evidence,
        total_connections=total_connections,
        total_conflicts=total_conflicts
    )


# --------------------------------------------------
# DOCUMENT ANALYSIS
# --------------------------------------------------

@app.route("/analysis/<evidence_id>")
def analysis(evidence_id):

    conn = get_db()

    evidence = conn.execute(
        "SELECT * FROM evidence WHERE evidence_id = ?",
        (evidence_id,)
    ).fetchone()

    conn.close()

    if evidence is None:

        flash("Evidence not found.")
        return redirect(url_for("dashboard"))

    extracted_text = evidence["extracted_text"] or ""

    analysis_result = analyze_document(extracted_text)

    return render_template(
        "analysis.html",
        evidence=evidence,
        analysis=analysis_result
    )


# --------------------------------------------------
# TIMELINE RECONSTRUCTION
# --------------------------------------------------

@app.route("/timeline/<evidence_id>")
def timeline(evidence_id):

    conn = get_db()

    evidence = conn.execute(
        "SELECT * FROM evidence WHERE evidence_id = ?",
        (evidence_id,)
    ).fetchone()

    conn.close()

    if evidence is None:

        flash("Evidence not found.")
        return redirect(url_for("dashboard"))

    extracted_text = evidence["extracted_text"] or ""

    timeline_events = build_timeline(extracted_text)

    return render_template(
        "timeline.html",
        evidence=evidence,
        events=timeline_events
    )


# --------------------------------------------------
# EVIDENCE UPLOAD
# --------------------------------------------------

@app.route("/upload", methods=["GET", "POST"])
def upload():

    if request.method == "POST":

        if "file" not in request.files:

            flash("No file selected.")
            return redirect(url_for("upload"))

        file = request.files["file"]

        if file.filename == "":

            flash("Please select a file.")
            return redirect(url_for("upload"))

        if not allowed_file(file.filename):

            flash("Only PDF, TXT and DOCX files are allowed.")
            return redirect(url_for("upload"))

        original_name = secure_filename(file.filename)

        evidence_id = "NYD-" + uuid.uuid4().hex[:10].upper()

        stored_filename = evidence_id + "_" + original_name

        file_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            stored_filename
        )

        file.save(file_path)

        try:

            # Calculate SHA-256 hash
            file_hash = calculate_hash(file_path)

            # Extract document text
            extracted_text = extract_text(file_path)

            conn = get_db()

            conn.execute(
                """
                INSERT INTO evidence
                (evidence_id, filename, stored_filename,
                 file_hash, extracted_text)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    evidence_id,
                    original_name,
                    stored_filename,
                    file_hash,
                    extracted_text
                )
            )

            conn.commit()
            conn.close()

        except Exception:

            if os.path.isfile(file_path):
                os.remove(file_path)

            flash("An error occurred while processing the evidence.")
            return redirect(url_for("upload"))

        flash("Evidence uploaded successfully!")

        return redirect(url_for("dashboard"))

    return render_template("evidence.html")


# --------------------------------------------------
# EVIDENCE INTEGRITY VERIFICATION
# --------------------------------------------------

@app.route("/verify/<evidence_id>", methods=["POST"])
def verify(evidence_id):

    conn = get_db()

    record = conn.execute(
        "SELECT * FROM evidence WHERE evidence_id = ?",
        (evidence_id,)
    ).fetchone()

    conn.close()

    if record is None:

        flash("Evidence not found.")
        return redirect(url_for("dashboard"))

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        record["stored_filename"]
    )

    if not os.path.isfile(file_path):

        flash("Evidence file is missing!")
        return redirect(url_for("dashboard"))

    current_hash = calculate_hash(file_path)

    if current_hash == record["file_hash"]:

        flash("INTEGRITY VERIFIED: No change detected.")

    else:

        flash("WARNING: Evidence file has changed!")

    return redirect(url_for("dashboard"))


# --------------------------------------------------
# DELETE EVIDENCE
# --------------------------------------------------

@app.route("/delete/<evidence_id>", methods=["POST"])
def delete_evidence(evidence_id):

    conn = get_db()

    record = conn.execute(
        "SELECT * FROM evidence WHERE evidence_id = ?",
        (evidence_id,)
    ).fetchone()

    if record is None:

        conn.close()

        flash("Evidence not found.")
        return redirect(url_for("dashboard"))

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        record["stored_filename"]
    )

    # Delete physical file
    if os.path.isfile(file_path):
        os.remove(file_path)

    # Delete database record
    conn.execute(
        "DELETE FROM evidence WHERE evidence_id = ?",
        (evidence_id,)
    )

    conn.commit()
    conn.close()

    flash("Evidence successfully deleted.")

    return redirect(url_for("dashboard"))


# --------------------------------------------------
# EVIDENCE CORRELATION
# --------------------------------------------------

@app.route("/correlate")
def correlate():

    conn = get_db()

    evidence_records = conn.execute(
        "SELECT evidence_id, extracted_text FROM evidence"
    ).fetchall()

    conn.close()

    results = correlate_evidence(evidence_records)

    return render_template(
        "correlation.html",
        results=results
    )


# --------------------------------------------------
# CONTRADICTION HUNTER
# --------------------------------------------------

@app.route("/contradictions")
def contradictions():

    conn = get_db()

    evidence_records = conn.execute(
        "SELECT evidence_id, extracted_text FROM evidence"
    ).fetchall()

    conn.close()

    findings = find_potential_contradictions(
        evidence_records
    )

    return render_template(
        "contradictions.html",
        findings=findings
    )


# --------------------------------------------------
# FORENSIC QUERY
# --------------------------------------------------

@app.route("/forensic-query", methods=["GET", "POST"])
def forensic_query():

    question = ""
    results = []

    if request.method == "POST":

        question = request.form.get(
            "question", ""
        ).strip().lower()

        conn = get_db()

        records = conn.execute(
            "SELECT evidence_id, extracted_text FROM evidence"
        ).fetchall()

        conn.close()

        keywords = [
            word for word in question.split()
            if len(word) > 2
        ]

        grouped_results = {}

        for record in records:

            text = record["extracted_text"] or ""

            sentences = text.replace("\n", " ").split(".")

            for sentence in sentences:

                sentence = sentence.strip()

                if (
                    sentence
                    and any(
                        keyword in sentence.lower()
                        for keyword in keywords
                    )
                    and not sentence.lower().startswith((
                        "case id",
                        "case overview",
                        "investigation notes",
                        "these records are fictional",
                        "end of report",
                        "evidence type",
                        "document id"
                    ))
                ):

                    evidence_id = record["evidence_id"]

                    if evidence_id not in grouped_results:

                        grouped_results[evidence_id] = []

                    if sentence not in grouped_results[evidence_id]:

                        grouped_results[evidence_id].append(sentence)

        results = [
            {
                "evidence_id": evidence_id,
                "sentences": sentences
            }
            for evidence_id, sentences in grouped_results.items()
        ]

    return render_template(
        "forensic_query.html",
        question=question,
        results=results
    )


# --------------------------------------------------
# FLASK STARTUP
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )