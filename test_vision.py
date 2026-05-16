import os
import gradio as gr
import base64
from groq import Groq

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def extract_text_from_image(image_path, groq_api_key):
    if not image_path:
        return "Barae meharbani koi tasweer (image) upload karein."
    if not groq_api_key:
        return "Barae meharbani GROQ API Key darj karein."
        
    try:
        # Initialize Groq client
        client = Groq(api_key=groq_api_key)
        
        # Encode image to base64
        base64_image = encode_image(image_path)
        
        # Determine MIME type roughly
        ext = image_path.lower().split('.')[-1]
        mime_type = f"image/{ext}" if ext in ["jpg", "jpeg", "png", "webp"] else "image/jpeg"
        if ext == "jpg":
            mime_type = "image/jpeg"
            
        print(f"Sending image to Groq Vision API...")
        
        # Call Groq Vision API
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Extract ALL the text from this image accurately. IMPORTANT: You MUST read and include the Sender Name, Phone Number, or Contact Information visible at the very TOP header of the screen (e.g., 'Punjab Government', 'JazzCash', or a phone number). Start your response with 'Sender: [Name/Number]' and then extract the rest of the message body. Do not add any extra explanations."},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{base64_image}",
                            },
                        },
                    ],
                }
            ],
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            temperature=0.0
        )
        
        return chat_completion.choices[0].message.content
        
    except Exception as e:
        return f"Error: {str(e)}"

# Gradio UI for testing
with gr.Blocks(title="Groq Vision OCR Tester", theme=gr.themes.Base()) as demo:
    gr.Markdown("<h1 style='text-align:center'>🖼️ Groq Vision OCR Tester</h1>")
    gr.Markdown("<p style='text-align:center'>Upload an image to extract text using Groq's lightning fast LLaMA 3.2 Vision model.</p>")
    
    with gr.Row():
        groq_api_key = gr.Textbox(
            label="GROQ API Key (gsk_...)",
            type="password",
            placeholder="Enter your Groq API Key here..."
            )
        
    with gr.Row():
        with gr.Column():
            image_input = gr.Image(type="filepath", label="Upload Image")
            analyze_btn = gr.Button("Extract Text", variant="primary")
            
        with gr.Column():
            output_text = gr.Textbox(label="Extracted Text (OCR Result)", lines=15)
            
    analyze_btn.click(fn=extract_text_from_image, inputs=[image_input, groq_api_key], outputs=output_text)

if __name__ == "__main__":
    demo.launch(server_port=7863) # Run on port 7863 to avoid clash
