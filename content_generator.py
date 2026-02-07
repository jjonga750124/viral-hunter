import google.generativeai as genai
import os

class ContentGenerator:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    def generate_script(self, video_title, video_data):
        """
        Generates a new script based on the viral video's title and metadata.
        """
        prompt = f"""
        You are a professional YouTube content creator. 
        I found a viral video titled: "{video_title}".
        
        Here is some more context about the video:
        - Channel: {video_data.get('channel_title')}
        - Viral Score (Views/Subs): {video_data.get('viral_score', 0):.2f}
        
        Please write a NEW, original script for a YouTube video on the same topic, 
        benchmarking the success factors of this viral video.
        
        The script should include:
        1. A Hook (Introduction) that grabs attention immediately.
        2. Verify the core message/value proposition.
        3. A well-structured Body with 3 main points.
        4. A Call to Action (CTA) at the end.
        
        Tone: Engaging, Informative, and slightly provocative if appropriate for the topic.
        Language: Korean (High quality, natural sounding).
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating script: {e}"

    def generate_image_prompts(self, script_content):
        """
        Generates Midjourney image prompts based on the script content.
        """
        prompt = f"""
        Based on the following YouTube video script, generate 5 distinct and high-quality image prompts 
        that can be used in Midjourney to create thumbnails or B-roll visuals for the video.
        
        Script Content:
        {script_content[:2000]}... (truncated for brevity)
        
        Requirements:
        1. Prompts must be in English.
        2. Optimized for Midjourney (include style descriptors like 'cinematic lighting', 'hyper-realistic', '4k', etc.).
        3. Provide exactly 5 prompts, numbered 1 to 5.
        4. Do not include any other text or explanations.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating image prompts: {e}"
