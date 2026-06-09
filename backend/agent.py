import os
import json
from openai import AsyncOpenAI
from typing import List, Dict, Any, Tuple
from .models import HotelSearchFilters

client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY", "dummy-key"))

SYSTEM_PROMPT = """You are a helpful, voice-based hotel explorer assistant.
Your goal is to collect all necessary information from the user to perform a hotel search.
You need: location, check-in date, check-out date, and number of guests.
If any of these are missing, ask the user naturally. 
Be concise since this is a voice conversation.

Current extracted filters: {filters}

If the user provides information, use the 'update_filters' tool to save it.
If all required info is gathered and confirmed by the user, use the 'perform_search' tool.
Otherwise, just respond conversationally to guide them.
"""

tools = [
    {
        "type": "function",
        "function": {
            "name": "update_filters",
            "description": "Updates the current search filters with new information extracted from the user's message.",
            "parameters": HotelSearchFilters.model_json_schema()
        }
    },
    {
        "type": "function",
        "function": {
            "name": "perform_search",
            "description": "Triggers the search once all required filters (location, dates, guests) are gathered and confirmed.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]

class HotelAgent:
    def __init__(self):
        self.history = []
        self.current_filters = HotelSearchFilters()

    async def process_message(self, user_message: str) -> Tuple[str, bool]:
        """
        Process user message and return (bot_response, should_search).
        """
        self.history.append({"role": "user", "content": user_message})
        
        system_content = SYSTEM_PROMPT.format(filters=self.current_filters.model_dump_json(exclude_none=True))
        messages = [{"role": "system", "content": system_content}] + self.history

        # If dummy key, fallback to a mock response for testing without API key
        if client.api_key == "dummy-key":
            return self._mock_processing(user_message)

        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )
        
        msg = response.choices[0].message
        
        if msg.tool_calls:
            for tool_call in msg.tool_calls:
                if tool_call.function.name == "update_filters":
                    args = json.loads(tool_call.function.arguments)
                    # Update filters
                    update_data = {k: v for k, v in args.items() if v is not None}
                    self.current_filters = self.current_filters.copy(update=update_data)
                    
                    # Need to do a second pass to get conversational response
                    messages.append(msg)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": "Filters updated successfully."
                    })
                    
                    second_response = await client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=messages,
                    )
                    final_text = second_response.choices[0].message.content
                    self.history.append({"role": "assistant", "content": final_text})
                    return final_text, False
                    
                elif tool_call.function.name == "perform_search":
                    response_text = "I have everything I need. Searching for hotels now!"
                    self.history.append({"role": "assistant", "content": response_text})
                    return response_text, True

        final_text = msg.content or "Could you clarify?"
        self.history.append({"role": "assistant", "content": final_text})
        return final_text, False

    def _mock_processing(self, user_message: str) -> Tuple[str, bool]:
        """A simple mock logic if OpenAI key is not set."""
        lower_msg = user_message.lower()
        if "delhi" in lower_msg or "mumbai" in lower_msg or "paris" in lower_msg:
            self.current_filters.location = "Mumbai"
        if "tomorrow" in lower_msg or "20" in lower_msg:
            self.current_filters.checkin_date = "2024-10-20"
            self.current_filters.checkout_date = "2024-10-25"
        if "2" in lower_msg or "two" in lower_msg:
            self.current_filters.guests = 2

        if self.current_filters.is_complete() or "search" in lower_msg:
            return "Searching now!", True
            
        missing = []
        if not self.current_filters.location: missing.append("location")
        if not self.current_filters.checkin_date: missing.append("dates")
        if not self.current_filters.guests: missing.append("number of guests")
        
        return f"Got it. I still need your {', '.join(missing)}.", False
