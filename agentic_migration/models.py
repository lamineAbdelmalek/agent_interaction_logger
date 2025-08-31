from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional

from pandas import DataFrame
from pydantic import BaseModel, Field


class TransactionalQuery(BaseModel):
    query: str
    params: Optional[Dict[str, Any]] = None


class Interaction(BaseModel):
    prompt: str
    agent_response: str
    interaction_date: datetime


class InteractionRequest(BaseModel):
    model_config = {"extra": "forbid"}
    start_date: Optional[datetime] = Field(
        default=None, description="start date in ISO format"
    )
    end_date: Optional[datetime] = Field(
        default=None, description="end date in ISO format"
    )


class InteractionManager(ABC):
    @abstractmethod
    def add_interaction(self, interaction: Interaction) -> None:
        """ """

    @abstractmethod
    def get_interactions(
        self, start_time: Optional[datetime] = None, end_time: Optional[datetime] = None
    ) -> List[Interaction]:
        """"""


class SqlRequestExecutor(ABC):
    """Abstract class for data source connection and querying."""

    @abstractmethod
    def run_select_query(
        self, query: str, params: Optional[Dict[str, Any]] = None
    ) -> DataFrame:
        """Run a SELECT query and return the results."""

    @abstractmethod
    def run_insert_query(
        self, query: str, params: Optional[Dict[str, Any]] = None
    ) -> None:
        """"""

    @abstractmethod
    def run_update_query(
        self, query: str, params: Optional[Dict[str, Any]] = None
    ) -> None:
        """"""

    @abstractmethod
    def run_queries_in_one_transaction(self, queries: List[TransactionalQuery]) -> None:
        """"""
