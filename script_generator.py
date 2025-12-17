import os
import uuid
import re
from typing import Dict, List
from google import genai
from google.genai import types

class ScriptGenerator:
    def __init__(self):
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        self.client = genai.Client(api_key=api_key)
        self.conversations = {}
        self.genre_contexts = {
            'thriller': 'thriller with tension, suspense, and dramatic pacing',
            'comedy': 'comedy with witty dialogue, humor, and comedic timing',
            'drama': 'drama with emotional depth, character development, and compelling conflicts',
            'action': 'action with dynamic scenes, fast-paced dialogue, and exciting sequences',
            'horror': 'horror with suspenseful atmosphere, psychological tension, and frightening elements',
            'sci-fi': 'science fiction with futuristic concepts, technological elements, and imaginative world-building',
            'romance': 'romance with emotional connections, relationship development, and heartfelt moments',
            'fantasy': 'fantasy with magical elements, epic quests, and imaginative worlds'
        }
        
    def create_new_conversation(self) -> str:
        conversation_id = str(uuid.uuid4())
        self.conversations[conversation_id] = []
        return conversation_id
    
    def _clean_response(self, text: str) -> str:
        """Remove HTML tags and clean up unwanted formatting from the response."""
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'^>\s*', '', text, flags=re.MULTILINE)
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        text = text.strip()
        return text
    
    def _get_system_prompt(self, genre: str, feature_type: str) -> str:
        genre_context = self.genre_contexts.get(genre.lower(), 'general screenplay')
        
        base_prompt = f"""You are ScriptSmith, an expert AI screenwriter specialized in creating professional movie scripts.
You have deep knowledge of screenplay formatting, character development, story structure, and {genre_context}.

Your capabilities include:
- Writing dialogue that feels natural and character-specific
- Creating detailed scene descriptions with proper INT/EXT formatting
- Developing complex characters with depth and motivation
- Structuring scenes with proper screenplay conventions
- Maintaining story continuity and character consistency
- Providing creative suggestions for plot development

Current focus: {feature_type}
Genre: {genre}

FORMATTING GUIDELINES:
- Use standard screenplay format
- Scene headings: INT. or EXT. followed by location and time
- Character names in CAPS before dialogue
- Action lines in present tense
- Parentheticals for character direction when needed

Provide creative, detailed, and professionally formatted responses."""

        if feature_type == 'dialogue':
            return base_prompt + "\n\nFocus on creating realistic, character-driven dialogue with natural flow and subtext."
        elif feature_type == 'scene':
            return base_prompt + "\n\nFocus on complete scene structure with setting, action, and dialogue properly formatted."
        elif feature_type == 'character':
            return base_prompt + "\n\nFocus on detailed character development including backstory, motivations, personality traits, and character arcs."
        elif feature_type == 'structure':
            return base_prompt + "\n\nFocus on story structure, act breaks, plot points, and narrative architecture."
        else:
            return base_prompt
    
    def generate_response(
        self,
        user_message: str,
        genre: str = 'general',
        feature_type: str = 'dialogue',
        conversation_id: str = None
    ) -> Dict:
        if conversation_id is None or conversation_id not in self.conversations:
            conversation_id = self.create_new_conversation()
        
        conversation_history = self.conversations[conversation_id]
        
        system_prompt = self._get_system_prompt(genre, feature_type)
        
        messages = []
        
        for msg in conversation_history:
            messages.append(types.Content(role="user", parts=[types.Part(text=msg['user'])]))
            messages.append(types.Content(role="model", parts=[types.Part(text=msg['assistant'])]))
        
        messages.append(types.Content(role="user", parts=[types.Part(text=user_message)]))
        
        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.9,
                    top_p=0.95,
                    top_k=40,
                    max_output_tokens=2048
                )
            )
            
            raw_response = response.text if response.text else "I apologize, but I couldn't generate a response. Please try again."
            assistant_response = self._clean_response(raw_response)
            
            self.conversations[conversation_id].append({
                'user': user_message,
                'assistant': assistant_response
            })
            
            return {
                'response': assistant_response,
                'conversation_id': conversation_id,
                'genre': genre,
                'feature_type': feature_type
            }
            
        except Exception as e:
            error_message = f"Error generating response: {str(e)}"
            return {
                'response': f"I encountered an error while processing your request. Please check your API key and try again. Error: {str(e)}",
                'conversation_id': conversation_id,
                'error': error_message
            }
    
    def get_conversation_context(self, conversation_id: str) -> List[Dict]:
        return self.conversations.get(conversation_id, [])
