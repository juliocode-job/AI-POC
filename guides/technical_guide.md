# Technical Guide: System Architecture, Setup, and Resilience

This guide provides technical specifications, setup steps, and implementation details for the developer and IT team maintaining the meeting slide automation system.

---

## 1. Project Directory Structure
To keep the codebase clean and ready for GitHub deployment, organize the files as follows:
```text
AI-Poc/
│
├── data/                        # Project assets and workflow exports
│   ├── synthetic_retail_ai_transcript.txt  # Official transcript for reference
│   └── n8n_workflow_export.json # n8n visual workflow export (JSON)
│
├── guides/                      # Double-Audience documentation guides
│   ├── user_guide.md            # Non-technical end-user manual
│   └── technical_guide.md       # Technical deployment & API specs (this file)
│
├── architecture_and_budget.md   # System architecture blueprint & monthly costs
└── README.md                    # Repository overview and quick start
```

---

## 2. API Model, Transcription Mechanics & Prompt Design
The system uses the **Gemini 3.5 Flash API** for core processing. 

### 1. Generating Transcripts with Timestamps from Raw Audio
Because **Gemini 3.5 Flash is a native multimodal model**, it processes audio files directly without needing an external speech-to-text service (like Whisper). It maps temporal voice waves to text, allowing it to generate timestamps. 

To output the transcript in the exact style requested (metadata header followed by `[MM:SS] Speaker:` tags), the system sends the raw audio file to Gemini with the following **System Instructions & Prompt** inside the first HTTP Request node (`Gemini - Generate Timed Transcript`):

```text
System Instruction:
You are an expert, high-accuracy meeting transcriber. You process audio recordings and output highly structured transcriptions with precise temporal markers.

Prompt:
Analyze the provided meeting recording and generate a formatted transcript matching this exact style:

1. METADATA HEADER (at the top):
Synthetic Transcript - [Topic/Title of the Call]
Company: [Detected Company Name]
Industry: [Detected Industry Sectors]
Meeting Length: [Approximate duration of the recording]
Participants:
- Name (Role/Title, Company Name)

2. TIMED TRANSCRIPT BODY:
For every speaker block, extract the start time from the audio timeline and format the turn exactly like this:
[MM:SS] Speaker Name:
[Speech content]

Do not omit any participants or speech. Keep the output clean and professional.
```

### 2. Structured Summarization (JSON Outputs)
Once the transcript is generated, n8n queries Gemini 3.5 Flash using **Structured Outputs** (`responseMimeType: "application/json"`) inside the node `Gemini - Extract Slide JSON`. The prompt enforces the retrieval of the Executive Summary, Objectives, Action Items, and Next Steps in a strict JSON format so the downstream Google Slides API can map the texts directly to slide shapes.

---

## 3. Layered Resilience & Fallback Logic
To minimize runtime crashes and guarantee "low-touch" reliability, the n8n workflow implements a three-layer failover mechanism:

```
[Gemini 3.5 Flash Call] ──(Error / Timeout?)──> [Exponential Backoff Retry]
                                                          │
                                               (3 failed attempts?)
                                                          ▼
                                               [Fallback to 2.5 Flash]
                                                          │
                                               (3 failed attempts?)
                                                          ▼
                                               [Fallback to 1.5 Flash]
                                                          │
                                                (All models failed?)
                                                          ▼
                                              [Graceful Mock Fallback]
```

1.  **Automatic Retry with Exponential Backoff**:
    *   Transient errors (network timeouts, HTTP 429 rate-limiting, Google server glitches) trigger an automatic retry.
    *   The n8n HTTP Request node is configured to pause before retrying, scaling the wait time progressively (2s, 4s, 8s).
2.  **Multi-Model Failover Pipeline**:
    *   If **Gemini 3.5 Flash** experiences a major outage and fails all retries, the workflow routes the query to a fallback HTTP Request node targeting **Gemini 2.5 Flash**, and then to **Gemini 1.5 Flash**.
3.  **Local Graceful Degradation (Mock Fallback)**:
    *   If all API connections fail, the workflow routes to an error branch that outputs slides based on cached mock data, preventing a pipeline crash while logging a high-priority warning for the technical team.

---

## 4. Setup & n8n Workflow Import

### Prerequisites
*   An active **n8n** instance (n8n Cloud or Self-Hosted VPS).
*   Google Gemini API Key (obtained from [Google AI Studio](https://aistudio.google.com/)).
*   Google Workspace Account (with Drive and Slides access).

### Deployment Steps
1.  **Import the Workflow**:
    *   Open your n8n workspace, create a new workflow, and import the **`data/n8n_workflow_export.json`** file (`Ctrl+I`).
2.  **Set Up API Credentials**:
    *   In n8n, go to **Credentials** and add your **Google Gemini API Key** as a global environment variable (`GEMINI_API_KEY`) or configure it directly in the HTTP nodes.
    *   Authenticate the **Google Drive**, **Google Slides**, and **Slack** nodes with your corporate accounts (OAuth2 authentication).
3.  **Define Folder & Template IDs**:
    *   In the *Google Drive Trigger* node, replace the folder ID placeholder with your actual `/Raw_Recordings` folder ID.
    *   In the *Duplicate Slides Template* node, insert your Google Slides template file ID and parent folder ID (`/Draft_Slides`).
4.  **Test the Pipeline**:
    *   Drop a raw meeting audio file into the Google Drive raw recordings folder.
    *   Verify in n8n that the execution triggers, generates the transcript, saves the `.txt` file, populates the slides, and sends a Slack alert containing the draft link.

---

## 5. Monitoring & Auditing Recommendations
1.  **Workflow Logs**: Run n8n with active execution logging. In case of issues, you can inspect the exact payload sent to and received from the Gemini HTTP endpoints.
2.  **Centralized Audit Sheet**: The workflow is configured to append execution metrics to a Google Sheet (`Append Sheet Log` node). Ensure the sheet is locked for write access only by n8n.
3.  **Slack Outage Alerts**: If the system triggers the fallback branch entirely (e.g., all models fail), the **Slack Tech Alert (Failure)** node fires immediately to alert the system administrator.
