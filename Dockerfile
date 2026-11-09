# INDIA QUANT: research tools, the daily paper run and the dashboard in one image. Paper trading only.
#   docker build -t india-quant .
#   docker compose up dashboard                       # http://127.0.0.1:8501
#   docker compose run --rm daily                     # fetch NSE data, forward tracker, paper run, report
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 INDIA_QUANT_DATA=/data
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY india_quant ./india_quant
COPY config ./config
COPY research ./research
COPY dashboard ./dashboard
COPY .streamlit ./.streamlit
RUN pip install --no-cache-dir -e ".[research,dashboard]"
RUN useradd --create-home quant && chown -R quant /app
USER quant
VOLUME ["/data"]
EXPOSE 8501
CMD ["streamlit", "run", "dashboard/app.py", "--server.address", "0.0.0.0", "--server.port", "8501", "--", "--root", "/data"]
