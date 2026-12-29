# Netflix Customer Intelligence Lab

Independent portfolio prototype using the supplied data, not an official Netflix product.

## Windows / VS Code
Install Python 3.11 and VS Code with the Python extension. Open this folder in VS Code.
In Terminal (PowerShell):
```
py -3.11 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe pipeline.py
.\\.venv\\Scripts\\python.exe -m streamlit run app.py
```
Open http://localhost:8501. No API key required for dashboard, SQL, models or keyword-based retrieval.
Pipeline may take several minutes. It rebuilds artifacts/ from data/. Use the same interpreter for all commands.
On macOS/Linux use python3 -m venv .venv, then .venv/bin/python for the commands above.

## Optional local generative AI
Install Ollama from https://ollama.com/download and run `ollama pull llama3.2` in a terminal. Start Ollama (or `ollama serve` if not running). In AI Copilot enable local Ollama and enter the installed model name. Requires sufficient RAM and disk. No API key or paid service needed. Text-to-SQL is available only with the LLM enabled. Local retrieval uses TF-IDF, not embedding-based vector search. Do not expose Ollama publicly.

## Contents
- data/: supplied CSVs and source PRD, schema, dictionary and business questions.
- pipeline.py: cleaning, payment reconciliation, SQLite tables, features, model training, evaluation, clustering.
- app.py: dashboard, 24-chart gallery, customer explorer, SQL workbench, copilot.
- sql/business_queries.sql: 37 starting queries, numbered to match the brief. See limitations below.
- artifacts/: prebuilt local snapshot, model metrics and trained models; regenerate with pipeline.py.
- .streamlit/config.toml: dark theme.

## Important limitations / next work
This is a runnable baseline, not a fully compliant final submission. SQLite is used for easy local setup instead of the PRD PostgreSQL schema with enforced foreign keys and indexes. The SQL file contains starting analyses; some questions need completion: Q20 cohort survival at 1/3/6 months, Q24 true monthly churn denominators, Q28 90-day filter, Q29 before/after price change, Q30 top churn reason, Q31 composite SQL risk score, Q32 completed-quarter filter, Q33 churn reason, Q34 upgrade/downgrade churn comparison, Q35 WAU/MAU, Q36 low-CSAT ticket proxy and Q37 normalized health score. Other queries should also be reviewed against the exact brief. No PostgreSQL deployment or public hosting is configured in this phase.

Model features are retrospective aggregates at a dataset snapshot, not a verified pre-churn observation window; leakage from post-outcome behavior is possible. Random-split metrics are exploratory, not a prospective performance guarantee. Build an as-of feature pipeline and temporal holdout before making next-cycle claims. CLV here is historical successful spend, not future lifetime value. Model selection uses CV AUC for churn and test MAE for regression (use validation for model selection in a final study). Cluster separation is weak; inspect profiles before naming. Explanation shows observed signals, not SHAP or causal effects. Root-cause view shows associations, not causal identification. Copilot uses optional local generation; no hosted API key required. Review SQL and outputs before use. Source data and synthetic names should not be represented as real Netflix customer records.

## Demo order
Executive overview → EDA gallery → churn & retention → segments → support search → model lab → AI Copilot. Use a customer ID from Customer explorer for prediction signals.
