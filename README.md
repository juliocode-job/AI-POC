# Retail AI Meeting Automation Assistant (POC)

This repository contains the deliverables and the functional Proof of Concept (POC) for the **AI Meeting Automation** technical assessment. The solution is designed to align with the core philosophy of **Main Street AI Advisors**: practical, low-cost, and resilient technology solutions tailored for Small and Medium Enterprises (SMEs).

---

## 🎯 Project Objective
The objective of this project is to automate the post-meeting recap process for business owners. It takes a raw meeting audio/video recording, processes it through Google Gemini AI, and generates a structured, styled slide deck containing:
1.  **Executive Summary** (max 3 sentences)
2.  **3 Key Strategic Objectives**
3.  **3 Actionable Deliverables** (with Assignees and Due Dates)
4.  **Immediate Next Steps**

---

## 💼 Business Context & Target Use Cases (Where to Use)
This tool is designed for Small and Medium Enterprises (SMEs) in the retail and specialty goods sectors. Since these businesses operate with lean teams, automating administrative summaries ensures high alignment with minimal overhead.

Key areas where this tool should be used include:
*   **Weekly Store Management Alignment**: Run the tool on weekly syncs between store managers and operations leads to track stock levels, promotional targets, and shift plans.
*   **Vendor and Wholesale Supplier Negotiations**: Process calls with suppliers discussing product wholesale prices, shipping terms, and bulk discounts to create instant reference decks.
*   **Staff Protocol & System Training**: Summarize training calls on customer experience tools or inventory systems, creating a visual checklist for employees.

---

## 📁 Repository Structure
To maintain a professional, production-ready standard, the repository is structured as follows:

```text
AI-Poc/
│
├── data/                        # Project assets, inputs, and workflow exports
│   ├── synthetic_retail_ai_transcript.txt  # Input: Official sample retail meeting transcript
│   ├── n8n_workflow_export.json # Input: Visual n8n workflow export (JSON)
│   └── meeting_summary.pptx     # Output: Generated presentation (after running)
│
├── guides/                      # Double-Audience documentation guides
│   ├── user_guide.md            # Non-technical guide for clients (no jargon, use cases)
│   └── technical_guide.md       # Technical guide for developers (API keys, setup details)
│
├── src/                         # Source code
│   └── poc_automation.py        # Functional Python POC script (resilient pipeline)
│
├── architecture_and_budget.md   # Part 1 & Part 2: n8n Blueprint + SME Cost Model
├── .env.example                 # Template for local environment variables
└── README.md                    # Repository overview and quick start (this file)
```

---

## 🔌 How to Import & View the n8n Workflow
The production-ready automation design is modeled inside **n8n** using universal, robust HTTP Request nodes (no external plugins required). This visual workflow shows exactly how audio files are transcribed, analyzed, saved for audit logs, and routed to Slack alerts.

### Step-by-Step Import Instructions:
1.  **Locate the export file**: The visual workflow file is saved in the repository at:
    `data/n8n_workflow_export.json`
2.  **Open n8n**: Access your n8n instance (either your n8n Cloud account or local self-hosted instance).
3.  **Create a new workflow**: In the n8n dashboard, click **"Create first workflow"** or **"Add workflow"** in the top right.
4.  **Import the JSON**:
    *   Click the **three dots** in the top-right corner of the editor canvas.
    *   Select **"Import from File"** (or press `Ctrl+I`).
    *   Select the **`data/n8n_workflow_export.json`** file from your local cloned directory.
5.  **Review the visual pipeline**: The nodes and connections will render instantly. You can inspect:
    *   *Where the process triggers*: **Google Drive Trigger** on new files.
    *   *Where the two-stage AI is called*: **Gemini - Generate Timed Transcript** and **Gemini - Extract Slide JSON** (HTTP Request nodes calling Gemini API).
    *   *Where the human review happens*: **Slack Alert (Review)** sending draft slide links to the host before final sharing.
    *   *How errors surface*: **Slack Tech Alert (Failure)** webhooks routing outage alerts to the tech team if all fallback models fail.

---

## 🚀 How to Run the Python POC Locally

The functional Python script demonstrates the exact flow of the backend logic. It reads the synthetic transcript, queries the Gemini API with backoff retries, and generates a widescreen presentation file.

### 1. Setup the Environment
Clone the repository, navigate to the folder, and create a virtual environment:
```powershell
python -m venv venv
.\venv\Scripts\activate
```

Install the required dependencies:
```powershell
pip install python-pptx google-generativeai python-dotenv
```

### 2. Configure API Credentials (Optional)
If you want to run live tests against the Gemini API:
1.  Copy `.env.example` to `.env`:
    ```powershell
    copy .env.example .env
    ```
2.  Open `.env` and add your Gemini API Key:
    ```env
    GEMINI_API_KEY=your_actual_api_key_here
    ```

*If no `.env` file is present, the script detects the missing key and automatically runs in **Mock Mode** using pre-configured retail data, validating the slide generation logic without crashing.*

### 3. Execute the Script
Run the script from the root folder:
```powershell
python src/poc_automation.py
```

### 4. Review Output
Once execution completes, check the `data/` folder:
*   The generated PowerPoint slide deck will be saved as **`data/meeting_summary.pptx`**.
*   You can open this presentation directly in PowerPoint or import it into Google Drive to open with Google Slides.
