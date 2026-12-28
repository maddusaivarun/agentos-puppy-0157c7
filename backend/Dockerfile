FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m agent && mkdir /data && chown agent /data
COPY server.py engine.py index.html ./
ENV AGENTOS_HOME=/data
USER agent
EXPOSE 8765
CMD ["sh","-c","test -n \"$SUPABASE_OWNER_ID$AGENTOS_TOKEN\" && exec uvicorn server:app --host 0.0.0.0 --port 8765 --workers 1"]
