# CricketIQ 🏏 — IPL 2024 Player Flaw Analysis

AI-powered cricket analytics platform that identifies batsman vulnerabilities using IPL 2024 ball-by-ball data and NLP over match commentary.

## Live Demo
🔗 **[cricketiq.streamlit.app](https://cricketiq.streamlit.app)**

## Features

### 🎯 Bowling Strategy Q&A (USP)
Type any natural language question:
- *"How to bowl to Virat Kohli in death overs?"*
- *"Best strategy against Rohit Sharma in powerplay?"*
- *"How does Bumrah trouble MS Dhoni?"*

Get a complete bowling strategy backed by real IPL 2024 stats and commentary evidence.

### 📊 Player Flaw Dashboard
- Flaw score breakdown by match phase
- Dismissal distribution pie chart
- Top 10 most dangerous bowler matchups
- Real commentary weakness evidence cards

### 📈 Head-to-Head Analysis
- Any batsman vs any bowler from IPL 2024
- Phase-wise flaw scores
- Runs distribution per ball
- Key delivery commentary

## Weakness Detection Performance
| Metric | Score |
|---|---|
| Precision | **0.963** |
| Recall | **0.987** |
| F1-Score | **0.975** |

Validated on 200 manually labeled deliveries.

## Dataset
- IPL 2024 ball-by-ball data
- 17,103 deliveries
- 102 batsmen, all IPL 2024 matches

## Tech Stack
- Python, Streamlit, Pandas, Plotly
- NLP keyword-based weakness detection
- Weighted flaw scoring algorithm
- Deployed on Streamlit Cloud

## Local Setup
```bash
git clone https://github.com/HarshaVardhanRepudi/cricketiq
cd cricketiq
pip install -r requirements.txt
streamlit run app.py
```

## Author
**Harsha Vardhan Repudi**
- GitHub: [github.com/HarshaVardhanRepudi](https://github.com/HarshaVardhanRepudi)
- CareerLens: [careerlens-gamma.vercel.app](https://careerlens-gamma.vercel.app)
