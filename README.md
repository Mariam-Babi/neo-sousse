# 🏙️ Smart City Platform — Neo-Sousse 2030

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Install Graphviz (system)
sudo apt-get install graphviz   # Linux
brew install graphviz            # macOS

# 3. Seed database
python database/seed_data.py

# 4. Run tests
python tests/test_scenarios.py

# 5. Launch dashboard
streamlit run app/dashboard.py
```

## Features
- 🔤 NL→SQL Compiler with lexer/parser/AST/codegen
- ⚙️ FSM engine for sensors, interventions, vehicles
- 🤖 AI report generator (rule-based + HuggingFace ready)
- 📊 Streamlit dashboard with Plotly charts
- 🗄️ SQLite3 with 1000+ seeded rows