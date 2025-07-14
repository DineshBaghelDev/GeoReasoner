🚀 Backend Setup Instructions

1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

2. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

3. Set up environment variables
cp .env.example .env

Then open .env and add your environment variables:

4. Run the Flask backend
python app.py

The app will be available at:

http://127.0.0.1:5000 (PORT=5000)
