import asyncio
import json
import re
from typing import Any, Dict, List, Optional

from ...core.logging import get_logger
from ...models.domain import AgentCapability
from .base import BaseAgent

logger = get_logger(__name__)

class TextProcessorAgent(BaseAgent):

    def __init__(self):
        capabilities = [
            AgentCapability(
                name="text_analysis",
                description="Analyze text for basic statistics",
                parameters={
                    "text": {"type": "string", "required": True},
                    "include_word_count": {"type": "boolean", "default": True},
                    "include_char_count": {"type": "boolean", "default": True},
                    "include_sentences": {"type": "boolean", "default": True}
                }
            ),
            AgentCapability(
                name="text_extraction",
                description="Extract specific patterns from text",
                parameters={
                    "text": {"type": "string", "required": True},
                    "pattern_type": {"type": "string", "required": True},
                    "custom_pattern": {"type": "string", "default": ""}
                }
            ),
            AgentCapability(
                name="text_transformation",
                description="Transform text format",
                parameters={
                    "text": {"type": "string", "required": True},
                    "transformation": {"type": "string", "required": True}
                }
            )
        ]

        super().__init__(
            agent_type="text_processor",
            capabilities=capabilities,
            description="Processes and analyzes text data",
            max_concurrent_tasks=5
        )

    async def _execute_impl(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        operation = parameters.get("operation", "analysis")

        if operation == "analysis":
            return await self._analyze_text(parameters)
        elif operation == "extraction":
            return await self._extract_patterns(parameters)
        elif operation == "transformation":
            return await self._transform_text(parameters)
        else:
            raise ValueError(f"Unsupported operation: {operation}")

    async def _validate_parameters(self, parameters: Dict[str, Any]) -> None:

        if "text" not in parameters:
            raise ValueError("Text is required for text processing")

        if not isinstance(parameters["text"], str):
            raise ValueError("Text must be a string")

    async def _analyze_text(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        text = parameters["text"]
        include_word_count = parameters.get("include_word_count", True)
        include_char_count = parameters.get("include_char_count", True)
        include_sentences = parameters.get("include_sentences", True)

        logger.info(f"Analyzing text of length {len(text)}")

        analysis = {
            "success": True,
            "operation": "analysis",
            "original_length": len(text)
        }

        if include_char_count:
            analysis["character_count"] = {
                "total": len(text),
                "without_spaces": len(text.replace(" ", "")),
                "alphabetic": len(re.findall(r'[a-zA-Z]', text)),
                "numeric": len(re.findall(r'[0-9]', text)),
                "special": len(re.findall(r'[^a-zA-Z0-9\s]', text))
            }

        if include_word_count:
            words = text.split()
            analysis["word_count"] = {
                "total": len(words),
                "unique": len(set(word.lower() for word in words)),
                "average_length": sum(len(word) for word in words) / len(words) if words else 0
            }

            word_freq = {}
            for word in words:
                clean_word = re.sub(r'[^a-zA-Z]', '', word.lower())
                if clean_word and len(clean_word) > 2:
                    word_freq[clean_word] = word_freq.get(clean_word, 0) + 1

            most_common = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
            analysis["word_count"]["most_common"] = most_common

        if include_sentences:
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]

            analysis["sentence_analysis"] = {
                "count": len(sentences),
                "average_length": sum(len(s) for s in sentences) / len(sentences) if sentences else 0,
                "average_words": sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0
            }

        return analysis

    async def _extract_patterns(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        text = parameters["text"]
        pattern_type = parameters["pattern_type"]
        custom_pattern = parameters.get("custom_pattern", "")

        logger.info(f"Extracting {pattern_type} patterns from text")

        patterns = {
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "phone": r'\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
            "url": r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
            "date": r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            "number": r'\b\d+(?:\.\d+)?\b',
            "custom": custom_pattern
        }

        if pattern_type not in patterns:
            raise ValueError(f"Unsupported pattern type: {pattern_type}")

        pattern = patterns[pattern_type]
        if not pattern:
            raise ValueError(f"Pattern for {pattern_type} is empty")

        try:
            matches = re.findall(pattern, text, re.IGNORECASE)

            return {
                "success": True,
                "operation": "extraction",
                "pattern_type": pattern_type,
                "pattern": pattern,
                "matches": matches,
                "match_count": len(matches),
                "unique_matches": list(set(matches)) if matches else []
            }

        except re.error as e:
            raise ValueError(f"Invalid regex pattern: {str(e)}")

    async def _transform_text(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        text = parameters["text"]
        transformation = parameters["transformation"]

        logger.info(f"Applying {transformation} transformation to text")

        transformations = {
            "uppercase": text.upper(),
            "lowercase": text.lower(),
            "title_case": text.title(),
            "sentence_case": text.capitalize(),
            "remove_spaces": text.replace(" ", ""),
            "remove_punctuation": re.sub(r'[^\w\s]', '', text),
            "remove_digits": re.sub(r'\d', '', text),
            "reverse": text[::-1],
            "word_reverse": " ".join(word[::-1] for word in text.split()),
            "remove_extra_spaces": re.sub(r'\s+', ' ', text).strip()
        }

        if transformation not in transformations:
            raise ValueError(f"Unsupported transformation: {transformation}")

        transformed_text = transformations[transformation]

        return {
            "success": True,
            "operation": "transformation",
            "transformation": transformation,
            "original_text": text,
            "transformed_text": transformed_text,
            "original_length": len(text),
            "transformed_length": len(transformed_text)
        }