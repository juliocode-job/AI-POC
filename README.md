# Retail AI Meeting Automation Assistant (n8n)

This repository contains the deliverables and the visual workflow export for the **AI Meeting Automation** technical assessment. The solution is designed to align with the core philosophy of **Main Street AI Advisors**: practical, low-cost, and resilient technology solutions tailored for Small and Medium Enterprises (SMEs), using **n8n** as the single orchestration engine.

---

## 🎯 Project Objective
The objective of this project is to automate the post-meeting recap process for business owners. It takes a raw meeting audio/video recording saved in Google Drive, processes it through Google Gemini AI, and automatically generates a structured draft Google Slides presentation containing:
1.  **Executive Summary** (max 3 sentences)
2.  **3 Key Strategic Objectives**
3.  **3 Actionable Deliverables** (with Assignees and Due Dates)
4.  **Immediate Next Steps**

---

## 💼 Business Context & Target Use Cases (Where to Use)
This tool is designed for Small and Medium Enterprises (SMEs) in the retail and specialty goods sectors. Since these businesses operate with lean teams, automating administrative summaries via a low-code platform ensures high alignment with minimal overhead.

Key areas where this tool should be used include:
*   **Weekly Store Management Alignment**: Run the tool on weekly syncs between store managers and operations leads to track stock levels, promotional targets, and shift plans.
*   **Vendor and Wholesale Supplier Negotiations**: Process calls with suppliers discussing product wholesale prices, shipping terms, and bulk discounts to create instant reference decks.
*   **Staff Protocol & System Training**: Summarize training calls on customer experience tools or inventory systems, creating a visual checklist for employees.

---

## 📁 Repository Structure
The repository is structured cleanly with a focus on low-code integration and documentation:

```text
AI-Poc/
│
├── data/                        # Project assets, inputs, and workflow exports
│   ├── synthetic_retail_ai_transcript.txt  # Input: Official sample retail meeting transcript
│   └── n8n_workflow_export.json # Input: Visual n8n workflow export (JSON)
│
├── guides/                      # Double-Audience documentation guides
│   ├── user_guide.md            # Non-technical guide for clients (no jargon, use cases)
│   └── technical_guide.md       # Technical guide for developers (API credentials, setup details)
│
├── architecture_and_budget.md   # Part 1 & Part 2: n8n Blueprint + SME Cost Model
└── README.md                    # Repository overview and quick start (this file)
```

---

## 🔌 How to Import & View the n8n Workflow
The automation design is modeled inside **n8n** using universal, robust HTTP Request nodes (no external plugins required). This visual workflow shows exactly how audio files are transcribed, analyzed, saved for audit logs, and routed to Slack alerts.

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
