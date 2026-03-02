FROM python:3.12-slim

WORKDIR /opt/bot

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONPATH="/opt/backend:/opt/bot"

CMD ["python", "-m", "bot.main"]
