import os
import gradio as gr
import google.generativeai as genai
import requests
import json
import time

# Configure Gemini API
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyDKSdp5NKi1VpXG_j765axYnuGIvTj3WIA")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

def query_hf(filename, api_url, api_key):
    headers = {"Authorization": f"Bearer {api_key}"}
    with open(filename, "rb") as f:
        data = f.read()
    response = requests.post(api_url, headers=headers, data=data)
    return response.json()

def analyze_voice(audio_path, hf_key):
    if not audio_path:
        return "Barae meharbani koi audio record karein ya upload karein."
    if not hf_key:
        return "Hugging Face API Key darj karein."
        
    try:
        print("Agent 1: Deepfake Detection (Hugging Face)...")
        deepfake_url = "https://api-inference.huggingface.co/models/dima806/deepfake_audio_detection"
        df_result = query_hf(audio_path, deepfake_url, hf_key)
        
        is_deepfake = False
        fake_prob = 0
        if isinstance(df_result, list) and len(df_result) > 0 and 'label' in df_result[0]:
            for item in df_result:
                if item['label'] == 'fake':
                    fake_prob = item['score'] * 100
                    if item['score'] > 0.5:
                        is_deepfake = True
                        break
        elif isinstance(df_result, dict) and "error" in df_result:
            return f"Hugging Face Deepfake Error (Wait and try again): {df_result['error']}"
            
        print("Agent 2: Whisper ASR (Hugging Face)...")
        whisper_url = "https://api-inference.huggingface.co/models/openai/whisper-large-v3"
        asr_result = query_hf(audio_path, whisper_url, hf_key)
        
        transcript = ""
        if isinstance(asr_result, dict) and 'text' in asr_result:
            transcript = asr_result['text']
        elif isinstance(asr_result, dict) and "error" in asr_result:
            return f"Hugging Face Whisper Error (Wait and try again): {asr_result['error']}"
        
        if not transcript.strip():
            transcript = "[No understandable speech detected]"
            
        print("Agent 3: Scam Analyzer (Gemini Text)...")
        prompt = f"""
        You are an expert Audio Forensics AI designed to protect people from scams.
        A user has uploaded a suspicious audio message. We have processed the audio.
        
        Deepfake Analysis:
        The audio has been tested. Is it AI-generated/Deepfake? {"YES" if is_deepfake else "NO"} (Fake Probability: {fake_prob:.2f}%)
        
        Audio Transcript (converted to text):
        "{transcript}"
        
        Analyze this and provide your response in Roman Urdu.
        Format your response like this:
        
        ### 🎙️ Deepfake Status: (Explain if it's an AI voice or Human voice based on the analysis above)
        ### 📜 Transcript: "{transcript}"
        ### 🚨 Threat Level: (Safe, Suspicious, OR High Risk Scam)
        
        **Tafseel (Details):** 
        (Explain why you think it's a scam in 3-4 lines of Roman Urdu. Does the transcript talk about BISP, OTP, or lottery? Is the voice fake?).
        """
        
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        return f"Error: {str(e)}"

# Gradio UI for testing
with gr.Blocks(title="Voice Scam Tester", theme=gr.themes.Base()) as demo:
    gr.Markdown("<h1 style='text-align:center'>🎙️ Fake Voice / Deepfake Tester</h1>")
    gr.Markdown("<p style='text-align:center'>Apni aawaz record karein. HF models aawaz pakrenge, aur Gemini text parhega.</p>")
    
    with gr.Row():
        hf_api_key = gr.Textbox(label="Hugging Face API Key (hf_...)", type="password", placeholder="Enter your HF token here...")
        
    with gr.Row():
        with gr.Column():
            audio_input = gr.Audio(type="filepath", label="Upload or Record Voice")
            analyze_btn = gr.Button("Analyze Audio", variant="primary")
            
        with gr.Column():
            output_text = gr.Markdown(label="Analysis Result")
            
    analyze_btn.click(fn=analyze_voice, inputs=[audio_input, hf_api_key], outputs=output_text)

if __name__ == "__main__":
    demo.launch(server_port=7862)
