# EduGuard AI – AI-Based Exam Failure Warning System

An intelligent academic monitoring and early-warning platform that uses Machine Learning to identify students at risk of academic failure and provides interactive AI-powered learning support.

## Overview

EduGuard AI is designed to help educational institutions identify academically at-risk students before their examinations.

The platform combines Machine Learning, academic performance analytics, and AI-powered visual learning to support both faculty and students.

## Key Features

### 1. Faculty Dashboard
- Manage student records and subjects.
- Monitor attendance and internal marks.
- View student academic performance.
- Identify high-risk students.
- Access prediction history and analytics.
- Export prediction reports as CSV.

### 2. Student Dashboard
- View personal academic information.
- Monitor attendance and internal marks.
- Check academic performance predictions.
- Access AI-powered learning resources.

### 3. Machine Learning Prediction
- Random Forest classification model.
- Uses internal marks, attendance percentage, and CGPA.
- Predicts PASS or FAIL.
- Categorizes students into HIGH and LOW academic risk levels.

### 4. AI Visual Learning Classroom
An interactive learning environment powered by Gemini AI and Three.js.

Features include:
- AI-generated topic explanations.
- Interactive 3D educational visualizations.
- TCP Three-Way Handshake simulation.
- OS CPU Scheduling simulations.
- AI search algorithm visualizations.
- K-Means clustering visualization.
- Neural network visualization.
- Python execution visualization.
- Voice-based explanations.

### 5. Academic Analytics
- Performance monitoring.
- Prediction history.
- High-risk student identification.
- Data visualization and CSV export.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Database | MySQL / PostgreSQL |
| Machine Learning | Scikit-learn, Random Forest |
| Data Processing | Pandas, NumPy |
| Generative AI | Google Gemini API |
| 3D Visualization | Three.js |
| Authentication | Flask-Login, Flask-Bcrypt |
| Deployment | Render |

## Project Structure

```text
ExamFailureWarningSystem/
│
├── app.py
├── routes.py
├── models.py
├── config.py
├── forms.py
├── extensions.py
├── requirements.txt
│
├── ml/
│   ├── generate_dataset.py
│   ├── student_dataset.csv
│   └── student_failure_model.pkl
│
├── templates/
│   ├── base.html
│   ├── faculty_dashboard.html
│   ├── student_dashboard.html
│   ├── visual_classroom.html
│   └── ...
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
│
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Rushi-kesh-creator/Exam-Failure-Warning-System.git
```

### 2. Navigate to the project

```bash
cd Exam-Failure-Warning-System
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

Windows:

```powershell
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secret_key
DATABASE_URL=your_database_connection_string
GEMINI_API_KEY=your_gemini_api_key
```

Configure your MySQL or PostgreSQL database before starting the application.

### 7. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## Machine Learning Workflow

1. Collect student academic information.
2. Calculate internal assessment marks.
3. Process attendance, internal marks, and CGPA.
4. Pass the input features to the trained Random Forest model.
5. Generate PASS/FAIL predictions.
6. Identify students requiring academic attention.

## Project Objective

The primary objective is to move from reactive academic evaluation to proactive academic intervention by identifying students who may need additional support.

## Future Enhancements

- More advanced interactive 3D learning simulations.
- Expanded academic performance analytics.
- Additional intelligent learning features.
- Improved prediction models using larger real-world datasets.

## Developer

**O. Sai Rushikesh Reddy**

B.Tech – Computer Science and Engineering (AI & ML)

Interests: Artificial Intelligence, Machine Learning, Data Science, and Full-Stack Development.

---

If you find this project interesting, consider giving the repository a ⭐.