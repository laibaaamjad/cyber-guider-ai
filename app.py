import os
import gradio as gr
import google.generativeai as genai
import PIL.Image
from link import check_domain_forensics

# Configure API Keys - Same as api.py
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyDKSdp5NKi1VpXG_j765axYnuGIvTj3WIA")

import requests

def analyze_media_unified(text=None, image=None, audio=None):
    url = "http://127.0.0.1:8000/analyze-media"
    
    try:
        files = None
        data = {}
        
        if image:
            with open(image, "rb") as f:
                files = {"file": (os.path.basename(image), f.read(), "image/png")}
                print(f"Sending image request to {url}")
                response = requests.post(url, data=data, files=files, timeout=60)
        elif audio:
            with open(audio, "rb") as f:
                files = {"file": (os.path.basename(audio), f.read(), "audio/m4a")}
                print(f"Sending audio request to {url}")
                response = requests.post(url, data=data, files=files, timeout=60)
        elif text:
            data = {"text_content": text}
            print(f"Sending text request to {url} with data: {data}")
            response = requests.post(url, data=data, timeout=60)
        else:
            return "Barae meharbani koi input faraham karein."

        print(f"Response received! Status code: {response.status_code}")
        
        if response.status_code == 200:
            res = response.json()
            output = f"### 🛡️ Cyber Guider Report\n"
            output += f"**Status:** {'🚨 SCAM DETECTED' if res['is_scam'] else '✅ SAFE'}\n"
            output += f"**Risk Level:** {res['risk_level']}\n"
            output += f"**Source:** {res['source']}\n\n"
            
            output += f"**🔍 Analysis:**\n{res['agent_explanation']}\n\n"
            
            if res['media_type'] == 'audio':
                output += f"**🎙️ Transcript:**\n\"{res['transcription']}\"\n\n"
            elif res['media_type'] == 'image':
                output += f"**🖼️ OCR Content:**\n{res['transcription'][:200]}...\n\n"
                
            output += f"**🚩 Warning:**\n{res['warning_text']}\n\n"
            output += f"**✅ Next Steps:**\n{res['next_steps']}"
            
            return output
        else:
            return f"Backend Error: {response.status_code}\n{response.text}"
            
    except Exception as e:
        return f"Error connecting to backend: {str(e)}"

custom_css = """
.tabs { justify-content: center; }
.tabs > .tab-nav { border-bottom: 1px solid #333; display: flex; justify-content: center; margin-bottom: 20px;}
.tabs > .tab-nav > button { border: none !important; font-size: 16px; font-weight: bold; background: none !important; color: #aaa; padding: 10px 40px; margin: 0 10px; border-radius: 0 !important;}
.tabs > .tab-nav > button.selected { color: #818cf8 !important; border-bottom: 3px solid #818cf8 !important; }
#main-container { max-width: 900px; margin: 0 auto; padding-top: 40px; }
.title-text { text-align: center; color: white; margin-bottom: 10px; font-size: 3em !important;}
.subtitle-text { text-align: center; color: #aaa; font-size: 16px; margin-bottom: 40px; }
"""

# Gradio Interface
with gr.Blocks(title="Cyber Guider AI") as demo:
    with gr.Column(elem_id="main-container"):
        gr.Markdown("<h1 class='title-text'>CYBER GUIDER</h1>")
        gr.Markdown("<p class='subtitle-text'>Analyse suspicious links, fake E-Challan screenshots, and deepfake audio voice notes to protect Pakistani citizens from scams.</p>")
        
        with gr.Tabs():
            # TAB 1: MESSAGE/TEXT
            with gr.Tab("MESSAGE"):
                gr.Markdown("<br><h3 style='text-align: center; color: #aaa;'>Paste suspicious SMS or WhatsApp message</h3>")
                with gr.Row():
                    msg_input = gr.Textbox(show_label=False, placeholder="Aapka 25000 ka inam nikla hai, is link par click karein...", lines=4, container=False, scale=4)
                    analyze_btn = gr.Button("Analyze Message", variant="primary", scale=1)
                
                with gr.Column(visible=False) as results_view:
                    gr.Markdown("<br>")
                    msg_result = gr.Textbox(label="Agentic Threat Intel Report", lines=6, interactive=False)
                
                def show_results(text):
                    warning = analyze_media_unified(text=text)
                    return gr.update(visible=True), warning
                    
                analyze_btn.click(fn=show_results, inputs=msg_input, outputs=[results_view, msg_result])
                
            # TAB 2: IMAGE
            with gr.Tab("IMAGE"):
                gr.Markdown("<br><h3 style='text-align: center; color: #aaa;'>Upload Screenshot for Analysis</h3>")
                image_input = gr.Image(type="filepath", label="Drop screenshot here")
                img_btn = gr.Button("Analyze Image (Agentic)", variant="primary")
                img_result = gr.Textbox(label="Agentic Roman Urdu Warning", lines=6, interactive=False)
                
                def show_img_results(img):
                    warning = analyze_media_unified(image=img)
                    return warning
                    
                img_btn.click(fn=show_img_results, inputs=image_input, outputs=img_result)
 
            # TAB 3: VOICE
            with gr.Tab("VOICE"):
                gr.Markdown("<br><h3 style='text-align: center; color: #aaa;'>Upload WhatsApp Voice Note</h3>")
                audio_input = gr.Audio(type="filepath", label="Drop voice note here")
                voice_btn = gr.Button("Analyze Voice (Groq)", variant="primary")
                voice_result = gr.Textbox(label="Groq Analysis Result", lines=8, interactive=False)
                
                def show_voice_results(audio):
                    warning = analyze_media_unified(audio=audio)
                    return warning
                    
                voice_btn.click(fn=show_voice_results, inputs=audio_input, outputs=voice_result)

        gr.Markdown("<br><br><hr>")
        gr.Markdown("<p style='text-align:center; color:#666;'>By submitting data above, you are helping protect citizens and sharing data with FIA cyber wings.</p>")

if __name__ == "__main__":
    demo.launch(share=True, theme=gr.themes.Base(), css=custom_css)
