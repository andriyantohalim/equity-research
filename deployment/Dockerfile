# Development candidate. Pin base image digest and audit service dependencies before release.
FROM python:3.12-slim AS runtime
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg MPLCONFIGDIR=/tmp/mplconfig HOME=/tmp
WORKDIR /opt/equity-research
COPY plugins/equity-research/requirements-reporting.txt plugins/equity-research/requirements-guardrails.txt ./
COPY plugins/equity-research/constraints/runtime-3.12.txt constraints/runtime-3.12.txt
COPY plugins/equity-research/scripts/requirements-mcp.txt scripts/requirements-mcp.txt
RUN python -m pip install --no-cache-dir -c constraints/runtime-3.12.txt -r requirements-reporting.txt -r requirements-guardrails.txt -r scripts/requirements-mcp.txt \
    && python -m pip check
COPY plugins/equity-research/plugin.json ./
COPY plugins/equity-research/.codex-plugin .codex-plugin
COPY plugins/equity-research/scripts scripts
COPY plugins/equity-research/skills skills
COPY plugins/equity-research/references references
COPY plugins/equity-research/policies policies
COPY plugins/equity-research/schemas schemas
COPY plugins/equity-research/examples examples
COPY plugins/equity-research/assets assets
COPY plugins/equity-research/templates templates
COPY plugins/equity-research/evals evals
COPY plugins/equity-research/com.github.copilot com.github.copilot
RUN groupadd --gid 10001 equity && useradd --uid 10001 --gid 10001 --no-create-home equity
USER 10001:10001
ENTRYPOINT ["python", "scripts/equity_mcp_server.py"]
