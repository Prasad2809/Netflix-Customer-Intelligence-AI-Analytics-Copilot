# 🎬 Netflix Customer Intelligence & AI Analytics Copilot

An independent data analytics and machine learning portfolio project that transforms customer data into actionable business insights through interactive dashboards, predictive analytics, customer segmentation, SQL analysis, and an AI-powered copilot.

> **Disclaimer:** This is an independent portfolio prototype using the supplied data. It is not an official Netflix product and is not affiliated with Netflix.

## 🌐 Project Access

**Local Dashboard:** [Open Netflix Analytics Dashboard](http://localhost:8502/)

*The link works only when the application is running locally on your computer.*

**GitHub Repository:** [Netflix Customer Intelligence & AI Analytics Copilot](https://github.com/Prasad2809/Netflix-Customer-Intelligence-AI-Analytics-Copilot)

## ✨ Key Features

- **Executive Overview:** Interactive business KPIs and performance insights.
- **Customer Explorer:** Explore customer profiles and behavioral patterns.
- **Churn & Retention Analytics:** Analyze customer churn and retention trends.
- **Customer Segmentation:** Identify customer groups and value segments.
- **Support Intelligence:** Search and analyze customer support information.
- **AI Analytics Copilot:** Ask questions about business data using retrieval and optional local generative AI.
- **SQL Workbench:** Run SQL queries for business analysis.
- **Machine Learning Lab:** Explore churn prediction, regression, and model evaluation.
- **EDA Gallery:** Visualize data through interactive charts.

## 🛠️ Technologies Used

- **Programming:** Python
- **Dashboard:** Streamlit
- **Data Analysis:** Pandas, NumPy
- **Visualization:** Plotly
- **Machine Learning:** Scikit-learn
- **Database:** SQLite
- **AI & NLP:** TF-IDF, Cosine Similarity, Optional Ollama
- **Development Tools:** VS Code, Git, GitHub

## 📁 Project Structure

```text
netflix_copilot/
│
├── app.py
├── pipeline.py
├── requirements.txt
├── README.md
│
├── data/
│   └── CSV datasets and project inputs
│
├── artifacts/
│   └── Generated analytics and model outputs
│
├── sql/
│   └── business_queries.sql
│
└── .streamlit/
    └── config.toml
```

## 💻 Installation & Setup (Windows / VS Code)

### Step 1: Clone the repository

```bash
git clone https://github.com/Prasad2809/Netflix-Customer-Intelligence-AI-Analytics-Copilot.git
```

### Step 2: Open the project folder

```bash
cd Netflix-Customer-Intelligence-AI-Analytics-Copilot
```

### Step 3: Create a virtual environment

```bash
py -3.11 -m venv .venv
```

### Step 4: Install dependencies

```bash
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 5: Generate analytics and model artifacts

```bash
.venv\Scripts\python.exe pipeline.py
```

### Step 6: Run the Streamlit application

```bash
.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502
```

### Step 7: Open the dashboard

Visit:

[http://localhost:8502/](http://localhost:8502/)

## 🤖 Optional: Local AI Integration

The project supports optional local generative AI using [Ollama](https://ollama.com/download).

1. Install Ollama.
2. Download a supported model, for example:

   ```bash
   ollama pull llama3.2
   ```

3. Start Ollama.
4. Enable local Ollama in the AI Copilot section.
5. Enter the installed model name.

The dashboard, SQL analysis, machine learning, and keyword-based retrieval can run without an external AI API key.

## 🚀 Demo Workflow

Recommended order for exploring the application:

1. Executive Overview
2. EDA Gallery
3. Churn & Retention
4. Customer Segments & Value
5. Support Intelligence
6. Model Lab
7. AI Copilot
8. SQL Workbench

## ⚠️ Project Limitations

- SQLite is used for local development instead of the proposed PostgreSQL deployment.
- Some business SQL questions require further validation and completion.
- Current model results are exploratory and should not be treated as guaranteed future predictions.
- Historical customer spending is used as a proxy, not a prediction of future lifetime value.
- Model features may contain post-outcome information, so a time-based validation pipeline is needed.
- Customer segments and model explanations require further review.
- AI-generated answers should be checked against the underlying data.

## 🔒 Data Privacy

- Do not upload confidential customer information or company datasets to a public repository.
- Keep API keys, credentials, environment files, and private configuration out of GitHub.
- Use approved or synthetic data for public demonstrations.

## 👨‍💻 Author

**PRASAD PRADEEP SHINDE**

Computer Engineering | Data Analytics | Python | Machine Learning

---

⭐ If you find this project interesting, feel free to explore the repository and its features.

**Built as an independent portfolio project to demonstrate data analytics, machine learning, SQL, and AI integration.**
