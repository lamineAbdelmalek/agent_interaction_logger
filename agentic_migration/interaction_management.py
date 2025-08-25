from datetime import datetime
from typing import List, Optional

from agentic_migration.models import (
    Interaction,
    InteractionManager,
    SqlRequestExecutor,
    TransactionalQuery,
)
from agentic_migration.utils.postgres_utils import PostgresDataSource


class SqlInteractionManager(InteractionManager):
    def __init__(self, executor: Optional[SqlRequestExecutor] = None):
        if executor is None:
            executor = PostgresDataSource()
        self.executor: SqlRequestExecutor = executor

    @staticmethod
    def _build_insert_insert_query(interaction: Interaction) -> TransactionalQuery:
        query = """
        INSERT INTO agent_interaction (INTERACTION_DATE, USER_PROMPT, AGENT_RESPONSE)
         Values (:interaction_timestamp, :prompt, :response);
        """
        params = {
            "interaction_timestamp": interaction.interaction_date,
            "prompt": interaction.prompt,
            "response": interaction.agent_response,
        }
        return TransactionalQuery(query=query, params=params)

    def add_interaction(self, interaction: Interaction) -> None:
        queries = [self._build_insert_insert_query(interaction=interaction)]
        self.executor.run_queries_in_one_transaction(queries=queries)

    def get_interactions(
        self, start_time: Optional[datetime] = None, end_time: Optional[datetime] = None
    ) -> List[Interaction]:

        base_query = """
        SELECT * FROM agent_interaction
        WHERE
        1=1
        """
        params_dict = dict()

        if start_time:
            if not isinstance(start_time, datetime):
                raise TypeError("Start date must be datetime")
            base_query = f"""
            {base_query}
            AND INTERACTION_DATE >= :start_date
            """
            params_dict["start_date"] = start_time
        if end_time:
            if not isinstance(end_time, datetime):
                raise TypeError("End date must be datetime")
            base_query = f"""
            {base_query}
            AND INTERACTION_DATE < :end_date
            """
            params_dict["end_date"] = end_time

        df = self.executor.run_select_query(query=base_query, params=params_dict)
        df = df.rename(
            columns={
                "INTERACTION_DATE": "interaction_date",
                "USER_PROMPT": "prompt",
                "AGENT_RESPONSE": "agent_response",
            }
        ).to_dict("records")
        return [Interaction.model_validate(record) for record in df]
