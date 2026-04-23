#!/bin/bash
# Run this on the server after uploading the zip. Usage: bash server-setup.sh

set -e
ZIP="${1:-laik-deploy.zip}"

echo "=== Unzipping $ZIP ==="
unzip -o "$ZIP" -d laik-app
cd laik-app

echo "=== Creating venv ==="
python3 -m venv venv
source venv/bin/activate

echo "=== Installing dependencies ==="
pip install --upgrade pip
pip install -r requirements.txt

echo "=== Setup done. Create .env with OPENAI_API_KEY if not present ==="
if [ ! -f .env ]; then
  echo "No .env found. Create it: echo 'OPENAI_API_KEY=your-key' > .env"
fi

echo "=== Run the bot with: ==="
echo "  source venv/bin/activate"
echo "  python main.py"
