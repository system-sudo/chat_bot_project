import os

from dotenv import load_dotenv
from langfuse import get_client, propagate_attributes

load_dotenv()

langfuse = get_client()


def log_recommendation(
    actor: str,
    actress: str,
    recommendation: str,
    user_id: str,
    session_id: str
):

    try:

        with propagate_attributes(
            user_id=user_id,
            session_id=session_id
        ):

            with langfuse.start_as_current_observation(
                as_type="span",
                name="movie-recommendation"
            ) as observation:

                observation.update(
                    input={
                        "actor": actor,
                        "actress": actress
                    },
                    output={
                        "recommendation": recommendation
                    }
                )

        langfuse.flush()

    except Exception as e:

        print(f"Langfuse logging failed: {e}")