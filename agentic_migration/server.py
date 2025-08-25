from datetime import datetime

from fastapi import FastAPI

from agentic_migration.agent import graph
from agentic_migration.interaction_management import SqlInteractionManager
from agentic_migration.models import Interaction

app = FastAPI()


@app.get("/answer_user_query")
def answer_user_query(user_query: str):
    res = graph.invoke({"user_query": user_query})
    response = res["response"]
    manager = SqlInteractionManager()
    interaction_date = datetime.now()
    interaction = Interaction(
        prompt=user_query, agent_response=response, interaction_date=interaction_date
    )
    manager.add_interaction(interaction=interaction)
    return response
