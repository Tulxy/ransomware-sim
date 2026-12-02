FROM python:3.13-slim
WORKDIR /lab
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home simulator \
    && touch /lab/.demo-only
COPY --chown=simulator:simulator simulace/ ./simulace/
COPY --chown=simulator:simulator testovaci_data/ ./testovaci_data/
USER simulator
ENV RANSOMWARE_DEMO_CONTAINER=yes
CMD ["python", "simulace/server.py"]
