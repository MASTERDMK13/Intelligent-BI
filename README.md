# Intelligent-BI
Natural Language to SQL AI powered by LangChain &amp; Gemini
# ◈ Intelligent BI — Natural Language to SQL

<p align="center">
  <img src="Working_Diagram.png" alt="Architecture Diagram" width="800"/>
</p>

<p align="center">
  <b>Ask questions in plain English. Get SQL, charts, and business insight — in seconds.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.14-blue?style=flat-square&logo=python" />
  <img src="https://img.shields.io/badge/LangChain-0.3-green?style=flat-square" />
  <img src="https://img.shields.io/badge/Streamlit-1.x-red?style=flat-square&logo=streamlit" />
  <img src="https://img.shields.io/badge/MySQL-8.0-orange?style=flat-square&logo=mysql" />
  <img src="https://img.shields.io/badge/Google%20Gemini-3%20Flash-purple?style=flat-square&logo=google" />
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" />
</p>

---

## 📌 Overview

**Intelligent BI** is a full-stack AI-powered business intelligence interface that converts natural language questions into executable SQL queries against a live MySQL database. It eliminates the need to write SQL manually — simply type a question, and the system returns a table, a chart, and a plain-English insight automatically.

The project ships with two interfaces:

| Interface | File | Description |
|-----------|------|-------------|
| 🖥️ **Web App (GUI)** | `gui_app.py` | Streamlit dashboard with multi-LLM support, interactive charts, and PDF export |
| ⌨️ **CLI App** | `app.py` | Lightweight terminal interface for quick querying |

---

## 🏗️ Architecture

The system follows a **6-stage pipeline**:

```
Stage 1 · INPUT LAYER
  └─ User submits a natural language question via UI or terminal

Stage 2 · ORCHESTRATION LAYER
  └─ Python + LangChain reads the question and injects database context (CSV schema map)

Stage 2a · CONTEXT INJECTION
  └─ database_table_descriptions.csv is merged with the live schema to build a rich prompt

Stage 3 · REASONING LAYER
  └─ LLM (Gemini / Llama 3 / Mistral) generates a precise SQL query

Stage 4 · EXECUTION LAYER
  └─ Query is run directly against the classicmodels MySQL database

Stage 5 · SYNTHESIS LAYER
  └─ LLM converts the raw result set into a human-readable answer

Stage 6 · OUTPUT LAYER
  └─ Table, chart (bar/pie), and 2-sentence business insight returned to the user
```

<p align="center">
  <img src="Table_Schema.png" alt="Database Schema" width="600"/>
</p>

---

## ✨ Features

- 🔤 **Natural Language Querying** — No SQL knowledge required
- 🤖 **Multi-LLM Support** — Switch between Google Gemini 3, Groq (Llama 3.3-70B), and Hugging Face (Mistral-7B) from the sidebar
- 📊 **Auto-Visualization** — Automatically renders bar charts or pie charts based on result shape and query intent
- 🧠 **Business Insight Generation** — Every result is summarized into a concise 2-sentence insight
- 🐛 **SQL Debug Mode** — Toggle to reveal the generated SQL query
- 📄 **PDF Export** — Download the full session as a formatted report
- 💬 **Prompt Chips** — One-click starter queries for common business questions
- 🔄 **Session Management** — Clear and restart sessions with a single click

---

## 🗃️ Database: classicmodels

The application queries the classic **MySQL Sample Database** (`classicmodels`), which models a toy car retailer.

| Table | Description |
|-------|-------------|
| `customers` | Customer names, contact info, country, credit limits |
| `orders` | Order dates, status, and linked customer |
| `orderdetails` | Line items — products, quantities, and prices per order |
| `products` | Product catalog with pricing, stock, and product lines |
| `payments` | Payment records per customer |
| `employees` | Staff hierarchy and reporting structure |
| `offices` | Office locations worldwide |
| `productlines` | High-level product category descriptions |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.14 |
| Orchestration | LangChain 0.3 |
| LLM (Primary) | Google Gemini 3 Flash |
| LLM (Alt 1) | Groq — Llama 3.3 70B Versatile |
| LLM (Alt 2) | Hugging Face — Mistral 7B Instruct |
| Database | MySQL 8 (`classicmodels`) |
| DB Driver | PyMySQL |
| GUI Framework | Streamlit |
| Charting | Plotly Express |
| Data Handling | Pandas |
| PDF Generation | FPDF |

---

## ⚙️ Setup & Installation

### Prerequisites

- Python 3.10+ (developed on 3.14)
- MySQL Server 8.0+ with the `classicmodels` database loaded
- API keys for at least one LLM provider

### 1 · Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2 · Install dependencies

```bash
pip install -r requirements.txt
```

<details>
<summary>Manual install (if no requirements.txt)</summary>

```bash
pip install langchain langchain-community langchain-google-genai langchain-groq \
            langchain-huggingface pymysql sqlalchemy streamlit plotly pandas fpdf2
```
</details>

### 3 · Load the sample database

```bash
mysql -u root -p < mysqlsampledatabase.sql
```

### 4 · Verify the database connection

Edit `test_db.py` with your MySQL credentials and run:

```bash
python test_db.py
```

Expected output:

```
--- CONNECTION SUCCESSFUL ---
AI found these tables: ['customers', 'employees', 'offices', 'orderdetails', 'orders', 'payments', 'productlines', 'products']
```

### 5 · Configure API keys

Open `gui_app.py` (or `app.py`) and replace the placeholder keys:

```python
# gui_app.py — KEYS dict (line ~50)
KEYS = {
    "Google Gemini": "YOUR_GOOGLE_API_KEY",
    "Groq (Llama 3)": "YOUR_GROQ_API_KEY",
    "Hugging Face":   "YOUR_HF_API_KEY"
}

# Also update the database credentials in init_db()
db_user     = "your_mysql_user"
db_password = "your_mysql_password"
```

> **Security tip:** Use environment variables or a `.env` file with `python-dotenv` rather than hardcoding credentials.

---

## 🚀 Running the Application

### Web App (recommended)

```bash
streamlit run gui_app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

### CLI App

```bash
python app.py
```

Type your question at the prompt and press Enter. Type `exit` to quit.

---

## 💡 Example Queries

| Question | What it does |
|----------|-------------|
| `Who are our top 10 customers by revenue?` | Aggregates payments, sorts descending |
| `Show monthly order count for 2004` | Groups orders by month with a date filter |
| `Which product line has the highest profit margin?` | Joins products and order details, computes margin |
| `List all employees who report to the VP of Sales` | Recursive employee hierarchy query |
| `Show me overdue payments` | Filters orders by status with date comparison |
| `Customers by country — pie chart` | Renders a donut-style pie chart automatically |

---

## 📁 Project Structure

```
.
├── gui_app.py                      # Streamlit web application (primary UI)
├── app.py                          # CLI application
├── test_db.py                      # Database connection tester
├── database_table_descriptions.csv # Schema metadata injected into LLM context
├── mysqlsampledatabase.sql         # MySQL dump for the classicmodels database
├── Table_Schema.png                # Entity-relationship diagram
├── Working_Diagram.png             # Full system architecture diagram
└── README.md
```

---

## 🔮 Roadmap

- [ ] Environment variable / `.env` support for credentials
- [ ] Multi-database support (PostgreSQL, SQLite)
- [ ] Query history with search and re-run
- [ ] Export results to CSV / Excel
- [ ] Voice-to-query input
- [ ] Containerization with Docker Compose (app + MySQL)
- [ ] Role-based access control for multi-user deployments

---

## 🤝 Contributing

Contributions are welcome! Please open an issue first to discuss the change, then submit a pull request.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add: your feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements

- [MySQL Sample Database](https://www.mysqltutorial.org/getting-started-with-mysql/mysql-sample-database/) by MySQLTutorial.org
- [LangChain](https://github.com/langchain-ai/langchain) for the orchestration framework
- [Google Gemini](https://deepmind.google/technologies/gemini/) for the reasoning layer
- [Streamlit](https://streamlit.io/) for the rapid UI framework

---

<p align="center">Built with ❤️ using Python, LangChain, and Google Gemini</p>
