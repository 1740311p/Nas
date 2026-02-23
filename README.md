# Resume Analyzer - Farzan Fan Andish Farda

Intelligent resume analysis and job matching platform powered by DeepSeek LLM for **Farzan Fan Andish Farda** (فرزان فن‌اندیش فردا).

## Features

- **AI-Enhanced Job Descriptions** -- Create job positions and let AI expand them with comprehensive skill requirements, industry competencies, and structured role definitions
- **PDF Resume Extraction** -- Upload PDF resumes with drag-and-drop; AI parses them into structured data (education, experience, skills, certifications, etc.)
- **Semantic Matching Analysis** -- Deep candidate-job matching that understands transferable skills, conceptual alignment, and growth potential (not keyword counting)
- **Scoring & Recommendation** -- Compatibility scores (0-100) for technical skills, experience, and cultural fit with PROCEED/MAYBE/REJECT recommendations
- **Interview Question Generation** -- Tailored technical, behavioral, and situational questions with evaluation rubrics (for candidates scoring 60%+)
- **PDF Report Export** -- Export complete analysis reports as PDF
- **Company Context Integration** -- All analyses factor in Farzan Fan Andish's specific industry, values, culture, and university partnership
- **Previous Analyses Tracking** -- View and manage all past analyses per job position from the dashboard

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python / Flask 3.1 |
| Frontend | HTML, CSS, JavaScript (vanilla) |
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

- **Tailscale**: Install Tailscale on both machines, then access via the Tailscale IP address
- **ngrok**: Run `ngrok http 5000` and use the generated public URL

## Usage Workflow

1. **Create a Job Position** -- Go to Job Positions, click "+ New Position", enter the title and basic description
2. **Enhance with AI** -- Click "Enhance with AI" to have DeepSeek expand the job description with comprehensive requirements
3. **Review & Activate** -- Review the enhanced description and click "Approve & Activate"
4. **Upload Resume** -- Navigate to the active position and upload a candidate's PDF resume
5. **Run Analysis** -- Click "Run Analysis" for a semantic matching evaluation with detailed scores
6. **Generate Questions** -- If the candidate scores above 60%, generate tailored interview questions
7. **Export Report** -- Download the full analysis as a PDF report
8. **Track Progress** -- View all analyses from the dashboard or per-position analysis pages

## Project Structure

```
Nas/
├── app.py                    # Flask application & routes (15 API endpoints)
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
├── data/
│   ├── company_context.json  # Farzan Fan Andish company profile (scraped)
│   ├── jobs.json             # Saved job positions (auto-created)
│   └── analyses.json         # Saved analysis results (auto-created)
├── services/
│   ├── __init__.py           # Package init
│   ├── llm_service.py        # DeepSeek API integration with error handling
│   ├── pdf_service.py        # PDF text extraction & LLM-based parsing
│   ├── pdf_export.py         # PDF report generation with Unicode support
│   └── data_store.py         # JSON data persistence (CRUD operations)
├── static/
│   ├── css/style.css         # Application styles (responsive, animations)
│   └── js/app.js             # Shared frontend utilities (toast, modal)
├── templates/
│   ├── base.html             # Base template with nav & layout
│   ├── index.html            # Dashboard with stats and recent analyses
│   ├── jobs.html             # Job position management
│   ├── analyze.html          # Resume upload, analysis, & previous analyses
│   └── results.html          # Full analysis results with candidate profile
└── uploads/                  # Temporary PDF upload directory
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/jobs` | List all job positions |
| GET | `/api/jobs/<id>` | Get a specific job |
| POST | `/api/jobs` | Create a new position |
| POST | `/api/jobs/<id>/enhance` | Enhance job description with AI |
| POST | `/api/jobs/<id>/finalize` | Activate a job position |
| DELETE | `/api/jobs/<id>` | Delete a job position |
| POST | `/api/upload-resume` | Upload and parse a PDF resume |
| POST | `/api/analyze` | Run matching analysis |
| POST | `/api/interview-questions` | Generate interview questions |
| GET | `/api/analyses` | List all analyses (filter by `?job_id=`) |
| GET | `/api/analyses/<id>` | Get a specific analysis |
| DELETE | `/api/analyses/<id>` | Delete an analysis |
| GET | `/api/export/<id>` | Export analysis report as PDF |
| GET | `/api/company-context` | View company context data |
| GET | `/api/stats` | Dashboard statistics |

## Company Context

The application includes a comprehensive company profile for Farzan Fan Andish Farda, compiled from the company website and public sources. This context is used in all LLM prompts to ensure analyses are relevant to the company's specific industry, technical domains, and culture. Key information includes:

- **Industry**: Electrical engineering, power systems, control & instrumentation, industrial automation
- **Services**: Engineering, design & manufacturing, installation & commissioning, control engineering, plant operation
- **Technical Domains**: PLC/DCS, SCADA, HMI, power electronics, inverters, motor control, and more
- **Industries Served**: Oil & gas, petrochemical, steel, cement, mining, water treatment
- **University Partnership**: Factory at Amirkabir University of Technology Science & Technology Park

## Configuration

All configuration is managed through the `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `DEEPSEEK_API_KEY` | (required) | Your DeepSeek API key |
| `DEEPSEEK_BASE_URL` | `https://api.deepseek.com/v1` | DeepSeek API base URL |
| `FLASK_SECRET_KEY` | `dev-secret-key-...` | Flask session secret key |
| `FLASK_DEBUG` | `True` | Enable Flask debug mode |
| `FLASK_HOST` | `0.0.0.0` | Server bind address |
| `FLASK_PORT` | `5000` | Server port |
| `MAX_UPLOAD_SIZE_MB` | `16` | Maximum PDF upload size |

## Running in Cursor

1. Open the `Nas` folder in Cursor
2. Open the integrated terminal
3. Create a virtual environment: `python -m venv venv`
4. Activate it: `source venv/bin/activate` (or `venv\Scripts\activate` on Windows)
5. Install dependencies: `pip install -r requirements.txt`
6. Copy and configure `.env`: `cp .env.example .env` then edit with your API key
7. Run the app: `python app.py`
8. Click the localhost URL in the terminal to open in your browser
