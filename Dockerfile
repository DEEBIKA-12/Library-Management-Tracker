
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000 8501

CMD ["sh", "-c", "python backend.py & python -m streamlit run frontend.py --server.address=0.0.0.0 --server.port=8501"]
