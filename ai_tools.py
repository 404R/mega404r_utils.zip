# === utils/ai_tools.py ===
"""
Enhanced AI-specific utilities and processing for Mega404r
Complete toolkit for AI response processing, provider optimization, and intelligent task management
"""

import asyncio
import json
import re
import time
import logging
import hashlib
import statistics
from typing import Dict, List, Any, Optional, Tuple, Union, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import base64
import io
from pathlib import Path
import pickle
import threading
from collections import defaultdict, deque
import numpy as np

# Set up logging
logger = logging.getLogger(__name__)


class TaskComplexity(Enum):
    """Task complexity levels"""
    SIMPLE = "simple"
    MEDIUM = "medium"
    COMPLEX = "complex"
    EXPERT = "expert"


class TaskUrgency(Enum):
    """Task urgency levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ResponseQuality(Enum):
    """Response quality ratings"""
    POOR = 1
    FAIR = 2
    GOOD = 3
    EXCELLENT = 4
    OUTSTANDING = 5


@dataclass
class TaskAnalysis:
    """Comprehensive task analysis results"""
    task_id: str
    original_task: str
    intent: str
    complexity: TaskComplexity
    urgency: TaskUrgency
    estimated_time: float
    required_tools: List[str]
    recommended_provider: str
    alternative_providers: List[str]
    preprocessing_steps: List[str]
    confidence_score: float
    keywords: List[str]
    task_type: str
    requires_context: bool
    multi_step: bool
    timestamp: str


@dataclass
class ProviderPerformance:
    """Provider performance metrics"""
    provider_name: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    average_response_time: float
    average_quality_score: float
    success_rate: float
    strengths: List[str]
    weaknesses: List[str]
    recent_performance: List[float]
    uptime_percentage: float
    last_updated: str


@dataclass
class ConversationTurn:
    """Single conversation turn"""
    turn_id: str
    timestamp: str
    user_input: str
    assistant_response: str
    provider_used: str
    response_time: float
    quality_score: float
    intent: str
    satisfaction_score: Optional[float] = None
    metadata: Dict[str, Any] = None


class AIResponseProcessor:
    """Enhanced AI response processing with advanced features"""

    def __init__(self):
        self.emotion_patterns = {
            'happy': ['😊', '😄', '🎉', '✨', 'great', 'awesome', 'fantastic', 'wonderful'],
            'sad': ['😢', '😞', '💔', 'sorry', 'unfortunate', 'disappointing'],
            'excited': ['🚀', '⚡', '🔥', 'amazing', 'incredible', 'outstanding'],
            'concerned': ['⚠️', '🤔', '😟', 'worried', 'concerned', 'careful'],
            'confident': ['💪', '✅', '👍', 'definitely', 'certainly', 'absolutely']
        }

        self.technical_patterns = {
            'code_blocks': r'```(\w+)?\n(.*?)\n```',
            'inline_code': r'`([^`]+)`',
            'urls': r'https?://[^\s<>"]+',
            'file_paths': r'[a-zA-Z]:[\\\/][\w\\\/.-]+|\/[\w\/.-]+',
            'ip_addresses': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
            'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'commands': r'\$\s([^\n]+)',
            'api_keys': r'[a-zA-Z0-9]{32,}'
        }

    def clean_response(self, text: str, output_format: str = "general") -> str:
        """Enhanced response cleaning with format-specific processing"""
        if not text:
            return ""

        # Remove excessive whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {2,}', ' ', text)

        if output_format == "voice":
            return self._clean_for_voice(text)
        elif output_format == "terminal":
            return self._clean_for_terminal(text)
        elif output_format == "markdown":
            return self._clean_for_markdown(text)
        elif output_format == "html":
            return self._clean_for_html(text)
        else:
            return self._clean_general(text)

    def _clean_for_voice(self, text: str) -> str:
        """Clean text specifically for voice output"""
        # Remove URLs for voice
        text = re.sub(self.technical_patterns['urls'], 'link', text)

        # Remove markdown formatting
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
        text = re.sub(r'\*(.*?)\*', r'\1', text)
        text = re.sub(r'`(.*?)`', r'\1', text)
        text = re.sub(r'#{1,6}\s', '', text)

        # Replace code blocks with voice-friendly descriptions
        text = re.sub(r'```[\w]*\n(.*?)\n```', r'[Code block containing \1]', text, flags=re.DOTALL)

        # Replace emojis with words
        emoji_to_word = {
            '🤖': 'robot', '✅': 'checkmark', '❌': 'error', '⚠️': 'warning',
            '🔍': 'search', '🌐': 'web', '🔒': 'security', '📊': 'chart',
            '💻': 'computer', '📝': 'note', '🎯': 'target', '⭐': 'star',
            '🚀': 'rocket', '⚡': 'lightning', '🔥': 'fire', '💡': 'lightbulb'
        }

        for emoji, word in emoji_to_word.items():
            text = text.replace(emoji, f' {word} ')

        # Clean up spacing
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def _clean_for_terminal(self, text: str) -> str:
        """Clean text for terminal output"""
        # Preserve code formatting but clean up excess
        return text.strip()

    def _clean_for_markdown(self, text: str) -> str:
        """Clean and enhance markdown formatting"""
        # Ensure proper markdown structure
        text = re.sub(r'^(#{1,6})\s*(.+)$', r'\1 \2', text, flags=re.MULTILINE)
        return text.strip()

    def _clean_for_html(self, text: str) -> str:
        """Convert markdown to clean HTML"""
        # Basic markdown to HTML conversion
        text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
        text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
        text = re.sub(r'`(.*?)`', r'<code>\1</code>', text)
        text = re.sub(r'^(#{1,6})\s(.+)$', self._convert_headers, text, flags=re.MULTILINE)
        return text.strip()

    def _clean_general(self, text: str) -> str:
        """General purpose cleaning"""
        # Fix common formatting issues
        text = re.sub(r'\*\*(.*?)\*\*', r'*\1*', text)  # Convert ** to *
        text = re.sub(r'#{1,6}\s', '', text)  # Remove markdown headers for general use
        return text.strip()

    def _convert_headers(self, match):
        """Convert markdown headers to HTML"""
        level = len(match.group(1))
        content = match.group(2)
        return f'<h{level}>{content}</h{level}>'

    def extract_structured_data(self, text: str) -> Dict[str, Any]:
        """Extract structured data from response"""
        structured = {
            'code_blocks': [],
            'urls': [],
            'emails': [],
            'file_paths': [],
            'commands': [],
            'technical_terms': [],
            'action_items': [],
            'questions': [],
            'statistics': [],
            'dates': [],
            'phone_numbers': []
        }

        # Extract code blocks
        code_matches = re.findall(self.technical_patterns['code_blocks'], text, re.DOTALL)
        for language, code in code_matches:
            structured['code_blocks'].append({
                'language': language or 'text',
                'code': code.strip(),
                'lines': len(code.strip().split('\n'))
            })

        # Extract URLs
        structured['urls'] = re.findall(self.technical_patterns['urls'], text)

        # Extract emails
        structured['emails'] = re.findall(self.technical_patterns['emails'], text)

        # Extract file paths
        structured['file_paths'] = re.findall(self.technical_patterns['file_paths'], text)

        # Extract commands
        structured['commands'] = re.findall(self.technical_patterns['commands'], text)

        # Extract action items
        action_patterns = [
            r'(?:you should|you need to|try to|consider|recommend|suggest) ([^.!?\n]+)',
            r'(?:action item|todo|task|step \d+):\s*([^.!?\n]+)',
            r'(?:next|then|finally),?\s*([^.!?\n]+)'
        ]

        for pattern in action_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            structured['action_items'].extend(matches)

        # Extract questions
        structured['questions'] = re.findall(r'[^.!?]*\?', text)

        # Extract statistics/numbers
        structured['statistics'] = re.findall(r'\b\d+(?:\.\d+)?%?\b', text)

        # Extract dates
        date_patterns = [
            r'\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b',
            r'\b\d{4}-\d{2}-\d{2}\b',
            r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b'
        ]

        for pattern in date_patterns:
            structured['dates'].extend(re.findall(pattern, text, re.IGNORECASE))

        return structured

    def detect_intent(self, text: str) -> str:
        """Enhanced intent detection with confidence scoring"""
        text_lower = text.lower()

        intent_patterns = {
            'search': {
                'keywords': ['search', 'find', 'look up', 'what is', 'who is', 'when is', 'where is', 'how to find'],
                'patterns': [r'\bwhat\s+is\b', r'\bwho\s+is\b', r'\bwhere\s+is\b'],
                'weight': 1.0
            },
            'create': {
                'keywords': ['create', 'make', 'generate', 'write', 'compose', 'build', 'design', 'develop'],
                'patterns': [r'\bmake\s+me\b', r'\bcreate\s+a\b', r'\bgenerate\s+a\b'],
                'weight': 1.2
            },
            'analyze': {
                'keywords': ['analyze', 'explain', 'break down', 'summarize', 'review', 'examine', 'evaluate'],
                'patterns': [r'\bexplain\s+how\b', r'\banalyze\s+this\b'],
                'weight': 1.1
            },
            'code': {
                'keywords': ['code', 'program', 'function', 'algorithm', 'debug', 'script', 'programming'],
                'patterns': [r'\bwrite\s+code\b', r'\bdebug\s+this\b', r'\bfunction\s+to\b'],
                'weight': 1.3
            },
            'security': {
                'keywords': ['scan', 'vulnerability', 'security', 'pentest', 'kali', 'nmap', 'exploit'],
                'patterns': [r'\bscan\s+for\b', r'\bsecurity\s+test\b'],
                'weight': 1.4
            },
            'automation': {
                'keywords': ['automate', 'fill form', 'submit', 'workflow', 'batch'],
                'patterns': [r'\bfill\s+out\b', r'\bautomate\s+this\b'],
                'weight': 1.2
            },
            'help': {
                'keywords': ['help', 'how', 'tutorial', 'guide', 'instructions', 'show me'],
                'patterns': [r'\bhow\s+do\s+i\b', r'\bshow\s+me\s+how\b'],
                'weight': 0.9
            },
            'chat': {
                'keywords': ['hello', 'hi', 'thanks', 'thank you', 'bye', 'goodbye'],
                'patterns': [r'\bhello\b', r'\bthanks\b'],
                'weight': 0.8
            }
        }

        intent_scores = {}

        for intent, config in intent_patterns.items():
            score = 0

            # Keyword matching
            for keyword in config['keywords']:
                if keyword in text_lower:
                    score += config['weight']

            # Pattern matching
            for pattern in config.get('patterns', []):
                if re.search(pattern, text_lower):
                    score += config['weight'] * 1.5

            intent_scores[intent] = score

        # Return highest scoring intent, or 'general' if none
        if intent_scores and max(intent_scores.values()) > 0:
            return max(intent_scores, key=intent_scores.get)

        return 'general'

    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities and important information"""
        entities = {
            'people': [],
            'organizations': [],
            'locations': [],
            'technologies': [],
            'tools': [],
            'programming_languages': [],
            'file_types': [],
            'protocols': []
        }

        # Technology patterns
        tech_patterns = {
            'programming_languages': [
                'python', 'javascript', 'java', 'c++', 'c#', 'ruby', 'php', 'go', 'rust',
                'swift', 'kotlin', 'typescript', 'scala', 'perl', 'r', 'matlab'
            ],
            'tools': [
                'docker', 'kubernetes', 'git', 'jenkins', 'ansible', 'terraform',
                'nmap', 'wireshark', 'metasploit', 'burp suite', 'selenium'
            ],
            'protocols': [
                'http', 'https', 'ftp', 'ssh', 'tcp', 'udp', 'smtp', 'imap', 'pop3'
            ]
        }

        text_lower = text.lower()

        for category, items in tech_patterns.items():
            for item in items:
                if item in text_lower:
                    entities[category].append(item)

        # Extract file types
        file_extensions = re.findall(r'\.([a-zA-Z0-9]{2,4})\b', text)
        entities['file_types'] = list(set(file_extensions))

        return entities

    def assess_response_quality(self, response: str, original_query: str) -> Dict[str, Any]:
        """Assess the quality of an AI response"""
        assessment = {
            'overall_score': 0.0,
            'completeness': 0.0,
            'relevance': 0.0,
            'clarity': 0.0,
            'actionability': 0.0,
            'technical_accuracy': 0.0,
            'length_appropriateness': 0.0,
            'issues': [],
            'strengths': []
        }

        if not response or len(response.strip()) < 10:
            assessment['issues'].append("Response too short")
            return assessment

        response_lower = response.lower()
        query_lower = original_query.lower()

        # Assess completeness
        if len(response) > 100:
            assessment['completeness'] += 0.3
        if len(response) > 300:
            assessment['completeness'] += 0.4
        if "..." not in response:
            assessment['completeness'] += 0.3

        # Assess relevance
        query_words = set(query_lower.split())
        response_words = set(response_lower.split())
        overlap = len(query_words.intersection(response_words))
        if overlap > 0:
            assessment['relevance'] = min(1.0, overlap / len(query_words))

        # Assess clarity
        sentences = response.split('.')
        if len(sentences) > 1:
            assessment['clarity'] += 0.3
        if any(word in response_lower for word in ['however', 'therefore', 'because', 'first', 'second']):
            assessment['clarity'] += 0.4
        if response.count('?') < len(response) / 50:  # Not too many questions
            assessment['clarity'] += 0.3

        # Assess actionability
        action_words = ['should', 'can', 'try', 'use', 'install', 'run', 'execute', 'configure']
        action_count = sum(1 for word in action_words if word in response_lower)
        assessment['actionability'] = min(1.0, action_count / 3)

        # Assess technical accuracy (basic checks)
        if 'code' in query_lower and '```' in response:
            assessment['technical_accuracy'] += 0.5
        if any(word in response_lower for word in ['documentation', 'official', 'recommended']):
            assessment['technical_accuracy'] += 0.3
        if 'error' not in response_lower or 'warning' in response_lower:
            assessment['technical_accuracy'] += 0.2

        # Length appropriateness
        query_length = len(original_query)
        response_length = len(response)
        ideal_ratio = 3 if query_length < 50 else 2
        actual_ratio = response_length / query_length if query_length > 0 else 0

        if 0.5 <= actual_ratio / ideal_ratio <= 2:
            assessment['length_appropriateness'] = 1.0
        else:
            assessment['length_appropriateness'] = max(0.1, 1 - abs(actual_ratio - ideal_ratio) / ideal_ratio)

        # Calculate overall score
        weights = {
            'completeness': 0.2,
            'relevance': 0.25,
            'clarity': 0.2,
            'actionability': 0.15,
            'technical_accuracy': 0.15,
            'length_appropriateness': 0.05
        }

        assessment['overall_score'] = sum(
            assessment[metric] * weight for metric, weight in weights.items()
        )

        # Identify strengths and issues
        if assessment['relevance'] > 0.8:
            assessment['strengths'].append("Highly relevant to query")
        if assessment['actionability'] > 0.7:
            assessment['strengths'].append("Provides actionable advice")
        if assessment['technical_accuracy'] > 0.8:
            assessment['strengths'].append("Technically accurate")

        if assessment['completeness'] < 0.3:
            assessment['issues'].append("Response seems incomplete")
        if assessment['clarity'] < 0.4:
            assessment['issues'].append("Could be clearer")
        if assessment['relevance'] < 0.3:
            assessment['issues'].append("Not very relevant to the query")

        return assessment

    def generate_response_summary(self, response: str) -> str:
        """Generate a concise summary of the response"""
        if len(response) < 100:
            return response

        # Extract key sentences
        sentences = [s.strip() for s in response.split('.') if len(s.strip()) > 20]

        if len(sentences) <= 2:
            return response

        # Score sentences by importance
        sentence_scores = {}
        keywords = ['important', 'key', 'main', 'first', 'recommend', 'should', 'must']

        for i, sentence in enumerate(sentences):
            score = 0
            sentence_lower = sentence.lower()

            # Position bonus (first and last sentences often important)
            if i == 0 or i == len(sentences) - 1:
                score += 2

            # Keyword bonus
            for keyword in keywords:
                if keyword in sentence_lower:
                    score += 1

            # Length penalty for very long sentences
            if len(sentence) > 200:
                score -= 1

            sentence_scores[sentence] = score

        # Select top sentences
        top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)[:2]
        summary = '. '.join([sentence for sentence, score in top_sentences]) + '.'

        return summary if len(summary) < len(response) * 0.8 else response


class ProviderOptimizer:
    """Advanced AI provider optimization with learning capabilities"""

    def __init__(self, data_file: str = "provider_performance.json"):
        self.data_file = Path(data_file)
        self.performance_data = {}
        self.provider_capabilities = {
            'openai': {
                'strengths': ['general', 'reasoning', 'analysis', 'complex', 'conversation'],
                'weaknesses': ['speed', 'cost'],
                'speed_rating': 'medium',
                'cost_rating': 'high',
                'reliability': 0.95,
                'max_tokens': 4096,
                'supports_streaming': True
            },
            'deepseek': {
                'strengths': ['coding', 'technical', 'debugging', 'programming', 'algorithms'],
                'weaknesses': ['creative', 'general_conversation'],
                'speed_rating': 'fast',
                'cost_rating': 'low',
                'reliability': 0.92,
                'max_tokens': 8192,
                'supports_streaming': True
            },
            'groq': {
                'strengths': ['speed', 'simple', 'factual', 'quick_responses'],
                'weaknesses': ['complex_reasoning', 'very_long_context'],
                'speed_rating': 'very_fast',
                'cost_rating': 'medium',
                'reliability': 0.88,
                'max_tokens': 2048,
                'supports_streaming': True
            },
            'kling': {
                'strengths': ['creative', 'artistic', 'storytelling', 'imagination', 'design'],
                'weaknesses': ['technical', 'factual', 'coding'],
                'speed_rating': 'medium',
                'cost_rating': 'medium',
                'reliability': 0.85,
                'max_tokens': 4096,
                'supports_streaming': False
            },
            'anthropic': {
                'strengths': ['complex', 'ethical', 'detailed', 'reasoning', 'analysis'],
                'weaknesses': ['speed', 'casual_conversation'],
                'speed_rating': 'slow',
                'cost_rating': 'high',
                'reliability': 0.97,
                'max_tokens': 8192,
                'supports_streaming': True
            },
            'ollama': {
                'strengths': ['privacy', 'offline', 'local', 'customizable'],
                'weaknesses': ['speed', 'capability', 'resources'],
                'speed_rating': 'slow',
                'cost_rating': 'free',
                'reliability': 0.75,
                'max_tokens': 2048,
                'supports_streaming': True
            }
        }

        self.load_performance_data()
        self.optimization_rules = self._initialize_optimization_rules()

    def _initialize_optimization_rules(self) -> Dict[str, Any]:
        """Initialize optimization rules"""
        return {
            'intent_mapping': {
                'code': ['deepseek', 'openai', 'anthropic'],
                'creative': ['kling', 'openai', 'anthropic'],
                'analysis': ['anthropic', 'openai', 'deepseek'],
                'quick': ['groq', 'deepseek', 'openai'],
                'complex': ['anthropic', 'openai', 'deepseek'],
                'security': ['openai', 'deepseek', 'anthropic'],
                'chat': ['groq', 'openai', 'kling']
            },
            'complexity_adjustments': {
                TaskComplexity.SIMPLE: {'prefer_fast': True, 'avoid_complex': True},
                TaskComplexity.MEDIUM: {'balanced': True},
                TaskComplexity.COMPLEX: {'prefer_capable': True, 'avoid_fast_only': True},
                TaskComplexity.EXPERT: {'require_advanced': True}
            },
            'urgency_adjustments': {
                TaskUrgency.LOW: {'optimize_cost': True},
                TaskUrgency.MEDIUM: {'balanced': True},
                TaskUrgency.HIGH: {'prefer_fast': True},
                TaskUrgency.CRITICAL: {'fastest_only': True}
            }
        }

    def load_performance_data(self):
        """Load performance data from file"""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.performance_data = {
                        provider: ProviderPerformance(**perf_data)
                        for provider, perf_data in data.items()
                    }
            except Exception as e:
                logger.error(f"Failed to load performance data: {e}")
                self._initialize_default_performance()
        else:
            self._initialize_default_performance()

    def _initialize_default_performance(self):
        """Initialize default performance data"""
        for provider in self.provider_capabilities:
            self.performance_data[provider] = ProviderPerformance(
                provider_name=provider,
                total_requests=0,
                successful_requests=0,
                failed_requests=0,
                average_response_time=0.0,
                average_quality_score=3.0,
                success_rate=1.0,
                strengths=self.provider_capabilities[provider]['strengths'],
                weaknesses=self.provider_capabilities[provider]['weaknesses'],
                recent_performance=[],
                uptime_percentage=100.0,
                last_updated=datetime.now().isoformat()
            )

    def save_performance_data(self):
        """Save performance data to file"""
        try:
            data = {
                provider: asdict(perf_data)
                for provider, perf_data in self.performance_data.items()
            }
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save performance data: {e}")

    def suggest_provider(self, task_analysis: TaskAnalysis,
                         available_providers: List[str] = None,
                         user_preferences: Dict[str, Any] = None) -> Tuple[str, List[str]]:
        """Suggest the best provider and alternatives"""

        if available_providers is None:
            available_providers = list(self.provider_capabilities.keys())

        user_preferences = user_preferences or {}

        # Score each provider
        provider_scores = {}

        for provider in available_providers:
            if provider not in self.provider_capabilities:
                continue

            score = self._calculate_provider_score(
                provider, task_analysis, user_preferences
            )
            provider_scores[provider] = score

        # Sort providers by score
        ranked_providers = sorted(
            provider_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        if not ranked_providers:
            return 'openai', []

        best_provider = ranked_providers[0][0]
        alternatives = [provider for provider, score in ranked_providers[1:4]]

        return best_provider, alternatives

    def _calculate_provider_score(self, provider: str,
                                  task_analysis: TaskAnalysis,
                                  user_preferences: Dict[str, Any]) -> float:
        """Calculate comprehensive score for a provider"""

        capabilities = self.provider_capabilities[provider]
        performance = self.performance_data.get(provider)

        score = 0.0

        # Base capability score
        intent = task_analysis.intent
        if intent in capabilities['strengths']:
            score += 10
        elif intent in capabilities['weaknesses']:
            score -= 5

        # Complexity matching
        complexity_bonus = {
            TaskComplexity.SIMPLE: {'fast': 5, 'simple': 5},
            TaskComplexity.MEDIUM: {'balanced': 3},
            TaskComplexity.COMPLEX: {'complex': 8, 'detailed': 6},
            TaskComplexity.EXPERT: {'advanced': 10, 'expert': 8}
        }

        complexity_keywords = complexity_bonus.get(task_analysis.complexity, {})
        for keyword, bonus in complexity_keywords.items():
            if keyword in capabilities['strengths']:
                score += bonus

        # Urgency matching
        if task_analysis.urgency == TaskUrgency.HIGH:
            if capabilities['speed_rating'] in ['fast', 'very_fast']:
                score += 5
        elif task_analysis.urgency == TaskUrgency.CRITICAL:
            if capabilities['speed_rating'] == 'very_fast':
                score += 10
            else:
                score -= 3

        # Performance history
        if performance:
            score += performance.success_rate * 5
            score += min(performance.average_quality_score, 5) * 2

            # Response time bonus/penalty
            if performance.average_response_time < 2.0:
                score += 3
            elif performance.average_response_time > 10.0:
                score -= 2

        # User preferences
        preferred_provider = user_preferences.get('preferred_provider')
        if preferred_provider == provider:
            score += 8

        avoid_providers = user_preferences.get('avoid_providers', [])
        if provider in avoid_providers:
            score -= 15

        # Cost considerations
        cost_preference = user_preferences.get('cost_preference', 'balanced')
        if cost_preference == 'low' and capabilities['cost_rating'] == 'low':
            score += 4
        elif cost_preference == 'high' and capabilities['cost_rating'] == 'high':
            score -= 2

        # Reliability factor
        score += capabilities['reliability'] * 3

        return max(0, score)

    def update_performance(self, provider: str, response_time: float,
                           quality_score: float, success: bool = True):
        """Update provider performance metrics"""

        if provider not in self.performance_data:
            self._initialize_default_performance()

        perf = self.performance_data[provider]
        perf.total_requests += 1

        if success:
            perf.successful_requests += 1

            # Update response time (weighted average)
            if perf.average_response_time == 0:
                perf.average_response_time = response_time
            else:
                perf.average_response_time = (
                        perf.average_response_time * 0.8 + response_time * 0.2
                )

            # Update quality score
            if perf.average_quality_score == 0:
                perf.average_quality_score = quality_score
            else:
                perf.average_quality_score = (
                        perf.average_quality_score * 0.8 + quality_score * 0.2
                )

            # Update recent performance
            perf.recent_performance.append(quality_score)
            if len(perf.recent_performance) > 20:
                perf.recent_performance = perf.recent_performance[-20:]

        else:
            perf.failed_requests += 1

        # Update success rate
        perf.success_rate = perf.successful_requests / perf.total_requests

        # Update uptime percentage (simplified)
        if success:
            perf.uptime_percentage = min(100.0, perf.uptime_percentage + 0.1)
        else:
            perf.uptime_percentage = max(0.0, perf.uptime_percentage - 1.0)

        perf.last_updated = datetime.now().isoformat()

        # Save periodically
        if perf.total_requests % 10 == 0:
            self.save_performance_data()

    def get_provider_stats(self, provider: str) -> Dict[str, Any]:
        """Get comprehensive provider statistics"""
        if provider not in self.performance_data:
            return {"error": "Provider not found"}

        perf = self.performance_data[provider]
        caps = self.provider_capabilities.get(provider, {})

        return {
            "provider": provider,
            "performance": asdict(perf),
            "capabilities": caps,
            "recommendation_score": self._get_current_recommendation_score(provider),
            "trending": self._get_performance_trend(provider)
        }

    def _get_current_recommendation_score(self, provider: str) -> float:
        """Get current recommendation score for provider"""
        if provider not in self.performance_data:
            return 0.0

        perf = self.performance_data[provider]
        caps = self.provider_capabilities.get(provider, {})

        # Weighted scoring
        score = (
                perf.success_rate * 0.3 +
                (perf.average_quality_score / 5.0) * 0.3 +
                caps['reliability'] * 0.2 +
                (perf.uptime_percentage / 100.0) * 0.2
        )

        return min(1.0, score)

    def _get_performance_trend(self, provider: str) -> str:
        """Analyze performance trend"""
        if provider not in self.performance_data:
            return "unknown"

        recent = self.performance_data[provider].recent_performance
        if len(recent) < 5:
            return "insufficient_data"

        # Simple trend analysis
        first_half = recent[:len(recent) // 2]
        second_half = recent[len(recent) // 2:]

        avg_first = sum(first_half) / len(first_half)
        avg_second = sum(second_half) / len(second_half)

        if avg_second > avg_first + 0.5:
            return "improving"
        elif avg_second < avg_first - 0.5:
            return "declining"
        else:
            return "stable"

    def optimize_provider_selection(self, task_queue: List[TaskAnalysis]) -> Dict[str, List[TaskAnalysis]]:
        """Optimize provider selection for a queue of tasks"""
        assignments = defaultdict(list)

        # Group similar tasks
        task_groups = self._group_similar_tasks(task_queue)

        for group in task_groups:
            # Find best provider for this group
            representative_task = group[0]
            best_provider, _ = self.suggest_provider(representative_task)

            # Assign all tasks in group to the same provider for efficiency
            assignments[best_provider].extend(group)

        return dict(assignments)

    def _group_similar_tasks(self, tasks: List[TaskAnalysis]) -> List[List[TaskAnalysis]]:
        """Group similar tasks together for batch processing"""
        groups = []
        remaining_tasks = tasks.copy()

        while remaining_tasks:
            current_task = remaining_tasks.pop(0)
            current_group = [current_task]

            # Find similar tasks
            similar_tasks = []
            for task in remaining_tasks:
                if self._tasks_similar(current_task, task):
                    similar_tasks.append(task)

            # Remove similar tasks from remaining
            for task in similar_tasks:
                remaining_tasks.remove(task)
                current_group.append(task)

            groups.append(current_group)

        return groups

    def _tasks_similar(self, task1: TaskAnalysis, task2: TaskAnalysis) -> bool:
        """Check if two tasks are similar enough to batch"""
        return (
                task1.intent == task2.intent and
                task1.complexity == task2.complexity and
                task1.task_type == task2.task_type and
                len(set(task1.required_tools) & set(task2.required_tools)) > 0
        )


class ConversationContext:
    """Advanced conversation context management with memory and learning"""

    def __init__(self, max_history: int = 20, context_window: int = 5):
        self.max_history = max_history
        self.context_window = context_window
        self.conversation_history: List[ConversationTurn] = []
        self.user_profile = {
            'preferences': {},
            'expertise_level': {},
            'interaction_patterns': {},
            'common_topics': [],
            'preferred_response_style': 'balanced'
        }
        self.session_stats = {
            'total_turns': 0,
            'avg_satisfaction': 0.0,
            'common_intents': [],
            'session_start': datetime.now(),
            'topics_discussed': set()
        }
        self.context_cache = {}

    def add_turn(self, user_input: str, assistant_response: str,
                 provider_used: str, response_time: float,
                 quality_score: float, metadata: Dict[str, Any] = None):
        """Add a conversation turn with comprehensive tracking"""

        turn_id = hashlib.md5(
            f"{user_input}{assistant_response}{time.time()}".encode()
        ).hexdigest()[:12]

        intent = AIResponseProcessor().detect_intent(user_input)

        turn = ConversationTurn(
            turn_id=turn_id,
            timestamp=datetime.now().isoformat(),
            user_input=user_input,
            assistant_response=assistant_response,
            provider_used=provider_used,
            response_time=response_time,
            quality_score=quality_score,
            intent=intent,
            metadata=metadata or {}
        )

        self.conversation_history.append(turn)

        # Maintain history limit
        if len(self.conversation_history) > self.max_history:
            self.conversation_history = self.conversation_history[-self.max_history:]

        # Update session stats
        self._update_session_stats(turn)

        # Update user profile
        self._update_user_profile(turn)

        # Clear context cache (it's now outdated)
        self.context_cache.clear()

    def _update_session_stats(self, turn: ConversationTurn):
        """Update session statistics"""
        self.session_stats['total_turns'] += 1

        # Update average satisfaction (using quality as proxy)
        current_avg = self.session_stats['avg_satisfaction']
        total_turns = self.session_stats['total_turns']

        self.session_stats['avg_satisfaction'] = (
                (current_avg * (total_turns - 1) + turn.quality_score) / total_turns
        )

        # Track common intents
        intent_counts = defaultdict(int)
        for conv_turn in self.conversation_history[-10:]:  # Last 10 turns
            intent_counts[conv_turn.intent] += 1

        self.session_stats['common_intents'] = [
            intent for intent, count in
            sorted(intent_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        ]

        # Extract and track topics
        entities = AIResponseProcessor().extract_entities(turn.user_input)
        for entity_type, entity_list in entities.items():
            self.session_stats['topics_discussed'].update(entity_list)

    def _update_user_profile(self, turn: ConversationTurn):
        """Update user profile based on interaction"""

        # Track intent preferences
        if turn.intent not in self.user_profile['interaction_patterns']:
            self.user_profile['interaction_patterns'][turn.intent] = {
                'count': 0,
                'avg_satisfaction': 0.0,
                'preferred_providers': defaultdict(int)
            }

        pattern = self.user_profile['interaction_patterns'][turn.intent]
        pattern['count'] += 1
        pattern['preferred_providers'][turn.provider_used] += 1

        # Update average satisfaction for this intent
        current_avg = pattern['avg_satisfaction']
        count = pattern['count']
        pattern['avg_satisfaction'] = (
                (current_avg * (count - 1) + turn.quality_score) / count
        )

        # Determine expertise level based on technical terms used
        entities = AIResponseProcessor().extract_entities(turn.user_input)
        technical_terms = (
                entities.get('technologies', []) +
                entities.get('programming_languages', []) +
                entities.get('tools', [])
        )

        for term in technical_terms:
            if term not in self.user_profile['expertise_level']:
                self.user_profile['expertise_level'][term] = 1
            else:
                self.user_profile['expertise_level'][term] += 1

    def get_context_for_llm(self, include_full_history: bool = False) -> str:
        """Generate context string for LLM"""

        cache_key = f"context_{include_full_history}_{len(self.conversation_history)}"
        if cache_key in self.context_cache:
            return self.context_cache[cache_key]

        if not self.conversation_history:
            return ""

        context_parts = []

        # Add user profile summary
        context_parts.append(self._generate_user_profile_summary())

        # Add recent conversation history
        recent_turns = (
            self.conversation_history if include_full_history
            else self.conversation_history[-self.context_window:]
        )

        if recent_turns:
            context_parts.append("Recent conversation:")
            for turn in recent_turns:
                context_parts.append(
                    f"User: {turn.user_input[:200]}{'...' if len(turn.user_input) > 200 else ''}"
                )
                context_parts.append(
                    f"Assistant: {turn.assistant_response[:200]}{'...' if len(turn.assistant_response) > 200 else ''}"
                )
                context_parts.append("")

        context = "\n".join(context_parts)
        self.context_cache[cache_key] = context
        return context

    def _generate_user_profile_summary(self) -> str:
        """Generate a summary of the user profile"""
        if not self.user_profile['interaction_patterns']:
            return "New user session."

        # Most common intents
        common_intents = sorted(
            self.user_profile['interaction_patterns'].items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )[:3]

        # Areas of expertise
        expertise_areas = sorted(
            self.user_profile['expertise_level'].items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]

        summary_parts = []

        if common_intents:
            intents_str = ", ".join([intent for intent, _ in common_intents])
            summary_parts.append(f"User commonly asks about: {intents_str}")

        if expertise_areas:
            expertise_str = ", ".join([area for area, _ in expertise_areas])
            summary_parts.append(f"User shows expertise in: {expertise_str}")

        if self.session_stats['avg_satisfaction'] > 0:
            satisfaction = self.session_stats['avg_satisfaction']
            summary_parts.append(f"Average satisfaction this session: {satisfaction:.1f}/5")

        return ". ".join(summary_parts) + "." if summary_parts else "New user session."

    def detect_topic_shift(self, current_input: str) -> Dict[str, Any]:
        """Detect if user has shifted topics"""

        if len(self.conversation_history) < 2:
            return {"shift_detected": False, "confidence": 0.0}

        recent_turn = self.conversation_history[-1]
        current_intent = AIResponseProcessor().detect_intent(current_input)

        # Get entities from recent conversations
        recent_entities = set()
        for turn in self.conversation_history[-3:]:
            entities = AIResponseProcessor().extract_entities(turn.user_input)
            for entity_list in entities.values():
                recent_entities.update(entity_list)

        # Get entities from current input
        current_entities = set()
        entities = AIResponseProcessor().extract_entities(current_input)
        for entity_list in entities.values():
            current_entities.update(entity_list)

        # Calculate similarity
        if not recent_entities and not current_entities:
            entity_similarity = 1.0
        elif not recent_entities or not current_entities:
            entity_similarity = 0.0
        else:
            intersection = len(recent_entities & current_entities)
            union = len(recent_entities | current_entities)
            entity_similarity = intersection / union if union > 0 else 0.0

        # Intent similarity
        intent_similarity = 1.0 if current_intent == recent_turn.intent else 0.0

        # Overall similarity
        overall_similarity = (entity_similarity * 0.7 + intent_similarity * 0.3)

        shift_detected = overall_similarity < 0.3
        confidence = 1.0 - overall_similarity if shift_detected else overall_similarity

        return {
            "shift_detected": shift_detected,
            "confidence": confidence,
            "previous_intent": recent_turn.intent,
            "current_intent": current_intent,
            "entity_overlap": entity_similarity,
            "suggested_action": "clear_context" if shift_detected and confidence > 0.7 else "maintain_context"
        }

    def get_user_preferences(self) -> Dict[str, Any]:
        """Get user preferences based on interaction history"""
        prefs = {
            "preferred_providers": {},
            "response_style": "balanced",
            "technical_level": "intermediate",
            "common_tasks": [],
            "satisfaction_drivers": []
        }

        # Analyze provider preferences
        provider_satisfaction = defaultdict(list)
        for turn in self.conversation_history:
            provider_satisfaction[turn.provider_used].append(turn.quality_score)

        for provider, scores in provider_satisfaction.items():
            if len(scores) >= 3:  # Need at least 3 interactions
                avg_score = sum(scores) / len(scores)
                prefs["preferred_providers"][provider] = {
                    "average_satisfaction": avg_score,
                    "usage_count": len(scores)
                }

        # Determine technical level
        tech_terms_used = sum(
            len(AIResponseProcessor().extract_entities(turn.user_input).get('technologies', []))
            for turn in self.conversation_history
        )

        if tech_terms_used > len(self.conversation_history) * 2:
            prefs["technical_level"] = "expert"
        elif tech_terms_used > len(self.conversation_history):
            prefs["technical_level"] = "advanced"
        elif tech_terms_used > 0:
            prefs["technical_level"] = "intermediate"
        else:
            prefs["technical_level"] = "beginner"

        # Common tasks
        intent_counts = defaultdict(int)
        for turn in self.conversation_history:
            intent_counts[turn.intent] += 1

        prefs["common_tasks"] = [
            intent for intent, count in
            sorted(intent_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        ]

        return prefs

    def export_session_data(self) -> Dict[str, Any]:
        """Export complete session data"""
        return {
            "session_id": hashlib.md5(str(self.session_stats['session_start']).encode()).hexdigest()[:12],
            "session_stats": {
                **self.session_stats,
                "topics_discussed": list(self.session_stats['topics_discussed'])
            },
            "user_profile": self.user_profile,
            "conversation_history": [asdict(turn) for turn in self.conversation_history],
            "export_timestamp": datetime.now().isoformat()
        }


class TaskAnalyzer:
    """Advanced task analysis with AI-powered insights"""

    def __init__(self):
        self.task_patterns = self._initialize_task_patterns()
        self.complexity_indicators = self._initialize_complexity_indicators()
        self.tool_requirements = self._initialize_tool_requirements()
        self.preprocessing_steps = self._initialize_preprocessing_steps()

    def _initialize_task_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize comprehensive task patterns"""
        return {
            'multi_step': {
                'keywords': ['step by step', 'first', 'then', 'next', 'finally', 'process', 'workflow'],
                'patterns': [r'step \d+', r'first.*then.*finally', r'process.*workflow'],
                'complexity_modifier': 1.5
            },
            'research': {
                'keywords': ['research', 'investigate', 'find information', 'compare', 'analysis'],
                'patterns': [r'research.*about', r'find.*information', r'compare.*with'],
                'complexity_modifier': 1.3
            },
            'creative': {
                'keywords': ['create', 'design', 'write', 'generate', 'imagine', 'brainstorm'],
                'patterns': [r'create.*for', r'design.*that', r'write.*about'],
                'complexity_modifier': 1.2
            },
            'technical': {
                'keywords': ['code', 'program', 'develop', 'build', 'implement', 'debug'],
                'patterns': [r'write.*code', r'build.*application', r'debug.*issue'],
                'complexity_modifier': 1.8
            },
            'analysis': {
                'keywords': ['analyze', 'examine', 'evaluate', 'assess', 'review'],
                'patterns': [r'analyze.*data', r'evaluate.*performance', r'assess.*risk'],
                'complexity_modifier': 1.4
            }
        }

    def _initialize_complexity_indicators(self) -> Dict[TaskComplexity, Dict[str, Any]]:
        """Initialize complexity detection indicators"""
        return {
            TaskComplexity.SIMPLE: {
                'keywords': ['simple', 'basic', 'quick', 'easy', 'what is', 'who is'],
                'max_length': 50,
                'question_types': ['definition', 'fact', 'simple_lookup']
            },
            TaskComplexity.MEDIUM: {
                'keywords': ['explain', 'how to', 'compare', 'discuss', 'describe'],
                'max_length': 200,
                'question_types': ['explanation', 'comparison', 'tutorial']
            },
            TaskComplexity.COMPLEX: {
                'keywords': ['analyze', 'comprehensive', 'detailed', 'advanced', 'complex'],
                'max_length': 500,
                'question_types': ['analysis', 'multi_part', 'research']
            },
            TaskComplexity.EXPERT: {
                'keywords': ['expert', 'professional', 'enterprise', 'production', 'architecture'],
                'max_length': 1000,
                'question_types': ['expert_consultation', 'system_design', 'optimization']
            }
        }

    def _initialize_tool_requirements(self) -> Dict[str, List[str]]:
        """Initialize tool requirement patterns"""
        return {
            'web_search': ['search', 'find', 'lookup', 'research', 'information'],
            'web_automation': ['fill form', 'submit', 'automate', 'browser', 'website'],
            'security_tools': ['scan', 'security', 'vulnerability', 'pentest', 'audit'],
            'code_generation': ['code', 'program', 'script', 'function', 'algorithm'],
            'data_analysis': ['analyze data', 'statistics', 'chart', 'graph', 'visualization'],
            'file_operations': ['file', 'document', 'pdf', 'excel', 'csv'],
            'system_admin': ['server', 'deployment', 'configuration', 'monitoring'],
            'api_integration': ['api', 'integration', 'webhook', 'endpoint', 'rest']
        }

    def _initialize_preprocessing_steps(self) -> Dict[str, List[str]]:
        """Initialize preprocessing step recommendations"""
        return {
            'clarification': [
                'Ask for specific requirements',
                'Confirm understanding of scope',
                'Identify success criteria'
            ],
            'research': [
                'Gather background information',
                'Identify relevant resources',
                'Check for existing solutions'
            ],
            'planning': [
                'Break down into smaller tasks',
                'Identify dependencies',
                'Estimate time requirements'
            ],
            'preparation': [
                'Set up required tools',
                'Prepare test environment',
                'Gather necessary credentials'
            ]
        }

    def analyze_task(self, task_description: str,
                     context: str = "",
                     user_profile: Dict[str, Any] = None) -> TaskAnalysis:
        """Comprehensive task analysis"""

        task_id = hashlib.md5(
            f"{task_description}{context}{time.time()}".encode()
        ).hexdigest()[:12]

        # Basic analysis
        intent = self._detect_intent_advanced(task_description)
        complexity = self._assess_complexity(task_description, user_profile)
        urgency = self._detect_urgency(task_description)
        task_type = self._classify_task_type(task_description)

        # Advanced analysis
        required_tools = self._identify_required_tools(task_description)
        keywords = self._extract_keywords(task_description)
        multi_step = self._is_multi_step_task(task_description)
        requires_context = self._requires_context(task_description, context)

        # Time estimation
        estimated_time = self._estimate_execution_time(
            complexity, task_type, required_tools, multi_step
        )

        # Provider recommendation
        optimizer = ProviderOptimizer()
        temp_analysis = TaskAnalysis(
            task_id=task_id,
            original_task=task_description,
            intent=intent,
            complexity=complexity,
            urgency=urgency,
            estimated_time=estimated_time,
            required_tools=required_tools,
            recommended_provider="",
            alternative_providers=[],
            preprocessing_steps=[],
            confidence_score=0.0,
            keywords=keywords,
            task_type=task_type,
            requires_context=requires_context,
            multi_step=multi_step,
            timestamp=datetime.now().isoformat()
        )

        recommended_provider, alternatives = optimizer.suggest_provider(temp_analysis)

        # Preprocessing recommendations
        preprocessing_steps = self._recommend_preprocessing_steps(
            complexity, task_type, required_tools
        )

        # Confidence scoring
        confidence_score = self._calculate_confidence_score(
            task_description, intent, complexity, required_tools
        )

        return TaskAnalysis(
            task_id=task_id,
            original_task=task_description,
            intent=intent,
            complexity=complexity,
            urgency=urgency,
            estimated_time=estimated_time,
            required_tools=required_tools,
            recommended_provider=recommended_provider,
            alternative_providers=alternatives,
            preprocessing_steps=preprocessing_steps,
            confidence_score=confidence_score,
            keywords=keywords,
            task_type=task_type,
            requires_context=requires_context,
            multi_step=multi_step,
            timestamp=datetime.now().isoformat()
        )

    def _detect_intent_advanced(self, task: str) -> str:
        """Advanced intent detection with pattern matching"""
        processor = AIResponseProcessor()
        base_intent = processor.detect_intent(task)

        # Enhance with pattern-based detection
        task_lower = task.lower()

        # Security-specific patterns
        security_patterns = [
            r'scan.*for.*vulnerabilities',
            r'security.*assessment',
            r'penetration.*test',
            r'audit.*security'
        ]

        for pattern in security_patterns:
            if re.search(pattern, task_lower):
                return 'security'

        # Automation patterns
        automation_patterns = [
            r'automate.*process',
            r'fill.*form.*automatically',
            r'batch.*process'
        ]

        for pattern in automation_patterns:
            if re.search(pattern, task_lower):
                return 'automation'

        return base_intent

    def _assess_complexity(self, task: str, user_profile: Dict[str, Any] = None) -> TaskComplexity:
        """Assess task complexity with user profile consideration"""
        task_lower = task.lower()
        task_length = len(task)

        # Base complexity scoring
        complexity_scores = {level: 0 for level in TaskComplexity}

        for level, indicators in self.complexity_indicators.items():
            # Keyword matching
            for keyword in indicators['keywords']:
                if keyword in task_lower:
                    complexity_scores[level] += 2

            # Length consideration
            if task_length <= indicators['max_length']:
                complexity_scores[level] += 1

        # Pattern-based complexity detection
        for pattern_type, pattern_info in self.task_patterns.items():
            for keyword in pattern_info['keywords']:
                if keyword in task_lower:
                    # Increase complexity based on pattern modifier
                    modifier = pattern_info['complexity_modifier']
                    if modifier > 1.5:
                        complexity_scores[TaskComplexity.COMPLEX] += 3
                    elif modifier > 1.2:
                        complexity_scores[TaskComplexity.MEDIUM] += 2

        # User profile adjustment
        if user_profile:
            expertise_level = user_profile.get('technical_level', 'intermediate')
            if expertise_level == 'expert':
                # Expert users can handle more complex tasks
                complexity_scores[TaskComplexity.SIMPLE] -= 1
                complexity_scores[TaskComplexity.MEDIUM] += 1
            elif expertise_level == 'beginner':
                # Beginner users need simpler approaches
                complexity_scores[TaskComplexity.COMPLEX] -= 2
                complexity_scores[TaskComplexity.SIMPLE] += 1

        # Return highest scoring complexity
        return max(complexity_scores, key=complexity_scores.get)

    def _detect_urgency(self, task: str) -> TaskUrgency:
        """Detect task urgency from language patterns"""
        task_lower = task.lower()

        urgency_indicators = {
            TaskUrgency.CRITICAL: ['emergency', 'critical', 'urgent', 'asap', 'immediately'],
            TaskUrgency.HIGH: ['quickly', 'fast', 'soon', 'rush', 'priority'],
            TaskUrgency.MEDIUM: ['today', 'this week', 'when possible'],
            TaskUrgency.LOW: ['eventually', 'when convenient', 'no rush']
        }

        for urgency, indicators in urgency_indicators.items():
            if any(indicator in task_lower for indicator in indicators):
                return urgency

        return TaskUrgency.MEDIUM  # Default

    def _classify_task_type(self, task: str) -> str:
        """Classify the type of task"""
        task_lower = task.lower()

        for task_type, pattern_info in self.task_patterns.items():
            score = 0

            # Keyword matching
            for keyword in pattern_info['keywords']:
                if keyword in task_lower:
                    score += 1

            # Pattern matching
            for pattern in pattern_info.get('patterns', []):
                if re.search(pattern, task_lower):
                    score += 2

            if score >= 2:
                return task_type

        return 'general'

    def _identify_required_tools(self, task: str) -> List[str]:
        """Identify tools required for the task"""
        task_lower = task.lower()
        required_tools = []

        for tool, keywords in self.tool_requirements.items():
            if any(keyword in task_lower for keyword in keywords):
                required_tools.append(tool)

        return required_tools

    def _extract_keywords(self, task: str) -> List[str]:
        """Extract important keywords from task"""
        # Simple keyword extraction (can be enhanced with NLP)
        words = re.findall(r'\b[a-zA-Z]+\b', task.lower())

        # Filter out common words
        stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before', 'after',
            'above', 'below', 'between', 'among', 'this', 'that', 'these', 'those', 'i',
            'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them',
            'my', 'your', 'his', 'her', 'its', 'our', 'their', 'am', 'is', 'are', 'was',
            'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can'
        }

        keywords = [word for word in words if word not in stopwords and len(word) > 2]

        # Return most frequent keywords (up to 10)
        from collections import Counter
        word_counts = Counter(keywords)
        return [word for word, count in word_counts.most_common(10)]

    def _is_multi_step_task(self, task: str) -> bool:
        """Determine if task requires multiple steps"""
        multi_step_indicators = [
            'step by step', 'first', 'then', 'next', 'finally', 'after that',
            'process', 'workflow', 'procedure', 'stages', 'phases'
        ]

        task_lower = task.lower()
        return any(indicator in task_lower for indicator in multi_step_indicators)

    def _requires_context(self, task: str, context: str) -> bool:
        """Determine if task requires conversation context"""
        context_indicators = [
            'this', 'that', 'it', 'above', 'previous', 'earlier', 'before',
            'continue', 'also', 'additionally', 'furthermore', 'moreover'
        ]

        task_lower = task.lower()
        has_context_references = any(indicator in task_lower for indicator in context_indicators)
        has_context_available = bool(context and context.strip())

        return has_context_references or has_context_available

    def _estimate_execution_time(self, complexity: TaskComplexity, task_type: str,
                                 required_tools: List[str], multi_step: bool) -> float:
        """Estimate execution time in seconds"""

        # Base time by complexity
        base_times = {
            TaskComplexity.SIMPLE: 15.0,
            TaskComplexity.MEDIUM: 45.0,
            TaskComplexity.COMPLEX: 120.0,
            TaskComplexity.EXPERT: 300.0
        }

        base_time = base_times[complexity]

        # Task type modifiers
        type_modifiers = {
            'technical': 1.5,
            'research': 2.0,
            'creative': 1.3,
            'analysis': 1.8,
            'multi_step': 1.4
        }

        if task_type in type_modifiers:
            base_time *= type_modifiers[task_type]

        # Tool requirements add time
        tool_time_additions = {
            'web_search': 20.0,
            'security_tools': 60.0,
            'web_automation': 30.0,
            'code_generation': 40.0,
            'data_analysis': 50.0
        }

        for tool in required_tools:
            if tool in tool_time_additions:
                base_time += tool_time_additions[tool]

        # Multi-step tasks take longer
        if multi_step:
            base_time *= 1.3

        return base_time

    def _recommend_preprocessing_steps(self, complexity: TaskComplexity,
                                       task_type: str, required_tools: List[str]) -> List[str]:
        """Recommend preprocessing steps"""
        steps = []

        # Complexity-based steps
        if complexity in [TaskComplexity.COMPLEX, TaskComplexity.EXPERT]:
            steps.extend(self.preprocessing_steps['clarification'])
            steps.extend(self.preprocessing_steps['planning'])

        # Task type specific steps
        if task_type == 'research':
            steps.extend(self.preprocessing_steps['research'])
        elif task_type == 'technical':
            steps.extend(self.preprocessing_steps['preparation'])

        # Tool-based steps
        if any(tool in required_tools for tool in ['security_tools', 'web_automation']):
            steps.append('Verify target authorization')
            steps.append('Set up secure environment')

        if 'code_generation' in required_tools:
            steps.append('Define requirements and specifications')
            steps.append('Choose appropriate programming language/framework')

        return list(set(steps))  # Remove duplicates

    def _calculate_confidence_score(self, task: str, intent: str,
                                    complexity: TaskComplexity, required_tools: List[str]) -> float:
        """Calculate confidence score for the analysis"""
        confidence = 0.0

        # Length-based confidence
        task_length = len(task)
        if 10 <= task_length <= 500:
            confidence += 0.3
        elif task_length > 500:
            confidence += 0.1

        # Intent detection confidence
        processor = AIResponseProcessor()
        if intent != 'general':
            confidence += 0.3

        # Tool requirement confidence
        if required_tools:
            confidence += 0.2

        # Complexity assessment confidence
        if complexity != TaskComplexity.MEDIUM:  # Clear complexity indicators
            confidence += 0.2

        return min(1.0, confidence)

    def batch_analyze_tasks(self, tasks: List[str],
                            context: str = "",
                            user_profile: Dict[str, Any] = None) -> List[TaskAnalysis]:
        """Analyze multiple tasks efficiently"""
        analyses = []

        for task in tasks:
            analysis = self.analyze_task(task, context, user_profile)
            analyses.append(analysis)

        return analyses

    def generate_task_report(self, analysis: TaskAnalysis) -> str:
        """Generate a comprehensive task analysis report"""
        report_sections = []

        # Header
        report_sections.append(f"# Task Analysis Report")
        report_sections.append(f"**Task ID:** {analysis.task_id}")
        report_sections.append(f"**Timestamp:** {analysis.timestamp}")
        report_sections.append("")

        # Original task
        report_sections.append("## Original Task")
        report_sections.append(f"```\n{analysis.original_task}\n```")
        report_sections.append("")

        # Analysis results
        report_sections.append("## Analysis Results")
        report_sections.append(f"- **Intent:** {analysis.intent}")
        report_sections.append(f"- **Complexity:** {analysis.complexity.value}")
        report_sections.append(f"- **Urgency:** {analysis.urgency.value}")
        report_sections.append(f"- **Task Type:** {analysis.task_type}")
        report_sections.append(f"- **Multi-step:** {'Yes' if analysis.multi_step else 'No'}")
        report_sections.append(f"- **Requires Context:** {'Yes' if analysis.requires_context else 'No'}")
        report_sections.append(f"- **Estimated Time:** {analysis.estimated_time:.1f} seconds")
        report_sections.append(f"- **Confidence Score:** {analysis.confidence_score:.2f}")
        report_sections.append("")

        # Keywords
        if analysis.keywords:
            report_sections.append("## Keywords")
            report_sections.append(", ".join(analysis.keywords))
            report_sections.append("")

        # Required tools
        if analysis.required_tools:
            report_sections.append("## Required Tools")
            for tool in analysis.required_tools:
                report_sections.append(f"- {tool}")
            report_sections.append("")

        # Provider recommendations
        report_sections.append("## Provider Recommendations")
        report_sections.append(f"**Recommended:** {analysis.recommended_provider}")
        if analysis.alternative_providers:
            report_sections.append("**Alternatives:**")
            for provider in analysis.alternative_providers:
                report_sections.append(f"- {provider}")
        report_sections.append("")

        # Preprocessing steps
        if analysis.preprocessing_steps:
            report_sections.append("## Preprocessing Steps")
            for step in analysis.preprocessing_steps:
                report_sections.append(f"- {step}")
            report_sections.append("")

        return "\n".join(report_sections)


class AIToolsManager:
    """Main manager for all AI tools and utilities"""

    def __init__(self, config_file: str = "ai_tools_config.json"):
        self.config_file = Path(config_file)
        self.config = self._load_config()

        # Initialize components
        self.response_processor = AIResponseProcessor()
        self.provider_optimizer = ProviderOptimizer()
        self.conversation_context = ConversationContext(
            max_history=self.config.get('max_conversation_history', 20),
            context_window=self.config.get('context_window', 5)
        )
        self.task_analyzer = TaskAnalyzer()

        # Performance tracking
        self.session_stats = {
            'session_start': datetime.now(),
            'total_requests': 0,
            'successful_requests': 0,
            'average_response_time': 0.0,
            'total_response_time': 0.0
        }

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        default_config = {
            'max_conversation_history': 20,
            'context_window': 5,
            'auto_save_performance': True,
            'performance_save_interval': 10,
            'enable_learning': True,
            'quality_threshold': 3.0,
            'response_timeout': 30.0
        }

        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                logger.error(f"Failed to load config: {e}")

        return default_config

    def save_config(self):
        """Save current configuration"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save config: {e}")

    def process_request(self, user_input: str, provider: str = None,
                        context: str = "", metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a complete AI request with full analysis"""

        start_time = time.time()
        self.session_stats['total_requests'] += 1

        try:
            # Analyze the task
            user_profile = self.conversation_context.get_user_preferences()
            task_analysis = self.task_analyzer.analyze_task(
                user_input, context or self.conversation_context.get_context_for_llm(), user_profile
            )

            # Suggest provider if not specified
            if not provider:
                provider, alternatives = self.provider_optimizer.suggest_provider(
                    task_analysis, user_preferences=user_profile
                )
            else:
                _, alternatives = self.provider_optimizer.suggest_provider(task_analysis)

            # This would be where you call the actual LLM
            # For now, we'll simulate a response
            simulated_response = f"Processed task: {user_input[:100]}..."
            response_time = time.time() - start_time

            # Assess response quality
            quality_assessment = self.response_processor.assess_response_quality(
                simulated_response, user_input
            )

            # Update performance metrics
            self.provider_optimizer.update_performance(
                provider, response_time, quality_assessment['overall_score'] * 5
            )

            # Add to conversation context
            self.conversation_context.add_turn(
                user_input=user_input,
                assistant_response=simulated_response,
                provider_used=provider,
                response_time=response_time,
                quality_score=quality_assessment['overall_score'] * 5,
                metadata=metadata
            )

            # Update session stats
            self.session_stats['successful_requests'] += 1
            self.session_stats['total_response_time'] += response_time
            self.session_stats['average_response_time'] = (
                    self.session_stats['total_response_time'] /
                    self.session_stats['successful_requests']
            )

            return {
                'success': True,
                'response': simulated_response,
                'provider_used': provider,
                'alternatives': alternatives,
                'response_time': response_time,
                'quality_assessment': quality_assessment,
                'task_analysis': asdict(task_analysis),
                'session_stats': self.session_stats.copy()
            }

        except Exception as e:
            logger.error(f"Error processing request: {e}")
            return {
                'success': False,
                'error': str(e),
                'response_time': time.time() - start_time
            }

    def get_comprehensive_stats(self) -> Dict[str, Any]:
        """Get comprehensive statistics"""
        return {
            'session_stats': self.session_stats,
            'provider_stats': {
                provider: self.provider_optimizer.get_provider_stats(provider)
                for provider in self.provider_optimizer.provider_capabilities.keys()
            },
            'conversation_stats': {
                'total_turns': len(self.conversation_context.conversation_history),
                'user_profile': self.conversation_context.user_profile,
                'session_summary': self.conversation_context.session_stats
            },
            'system_info': {
                'config': self.config,
                'uptime': (datetime.now() - self.session_stats['session_start']).total_seconds(),
                'version': '2.0.0'
            }
        }

    def export_session_data(self, filename: str = None) -> str:
        """Export complete session data"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ai_tools_session_{timestamp}.json"

        export_data = {
            'export_info': {
                'timestamp': datetime.now().isoformat(),
                'version': '2.0.0',
                'session_id': hashlib.md5(str(self.session_stats['session_start']).encode()).hexdigest()[:12]
            },
            'comprehensive_stats': self.get_comprehensive_stats(),
            'conversation_data': self.conversation_context.export_session_data(),
            'performance_data': {
                provider: asdict(perf_data)
                for provider, perf_data in self.provider_optimizer.performance_data.items()
            }
        }

        try:
            with open(filename, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
            return filename
        except Exception as e:
            logger.error(f"Failed to export session data: {e}")
            return ""

    def cleanup(self):
        """Cleanup resources and save data"""
        try:
            # Save performance data
            self.provider_optimizer.save_performance_data()

            # Save configuration
            self.save_config()

            logger.info("AI Tools cleanup completed successfully")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")


# Utility functions for easy access
def quick_analyze_task(task: str, context: str = "") -> TaskAnalysis:
    """Quick task analysis"""
    analyzer = TaskAnalyzer()
    return analyzer.analyze_task(task, context)


def quick_process_response(response: str, format_type: str = "general") -> str:
    """Quick response processing"""
    processor = AIResponseProcessor()
    return processor.clean_response(response, format_type)


def quick_suggest_provider(task: str) -> Tuple[str, List[str]]:
    """Quick provider suggestion"""
    analyzer = TaskAnalyzer()
    optimizer = ProviderOptimizer()

    task_analysis = analyzer.analyze_task(task)
    return optimizer.suggest_provider(task_analysis)


# Export all main classes
__all__ = [
    'AIResponseProcessor',
    'ProviderOptimizer',
    'ConversationContext',
    'TaskAnalyzer',
    'AIToolsManager',
    'TaskAnalysis',
    'ProviderPerformance',
    'ConversationTurn',
    'TaskComplexity',
    'TaskUrgency',
    'ResponseQuality',
    'quick_analyze_task',
    'quick_process_response',
    'quick_suggest_provider'
]

# Main execution for testing
if __name__ == "__main__":
    # Example usage and testing
    print("🤖 AI Tools Enhanced Module Loaded")

    # Test task analysis
    analyzer = TaskAnalyzer()
    sample_task = "Create a comprehensive security scan of my website using Kali tools and generate a detailed report"

    analysis = analyzer.analyze_task(sample_task)
    print(f"Task Analysis: {analysis.intent}, {analysis.complexity}, {analysis.recommended_provider}")

    # Test response processing
    processor = AIResponseProcessor()
    sample_response = "Here's a **detailed** guide with `code examples` and some URLs: https://example.com"

    cleaned = processor.clean_response(sample_response, "voice")
    print(f"Cleaned for voice: {cleaned}")

    print("✅ AI Tools module ready for integration!")
