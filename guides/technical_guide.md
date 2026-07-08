# Technical Guide: System Architecture, Setup, and Resilience

This guide provides technical specifications, setup steps, and implementation details for the developer and IT team maintaining the meeting slide automation system.

---

## 1. Project Directory Structure
To keep the codebase clean and ready for GitHub deployment, organize the files as follows:
```text
AI-Poc/
│
├── data/                        # Project assets and outputs
│   ├── synthetic_retail_ai_transcript.txt  # Sample transcript for local validation
│   ├── n8n_workflow_export.json # n8n visual workflow export (JSON)
│   └── meeting_summary.pptx     # Generated presentation
│
├── guides/                      # Double-Audience documentation guides
│   ├── user_guide.md            # Non-technical end-user manual
│   └── technical_guide.md       # Technical deployment & API specs (this file)
│
├── src/                         # Source code
│   └── poc_automation.py        # Python automation script (resilient pipeline)
│
├── architecture_and_budget.md   # System architecture blueprint & monthly costs
└── .env.example                 # Example template for environment variables
```

*Note: The script defaults to reading the input transcript from `data/synthetic_retail_ai_transcript.txt` and writes output slides to `data/meeting_summary.pptx`.*

---

## 2. API Model, Transcription Mechanics & Prompt Design
The system uses the **Gemini 3.5 Flash API** for core processing. 

### 1. Generating Transcripts with Timestamps from Raw Audio
Because **Gemini 3.5 Flash is a native multimodal model**, it processes audio files directly without needing an external speech-to-text service (like Whisper). It maps temporal voice waves to text, allowing it to generate timestamps. 

To output the transcript in the exact style requested (metadata header followed by `[MM:SS] Speaker:` tags), the system sends the raw audio file to Gemini with the following **System Instructions & Prompt**:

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
Once the transcript is generated (or read from a file like `synthetic_retail_ai_transcript.txt`), the Python script or n8n workflow queries Gemini 3.5 Flash using **Structured Outputs** (`response_mime_type="application/json"`). The prompt enforces the retrieval of the Executive Summary, Objectives, Action Items, and Next Steps in a strict JSON format so the downstream PPTX engine can map the texts directly to slide shapes.


---

## 3. Layered Resilience & Fallback Logic
To minimize runtime crashes and guarantee "low-touch" reliability, `src/poc_automation.py` implements a three-layer failover mechanism:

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
    *   The system pauses before retrying to allow the API to recover, scaling the wait time progressively: $2^n \times \text{base\_delay}$ (2s, 4s, 8s).
2.  **Multi-Model Failover Pipeline**:
    *   If **Gemini 3.5 Flash** experiences a major outage and fails all retries, the code downgrades the request to **Gemini 2.5 Flash**.
    *   If that also fails, it downshifts to **Gemini 1.5 Flash**.
3.  **Local Graceful Degradation**:
    *   If all API connections fail or no network is available, the script catches the runtime exception, prints a clear console warning, and falls back to generating the presentation using local cached mock data. This prevents pipeline crashes.

---

## 4. Local Setup & Testing

### Prerequisites
*   Python 3.11 or later
*   Google Gemini API Key (obtained from [Google AI Studio](https://aistudio.google.com/))

### Installation
1.  **Clone the repository** and navigate to the folder:
    ```powershell
    cd AI-Poc
    ```
2.  **Create a local virtual environment**:
    ```powershell
    python -m venv venv
    .\venv\Scripts\activate
    ```
3.  **Install dependencies**:
    ```powershell
    pip install python-pptx google-generativeai python-dotenv
    ```

### Environment Configuration
1.  Create a file named `.env` in the root folder.
2.  Add your Gemini API Key:
    ```env
    GEMINI_API_KEY=your_actual_api_key_here
    ```

### Verification
Run the automation script:
```powershell
python src/poc_automation.py
```
*   **If `.env` is loaded**: The script will query the Gemini API using the synthetic transcript, perform real-time extraction, and output `data/meeting_summary.pptx`.
*   **If no API key is set**: The script outputs a warning and runs in **Mock Mode**, successfully generating `data/meeting_summary.pptx` using pre-packaged data to prove the PowerPoint writer functions correctly.

---

## 5. Scaling Recommendations & Future Extensions (POC Extensions)
To scale this from a local script to a company-wide automated system without adding unnecessary complexity, the technical team can consider these future extensions:

*   **Script Scheduling (Low-Touch Local)**: 
    *   Schedule the Python script to run every hour using Windows Task Scheduler or a Linux Cron Job. This requires zero infrastructure changes and operates at $0 license cost.
*   **n8n / Low-Code Integration (Optional Cloud Migration)**:
    *   If the business demands direct Google Slides API integration (rather than importing `.pptx` files), the script logic can be ported to a low-code integration tool like **n8n**.
    *   *Trigger*: A Google Drive node triggers when a new meeting video is uploaded.
    *   *AI Node*: Call the Gemini API using the same retry/fallback logic designed in this POC.
    *   *Slides Node*: Duplicate a template Google Slides deck and batch-replace text tags (e.g., `{{executive_summary}}`) with the parsed JSON keys.
*   **Error Reporting**:
    *   For production monitoring, configure the script or n8n to send a webhook alert to Slack or Email if all fallback API models fail and the pipeline degrades to mock output.

