"""
LLM Integration (Groq and Google Gemini)
Provides unified interface for different LLM providers
"""

from abc import ABC, abstractmethod
from typing import List
from config import Config


class BaseLLM(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    def generate(self, prompt: str, context: str = None) -> str:
        """
        Generate response from LLM
        
        Args:
            prompt: User query/prompt
            context: Additional context (retrieved documents)
            
        Returns:
            Generated response
        """
        pass


class GroqLLM(BaseLLM):
    """Groq API integration"""
    
    def __init__(self):
        """Initialize Groq client"""
        try:
            from groq import Groq
            self.client = Groq(api_key=Config.GROQ_API_KEY)
            self.model = Config.GROQ_MODEL
            print(f"✓ Groq initialized with model: {self.model}")
        except ImportError:
            raise ImportError("groq package not installed. Install with: pip install groq")
    
    def generate(self, prompt: str, context: str = None) -> str:
        """
        Generate response using Groq
        
        Args:
            prompt: User query
            context: Retrieved context from vector database
            
        Returns:
            Generated response
        """
        # Build system message with context
        system_message = "You are a helpful assistant. Answer questions based on the provided context. If the context doesn't contain the answer, say so clearly."
        
        if context:
            system_message += f"\n\nContext:\n{context}"
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            return f"Error generating response: {str(e)}"


class GeminiLLM(BaseLLM):
    """Google Gemini model integration"""
    
    def __init__(self):
        """Initialize Gemini client"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=Config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
            print(f"✓ Gemini initialized with model: {Config.GEMINI_MODEL}")
        except ImportError:
            raise ImportError("google-generativeai package not installed. Install with: pip install google-generativeai")
    
    def generate(self, prompt: str, context: str = None) -> str:
        """
        Generate response using Gemini
        
        Args:
            prompt: User query
            context: Retrieved context from vector database
            
        Returns:
            Generated response
        """
        # Build prompt with context
        full_prompt = prompt
        
        if context:
            full_prompt = f"""You are a helpful and accurate assistant.
Answer the question based ONLY on the provided context below.
If the context does not contain the answer, say 'I cannot find the answer in the provided documents.'
Do NOT make up or hallucinate information.

Context:
{context}

Question: {prompt}

Answer:"""
        
        try:
            response = self.model.generate_content(full_prompt)
            return response.text
        
        except Exception as e:
            return f"Error generating response: {str(e)}"


class DummyLLM(BaseLLM):
    """Dummy LLM for testing without API keys"""
    
    def generate(self, prompt: str, context: str = None) -> str:
        """
        Generate dummy response
        
        Args:
            prompt: User query
            context: Retrieved context
            
        Returns:
            Dummy response
        """
        return f"This is a dummy response for query: '{prompt}'. Context length: {len(context) if context else 0} chars."


class LLMFactory:
    """Factory for creating LLM instances"""
    
    @staticmethod
    def create_llm() -> BaseLLM:
        """
        Create LLM instance based on config
        
        Returns:
            LLM instance
            
        Raises:
            ValueError: If provider not recognized
        """
        provider = Config.LLM_PROVIDER.lower()
        
        if provider == "groq":
            return GroqLLM()
        elif provider == "gemini":
            return GeminiLLM()
        elif provider == "dummy":
            return DummyLLM()
        else:
            raise ValueError(f"Unknown LLM provider: {provider}")


def get_llm() -> BaseLLM:
    """
    Get LLM instance
    
    Returns:
        LLM instance
    """
    return LLMFactory.create_llm()
