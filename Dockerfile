FROM ghcr.io/astral-sh/uv:0.7.13-python3.12-bookworm as builder

WORKDIR /agent_interaction_logger
COPY pyproject.toml uv.lock ./
RUN uv export --frozen --no-editable --no-emit-project --no-dev --no-hashes --format requirements-txt > requirements.txt

FROM python:3.12.1-slim as final
WORKDIR /agent_interaction_logger
COPY --from=builder /agent_interaction_logger/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
RUN rm -f requirements.txt
COPY agent_interaction_logger/ agent_interaction_logger/
COPY pyproject.toml ./
RUN pip install .
ENV LANGGRAPH_APP_PORT=2025
ENV FASTAPI_PORT=8000
EXPOSE $LANGGRAPH_APP_PORT
EXPOSE $FASTAPI_PORT
COPY langgraph.json ./
CMD sh -c "langgraph dev --host 0.0.0.0 --port ${LANGGRAPH_APP_PORT} & uvicorn agent_interaction_logger.server:app --host 0.0.0.0 --port ${FASTAPI_PORT}"