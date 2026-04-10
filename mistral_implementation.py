from llm_interface import LLMInterface
from mistralai import Mistral

class MistralImplementation(LLMInterface):
    def __init__(self, api_key, model="mistral-large-latest"):
        """
        Initialize the Mistral LLM implementation.

        Args:
            api_key (str): The API key for authenticating with the Mistral service.
            model (str): The model to use for generating responses.
        """
        self.api_key = api_key
        self.client = Mistral(api_key=api_key)
        self.model = model

    def generate_response(self, conversation_history, specific_prompt=None):
        """
        Generate a response using the Mistral API.

        Args:
            conversation_history (list): A list of conversation messages in the format:
                                         [{"role": "user", "content": "message"}, ...]
            specific_prompt (str, optional): An additional system-level prompt to guide the response.

        Returns:
            str: The generated response from the Mistral API.
        """
        try:
            # Check for dummy key to avoid API errors during testing
            if self.api_key == "dummy-key":
                return "I am in demo mode (dummy API key). Please set a valid MISTRAL_API_KEY to generate real responses."

            messages = list(conversation_history)
            # If a specific prompt is provided, prepend it as a system message
            if specific_prompt:
                # Ensure we don't have multiple system messages (Mistral API requirement)
                if messages and messages[0].get("role") == "system":
                    messages[0] = {"role": "system", "content": specific_prompt}
                else:
                    messages.insert(0, {"role": "system", "content": specific_prompt})

            # Use the Mistral client to generate a response
            chat_response = self.client.chat.complete(
                model=self.model,
                messages=messages
            )

            # Extract and return the content of the response
            return chat_response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error: {str(e)}"