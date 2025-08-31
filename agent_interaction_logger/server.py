from datetime import datetime
from typing import Annotated, List

from fastapi import FastAPI, Query

from agent_interaction_logger.agent import graph
from agent_interaction_logger.interaction_management import \
    SqlInteractionManager
from agent_interaction_logger.models import Interaction, InteractionRequest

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


@app.get("/interaction", response_model=List[Interaction])
def get_interation(input_request: Annotated[InteractionRequest, Query()]):
    manager = SqlInteractionManager()
    return manager.get_interactions(
        start_time=input_request.start_date, end_time=input_request.end_date
    )
