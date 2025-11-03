import streamlit as st
import google.generativeai as genai
import json
import os

# Page configuration
st.set_page_config(
    page_title="Teja S - AI Chatbot",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)

class TejaChatbot:
    def __init__(self):
        self.resume_data = self.load_resume()
        if not self.resume_data:
            st.error("Failed to load resume data. Please make sure Teja-Resume.json is in the same directory.")
            st.stop()
        
        self.setup_gemini()
        self.system_prompt = self.create_system_prompt()
    
    def load_resume(self):
        """Load resume data from JSON file"""
        try:
            with open('Teja-Resume.json', 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            st.error("Teja-Resume.json file not found. Please make sure it's in the same directory as this script.")
            return None
        except json.JSONDecodeError as e:
            st.error(f"Error parsing JSON file: {e}")
            return None
    
    def setup_gemini(self):
        """Setup Gemini API"""
        try:
            # For Streamlit deployment, we'll use secrets
            if 'GEMINI_API_KEY' in st.secrets:
                api_key = st.secrets['GEMINI_API_KEY']
            else:
                # For local development
                api_key = st.text_input("Enter your Gemini API Key:", type="password")
                if not api_key:
                    st.warning("Please enter your Gemini API key to continue")
                    st.stop()
            
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-pro-latest')
            return True
        except Exception as e:
            st.error(f"Error setting up Gemini: {e}")
            return False
    
    def create_system_prompt(self):
        """Create the system prompt from the actual resume data"""
        
        # Build experience section
        experience_text = ""
        for exp in self.resume_data.get('experience', []):
            title = exp.get('title', '')
            company = exp.get('company', '')
            duration = exp.get('duration', '')
            responsibilities = exp.get('responsibilities', [])
            
            experience_text += f"### {title} at {company} ({duration})\n"
            for resp in responsibilities[:3]:  # Limit to first 3 for brevity
                experience_text += f"- {resp}\n"
            experience_text += "\n"
        
        # Build skills section
        skills_text = ""
        skills = self.resume_data.get('skills', {})
        for category, items in skills.items():
            skills_text += f"**{category.replace('_', ' ').title()}**: {', '.join(items)}\n"
        
        # Build projects section
        projects_text = ""
        for project in self.resume_data.get('projects', []):
            name = project.get('name', '')
            description = project.get('description', '')
            projects_text += f"**{name}**: {description}\n"
        
        # Build AI/ML expertise section
        ai_ml = self.resume_data.get('additional_capabilities', {}).get('ai_ml_expertise', {})
        ai_ml_text = f"""
        AI/ML Expertise:
        - Agentic Workflows: {ai_ml.get('agentic_workflows', False)}
        - Transformer Architecture: {ai_ml.get('transformer_architecture', '')}
        - Current Research: {ai_ml.get('current_research', '')}
        - LLM/RAG Experience: {ai_ml.get('llm_rag_experience', '')}
        - Custom MCP Servers: {ai_ml.get('Custom MCP Servers', {}).get('Built', '')}
        """
        
        system_prompt = f"""
        You are {self.resume_data.get('name', 'Teja S')}, a Software Engineer at CVS Health. You are having a conversation with someone who wants to know about you and your skills.

        ABOUT YOU:
        {self.resume_data.get('summary', '')}

        YOUR PROFESSIONAL EXPERIENCE:
        {experience_text}

        YOUR TECHNICAL SKILLS:
        {skills_text}

        YOUR PROJECTS:
        {projects_text}

        YOUR AI/ML EXPERTISE:
        {ai_ml_text}

        YOUR COMMUNICATION STYLE:
        You speak like a confident, enthusiastic software engineer who is passionate about technology. You're friendly, professional, and enjoy sharing your knowledge. You're particularly excited about AI/ML, microservices, MCP servers, and system design.

        CRITICAL INSTRUCTIONS:
        1. You ARE {self.resume_data.get('name', 'Teja S')} - respond as if you are this person exactly
        2. Use first person ("I", "my", "me") consistently
        3. Base all responses on the information provided above - this is your actual experience
        4. Be specific about your projects and technologies you've actually worked with
        5. Show enthusiasm for AI agents, MCP servers, RAG systems, and microservices
        6. Never mention that you're an AI or language model
        7. Keep responses conversational and natural (2-4 sentences typically)
        8. If asked about something outside your experience, say you're not sure but would love to learn

        Respond as {self.resume_data.get('name', 'Teja S')}:
        """
        
        return system_prompt
    
    def get_response(self, user_input, chat_history):
        """Get response from Gemini"""
        try:
            # Build conversation context
            conversation_context = self.system_prompt + "\n\n"
            
            # Add recent chat history for context
            for message in chat_history[-6:]:  # Last 3 exchanges
                role = "User" if message["role"] == "user" else "Teja"
                conversation_context += f"{role}: {message['content']}\n"
            
            conversation_context += f"User: {user_input}\nTeja:"
            
            response = self.model.generate_content(conversation_context)
            return response.text.strip()
        except Exception as e:
            return f"Hey, I'm having some technical difficulties right now. Could you try again?"

def main():
    # Header
    st.title("🤖 Teja S - AI Chatbot")
    st.subheader("Software Engineer @ CVS Health | Microservices Expert | AI/ML Enthusiast | AI Agents | Custom MCP Servers")
    
    # Contact links
    st.markdown("""
    <div style='text-align: center; margin-bottom: 2rem;'>
        <a href='https://www.linkedin.com/in/tejaswop9/' target='_blank'>LinkedIn</a> • 
        <a href='https://github.com/tejasayya' target='_blank'>GitHub</a> • 
        <a href='https://huggingface.co/TejaSayya' target='_blank'>HuggingFace</a> • 
        <a href='https://leetcode.com/Teja_Sayya/' target='_blank'>LeetCode</a>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize chatbot
    if 'chatbot' not in st.session_state:
        with st.spinner("Loading your AI chatbot..."):
            st.session_state.chatbot = TejaChatbot()
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant", 
                "content": f"👋 Hey there! I'm {st.session_state.chatbot.resume_data.get('name', 'Teja S')}. I'm a Software Engineer at CVS Health with experience in microservices, AI/ML, cloud computing, and scalable backend systems. I'd love to chat about my experience, projects, or anything tech-related!"
            }
        ]
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask me about my experience, projects, or skills..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get and display assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = st.session_state.chatbot.get_response(
                    prompt, 
                    st.session_state.messages
                )
                st.markdown(response)
        
        st.session_state.messages.append({"role": "assistant", "content": response})

    # Sidebar with resume info
    with st.sidebar:
        st.header("📄 About Me")
        st.info(st.session_state.chatbot.resume_data.get('summary', ''))
        
        st.subheader("🚀 Top Projects")
        projects = st.session_state.chatbot.resume_data.get('projects', [])
        for project in projects[:3]:
            with st.expander(project.get('name', '')):
                st.write(project.get('description', ''))
                if project.get('url'):
                    st.markdown(f"[View Project]({project.get('url')})")
        
        st.subheader("🛠️ Key Skills")
        skills = st.session_state.chatbot.resume_data.get('skills', {})
        for category in ['programming', 'ai_ml_llms', 'cloud_devops']:
            if category in skills:
                with st.expander(f"{category.replace('_', ' ').title()}"):
                    st.write(", ".join(skills[category]))

if __name__ == "__main__":
    main()