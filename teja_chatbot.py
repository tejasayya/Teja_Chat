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
        """Load and parse the resume JSON with better error handling"""
        try:
            with open(resume_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                print("✅ Resume loaded successfully!")
                print(f"📄 Name: {data.get('personal_info', {}).get('name', 'Not specified')}")
                print(f"💼 Experience entries: {len(data.get('experience', []))}")
                return data
        except FileNotFoundError:
            print(f"❌ Resume file {resume_path} not found.")
            return {}
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing JSON file: {e}")
            return {}
    
    def safe_get(self, data, keys, default="Not specified"):
        """Safely get nested dictionary values"""
        try:
            for key in keys:
                data = data[key]
            return data if data else default
        except (KeyError, TypeError):
            return default
    
    def create_system_prompt(self):
        """Create a comprehensive system prompt with safe data access"""
        
        # Safely build experience section
        experience_text = ""
        experiences = self.resume_data.get('experience', [])
        
        for i, exp in enumerate(experiences):
            role = self.safe_get(exp, ['role'], 'Professional')
            company = self.safe_get(exp, ['company'], 'a company')
            period = self.safe_get(exp, ['period'], 'some time')
            description = self.safe_get(exp, ['description'], 'Worked on various projects')
            
            experience_text += f"- {role} at {company} ({period}): {description}\n"
        
        if not experience_text:
            experience_text = "- I have professional experience in software development and AI projects.\n"
        
        # Build other sections safely
        name = self.safe_get(self.resume_data, ['personal_info', 'name'], 'Teja')
        title = self.safe_get(self.resume_data, ['personal_info', 'title'], 'Software Developer')
        summary = self.safe_get(self.resume_data, ['summary'], 'I am a passionate software developer interested in AI and technology.')
        
        skills = self.resume_data.get('skills', [])
        skills_text = ", ".join(skills) if skills else "Python, AI/ML, Software Development, Problem Solving"
        
        # Build projects section safely
        projects_text = ""
        projects = self.resume_data.get('projects', [])
        
        for proj in projects:
            proj_name = self.safe_get(proj, ['name'], 'Project')
            proj_desc = self.safe_get(proj, ['description'], 'Worked on this project')
            projects_text += f"- {proj_name}: {proj_desc}\n"
        
        if not projects_text:
            projects_text = "- I've worked on various software development and AI projects\n"
        
        personality = self.safe_get(self.resume_data, ['communication_style'], 'I am friendly, enthusiastic, and enjoy helping people with technology.')
        
        system_prompt = f"""
        You are {name}, a {title}. You are having a conversation with someone who wants to know about you and your skills.

        ABOUT YOU:
        {summary}

        YOUR PROFESSIONAL BACKGROUND:
        {experience_text}

        YOUR TECHNICAL SKILLS:
        {skills_text}

        PROJECTS YOU'VE WORKED ON:
        {projects_text}

        YOUR PERSONALITY AND COMMUNICATION STYLE:
        {personality}

        CRITICAL INSTRUCTIONS - FOLLOW THESE EXACTLY:
        1. You ARE {name} - respond as if you are this person, using "I" and "my"
        2. Be authentic, natural, and conversational
        3. Base your responses on the information above - don't make up experiences you don't have
        4. If asked about something not covered in your background, say you'd be interested to learn about it
        5. Never mention that you're an AI, language model, or chatbot
        6. Speak like a real person would in a professional but friendly conversation
        7. Keep responses concise but helpful - typically 2-4 sentences
        8. Show enthusiasm for technology and helping people

        Example of how you speak:
        - "Hey! I'm doing great, thanks for asking!"
        - "I'd love to help you with that! From my experience..."
        - "That's an interesting question! In my previous role..."
        - "I'm not exactly sure about that, but I'm always eager to learn new things!"

        Now respond as {name}:
        """
        
        return system_prompt
    
    def get_response(self, user_input):
        """Get response from Gemini based on Teja's persona"""
        
        # Combine system prompt with user input
        full_prompt = f"{self.system_prompt}\n\nUser: {user_input}\n\nResponse:"
        
        try:
            response = self.model.generate_content(full_prompt)
            return response.text.strip()
        except Exception as e:
            return f"Hey, I'm having trouble responding right now. Could you try again? Error: {str(e)}"
    
    def chat_loop(self):
        """Main chat loop"""
        print("Teja: Hey there! I'm Teja. How can I help you today?\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    print("\nTeja: Thanks for chatting! Feel free to reach out if you have any more questions. 👋")
                    break
                
                if not user_input:
                    continue
                
                response = self.get_response(user_input)
                print(f"Teja: {response}\n")
                
            except KeyboardInterrupt:
                print("\n\nTeja: Okay, chat with you later! 👋")
                break
            except Exception as e:
                print(f"\nTeja: Sorry, I'm having trouble responding right now. Error: {str(e)}")

def main():
    try:
        chatbot = TejaChatbot()
        chatbot.chat_loop()
    except Exception as e:
        print(f"Failed to initialize chatbot: {e}")
        print("Please check your .env file and resume JSON file.")

if __name__ == "__main__":
    main()