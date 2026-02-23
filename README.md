# Resume Analyzer - Farzan Fan Andish Farda

Intelligent resume analysis and job matching platform powered by DeepSeek LLM for **Farzan Fan Andish Farda** (فرزان فن‌اندیش فردا).

## Features

- **AI-Enhanced Job Descriptions** — Create job positions and let AI expand them with comprehensive skill requirements, industry competencies, and structured role definitions
- **PDF Resume Extraction** — Upload PDF resumes with drag-and-drop; AI parses them into structured data (education, experience, skills, certifications, etc.)
- **Semantic Matching Analysis** — Deep candidate-job matching that understands transferable skills, conceptual alignment, and growth potential (not keyword counting)
- **Scoring & Recommendation** — Compatibility scores (0–100) for technical skills, experience, and cultural fit with PROCEED/MAYBE/REJECT recommendations
- **Interview Question Generation** — Tailored technical, behavioral, and situational questions with evaluation rubrics
- **PDF Report Export** — Export complete analysis reports as PDF
- **Company Context Integration** — All analyses factor in Farzan Fan Andish's specific industry, values, and culture

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python / Flask |
| Frontend | HTML, CSS, JavaScript |
| Data Storage | JSON files |
| PDF Processing | pdfplumber |
| LLM | DeepSeek API |
| PDF Export | fpdf2 |
| Config | python-dotenv |

## Setup

### 1. Clone and install dependencies

```bash
cd Nas
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and add your DeepSeek API key:

```
DEEPSEEK_API_KEY=your_actual_api_key_here
```

Get your API key from [DeepSeek Platform](https://platform.deepseek.com/).

### 3. Run the application

```bash
python app.py
```

The server starts at `http://0.0.0.0:5000`.

## Accessing the Application

### From the same machine
Open `http://localhost:5000` in your browser.

### From other devices on the local network
1. Find your machine's IP address:
   - **Linux/Mac**: `hostname -I` or `ifconfig`
   - **Windows**: `ipconfig`
2. Open `http://<your-ip>:5000` from any device on the same network.

### Remote access (optional)
For access outside your local network:
- **Tailscale**: Install Tailscale on both machines, then access via the Tailscale IP
- **ngrok**: Run `ngrok http 5000` and use the generated public URL

## Usage Workflow

1. **Create a Job Position** — Go to Job Positions, click "+ New Position", enter the title and basic description
2. **Enhance with AI** — Click "Enhance with AI" to have DeepSeek expand the job description with comprehensive requirements
3. **Review & Activate** — Review the enhanced description and click "Approve & Activate"
4. **Upload Resume** — Navigate to the active position and upload a candidate's PDF resume
5. **Run Analysis** — Click "Run Analysis" for a semantic matching evaluation with detailed scores
6. **Generate Questions** — If the candidate scores above 60%, generate tailored interview questions
7. **Export Report** — Download the full analysis as a PDF report

## Project Structure

```
Nas/
├── app.py                    # Flask application & routes
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
├── data/
│   ├── company_context.json  # Farzan Fan Andish company profile
│   ├── jobs.json             # Saved job positions
│   └── analyses.json         # Saved analysis results
├── services/
│   ├── llm_service.py        # DeepSeek API integration
│   ├── pdf_service.py        # PDF text extraction & parsing
│   ├── pdf_export.py         # PDF report generation
│   └── data_store.py         # JSON data persistence
├── static/
│   ├── css/style.css         # Application styles
│   └── js/app.js             # Shared frontend utilities
├── templates/
│   ├── base.html             # Base template with nav & layout
│   ├── index.html            # Dashboard
│   ├── jobs.html             # Job position management
│   ├── analyze.html          # Resume upload & analysis
│   └── results.html          # Saved analysis results
└── uploads/                  # Temporary PDF upload directory
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/jobs` | List all job positions |
| POST | `/api/jobs` | Create a new position |
| POST | `/api/jobs/<id>/enhance` | Enhance job description with AI |
| POST | `/api/jobs/<id>/finalize` | Activate a job position |
| DELETE | `/api/jobs/<id>` | Delete a job position |
| POST | `/api/upload-resume` | Upload and parse a PDF resume |
| POST | `/api/analyze` | Run matching analysis |
| POST | `/api/interview-questions` | Generate interview questions |
| GET | `/api/export/<id>` | Export analysis report as PDF |
| GET | `/api/company-context` | View company context data |
| GET | `/api/stats` | Dashboard statistics |
