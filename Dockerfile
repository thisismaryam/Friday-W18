# FRIDAY's packing list (week 18, deck 2). Docker reads it top to bottom.
# Build it:  docker build -t friday .      Check what went in:  docker history --no-trunc friday
FROM python:3.12-slim

WORKDIR /app

# Install dependencies before copying application code so source edits reuse this layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code after dependencies.
COPY . .

# No ENV with a key/secret/token anywhere: it would be baked into the image.
CMD ["python", "-m", "friday"]