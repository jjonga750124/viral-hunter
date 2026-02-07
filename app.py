import streamlit as st
import pandas as pd
from viral_finder import ViralFinder
from content_generator import ContentGenerator

# Page Configuration
st.set_page_config(page_title="Viral Content Hunter", page_icon="🚀", layout="wide")

# Title and Description
st.title("🚀 Viral Content Hunter")
st.markdown("""
유튜브에서 현재 뜨고 있는 '떡상' 소재를 발굴하고, 
AI를 통해 즉시 벤치마킹 대본과 썸네일 프롬프트를 생성하세요.
""")

# Sidebar for API Keys and Inputs
with st.sidebar:
    st.header("Settings")
    youtube_api_key = st.text_input("YouTube Data API Key", value=st.secrets["YOUTUBE_API_KEY"], type="password")
    gemini_api_key = st.text_input("Gemini API Key", value=st.secrets["GEMINI_API_KEY"], type="password")
    
    st.divider()
    
    keyword = st.text_input("Topic Keyword", placeholder="예: 재테크, AI, 건강")
    search_button = st.button("Search Viral Videos")

# Session State Initialization
if 'results' not in st.session_state:
    st.session_state.results = []
if 'selected_videos' not in st.session_state:
    st.session_state.selected_videos = []

# Main Logic
if search_button:
    if not youtube_api_key:
        st.error("Please enter your YouTube Data API Key.")
    elif not keyword:
        st.error("Please enter a keyword.")
    else:
        with st.spinner(f"Searching for viral videos about '{keyword}'..."):
            finder = ViralFinder(youtube_api_key)
            results = finder.search_videos(keyword)
            st.session_state.results = results
            
            if not results:
                st.warning("No videos found. Try a different keyword.")

# Display Results
if st.session_state.results:
    st.subheader(f"Results for '{keyword}'")
    
    # Create a form to handle selection
    with st.form("video_selection_form"):
        col1, col2, col3 = st.columns(3)
        cols = [col1, col2, col3]
        
        selected_indices = []
        
        for i, video in enumerate(st.session_state.results):
            with cols[i % 3]:
                st.image(video['thumbnail'], use_container_width=True)
                st.markdown(f"**[{video['title']}]({video['url']})**")
                st.caption(f"Channel: {video['channel_title']}")
                st.info(f"🔥 Viral Score: {video['viral_score']:.2f} (Views: {video['view_count']:,} / Subs: {video['subscriber_count']:,})")
                
                # Checkbox for selection
                if st.checkbox("Select this video", key=f"select_{i}"):
                    selected_indices.append(i)
        
        st.divider()
        generate_button = st.form_submit_button("Generate AI Content for Selected Videos")

    # Content Generation
    if generate_button and selected_indices:
        if not gemini_api_key:
            st.error("Please enter your Gemini API Key to generate content.")
        else:
            generator = ContentGenerator(gemini_api_key)
            
            for idx in selected_indices:
                video = st.session_state.results[idx]
                st.header(f"📝 Content Plan for: {video['title']}")
                
                with st.spinner("Generating Script..."):
                    script = generator.generate_script(video['title'], video)
                    with st.expander("Show Generated Script", expanded=True):
                        st.markdown(script)
                
                with st.spinner("Generating Image Prompts..."):
                    prompts = generator.generate_image_prompts(script)
                    with st.expander("Show Image Prompts", expanded=True):
                        st.markdown(prompts)
                
                st.success("Generation Complete!")
                st.divider()

    elif generate_button and not selected_indices:
        st.warning("Please select at least one video.")
