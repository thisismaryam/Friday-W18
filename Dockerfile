# FRIDAY's packing list (week 18, deck 2). Docker reads it top to bottom.
# Build it:  docker build -t friday .      Check what went in:  docker history --no-trunc friday
FROM python:3.12-slim

WORKDIR /app

# TODO 1: package list first, then install — so everyday code edits don't reinstall packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# TODO 2: the rest of the code last
COPY . .

# No ENV with a key/secret/token anywhere: it would be baked into the image.
CMD ["python", "-m", "friday"]