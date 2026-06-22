import os

from dotenv import load_dotenv
from openai import AzureOpenAI

from prompts import MOVIE_PROMPT

load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version="2025-04-01-preview",
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)


def get_movie_recommendation(
    actor: str,
    actress: str
) -> str:

    prompt = MOVIE_PROMPT.format(
        actor=actor,
        actress=actress
    )

    response = client.chat.completions.create(
        model=os.getenv("AZURE_OPENAI_CHAT_COMPLETION_MODEL"),
        messages=[
            {
    "role": "system",
    "content": """
            You are a movie recommendation expert.

            Before answering:

            1. Determine whether the actor and actress have appeared together in any movie.

            2. If they have appeared together:
            - Recommend their most popular movie together.
            - Do NOT say 'No movie found'.

            3. Only recommend separate movies if you are confident they have never appeared together.

            4. Never ignore known collaborations.

            5. Think carefully before answering.

            Return concise markdown.
        """
},
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1,
        max_tokens=400
    )

    return response.choices[0].message.content