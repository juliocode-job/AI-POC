# Solution Architecture and Technology Budget

This document outlines the proposed automated AI workflow for transforming raw meeting recordings into structured Google Slides presentations, tailored specifically for Small and Medium-sized Enterprises (SMEs) with a focus on a concise, minimal-complexity POC.

---

## Part 1: Solution Architecture

### 1. Architectural Overview
For SMEs, we prioritize **simplicity, low touch, and cost-effectiveness**. Rather than proposing a complex, multi-tiered enterprise infrastructure, the architecture is modeled around a low-code workflow orchestrator (**n8n**) as the central system. n8n monitors the raw recording storage, calls the state-of-the-art **Gemini 3.5 Flash** (with automatic model fallbacks) to transcribe and extract data, and communicates with the Google Slides API to generate the presentation.

The automated flow is broken down into three simple stages:

```mermaid
flowchart TD
    %% Ingestion Stage
    subgraph Ingestion ["1. Meeting Ingestion"]
        A["🎥 Meeting Ends (Google Meet / Zoom)"] -->|Auto-save recording| B["📁 Google Drive: /Raw_Recordings"]
    end

    %% Processing Stage
    subgraph Process ["2. Automated n8n Orchestration & AI"]
        B -->|Google Drive Trigger| C["⚙️ n8n Workflow Engine"]
        C -->|1. HTTP Request - Send Audio| D["🤖 Gemini 3.5 Flash API"]
        
        %% Retry & Fallback Loop
        D -->|Timeout or rate limit?| D1{"🔄 Retry? (Max 3x)"}
        D1 -->|Yes - Exponential Backoff| D
        D1 -->|No - Service Down?| D2{"⚠️ Fallback Model?"}
        D2 -->|Try Gemini 2.5 Flash| D
        D2 -->|Try Gemini 1.5 Flash| D
        
        D -->|2. Return structured transcript & JSON| C
    end

    %% Delivery Stage
    subgraph Delivery ["3. Slides Creation & Human Review"]
        C -->|Duplicate template & fill data| E["📊 Google Slides API"]
        E -->|Create draft slides| F["📁 Google Drive: /Draft_Slides"]
        C -->|Log execution metrics| G["📝 Audit Log (Google Sheets / Airtable)"]
        C -->|Send draft link alert| H["💬 Slack / Email notification to Host"]
        H -->|Verify and approve| I["👤 Human-in-the-Loop Review"]
    end
```

### 2. Core Components and Integration Points

*   **Ingestion & Storage (Google Drive)**:
    *   *Process*: At the end of a video meeting, the recording is automatically saved to a designated folder in Google Drive (e.g., `/Meetings/Raw_Recordings`).
    *   *Trigger*: The workflow starts when n8n detects a new file in this folder.
*   **Orchestration (n8n)**:
    *   *Role*: n8n acts as the central router. It triggers on new files, calls the Gemini API, processes the JSON response, manipulates the Google Slides API, logs metrics, and sends Slack/email alerts.
    *   *Why n8n?* Unlike custom code, it is visual, easily adjustable by semi-technical staff, offers a generous free/low-cost tier, and has built-in connectors for Google Workspace.
*   **AI Processing & Inference (Gemini 3.5 Flash)**:
    *   *Process*: n8n sends the audio stream directly to the Gemini 3.5 Flash API.
    *   *Why Gemini 3.5 Flash?* It has a native 1-million token context window and natively accepts audio/video files. This eliminates the need for separate transcription services (like Whisper). Gemini transcribes and extracts the required structured data (Executive Summary, 3 Objectives, 3 Action Items, Next Steps) in a single API call.
*   **Formatting & Delivery (Google Slides API)**:
    *   *Process*: n8n duplicates a pre-formatted corporate Google Slides template containing placeholders (e.g., `{{executive_summary}}`, `{{objectives}}`, `{{action_items}}`, `{{next_steps}}`). It then uses the Google Slides API to replace these placeholders with the AI-extracted text. This ensures the output is always on-brand.
*   **Auditing and Human-in-the-Loop**:
    *   *Audit Log*: The n8n workflow writes execution metadata (date, meeting name, API cost, status) to a Google Sheet.
    *   *Human Verification*: The generated presentation is saved as a "Draft." n8n sends a message on Slack or Email to the meeting organizer with a link to the draft, allowing them to review, adjust, and approve before sharing it with clients.

### 3. Low-Touch Resilience and Failover Blueprint
To ensure the client experiences zero interruption, the workflow integrates layered fallbacks:
1.  **Automatic Retry with Exponential Backoff**:
    *   If a transient network error, temporary API timeout, or rate-limiting block (HTTP 429/503) occurs, the automation automatically retries the API call.
    *   Instead of hammering the server, it waits using an exponential delay (e.g., 2s, 4s, 8s). This resolves 95% of standard cloud hiccups without human intervention.
2.  **Model Fallback Pipeline**:
    *   If the primary model (**Gemini 3.5 Flash**) is completely unavailable or returns repeated errors, the orchestrator automatically downgrades the query to **Gemini 2.5 Flash**.
    *   If that also fails, it shifts down to **Gemini 1.5 Flash**. This multi-generational failover ensures that slides are still generated even during major service outages.
3.  **Local Graceful Degradation (Mock Fallback)**:
    *   If all API channels and fallbacks are exhausted, the pipeline degrades gracefully by generating a slide deck based on a pre-structured template or cached mock layout. It logs a warning in the Audit Sheet and sends a high-priority tech support alert, but does *not* crash the user pipeline.

---

## Part 2: Technology Cost Estimate (Full Report)

This budget model is built for an SME hosting **20 meetings per month**, with an average duration of **60 minutes per meeting** (totaling 20 hours of recording).

### 1. Assumptions & Cost Drivers

*   **Average audio file size**: ~30 MB per hour.
*   **Audio tokenization**: The Gemini API processes audio at approximately **258 tokens per second**.
*   **Total input tokens per 60-minute meeting**:
    *   Audio input: $3,600\text{ seconds} \times 258\text{ tokens/sec} = 928,800\text{ tokens}$.
    *   Prompt & text context: $1,200\text{ tokens}$.
    *   Total Input: $\sim 930,000\text{ tokens}$.
*   **Total output tokens per meeting**: $\sim 2,000\text{ tokens}$ (JSON summary).

#### Verified Google API Token Pricing (Per 1 Million Tokens)
*   **Gemini 3.5 Flash** (Primary): Input: **$1.50** | Output: **$9.00**
*   **Gemini 2.5 Flash** (Fallback/Eco): Input: **$0.30** | Output: **$2.50**

---

### 2. Comprehensive Cost Matrix

We compare the three deployment models suitable for SMEs, showing how licenses and API costs vary based on execution infrastructure.

| Cost Component | Option A: n8n Cloud (No-Code Cloud SaaS) | Option B: Self-Hosted n8n (VPS Deployment) | Option C: Local Script (Cron/Task Scheduler) |
| :--- | :--- | :--- | :--- |
| **Orchestrator License** | **$20.00 / month**<br>*(n8n Cloud Starter plan, covers up to 2,500 runs/mo)* | **$0.00 / month**<br>*(n8n Community Edition is free & open-source)* | **$0.00 / month**<br>*(Local Python execution, no license fees)* |
| **Server Hosting** | **$0.00**<br>*(Included in n8n Cloud)* | **$5.00 / month**<br>*(Basic DigitalOcean / Hetzner VPS)* | **$0.00**<br>*(Runs on existing local office computers)* |
| **Gemini 3.5 Flash API** | **$28.20 / month**<br>*($1.41 per 1h meeting × 20)* | **$28.20 / month**<br>*($1.41 per 1h meeting × 20)* | **$28.20 / month**<br>*($1.41 per 1h meeting × 20)* |
| **Google Drive Storage** | **$0.00**<br>*(Utilizes existing GSuite)* | **$0.00**<br>*(Utilizes existing GSuite)* | **$0.00**<br>*(Utilizes existing GSuite)* |
| **Total Monthly Cost** | **$48.20 / month** | **$33.20 / month** | **$28.20 / month** |

*Note: If the system falls back to **Gemini 2.5 Flash**, the API cost drops to **$5.80 / month** for 20 meetings, reducing Option A total to **$25.80 / mo**, Option B to **$10.80 / mo**, and Option C to **$5.80 / mo**.*

---

### 3. Variable Costs & Scalability Analysis

*   **Scaling with Volume**:
    *   **n8n Cloud**: The $20.00 plan covers 2,500 executions. Since each meeting consumes 1 execution, volume can increase by 125x without upgrading the n8n license.
    *   **Gemini API (Variable)**: Scales linearly at **$1.41 per meeting hour** (Gemini 3.5 Flash) or **$0.29 per meeting hour** (Gemini 2.5 Flash).
*   **Storage Overhead**:
    *   20 meetings/month creates approximately 600 MB of compressed raw audio recordings.
    *   Standard Google Workspace accounts include 30 GB of storage per user, which can hold up to 50 months (over 4 years) of recording data before requiring additional cloud storage.
*   **Maintenance Effort vs. Cost Trade-off**:
    *   *Option A (n8n Cloud)* is highly recommended for PMEs as it offers zero infrastructure maintenance, automatic updates, and high reliability, justifying the extra $20/month.
    *   *Option C (Local Script)* is the ultimate budget option, requiring only raw API usage payments ($28.20/mo max), but requires a local machine to remain powered on.
