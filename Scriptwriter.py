import streamlit as st
import requests
import json
import time
from datetime import datetime, timedelta
import re
from urllib.parse import quote

# API Keys Configuration
GEMINI_API_KEY = "AIzaSyDxOT0qyfHbf162QSfOEgHtTvzgsK90H6w"
YOUTUBE_API_KEY = "AIzaSyDf3aAnAyrmGxp2imtzM1YUyCqwEtQG8mY"
GOOGLE_CUSTOM_SEARCH_API_KEY = "AIzaSyDnPnEBzfGYJrx4LNxpHk1vsvVe6BrWE4Y"
GOOGLE_CSE_ID = "AIzaSyDBv8BRhXJZb6Ne7_PdZHls4lkQApvqCL0"

# App Configuration
st.set_page_config(
    page_title="Professional Script Generator",
    page_icon="📝",
    layout="wide"
)

# Initialize session state
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'topic_submitted' not in st.session_state:
    st.session_state.topic_submitted = False
if 'research_completed' not in st.session_state:
    st.session_state.research_completed = False
if 'youtube_videos' not in st.session_state:
    st.session_state.youtube_videos = []
if 'articles' not in st.session_state:
    st.session_state.articles = []
if 'research_data' not in st.session_state:
    st.session_state.research_data = ""

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .script-container {
        background: #f8f9fa;
        padding: 2rem;
        border-radius: 10px;
        border-left: 5px solid #667eea;
        margin: 1rem 0;
    }
    .step-container {
        background: #e8f4f8;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        border-left: 5px solid #28a745;
    }
    .progress-info {
        background: #fff3cd;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #ffc107;
        margin: 0.5rem 0;
    }
    .step-button {
        width: 100%;
        padding: 1rem;
        margin: 0.5rem 0;
        font-size: 1.1rem;
        font-weight: bold;
    }
    .completed-step {
        background: #d4edda;
        border: 2px solid #28a745;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Main Header
st.markdown("""
<div class="main-header">
    <h1>🎬 Professional Script Generator</h1>
    <p>Million Dollar Script Writer ke jaisa Step-by-Step Process</p>
</div>
""", unsafe_allow_html=True)

# Functions
@st.cache_data(ttl=3600)
def search_youtube_videos(topic, max_results=20):
    """YouTube se related videos search karne ke liye"""
    try:
        search_url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            'part': 'snippet',
            'q': topic,
            'type': 'video',
            'maxResults': max_results,
            'order': 'relevance',
            'key': YOUTUBE_API_KEY,
            'publishedAfter': (datetime.now() - timedelta(days=365)).isoformat() + 'Z'
        }
        
        response = requests.get(search_url, params=params)
        data = response.json()
        
        videos = []
        if 'items' in data:
            for item in data['items']:
                video_data = {
                    'title': item['snippet']['title'],
                    'description': item['snippet']['description'][:500],
                    'video_id': item['id']['videoId'],
                    'channel': item['snippet']['channelTitle'],
                    'published_at': item['snippet']['publishedAt']
                }
                videos.append(video_data)
        
        return videos
    except Exception as e:
        st.error(f"YouTube search mein error: {str(e)}")
        return []

@st.cache_data(ttl=3600)
def search_google_articles(topic, num_results=15):
    """Google se related articles search karne ke liye"""
    try:
        search_url = "https://www.googleapis.com/customsearch/v1"
        params = {
            'key': GOOGLE_CUSTOM_SEARCH_API_KEY,
            'cx': GOOGLE_CSE_ID,
            'q': topic,
            'num': num_results,
            'dateRestrict': 'y1'
        }
        
        response = requests.get(search_url, params=params)
        data = response.json()
        
        articles = []
        if 'items' in data:
            for item in data['items']:
                article_data = {
                    'title': item['title'],
                    'snippet': item['snippet'],
                    'link': item['link'],
                    'source': item.get('displayLink', 'Unknown')
                }
                articles.append(article_data)
        
        return articles
    except Exception as e:
        st.error(f"Google search mein error: {str(e)}")
        return []

def generate_script_with_gemini_api(topic, research_data):
    """Gemini REST API se professional script generate karne ke liye"""
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro-latest:generateContent?key={GEMINI_API_KEY}"
        
        script_prompt = f"""
        Aap ek million dollar freelance script writer hain jo top YouTube creators ke liye scripts create karte hain.
        
        TASK: "{topic}" pe ek 30-minute ka engaging, informative aur professional script create kariye.
        
        RESEARCH DATA:
        {research_data}
        
        SCRIPT CREATION GUIDELINES:
        1. Script should be 3000+ words (30 minutes speaking time)
        2. Paragraph format mein likhiye - NO headings, NO bullet points
        3. Natural conversation style mein likhiye
        4. Hook se start kariye jo audience ko grab kare
        5. Research data se authentic facts aur statistics use kariye
        6. Storytelling elements include kariye
        7. Audience engagement techniques use kariye
        8. Call-to-action se end kariye
        9. Flow natural aur smooth hona chahiye
        10. Every paragraph should connect seamlessly with the next
        
        SCRIPT STRUCTURE (but don't use headings):
        - Strong opening hook (2-3 paragraphs)
        - Problem/topic introduction with statistics (3-4 paragraphs)
        - Main content with multiple angles and perspectives (15-20 paragraphs)
        - Real examples and case studies (5-7 paragraphs)
        - Actionable insights and solutions (4-5 paragraphs)
        - Strong conclusion with call-to-action (2-3 paragraphs)
        
        LANGUAGE: Mix of English and Urdu words (jaise aap normally baat karte hain)
        
        TONE: Conversational, authoritative but friendly, engaging
        
        START SCRIPT CREATION NOW:
        """
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        data = {
            "contents": [{
                "parts": [{"text": script_prompt}]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "topK": 40,
                "topP": 0.95,
                "maxOutputTokens": 8192,
            }
        }
        
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result and len(result['candidates']) > 0:
                return result['candidates'][0]['content']['parts'][0]['text']
            else:
                st.error("Gemini se response nahi mila")
                return None
        else:
            st.error(f"Gemini API error: {response.status_code}")
            return None
            
    except Exception as e:
        st.error(f"Script generation mein error: {str(e)}")
        return None

def create_research_prompt(topic, youtube_videos, articles):
    """Research data se comprehensive prompt banane ke liye"""
    prompt = f"""
    Topic: {topic}
    
    YOUTUBE RESEARCH DATA:
    """
    
    for i, video in enumerate(youtube_videos[:10], 1):
        prompt += f"""
        Video {i}:
        Title: {video['title']}
        Channel: {video['channel']}
        Description: {video['description']}
        
        """
    
    prompt += "\nARTICLES RESEARCH DATA:\n"
    
    for i, article in enumerate(articles[:10], 1):
        prompt += f"""
        Article {i}:
        Title: {article['title']}
        Source: {article['source']}
        Summary: {article['snippet']}
        
        """
    
    return prompt

# Progress Indicator
col1, col2, col3 = st.columns(3)
with col1:
    if st.session_state.step >= 1:
        st.markdown("### ✅ Step 1: Topic Input")
    else:
        st.markdown("### 📝 Step 1: Topic Input")

with col2:
    if st.session_state.step >= 2:
        st.markdown("### ✅ Step 2: Research Config")
    else:
        st.markdown("### ⏳ Step 2: Research Config")

with col3:
    if st.session_state.step >= 3:
        st.markdown("### ✅ Step 3: Generate Script")
    else:
        st.markdown("### ⏳ Step 3: Generate Script")

st.markdown("---")

# STEP 1: TOPIC INPUT
if st.session_state.step == 1:
    st.markdown("""
    <div class="step-container">
        <h2>📝 Step 1: Topic Input</h2>
        <p>Apna script topic detail mein enter kariye. Jitna detailed topic denge, utna better research aur script milega.</p>
    </div>
    """, unsafe_allow_html=True)
    
    topic = st.text_area(
        "🎯 Script Topic Enter Kariye:",
        placeholder="Example: How to start a successful online business in Pakistan 2024 - Complete guide with real examples and case studies",
        height=100,
        help="Detailed topic enter kariye with context aur specifics"
    )
    
    # Topic examples
    with st.expander("💡 Topic Examples"):
        st.markdown("""
        **Good Topic Examples:**
        - "Complete guide to freelancing on Upwork for Pakistani beginners 2024"
        - "How to grow Instagram followers organically without paying for ads - Real strategies"
        - "Cryptocurrency investment guide for beginners in Pakistan - Safe methods"
        - "YouTube monetization complete process - From 0 to $1000 monthly"
        - "Digital marketing agency kaise start karein Pakistan mein - Step by step"
        """)
    
    if st.button("📤 Submit Topic & Move to Next Step", key="submit_topic", use_container_width=True):
        if topic and len(topic.strip()) > 10:
            st.session_state.topic = topic
            st.session_state.topic_submitted = True
            st.session_state.step = 2
            st.success("✅ Topic successfully submitted!")
            st.rerun()
        else:
            st.error("❌ Please enter a detailed topic (minimum 10 characters)")

# STEP 2: RESEARCH CONFIGURATION
elif st.session_state.step == 2:
    # Show completed step 1
    st.markdown(f"""
    <div class="completed-step">
        <h4>✅ Step 1 Completed: Topic Submitted</h4>
        <p><strong>Topic:</strong> {st.session_state.topic}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="step-container">
        <h2>🔍 Step 2: Research Configuration</h2>
        <p>Research depth aur script length select kariye. Deep research better script generate karta hai.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        research_depth = st.selectbox(
            "🎥 Research Depth:",
            ["Deep Research (20 videos + 15 articles)", "Medium Research (15 videos + 10 articles)", "Quick Research (10 videos + 8 articles)"],
            help="Deep research recommend karta hun better quality ke liye"
        )
    
    with col2:
        script_length = st.selectbox(
            "📏 Script Length:",
            ["30 Minutes (3000+ words)", "20 Minutes (2000+ words)", "15 Minutes (1500+ words)"],
            help="30 minutes most comprehensive script hota hai"
        )
    
    # Advanced Options
    with st.expander("🔧 Advanced Research Options"):
        col1, col2 = st.columns(2)
        with col1:
            include_stats = st.checkbox("📊 Include Statistics", value=True)
            include_examples = st.checkbox("💡 Include Real Examples", value=True)
        with col2:
            include_trends = st.checkbox("📈 Include Latest Trends", value=True)
            include_cta = st.checkbox("📢 Include Call-to-Action", value=True)
    
    if st.button("🔍 Start Research & Move to Next Step", key="start_research", use_container_width=True):
        st.session_state.research_depth = research_depth
        st.session_state.script_length = script_length
        st.session_state.include_stats = include_stats
        st.session_state.include_examples = include_examples
        st.session_state.include_trends = include_trends
        st.session_state.include_cta = include_cta
        st.session_state.step = 3
        st.success("✅ Research configuration saved!")
        st.rerun()

# STEP 3: GENERATE SCRIPT
elif st.session_state.step == 3:
    # Show completed steps
    st.markdown(f"""
    <div class="completed-step">
        <h4>✅ Step 1 & 2 Completed</h4>
        <p><strong>Topic:</strong> {st.session_state.topic}</p>
        <p><strong>Research:</strong> {st.session_state.research_depth}</p>
        <p><strong>Length:</strong> {st.session_state.script_length}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="step-container">
        <h2>🚀 Step 3: Generate Professional Script</h2>
        <p>Ab sab kuch ready hai. Script generation start kariye aur 2-3 minutes wait kariye.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🎬 Generate Professional Script", key="generate_script", use_container_width=True):
        # Research configuration
        if st.session_state.research_depth == "Deep Research (20 videos + 15 articles)":
            video_count, article_count = 20, 15
        elif st.session_state.research_depth == "Medium Research (15 videos + 10 articles)":
            video_count, article_count = 15, 10
        else:
            video_count, article_count = 10, 8
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Step 1: YouTube Research
        status_text.text("🎥 YouTube videos research kar rahe hain...")
        progress_bar.progress(20)
        youtube_videos = search_youtube_videos(st.session_state.topic, video_count)
        
        if youtube_videos:
            st.markdown(f"""
            <div class="progress-info">
                ✅ YouTube Research Complete: {len(youtube_videos)} videos found
            </div>
            """, unsafe_allow_html=True)
            st.session_state.youtube_videos = youtube_videos
        
        # Step 2: Google Articles Research  
        status_text.text("📰 Articles aur blogs research kar rahe hain...")
        progress_bar.progress(40)
        articles = search_google_articles(st.session_state.topic, article_count)
        
        if articles:
            st.markdown(f"""
            <div class="progress-info">
                ✅ Articles Research Complete: {len(articles)} articles found
            </div>
            """, unsafe_allow_html=True)
            st.session_state.articles = articles
        
        # Step 3: Compile Research Data
        status_text.text("🔍 Research data compile kar rahe hain...")
        progress_bar.progress(60)
        research_data = create_research_prompt(st.session_state.topic, youtube_videos, articles)
        st.session_state.research_data = research_data
        
        # Step 4: Generate Script
        status_text.text("✍️ Professional script generate kar rahe hain...")
        progress_bar.progress(80)
        
        script = generate_script_with_gemini_api(st.session_state.topic, research_data)
        
        progress_bar.progress(100)
        status_text.text("✅ Script generation complete!")
        
        if script:
            # Display Script
            st.markdown("## 📝 Generated Professional Script")
            st.markdown(f"""
            <div class="script-container">
                <h3>Topic: {st.session_state.topic}</h3>
                <p><strong>Length:</strong> ~{len(script.split())} words ({len(script.split())//100} minutes reading time)</p>
                <p><strong>Research Sources:</strong> {len(youtube_videos)} videos + {len(articles)} articles</p>
                <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Script Content
            st.markdown("### 📜 Your Professional Script:")
            st.text_area("Generated Script:", script, height=600, help="Script copy kariye aur use kariye")
            
            # Download option
            st.download_button(
                label="📥 Download Script as Text File",
                data=script,
                file_name=f"script_{st.session_state.topic.replace(' ', '_')[:50]}.txt",
                mime="text/plain",
                use_container_width=True
            )
            
            # Reset option
            if st.button("🔄 Create New Script", use_container_width=True):
                # Reset session state
                for key in ['step', 'topic_submitted', 'research_completed', 'youtube_videos', 'articles', 'research_data']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.session_state.step = 1
                st.rerun()
        
        else:
            st.error("❌ Script generate nahi ho saki. Please try again!")

# Sidebar - Research Preview
st.sidebar.header("📊 Process Overview")

if st.session_state.step >= 1 and 'topic' in st.session_state:
    st.sidebar.markdown(f"**Topic:** {st.session_state.topic[:50]}...")

if st.session_state.step >= 2 and 'research_depth' in st.session_state:
    st.sidebar.markdown(f"**Research:** {st.session_state.research_depth}")
    st.sidebar.markdown(f"**Length:** {st.session_state.script_length}")

if len(st.session_state.youtube_videos) > 0:
    with st.sidebar.expander("🎥 YouTube Research Preview"):
        for i, video in enumerate(st.session_state.youtube_videos[:3], 1):
            st.write(f"**{i}.** {video['title'][:40]}...")

if len(st.session_state.articles) > 0:
    with st.sidebar.expander("📰 Articles Research Preview"):
        for i, article in enumerate(st.session_state.articles[:3], 1):
            st.write(f"**{i}.** {article['title'][:40]}...")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>🎬 Professional Script Generator - Step by Step Process</p>
    <p>Research-based • AI-powered • Professional Quality</p>
</div>
""", unsafe_allow_html=True)

# Instructions
with st.expander("📖 Step-by-Step Instructions"):
    st.markdown("""
    ### 🎯 Step 1: Topic Input
    - Detailed aur specific topic enter kariye
    - Context aur examples include kariye
    - Minimum 10 characters required
    
    ### 🔍 Step 2: Research Configuration  
    - Research depth select kariye (Deep recommended)
    - Script length choose kariye (30 min recommended)
    - Advanced options configure kariye
    
    ### 🚀 Step 3: Generate Script
    - Final generation button click kariye
    - 2-3 minutes wait kariye
    - Professional script download kariye
    
    ### ✨ Features:
    - YouTube videos research
    - Google articles research  
    - AI-powered script generation
    - Professional freelancer quality
    - Download functionality
    - Step-by-step process
    """)

# API Status Check
with st.expander("🔧 API Status Check"):
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Test YouTube API"):
            test_videos = search_youtube_videos("test", 1)
            if test_videos:
                st.success("✅ YouTube API Working")
            else:
                st.error("❌ YouTube API Error")
    
    with col2:
    if st.session_state.step >= 2:
        st.markdown("### ✅ Step 2: Research Config")
    else:
        st.markdown("### ⏳ Step 2: Research Config")

with col3:
    if st.session_state.step >= 3:
        st.markdown("### ✅ Step 3: Generate Script")
    else:
        st.markdown("### ⏳ Step 3: Generate Script")

st.markdown("---")

# STEP 1: TOPIC INPUT
if st.session_state.step == 1:
    st.markdown("""
    <div class="step-container">
        <h2>📝 Step 1: Topic Input</h2>
        <p>Apna script topic detail mein enter kariye. Jitna detailed topic denge, utna better research aur script milega.</p>
    </div>
    """, unsafe_allow_html=True)
    
    topic = st.text_area(
        "🎯 Script Topic Enter Kariye:",
        placeholder="Example: How to start a successful online business in Pakistan 2024 - Complete guide with real examples and case studies",
        height=100,
        help="Detailed topic enter kariye with context aur specifics"
    )
    
    # Topic examples
    with st.expander("💡 Topic Examples"):
        st.markdown("""
        **Good Topic Examples:**
        - "Complete guide to freelancing on Upwork for Pakistani beginners 2024"
        - "How to grow Instagram followers organically without paying for ads - Real strategies"
        - "Cryptocurrency investment guide for beginners in Pakistan - Safe methods"
        - "YouTube monetization complete process - From 0 to $1000 monthly"
        - "Digital marketing agency kaise start karein Pakistan mein - Step by step"
        """)
    
    if st.button("📤 Submit Topic & Move to Next Step", key="submit_topic", use_container_width=True):
        if topic and len(topic.strip()) > 10:
            st.session_state.topic = topic
            st.session_state.topic_submitted = True
            st.session_state.step = 2
            st.success("✅ Topic successfully submitted!")
            st.rerun()
        else:
            st.error("❌ Please enter a detailed topic (minimum 10 characters)")

# STEP 2: RESEARCH CONFIGURATION
elif st.session_state.step == 2:
    # Show completed step 1
    st.markdown(f"""
    <div class="completed-step">
        <h4>✅ Step 1 Completed: Topic Submitted</h4>
        <p><strong>Topic:</strong> {st.session_state.topic}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="step-container">
        <h2>🔍 Step 2: Research Configuration</h2>
        <p>Research depth aur script length select kariye. Deep research better script generate karta hai.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        research_depth = st.selectbox(
            "🎥 Research Depth:",
            ["Deep Research (20 videos + 15 articles)", "Medium Research (15 videos + 10 articles)", "Quick Research (10 videos + 8 articles)"],
            help="Deep research recommend karta hun better quality ke liye"
        )
    
    with col2:
        script_length = st.selectbox(
            "📏 Script Length:",
            ["30 Minutes (3000+ words)", "20 Minutes (2000+ words)", "15 Minutes (1500+ words)"],
            help="30 minutes most comprehensive script hota hai"
        )
    # Advanced Options
    with st.expander("🔧 Advanced Research Options"):
        col1, col2 = st.columns(2)
        with col1:
            include_stats = st.checkbox("📊 Include Statistics", value=True)
            include_examples = st.checkbox("💡 Include Real Examples", value=True)
        with col2:
            include_trends = st.checkbox("📈 Include Latest Trends", value=True)
            include_cta = st.checkbox("📢 Include Call-to-Action", value=True)
    
    if st.button("🔍 Start Research & Move to Next Step", key="start_research", use_container_width=True):
        st.session_state.research_depth = research_depth
        st.session_state.script_length = script_length
        st.session_state.include_stats = include_stats
        st.session_state.include_examples = include_examples
        st.session_state.include_trends = include_trends
        st.session_state.include_cta = include_cta
        st.session_state.step = 3
        st.success("✅ Research configuration saved!")
        st.rerun()

# STEP 3: GENERATE SCRIPT
elif st.session_state.step == 3:
    # Show completed steps
    st.markdown(f"""
    <div class="completed-step">
        <h4>✅ Step 1 & 2 Completed</h4>
        <p><strong>Topic:</strong> {st.session_state.topic}</p>
        <p><strong>Research:</strong> {st.session_state.research_depth}</p>
        <p><strong>Length:</strong> {st.session_state.script_length}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="step-container">
        <h2>🚀 Step 3: Generate Professional Script</h2>
        <p>Ab sab kuch ready hai. Script generation start kariye aur 2-3 minutes wait kariye.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🎬 Generate Professional Script", key="generate_script", use_container_width=True):
        # Research configuration
        if st.session_state.research_depth == "Deep Research (20 videos + 15 articles)":
            video_count, article_count = 20, 15
        elif st.session_state.research_depth == "Medium Research (15 videos + 10 articles)":
            video_count, article_count = 15, 10
        else:
            video_count, article_count = 10, 8
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Step 1: YouTube Research
        status_text.text("🎥 YouTube videos research kar rahe hain...")
        progress_bar.progress(20)
        youtube_videos = search_youtube_videos(st.session_state.topic, video_count)
        
        if youtube_videos:
            st.markdown(f"""
            <div class="progress-info">
                ✅ YouTube Research Complete: {len(youtube_videos)} videos found
            </div>
            """, unsafe_allow_html=True)
            st.session_state.youtube_videos = youtube_videos
        
        # Step 2: Google Articles Research  
        status_text.text("📰 Articles aur blogs research kar rahe hain...")
        progress_bar.progress(40)
        articles = search_google_articles(st.session_state.topic, article_count)
        
        if articles:
            st.markdown(f"""
            <div class="progress-info">
                ✅ Articles Research Complete: {len(articles)} articles found
            </div>
            """, unsafe_allow_html=True)
            st.session_state.articles = articles
        
        # Step 3: Compile Research Data
        status_text.text("🔍 Research data compile kar rahe hain...")
        progress_bar.progress(60)
        research_data = create_research_prompt(st.session_state.topic, youtube_videos, articles)
        st.session_state.research_data = research_data
        
        # Step 4: Generate Script
        status_text.text("✍️ Professional script generate kar rahe hain...")
        progress_bar.progress(80)
        
        script = generate_script_with_gemini_api(st.session_state.topic, research_data)
        
        progress_bar.progress(100)
        status_text.text("✅ Script generation complete!")
        
        if script:
            # Display Script
            st.markdown("## 📝 Generated Professional Script")
            st.markdown(f"""
            <div class="script-container">
                <h3>Topic: {st.session_state.topic}</h3>
                <p><strong>Length:</strong> ~{len(script.split())} words ({len(script.split())//100} minutes reading time)</p>
                <p><strong>Research Sources:</strong> {len(youtube_videos)} videos + {len(articles)} articles</p>
                <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Script Content
            st.markdown("### 📜 Your Professional Script:")
            st.text_area("Generated Script:", script, height=600, help="Script copy kariye aur use kariye")
            
            # Download option
            st.download_button(
                label="📥 Download Script as Text File",
                data=script,
                file_name=f"script_{st.session_state.topic.replace(' ', '_')[:50]}.txt",
                mime="text/plain",
                use_container_width=True
            )
            
            # Reset option
            if st.button("🔄 Create New Script", use_container_width=True):
                # Reset session state
                for key in ['step', 'topic_submitted', 'research_completed', 'youtube_videos', 'articles', 'research_data']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.session_state.step = 1
                st.rerun()
        
        else:
            st.error("❌ Script generate nahi ho saki. Please try again!")

# Sidebar - Research Preview
st.sidebar.header("📊 Process Overview")

if st.session_state.step >= 1 and 'topic' in st.session_state:
    st.sidebar.markdown(f"**Topic:** {st.session_state.topic[:50]}...")

      if st.session_state.step >= 2 and 'research_depth' in st.session_state:
    st.sidebar.markdown(f"**Research:** {st.session_state.research_depth}")
    st.sidebar.markdown(f"**Length:** {st.session_state.script_length}")

if len(st.session_state.youtube_videos) > 0:
    with st.sidebar.expander("🎥 YouTube Research Preview"):
        for i, video in enumerate(st.session_state.youtube_videos[:3], 1):
            st.write(f"**{i}.** {video['title'][:40]}...")

if len(st.session_state.articles) > 0:
    with st.sidebar.expander("📰 Articles Research Preview"):
        for i, article in enumerate(st.session_state.articles[:3], 1):
            st.write(f"**{i}.** {article['title'][:40]}...")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>🎬 Professional Script Generator - Step by Step Process</p>
    <p>Research-based • AI-powered • Professional Quality</p>
</div>
""", unsafe_allow_html=True)

# Instructions
with st.expander("📖 Step-by-Step Instructions"):
    st.markdown("""
    ### 🎯 Step 1: Topic Input
    - Detailed aur specific topic enter kariye
    - Context aur examples include kariye
    - Minimum 10 characters required
    
    ### 🔍 Step 2: Research Configuration  
    - Research depth select kariye (Deep recommended)
    - Script length choose kariye (30 min recommended)
    - Advanced options configure kariye
    
    ### 🚀 Step 3: Generate Script
    - Final generation button click kariye
    - 2-3 minutes wait kariye
    - Professional script download kariye
    
    ### ✨ Features:
    - YouTube videos research
    - Google articles research  
    - AI-powered script generation
    - Professional freelancer quality
    - Download functionality
    - Step-by-step process
    """)

# API Status Check
with st.expander("🔧 API Status Check"):
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Test YouTube API"):
            test_videos = search_youtube_videos("test", 1)
            if test_videos:
                st.success("✅ YouTube API Working")
            else:
                st.error("❌ YouTube API Error")
    
    with col2:
        if st.button("Test Google API"):
            test_articles = search_google_articles("test", 1)
            if test_articles:
                st.success("✅ Google API Working")  
            else:
                st.error("❌ Google API Error")
    
    with col3:
        if st.button("Test Gemini API"):
            test_script = generate_script_with_gemini_api("test topic", "test research data")
            if test_script:
                st.success("✅ Gemini API Working")
            else:
                st.error("❌ Gemini API Error")
