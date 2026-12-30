
import joblib
import pandas as pd
import csv
import os
from google import genai
from functools import wraps
from app import app

from flask import render_template, redirect, url_for, flash, request, Response, jsonify
from flask_login import login_user, logout_user, login_required, current_user

from forms import (
    FacultyRegistrationForm,
    LoginForm,
    StudentForm,
    SubjectForm,
    AddSubjectForm,
    EditStudentForm,
    EditSubjectForm
)

from models import User, Student, StudentSubject, Subject, Prediction
from extensions import db

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)
model = joblib.load("ml/student_failure_model.pkl")


# ==========================================
# FACULTY ACCESS CONTROL
# ==========================================

def faculty_required(func):
    @wraps(func)
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.role != "faculty":
            flash("Faculty access only!", category="danger")
            return redirect(url_for("student_dashboard"))

        return func(*args, **kwargs)

    return wrapper


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
@app.route("/home")
def home_page():
    return render_template("home.html")


# ==========================================
# FACULTY REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register_page():

    form = FacultyRegistrationForm()

    if form.validate_on_submit():

        user_to_create = User(
            username=form.username.data,
            email=form.email.data,
            role="faculty"
        )

        user_to_create.password = form.password1.data

        db.session.add(user_to_create)
        db.session.commit()

        flash("Faculty account created successfully!", "success")

        return redirect(url_for("home_page"))

    return render_template("register.html", form=form)


# ==========================================
# COMMON LOGIN FOR FACULTY AND STUDENTS
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login_page():

    form = LoginForm()

    if form.validate_on_submit():

        attempted_user = User.query.filter_by(
            username=form.username.data
        ).first()

        if attempted_user and attempted_user.check_password(
            attempted_password=form.password.data
        ):

            login_user(attempted_user)

            flash(
                f"Success! You are logged in as {attempted_user.username}",
                category="success"
            )

            if attempted_user.role == "student":
                return redirect(url_for("student_dashboard"))

            elif attempted_user.role == "faculty":
                return redirect(url_for("faculty_dashboard"))

            logout_user()

            flash("Invalid account role.", "danger")

        else:

            flash(
                "Username and password do not match",
                category="danger"
            )

    return render_template("login.html", form=form)


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
@login_required
def logout_page():

    logout_user()

    flash("You have been logged out!", category="info")

    return redirect(url_for("home_page"))


# ==========================================
# FACULTY DASHBOARD
# ==========================================

@app.route("/faculty/dashboard")
@faculty_required
def faculty_dashboard():

    total_students = Student.query.count()

    total_subjects = Subject.query.count()

    total_predictions = Prediction.query.count()

    high_risk_students = Prediction.query.filter_by(
        risk_level="HIGH"
    ).count()

    recent_predictions = Prediction.query.order_by(
        Prediction.created_at.desc()
    ).limit(5).all()

    pass_count = Prediction.query.filter_by(
        predicted_result="PASS"
    ).count()

    fail_count = Prediction.query.filter_by(
        predicted_result="FAIL"
    ).count()

    return render_template(
        "faculty_dashboard.html",
        total_students=total_students,
        total_subjects=total_subjects,
        total_predictions=total_predictions,
        high_risk_students=high_risk_students,
        recent_predictions=recent_predictions,
        pass_count=pass_count,
        fail_count=fail_count
    )


# ==========================================
# STUDENT DASHBOARD
# ==========================================

@app.route("/student/dashboard")
@login_required
def student_dashboard():

    if current_user.role != "student":

        flash("Student access only!", category="danger")

        return redirect(url_for("faculty_dashboard"))

    student = current_user.student

    if student is None:

        flash("Student profile not found!", category="danger")

        logout_user()

        return redirect(url_for("login_page"))

    subject_records = StudentSubject.query.filter_by(
        student_id=student.id
    ).all()

    if subject_records:

        average_attendance = round(
            sum(record.attendance for record in subject_records)
            / len(subject_records),
            2
        )

    else:

        average_attendance = 0

    predictions = Prediction.query.filter_by(
        student_id=student.id
    ).order_by(
        Prediction.created_at.desc()
    ).all()

    high_risk_count = Prediction.query.filter_by(
        student_id=student.id,
        risk_level="HIGH"
    ).count()

    prediction_count = len(predictions)

    return render_template(
        "student_dashboard.html",
        student=student,
        subject_records=subject_records,
        predictions=predictions,
        average_attendance=average_attendance,
        high_risk_count=high_risk_count,
        prediction_count=prediction_count
    )

@app.route("/student/visual-classroom")
@login_required
def visual_classroom():

    if current_user.role != "student":
        flash("Student access only!", "danger")
        return redirect(url_for("faculty_dashboard"))

    return render_template("visual_classroom.html")

# ==========================================
# VISUAL CLASSROOM API
# STUDENT ONLY
# ==========================================

@app.route("/api/visual-classroom", methods=["POST"])
@login_required
def generate_visual_classroom():

    if current_user.role != "student":
        return jsonify({
            "success": False,
            "message": "Student access only!"
        }), 403

    data = request.get_json(silent=True) or {}

    subject = data.get("subject", "").strip()
    topic = data.get("topic", "").strip()

    if not subject or not topic:
        return jsonify({
            "success": False,
            "message": "Please provide both subject and topic."
        }), 400

    if len(subject) > 100 or len(topic) > 200:
        return jsonify({
            "success": False,
            "message": "Subject or topic is too long."
        }), 400

    # Identify suitable visualization
    subject_lower = subject.lower()
    topic_lower = topic.lower()

    visualization_type = "generic"

    if "network" in subject_lower:

        if "tcp" in topic_lower or "handshake" in topic_lower:
            visualization_type = "tcp_handshake"

        elif "osi" in topic_lower:
            visualization_type = "osi_model"

    elif "operating system" in subject_lower or subject_lower == "os":

        if any(word in topic_lower for word in
               ["scheduling", "fcfs", "sjf", "round robin"]):
            visualization_type = "process_scheduling"

    elif "artificial intelligence" in subject_lower:

        if any(word in topic_lower for word in
               ["search", "bfs", "dfs", "a*", "astar"]):
            visualization_type = "ai_search"

    elif "machine learning" in subject_lower:

        if any(word in topic_lower for word in
               ["k-means", "kmeans", "clustering"]):
            visualization_type = "kmeans"

    elif "deep learning" in subject_lower:

        if any(word in topic_lower for word in
               ["neural network", "perceptron", "cnn", "layers"]):
            visualization_type = "neural_network"

    elif "python" in subject_lower:

        if any(word in topic_lower for word in
               ["loop", "for loop", "while loop", "iteration"]):
            visualization_type = "python_execution"

        elif any(word in topic_lower for word in
                 ["array", "stack", "queue", "list", "dictionary"]):
            visualization_type = "python_data_structures"

    try:

        prompt = f"""
        You are an expert visual learning teacher.

        Subject: {subject}
        Topic: {topic}

        Explain this topic for a college student in simple English.

        Follow this structure:

        1. Introduction
        2. Basic Concept
        3. Step-by-Step Explanation
        4. Real-World Example
        5. Important Points to Remember

        Use simple language and clear examples.
        Make the explanation educational and easy to understand.
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return jsonify({
            "success": True,
            "subject": subject,
            "topic": topic,
            "explanation": response.text,
            "visualization_type": visualization_type
        })

    except Exception as e:

        print("Gemini API Error:", e)

        return jsonify({
            "success": False,
            "message": "AI explanation could not be generated. Please try again."
        }), 503
# ==========================================
# SUBJECT RECORDS
# FACULTY ONLY
# ==========================================

@app.route("/subject-records")
@faculty_required
def subject_records():

    records = StudentSubject.query.all()

    return render_template(
        "subject_records.html",
        records=records
    )


# ==========================================
# FACULTY PREDICTION
# FACULTY ONLY
# ==========================================

@app.route("/predict/<int:record_id>")
@faculty_required
def predict_student(record_id):

    record = StudentSubject.query.get_or_404(record_id)

    student = Student.query.get(record.student_id)

    higher_mid = max(record.mid1, record.mid2)

    lower_mid = min(record.mid1, record.mid2)

    internal_marks = round(
        record.assignment1 +
        record.assignment2 +
        (0.8 * higher_mid) +
        (0.2 * lower_mid)
    )

    features = pd.DataFrame([{
        "internal_marks": internal_marks,
        "attendance": record.attendance,
        "cgpa": student.cgpa
    }])

    prediction = model.predict(features)[0]

    probabilities = model.predict_proba(features)[0]

    confidence = float(
        round(max(probabilities) * 100, 2)
    )

    result = "PASS" if prediction == 1 else "FAIL"

    risk_score = confidence / 100

    risk_level = "HIGH" if result == "FAIL" else "LOW"

    new_prediction = Prediction(
        student_id=record.student_id,
        subject_id=record.subject_id,
        risk_score=risk_score,
        risk_level=risk_level,
        predicted_result=result,
        confidence=confidence
    )

    db.session.add(new_prediction)

    db.session.commit()

    flash(
        f"Prediction Result: {result} ({risk_level} RISK)",
        "success"
    )

    return redirect(url_for("subject_records"))


# ==========================================
# VIEW ALL PREDICTIONS
# FACULTY ONLY
# ==========================================

@app.route("/predictions")
@faculty_required
def predictions_page():

    predictions = Prediction.query.all()

    return render_template(
        "predictions.html",
        predictions=predictions
    )


# ==========================================
# EDIT STUDENT
# FACULTY ONLY
# ==========================================

@app.route("/edit_student/<int:student_id>", methods=["GET", "POST"])
@faculty_required
def edit_student(student_id):

    student = Student.query.get_or_404(student_id)

    form = EditStudentForm(obj=student)

    if form.validate_on_submit():

        student.roll_no = form.roll_no.data
        student.name = form.name.data
        student.branch = form.branch.data
        student.year = form.year.data
        student.section = form.section.data
        student.cgpa = form.cgpa.data

        db.session.commit()

        flash("Student updated successfully!", "success")

        return redirect(url_for("students_page"))

    return render_template(
        "edit_student.html",
        form=form
    )


# ==========================================
# DELETE STUDENT
# FACULTY ONLY
# ==========================================

@app.route("/delete_student/<int:student_id>")
@faculty_required
def delete_student(student_id):

    student = Student.query.get_or_404(student_id)

    Prediction.query.filter_by(
        student_id=student.id
    ).delete()

    db.session.delete(student)

    db.session.commit()

    flash("Student deleted successfully!", "success")

    return redirect(url_for("students_page"))


# ==========================================
# EDIT SUBJECT RECORD
# FACULTY ONLY
# ==========================================

@app.route("/edit_record/<int:record_id>", methods=["GET", "POST"])
@faculty_required
def edit_record(record_id):

    record = StudentSubject.query.get_or_404(record_id)

    form = EditSubjectForm(obj=record)

    if form.validate_on_submit():

        record.attendance = form.attendance.data
        record.assignment1 = form.assignment1.data
        record.assignment2 = form.assignment2.data
        record.mid1 = form.mid1.data
        record.mid2 = form.mid2.data

        db.session.commit()

        flash("Subject record updated successfully!", "success")

        return redirect(url_for("subject_records"))

    return render_template(
        "edit_record.html",
        form=form
    )


# ==========================================
# DELETE SUBJECT RECORD
# FACULTY ONLY
# ==========================================

@app.route("/delete_record/<int:record_id>")
@faculty_required
def delete_record(record_id):

    record = StudentSubject.query.get_or_404(record_id)

    Prediction.query.filter_by(
        student_id=record.student_id,
        subject_id=record.subject_id
    ).delete()

    db.session.delete(record)

    db.session.commit()

    flash("Subject record deleted successfully!", "success")

    return redirect(url_for("subject_records"))


# ==========================================
# HIGH-RISK STUDENTS
# FACULTY ONLY
# ==========================================

@app.route("/high-risk-students")
@faculty_required
def high_risk_students():

    predictions = Prediction.query.filter_by(
        risk_level="HIGH"
    ).all()

    return render_template(
        "high_risk_students.html",
        predictions=predictions
    )


# ==========================================
# ANALYTICS
# FACULTY ONLY
# ==========================================

@app.route("/analytics")
@faculty_required
def analytics():

    pass_count = Prediction.query.filter_by(
        predicted_result="PASS"
    ).count()

    fail_count = Prediction.query.filter_by(
        predicted_result="FAIL"
    ).count()

    return render_template(
        "analytics.html",
        pass_count=pass_count,
        fail_count=fail_count
    )


# ==========================================
# EXPORT PREDICTIONS TO CSV
# FACULTY ONLY
# ==========================================

@app.route("/export_predictions")
@faculty_required
def export_predictions():

    predictions = Prediction.query.all()

    print("Total Predictions:", len(predictions))

    csv_data = "Student,Subject,Risk Level,Result,Confidence\n"

    for p in predictions:

        csv_data += (
            f"{p.student.name},"
            f"{p.subject.subject_name},"
            f"{p.risk_level},"
            f"{p.predicted_result},"
            f"{p.confidence}%\n"
        )

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=predictions.csv"
        }
    )


# ==========================================
# STUDENT SELF-PREDICTION
# STUDENT ONLY
# ==========================================

@app.route("/student/predict/<int:record_id>")
@login_required
def student_predict(record_id):

    if current_user.role != "student":

        flash("Student access only!", "danger")

        return redirect(url_for("faculty_dashboard"))

    student = current_user.student

    if student is None:

        flash("Student profile not found!", "danger")

        logout_user()

        return redirect(url_for("login_page"))

    # Only allow students to predict their own subject records

    record = StudentSubject.query.filter_by(
        id=record_id,
        student_id=student.id
    ).first_or_404()

    higher_mid = max(record.mid1, record.mid2)

    lower_mid = min(record.mid1, record.mid2)

    internal_marks = round(
        record.assignment1 +
        record.assignment2 +
        (0.8 * higher_mid) +
        (0.2 * lower_mid)
    )

    features = pd.DataFrame([{
        "internal_marks": internal_marks,
        "attendance": record.attendance,
        "cgpa": student.cgpa
    }])

    prediction_result = model.predict(features)[0]

    probabilities = model.predict_proba(features)[0]

    confidence = round(
        float(max(probabilities)) * 100,
        2
    )

    result = "PASS" if prediction_result == 1 else "FAIL"

    risk_level = "HIGH" if result == "FAIL" else "LOW"

    new_prediction = Prediction(
        student_id=student.id,
        subject_id=record.subject_id,
        risk_score=confidence / 100,
        risk_level=risk_level,
        predicted_result=result,
        confidence=confidence
    )

    db.session.add(new_prediction)

    db.session.commit()

    flash(
        f"AI Prediction: {result} | Risk: {risk_level} | Confidence: {confidence}%",
        "success"
    )

    return redirect(url_for("student_dashboard"))
