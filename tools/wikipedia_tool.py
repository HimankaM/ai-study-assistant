import wikipedia
from typing import Optional


# Map common topic names to exact Wikipedia page titles
TOPIC_ALIASES = {
    "solar system": "Solar System",
    "machine learning": "Machine learning",
    "artificial intelligence": "Artificial intelligence",
    "climate change": "Climate change",
    "bitcoin": "Bitcoin",
    "world war 2": "World War II",
    "world war ii": "World War II",
    "human brain": "Human brain",
    "black holes": "Black hole",
    "black hole": "Black hole",
    "gravity": "Gravitational force",
    "dna": "DNA",
    "photosynthesis": "Photosynthesis",
}


def search_wikipedia(topic: str, sentences: Optional[int] = 8) -> str:
    """
    Search Wikipedia for a given topic and return a summary.

    Args:
        topic (str): The topic to search for on Wikipedia.
        sentences (int): Number of sentences to return in the summary.

    Returns:
        str: A plain text summary of the topic from Wikipedia,
             or an error message if the topic is not found.
    """
    try:
        wikipedia.set_lang("en")

        # Check alias map first
        resolved = TOPIC_ALIASES.get(topic.lower().strip(), topic)

        try:
            summary = wikipedia.summary(resolved, sentences=sentences, auto_suggest=False)
            if summary and len(summary) > 100:
                return summary
        except Exception:
            pass

        # Try with auto_suggest
        try:
            summary = wikipedia.summary(topic, sentences=sentences, auto_suggest=True)
            if summary and len(summary) > 100:
                return summary
        except wikipedia.exceptions.DisambiguationError as e:
            # Pick first valid option
            for option in e.options[:5]:
                try:
                    summary = wikipedia.summary(option, sentences=sentences, auto_suggest=False)
                    if summary and len(summary) > 100:
                        return summary
                except Exception:
                    continue
        except Exception:
            pass

        # Last resort: search and pick top result
        results = wikipedia.search(topic, results=3)
        for result in results:
            try:
                summary = wikipedia.summary(result, sentences=sentences, auto_suggest=False)
                if summary and len(summary) > 100:
                    return summary
            except Exception:
                continue

        return f"No Wikipedia page found for '{topic}'."

    except Exception as e:
        return f"Unexpected error while searching Wikipedia: {str(e)}"