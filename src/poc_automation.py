import os
import json
import argparse
import time
from dotenv import load_dotenv

# Try importing pptx and google.generativeai, handle errors gracefully for portable run
try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
except ImportError:
    print("Error: 'python-pptx' library is missing. Install it using: pip install python-pptx")
    Presentation = None

try:
    import google.generativeai as genai
except ImportError:
    print("Warning: 'google-generativeai' library is missing. API mode will be disabled unless installed.")
    genai = None

# Load environment variables
load_dotenv()

# Pre-defined Mock Data in case API is not configured or fails
MOCK_SUMMARY_DATA = {
    "executive_summary": (
        "The team met to establish a strategy for introducing AI into retail operations. "
        "The primary focus is to improve stock management and reduce customer response times. "
        "They plan to implement a predictive inventory forecasting system and deploy an AI chatbot for customer service, "
        "aiming to keep costs under $300/month during the pilot phase."
    ),
    "objectives": [
        "Implement a predictive inventory forecasting system to reduce stockouts by 20% by the end of Q3.",
        "Launch an AI chatbot for customer service on the website/WhatsApp to handle 40% of basic inquiries.",
        "Design and complete a training program for in-store staff on using the new AI tools by the end of next month."
    ],
    "action_items": [
        {"task": "Research and shortlist predictive inventory AI software vendors.", "assignee": "David (Inventory Lead)", "due_date": "July 17th"},
        {"task": "Draft chatbot dialogue flow and research suitable low-cost platforms (e.g. Landbot, ManyChat).", "assignee": "Emily (CX Lead)", "due_date": "July 17th"},
        {"task": "Co-develop the initial draft of the staff training program.", "assignee": "Emily & David", "due_date": "August 5th"}
    ],
    "next_steps": [
        "David and Emily to submit their research shortlists to Sarah by July 17th.",
        "Sarah to review candidate platforms and budget options.",
        "Team meeting scheduled for July 20th to finalize vendor choices and launch pilot phase."
    ]
}

def analyze_transcript_with_gemini(transcript_text, api_key):
    """
    Sends the transcript text to the Gemini API and retrieves a structured JSON summary.
    Includes automatic retry with exponential backoff and model fallback.
    """
    if not genai:
        print("[-] google-generativeai package not installed. Falling back to Mock Data.")
        return MOCK_SUMMARY_DATA

    models = ["gemini-3.5-flash", "gemini-2.5-flash", "gemini-1.5-flash"]
    max_retries = 3
    base_delay = 2  # seconds

    prompt = f"""
    Analyze the following retail meeting transcript and extract:
    1. An executive summary (max 3 sentences).
    2. Exactly 3 main objectives established in the meeting.
    3. Exactly 3 actionable items, including task description, assignee name, and due date.
    4. Key next steps.

    You must return the response strictly as a JSON object with the following structure:
    {{
        "executive_summary": "string",
        "objectives": ["objective 1", "objective 2", "objective 3"],
        "action_items": [
            {{"task": "task 1", "assignee": "name", "due_date": "date"}},
            {{"task": "task 2", "assignee": "name", "due_date": "date"}},
            {{"task": "task 3", "assignee": "name", "due_date": "date"}}
        ],
        "next_steps": ["step 1", "step 2", "step 3"]
    }}

    Do not wrap the response in markdown code blocks. Return raw JSON.

    Transcript:
    {transcript_text}
    """

    for model_name in models:
        print(f"[+] Attempting analysis with model: {model_name}")
        for attempt in range(max_retries):
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel(model_name)
                
                print(f"[~] Call attempt {attempt + 1} of {max_retries} for {model_name}...")
                response = model.generate_content(
                    prompt,
                    generation_config={"response_mime_type": "application/json"}
                )
                
                # Parse output JSON
                data = json.loads(response.text.strip())
                print(f"[+] Successfully received structured analysis from Gemini ({model_name}).")
                return data

            except Exception as e:
                print(f"[-] Error on attempt {attempt + 1} for model {model_name}: {e}")
                if attempt < max_retries - 1:
                    sleep_time = base_delay * (2 ** attempt)
                    print(f"[i] Retrying in {sleep_time} seconds (Exponential Backoff)...")
                    time.sleep(sleep_time)
                else:
                    print(f"[-] All retries failed for model {model_name}.")
                    break  # Move to fallback model

    # If all models and retries fail, fall back to Mock Data to prevent crashes
    print("[-] All configured Gemini models and retries failed. Falling back to Mock Data.")
    return MOCK_SUMMARY_DATA

def create_presentation(data, output_path="data/meeting_summary.pptx"):
    """
    Generates a beautifully structured PowerPoint presentation using python-pptx.
    """
    if not Presentation:
        print("[-] Cannot generate presentation file. 'python-pptx' is not installed.")
        return False
    
    prs = Presentation()
    
    # Configure Slide Dimensions to 16:9 widescreen
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Design Theme Colors (Elegant Dark Blue/Slate Theme for Business)
    COLOR_BG = RGBColor(15, 23, 42)      # Slate 900 (Dark Slate Blue)
    COLOR_CARD = RGBColor(30, 41, 59)    # Slate 800 (Card background)
    COLOR_TEXT = RGBColor(241, 245, 249) # Slate 100 (Primary Text)
    COLOR_MUTED = RGBColor(148, 163, 184) # Slate 400 (Secondary Text)
    COLOR_ACCENT = RGBColor(56, 189, 248) # Sky 400 (Accent Cyan)

    def apply_dark_background(slide):
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = COLOR_BG

    def add_title(slide, text):
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(1.0))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_bottom = tf.margin_right = 0
        
        p = tf.paragraphs[0]
        p.text = text.upper()
        p.font.name = "Arial"
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = COLOR_ACCENT
        return title_box

    # --- SLIDE 1: TITLE & EXECUTIVE SUMMARY ---
    slide_layout = prs.slide_layouts[6] # Blank layout
    slide1 = prs.slides.add_slide(slide_layout)
    apply_dark_background(slide1)
    
    # Main Header
    main_title_box = slide1.shapes.add_textbox(Inches(0.8), Inches(1.2), Inches(11.7), Inches(1.5))
    tf1 = main_title_box.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = "MEETING ANALYSIS"
    p1.font.name = "Arial"
    p1.font.size = Pt(36)
    p1.font.bold = True
    p1.font.color.rgb = COLOR_ACCENT
    
    p1_sub = tf1.add_paragraph()
    p1_sub.text = "Retail AI Implementation Strategy"
    p1_sub.font.name = "Arial"
    p1_sub.font.size = Pt(20)
    p1_sub.font.color.rgb = COLOR_MUTED
    p1_sub.space_before = Pt(8)
    
    # Executive Summary Box
    summary_box = slide1.shapes.add_textbox(Inches(0.8), Inches(3.2), Inches(11.7), Inches(3.0))
    tf_summary = summary_box.text_frame
    tf_summary.word_wrap = True
    
    p_sum_hdr = tf_summary.paragraphs[0]
    p_sum_hdr.text = "EXECUTIVE SUMMARY"
    p_sum_hdr.font.name = "Arial"
    p_sum_hdr.font.size = Pt(16)
    p_sum_hdr.font.bold = True
    p_sum_hdr.font.color.rgb = COLOR_ACCENT
    p_sum_hdr.space_after = Pt(12)
    
    p_sum_body = tf_summary.add_paragraph()
    p_sum_body.text = data.get("executive_summary", "")
    p_sum_body.font.name = "Arial"
    p_sum_body.font.size = Pt(16)
    p_sum_body.font.color.rgb = COLOR_TEXT
    p_sum_body.line_spacing = 1.3

    # --- SLIDE 2: 3 MAIN OBJECTIVES ---
    slide2 = prs.slides.add_slide(slide_layout)
    apply_dark_background(slide2)
    add_title(slide2, "Key Strategic Objectives")
    
    # Columns for 3 objectives
    col_width = Inches(3.6)
    col_gap = Inches(0.4)
    start_left = Inches(0.8)
    top_pos = Inches(2.2)
    height = Inches(4.2)
    
    objectives = data.get("objectives", [])[:3]
    for i, obj in enumerate(objectives):
        left_pos = start_left + i * (col_width + col_gap)
        
        # Background card
        shape = slide2.shapes.add_shape(
            1, # Rectangle
            left_pos, top_pos, col_width, height
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = COLOR_CARD
        shape.line.color.rgb = COLOR_ACCENT
        shape.line.width = Pt(1)
        
        # Text inside card
        tf = shape.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.4)
        tf.margin_left = tf.margin_right = Inches(0.3)
        
        p_num = tf.paragraphs[0]
        p_num.text = f"0{i+1}"
        p_num.font.name = "Arial"
        p_num.font.size = Pt(28)
        p_num.font.bold = True
        p_num.font.color.rgb = COLOR_ACCENT
        p_num.space_after = Pt(14)
        
        p_text = tf.add_paragraph()
        p_text.text = obj
        p_text.font.name = "Arial"
        p_text.font.size = Pt(14)
        p_text.font.color.rgb = COLOR_TEXT
        p_text.line_spacing = 1.2

    # --- SLIDE 3: ACTION ITEMS ---
    slide3 = prs.slides.add_slide(slide_layout)
    apply_dark_background(slide3)
    add_title(slide3, "Actionable Deliverables")
    
    action_items = data.get("action_items", [])[:3]
    for i, item in enumerate(action_items):
        item_top = Inches(2.0 + i * 1.5)
        
        # Action Item Row Container
        shape = slide3.shapes.add_shape(
            1, Inches(0.8), item_top, Inches(11.7), Inches(1.2)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = COLOR_CARD
        shape.line.fill.background() # No border
        
        tf = shape.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.4)
        tf.margin_top = Inches(0.2)
        
        p_task = tf.paragraphs[0]
        p_task.text = f"Task: {item.get('task', '')}"
        p_task.font.name = "Arial"
        p_task.font.size = Pt(14)
        p_task.font.bold = True
        p_task.font.color.rgb = COLOR_TEXT
        
        p_details = tf.add_paragraph()
        p_details.text = f"Assignee: {item.get('assignee', 'N/A')}   |   Due Date: {item.get('due_date', 'N/A')}"
        p_details.font.name = "Arial"
        p_details.font.size = Pt(12)
        p_details.font.color.rgb = COLOR_ACCENT
        p_details.space_before = Pt(6)

    # --- SLIDE 4: NEXT STEPS ---
    slide4 = prs.slides.add_slide(slide_layout)
    apply_dark_background(slide4)
    add_title(slide4, "Immediate Next Steps")
    
    steps_box = slide4.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.7), Inches(4.5))
    tf_steps = steps_box.text_frame
    tf_steps.word_wrap = True
    
    next_steps = data.get("next_steps", [])
    for i, step in enumerate(next_steps):
        p = tf_steps.paragraphs[0] if i == 0 else tf_steps.add_paragraph()
        p.text = f"•   {step}"
        p.font.name = "Arial"
        p.font.size = Pt(16)
        p.font.color.rgb = COLOR_TEXT
        p.space_after = Pt(18)
        p.line_spacing = 1.2
        
    prs.save(output_path)
    print(f"[+] Presentation saved successfully as '{output_path}'.")
    return True

def main():
    parser = argparse.ArgumentParser(description="AI Retail Meeting Automation Tool (POC)")
    parser.add_argument(
        "--transcript", 
        type=str, 
        default="data/synthetic_retail_ai_transcript.txt", 
        help="Path to the transcript text file"
    )
    parser.add_argument(
        "--output", 
        type=str, 
        default="data/meeting_summary.pptx", 
        help="Output path for the generated presentation"
    )
    args = parser.parse_args()

    # Determine if API Key is present
    api_key = os.getenv("GEMINI_API_KEY")
    
    # Read the transcript content
    if os.path.exists(args.transcript):
        print(f"[+] Reading transcript from '{args.transcript}'...")
        with open(args.transcript, "r", encoding="utf-8") as f:
            transcript_content = f.read()
    else:
        print(f"[-] Transcript file '{args.transcript}' not found. Simulating with default transcript.")
        transcript_content = None

    # Process and analyze transcript
    if api_key and transcript_content:
        data = analyze_transcript_with_gemini(transcript_content, api_key)
    else:
        if not api_key:
            print("[-] GEMINI_API_KEY environment variable not found in .env or system environment.")
        print("[*] Running in Mock/Simulated Mode using built-in synthetic results.")
        data = MOCK_SUMMARY_DATA

    # Generate slides
    if Presentation:
        create_presentation(data, args.output)
    else:
        print("\n[-] Missing python-pptx! Could not generate the PowerPoint file.")
        print("Please run: pip install python-pptx")
        print("\nExtracted Data:")
        print(json.dumps(data, indent=2))

if __name__ == "__main__":
    main()
