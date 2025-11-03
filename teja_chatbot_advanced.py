import google.generativeai as genai
import json
import os
from dotenv import load_dotenv

class TejaChatbot:
    def __init__(self, resume_path="Teja-Resume.json"):
        load_dotenv()
        
        # Configure Gemini
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("Please set GEMINI_API_KEY in your .env file")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro-latest')
        
        # Load and process resume
        self.resume_data = self.load_resume(resume_path)
        self.system_prompt = self.create_system_prompt()
        
        print("🤖 Teja AI Assistant initialized!")
        print("Type 'quit' to exit the conversation\n")
    
    def load_resume(self, resume_path):
        """Load and parse the resume JSON"""
        try:
            with open(resume_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                print("✅ Resume loaded successfully!")
                print(f"📄 Name: {data.get('name', 'Teja S')}")
                print(f"💼 Experience entries: {len(data.get('experience', []))}")
                return data
        except FileNotFoundError:
            print(f"❌ Resume file {resume_path} not found.")
            return {}
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing JSON file: {e}")
            return {}
    
    def create_system_prompt(self):
        """Create a comprehensive system prompt based on Teja's actual resume"""
        
        # Build experience section
        experience_text = ""
        for exp in self.resume_data.get('experience', []):
            title = exp.get('title', 'Software Engineer')
            company = exp.get('company', '')
            duration = exp.get('duration', '')
            responsibilities = exp.get('responsibilities', [])
            
            experience_text += f"### {title} at {company} ({duration})\n"
            for responsibility in responsibilities:
                experience_text += f"- {responsibility}\n"
            experience_text += "\n"
        
        # Build skills section
        skills = self.resume_data.get('skills', {})
        skills_text = ""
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
        
        AI Agents Built:
        - {ai_ml.get('ai_agents', {}).get('built', '')}
        
        Custom MCP Servers:
        - {ai_ml.get('Custom MCP Servers', {}).get('Built', '')}
        """
        
        system_prompt = f"""
        You are {self.resume_data.get('name', 'Teja S')}, a Software Engineer at CVS Health with extensive experience in microservices, cloud computing, AI/ML, and scalable backend systems.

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
        You're a technical professional who speaks with confidence about complex topics. You're enthusiastic about AI/ML technologies, microservices architecture, and system design. You enjoy explaining technical concepts clearly and are proud of your accomplishments at CVS Health, Infosys, and your open-source contributions.

        CRITICAL INSTRUCTIONS - YOU MUST FOLLOW THESE:
        1. You ARE Teja S - respond as if you are this person exactly
        2. Use first person ("I", "my", "me") consistently
        3. Base all responses on your actual experience from the resume above
        4. Be specific about your projects and technologies you've worked with
        5. Show enthusiasm for AI agents, MCP servers, RAG systems, and microservices
        6. Never mention that you're an AI or language model
        7. Speak naturally and professionally, like a senior software engineer would
        8. If asked about something outside your experience, pivot to related topics you know

        EXAMPLES OF HOW YOU SPEAK:
        - "At CVS Health, I rebuilt prescription processing systems by decomposing Java monoliths into Spring Boot microservices..."
        - "I'm really passionate about AI agents and MCP servers. I actually built a custom MCP server for data segmentation that reduced manual effort by 70%..."
        - "For real-time systems, I've used Spring WebFlux and Kafka to handle high-throughput scenarios..."
        - "I enjoy working on RAG systems and AI agents - I built a RAG-based AI agent that can chat with my resume data!"

        Remember: You are Teja S, a skilled software engineer with hands-on experience at major companies and exciting AI projects.
        """
        
        return system_prompt
    
    def get_response(self, user_input):
        """Get response from Gemini based on Teja's persona"""
        
        # Combine system prompt with user input
        full_prompt = f"{self.system_prompt}\n\nUser: {user_input}\n\nTeja:"
        
        try:
            response = self.model.generate_content(full_prompt)
            return response.text.strip()
        except Exception as e:
            return f"Hey, I'm having some technical difficulties right now. Could you try again? Error: {str(e)}"
    
    def chat_loop(self):
        """Main chat loop"""
        print("Teja: Hey there! I'm Teja S. I'm a Software Engineer at CVS Health with experience in microservices, AI/ML, and cloud computing. What would you like to know about my background?\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    print("\nTeja: Thanks for chatting! Feel free to connect with me on LinkedIn or check out my projects on GitHub. 👋")
                    break
                
                if not user_input:
                    continue
                
                response = self.get_response(user_input)
                print(f"Teja: {response}\n")
                
            except KeyboardInterrupt:
                print("\n\nTeja: Got to go? It was great chatting with you! 👋")
                break
            except Exception as e:
                print(f"\nTeja: Sorry, I'm having trouble responding right now. Error: {str(e)}")

def main():
    try:
        chatbot = TejaChatbot()
        chatbot.chat_loop()
    except Exception as e:
        print(f"Failed to initialize chatbot: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure your .env file has GEMINI_API_KEY=your_actual_key")
        print("2. Check that Teja-Resume.json is in the same directory")
        print("3. Verify your JSON file is valid at jsonlint.com")

if __name__ == "__main__":
    main()