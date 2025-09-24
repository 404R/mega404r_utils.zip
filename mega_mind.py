# === utils/mega_mind.py ===
"""
MegaMind: The Thinking Core of Mega404r
Asks multiple LLMs, evaluates responses, merges or selects the best.
Builds trust scores and learns quality over time.
"""

import json
import logging
from typing import Dict, List, Tuple

from utils.llm import LLMRouter
from utils.ai_tools import AIResponseProcessor
from utils.logging_config import *  # initializes logging

logger = logging.getLogger(__name__)

class MegaMind:
    def __init__(self):
        self.llm_router = LLMRouter()
        self.response_processor = AIResponseProcessor()
        self.models = [
            "gpt-4", "claude-3-opus-20240229",
            "deepseek-chat", "groq-llama3-70b-8192"
        ]
        self.trust_scores = {model: 0.8 for model in self.models}
        self.history: List[Dict] = []

    def think(self, task: str, system_prompt: str = "", temperature: float = 0.7) -> str:
        """Main logic: asks all LLMs and returns best/merged result"""
        responses: Dict[str, Tuple[str, float]] = {}

        for model in self.models:
            reply = self.llm_router.ask(model=model, prompt=task, system_prompt=system_prompt, temperature=temperature)
            score = self.evaluate_response(reply)
            responses[model] = (reply, score)
            logger.info(f"[{model}] response score: {score:.2f}")

        best_model = max(responses.items(), key=lambda x: x[1][1])[0]
        best_score = responses[best_model][1]

        # Optional: Merge top 2 if scores are close
        sorted_models = sorted(responses.items(), key=lambda x: x[1][1], reverse=True)
        if len(sorted_models) >= 2:
            top, second = sorted_models[:2]
            if abs(top[1][1] - second[1][1]) < 0.2:
                logger.info("Merging top 2 model responses")
                merged = self.merge_responses(top[1][0], second[1][0])
                return merged

        return responses[best_model][0]

    def evaluate_response(self, response: str) -> float:
        """Score response based on structure, clarity, and content"""
        if not response or "error" in response.lower():
            return 0.0

        structured = self.response_processor.extract_structured_data(response)

        score = 0.0
        score += len(structured["code_blocks"]) * 1.2
        score += len(structured["action_items"]) * 1.0
        score += len(structured["questions"]) * 0.5
        score += min(len(response) / 500, 1.0)

        return round(min(score, 5.0), 2)

    def merge_responses(self, r1: str, r2: str) -> str:
        """Simple merging of top responses"""
        lines1 = r1.strip().splitlines()
        lines2 = r2.strip().splitlines()
        merged = []

        for i in range(max(len(lines1), len(lines2))):
            if i < len(lines1):
                merged.append(lines1[i])
            if i < len(lines2):
                merged.append(lines2[i])

        merged_text = "\n".join(merged)
        return self.response_processor.clean_response(merged_text)

    def log_result(self, model: str, response: str, score: float):
        """Save results for future fine-tuning"""
        entry = {
            "model": model,
            "score": score,
            "length": len(response),
            "keywords": self.response_processor.extract_structured_data(response).get("keywords", [])
        }
        self.history.append(entry)
        with open("logs/mega_mind_history.json", "w") as f:
            json.dump(self.history, f, indent=2)

