from datetime import datetime

class SourceReference:
    """Represents a source link."""
    def __init__(self, title, url, source_type="web", snippet=None):
        self.title = title
        self.url = url
        self.snippet = snippet
        self.source_type = source_type
        self.retrieved_at = datetime.now().isoformat()

    def to_markdown(self):
        return f"[{self.title}]({self.url})"


class ChatResponse:
    """Represents the chat response."""
    def __init__(self, response_text, sources=None):
        self.response = response_text
        self.timestamp = datetime.now().isoformat()
        self.sources = sources or []
        self.sources_text = " | ".join([s.to_markdown() for s in self.sources])


class BasicChatModel:
    """
    A simplified chat model that mimics your FastAPI endpoint logic
    but works without any API framework.
    """

    def __init__(self, ai_model=None):
        # Your AI model or service can be passed here
        self.ai = ai_model

    def generate_response(self, message, location=None):
        """Process a chat message and return a ChatResponse."""

        if not message or message.strip() == "":
            return ChatResponse("Message cannot be empty.")

        # Dummy behavior (replace with your model call)
        response_text = f"You said: {message}"

        # Example sources (replace or remove)
        example_sources = [
            SourceReference(
                title="PhilRice",
                url="https://www.philrice.gov.ph",
                source_type="official"
            ),
            SourceReference(
                title="PSA",
                url="https://openstat.psa.gov.ph",
                source_type="official"
            )
        ]

        return ChatResponse(response_text=response_text, sources=example_sources)

"""Update niyo ito, dito yung connection ng mga api niyo na maggegenerate ng response."""