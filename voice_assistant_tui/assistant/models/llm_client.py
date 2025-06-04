import asyncio
import os
from collections.abc import AsyncGenerator

import httpx
from openai import AsyncOpenAI

from .config import LLMConfig


class LLMClient:
    """Client for interacting with OpenAI-compatible LLM APIs."""

    def __init__(self, config: LLMConfig | None = None) -> None:
        self.config = config or LLMConfig()

        # Check for API key in environment if not in config
        api_key = self.config.api_key or os.getenv("OPENAI_API_KEY", "")

        if not api_key:
            raise ValueError("No API key provided. Set OPENAI_API_KEY environment variable or configure in settings.")

        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=self.config.api_base,
            timeout=httpx.Timeout(30.0, connect=5.0),
        )

        self._conversation_history: list[dict[str, str]] = []

    async def send_message(
        self,
        message: str,
        system_prompt: str | None = None
    ) -> AsyncGenerator[str, None]:
        """Send a message and stream the response."""
        # Add user message to history
        self._conversation_history.append({"role": "user", "content": message})

        # Prepare messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # Keep last 20 turns or ~2000 tokens worth of context
        messages.extend(self._conversation_history[-20:])

        try:
            # Create streaming completion
            stream = await self.client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
                stream=True,
            )

            full_response = ""
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield content

            # Add assistant response to history
            if full_response:
                self._conversation_history.append({"role": "assistant", "content": full_response})

        except Exception as e:
            # Handle API errors gracefully
            error_msg = f"Error communicating with LLM: {e!s}"
            yield error_msg
            self._conversation_history.append({"role": "assistant", "content": error_msg})

    def clear_history(self) -> None:
        """Clear conversation history."""
        self._conversation_history.clear()

    def get_history(self) -> list[dict[str, str]]:
        """Get current conversation history."""
        return self._conversation_history.copy()


class MockLLMClient:
    """Mock LLM client for demo purposes when no API key is available."""
    
    def __init__(self) -> None:
        self._conversation_history: list[dict[str, str]] = []
        self.responses = [
            "Hello! I'm a mock AI assistant. This is a demo response since no API key is configured.",
            "I can help you test the voice assistant interface. Try typing different messages!",
            "To configure a real LLM, you'll need to set up your OpenAI API key in the settings.",
            "This is another sample response. The voice assistant supports speech-to-text and text-to-speech.",
            "You can access settings with F4, logs with F3, and the command palette with Ctrl+P.",
            "Mock response: The application supports different themes which you can configure in settings.",
            "Demo message: Try using voice input with Shift+Shift for the enhanced voice workflow.",
            "Sample AI response: All the core features are working, just using mock data for now.",
        ]
        self.response_index = 0
    
    async def send_message(
        self,
        message: str,
        system_prompt: str | None = None
    ) -> AsyncGenerator[str, None]:
        """Send a message and stream a mock response."""
        # Add user message to history
        self._conversation_history.append({"role": "user", "content": message})
        
        # Get response
        response = self.responses[self.response_index % len(self.responses)]
        self.response_index += 1
        
        # Stream the response word by word
        words = response.split()
        full_response = ""
        
        for i, word in enumerate(words):
            if i == 0:
                full_response = word
            else:
                full_response += " " + word
            
            yield " " + word if i > 0 else word
            await asyncio.sleep(0.1)  # Simulate streaming delay
        
        # Add response to history
        self._conversation_history.append({"role": "assistant", "content": full_response})
    
    def clear_history(self) -> None:
        """Clear conversation history."""
        self._conversation_history.clear()
    
    def get_history(self) -> list[dict[str, str]]:
        """Get current conversation history."""
        return self._conversation_history.copy()

