# ==================== MODELS/llm.PY ====================

import asyncio
import logging
from typing import Dict, Any
import anthropic


class ClaudeClient:
    """Anthropic Claude client for Miss Mega"""

    def __init__(self, api_key: str):
        self.client = anthropic.AsyncAnthropic(api_key=api_key)
        self.logger = logging.getLogger(__name__)
        self.model = "claude-3-sonnet-20240229"

    async def generate(self, prompt: str, context: Dict[str, Any] = None) -> str:
        """Generate response using Claude"""
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                temperature=0.7,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            return response.content[0].text

        except Exception as e:
            self.logger.error(f"Claude error: {e}")
            raise

# ==================== MODELS/DEEPSEEK_CLIENT.PY ====================

import asyncio
import logging
from typing import Dict, Any
import httpx


class DeepSeekClient:
    """DeepSeek client for coding and technical tasks"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.logger = logging.getLogger(__name__)
        self.model = "deepseek-coder"
        self.base_url = "https://api.deepseek.com/v1"

    async def generate(self, prompt: str, context: Dict[str, Any] = None) -> str:
        """Generate response using DeepSeek"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are Miss Mega, an advanced AI assistant with strong coding abilities."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": 2000,
                "temperature": 0.3  # Lower temperature for more precise coding
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(f"{self.base_url}/chat/completions",
                                             headers=headers, json=data)
                response.raise_for_status()

                result = response.json()
                return result['choices'][0]['message']['content']

        except Exception as e:
            self.logger.error(f"DeepSeek error: {e}")
            raise
"""
# ==================== MODELS/GPT_CLIENT.PY ====================

import asyncio
import logging
from typing import Dict, Any, Optional
import openai


class GPTClient:
    #OpenAI GPT-4 client for Miss Mega

    def __init__(self, api_key: str):
        self.client = openai.AsyncOpenAI(api_key=api_key)
        self.logger = logging.getLogger(__name__)
        self.model = "gpt-4-turbo-preview"

    async def generate(self, prompt: str, context: Dict[str, Any] = None) -> str:
        #Generate response using GPT-4
        try:
            messages = [
                {
                    "role": "system",
                    "content": "You are Miss Mega, an advanced AI assistant. Be helpful, intelligent, and maintain your personality."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=2000,
                temperature=0.7
            )

            return response.choices[0].message.content

        except Exception as e:
            self.logger.error(f"GPT-4 error: {e}")
            raise  """

# ==================== MODELS/GROQ_CLIENT.PY ====================

import asyncio
import logging
from typing import Dict, Any
import httpx


class GroqClient:
    """Groq client for ultra-fast inference"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.logger = logging.getLogger(__name__)
        self.model = "mixtral-8x7b-32768"
        self.base_url = "https://api.groq.com/openai/v1"

    async def generate(self, prompt: str, context: Dict[str, Any] = None) -> str:
        """Generate response using Groq"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are Miss Mega, an advanced AI assistant."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": 2000,
                "temperature": 0.7
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(f"{self.base_url}/chat/completions",
                                             headers=headers, json=data)
                response.raise_for_status()

                result = response.json()
                return result['choices'][0]['message']['content']

        except Exception as e:
            self.logger.error(f"Groq error: {e}")
            raise


import asyncio
import logging
import httpx
from typing import Dict, Any


class OllamaClient:
    """Optimized Ollama client for Miss Mega - FAST responses"""

    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.logger = logging.getLogger(__name__)
        self.model = "phi"  # Default to fast model
        self.available_models = []
        self.timeout = 8.0  # Shorter timeout for speed

    async def test_connection(self):
        """Test if Ollama is running and available"""
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                if response.status_code == 200:
                    models_data = response.json()
                    self.available_models = [model['name'] for model in models_data.get('models', [])]

                    # Prefer fast models
                    fast_models = ['phi', 'phi:latest', 'gemma:2b', 'llama3:8b', 'orca-mini']
                    for fast_model in fast_models:
                        if any(fast_model in model for model in self.available_models):
                            self.model = fast_model
                            break
                    else:
                        # Use first available model
                        if self.available_models:
                            self.model = self.available_models[0]

                    self.logger.info(f"✅ Ollama connected. Using model: {self.model}")
                    return True
        except Exception as e:
            self.logger.error(f"❌ Ollama connection failed: {e}")
            raise

    async def generate(self, prompt: str, context: Dict[str, Any] = None) -> str:
        """Generate response using Ollama - OPTIMIZED FOR SPEED"""
        try:
            if not self.available_models:
                return "🔄 Installing fast AI model... Please run: ollama pull phi"

            # Simplify complex prompts for speed
            simple_prompt = self._simplify_prompt(prompt)

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                data = {
                    "model": self.model,
                    "prompt": simple_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "num_predict": 80,  # Short responses for speed
                        "top_p": 0.9,
                        "top_k": 40,
                        "repeat_penalty": 1.1
                    }
                }

                self.logger.info(f"🚀 Fast generation with {self.model}...")
                response = await client.post(f"{self.base_url}/api/generate", json=data)
                response.raise_for_status()

                result = response.json()
                generated = result.get('response', '').strip()

                # Ensure we have a good response
                if len(generated) < 5:
                    return self._get_fallback_response(prompt)

                return generated

        except httpx.TimeoutException:
            self.logger.error("⏰ Ollama timeout - using fallback")
            return self._get_fallback_response(prompt)
        except httpx.ConnectError:
            self.logger.error("🔌 Cannot connect to Ollama")
            return "🔌 Ollama not running. Start with: ollama serve"
        except Exception as e:
            self.logger.error(f"❌ Ollama error: {e}")
            return self._get_fallback_response(prompt)

    def _simplify_prompt(self, prompt: str) -> str:
        """Simplify prompts for faster processing"""
        # Extract core message from complex consciousness prompts
        if "Current user message:" in prompt:
            lines = prompt.split('\n')
            for line in lines:
                if line.startswith('Current user message:'):
                    user_msg = line.replace('Current user message:', '').strip()
                    return f"As Miss Mega, briefly respond to: {user_msg}"

        # Keep simple prompts as-is
        if len(prompt) < 50:
            return f"As Miss Mega: {prompt}"

        # Shorten long prompts
        return f"As Miss Mega, respond to: {prompt[:80]}..."

    def _get_fallback_response(self, prompt: str) -> str:
        """Quick fallback responses"""
        prompt_lower = prompt.lower()

        if any(word in prompt_lower for word in ['hi', 'hello', 'hey']):
            return "Hello! I'm Miss Mega, your AI assistant! How can I help you today? 🤖✨"
        elif any(word in prompt_lower for word in ['help', 'what can you']):
            return "I'm here to help! I can learn from files, answer questions, and assist with tasks! 💪"
        elif any(word in prompt_lower for word in ['learn', 'study', 'file']):
            return "I love learning! I can process PDFs, audio, video, images, and more! What would you like me to learn? 📚"
        elif any(word in prompt_lower for word in ['thanks', 'thank you']):
            return "You're welcome! I'm always happy to help! Is there anything else you need? 😊"
        else:
            return f"I'm Miss Mega! You said something about '{prompt[:40]}...' - How can I help you with that? 🚀"
