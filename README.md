# DataStat

**DataStat** is a local-first statistical data analysis application with an enterprise dark dashboard.

- **Frontend:** React + TypeScript + Vite + Recharts
- **Backend:** Python + FastAPI + Pandas + NumPy + SciPy + Matplotlib/Seaborn
- **Storage:** Local filesystem only
- **Supported uploads:** CSV, XLSX, XLS

## Features

1. Upload CSV or Excel datasets.
2. Inspect dataset dimensions, columns, data types, missing values and duplicates.
3. Preview the uploaded dataset.
4. Apply user-selected preprocessing options (duplicate removal and missing-value handling).
5. Generate descriptive statistics, distribution summaries, skewness, kurtosis, correlations, covariance, IQR outlier flags and optional Welch t-tests.
6. Automatically recommend and generate charts based on column types.
7. View results in a React dashboard.
8. Download cleaned CSV, JSON results, Markdown report and generated chart images.

The app does not use external AI APIs, cloud services, Firebase, or a cloud database. Uploaded data and generated files remain in the local `storage/` directory.

## Requirements

- Python 3.10+
- Node.js 18+
- npm

## Project layout

```text
DataStat/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── preprocessing/
│   │   ├── statistics/
│   │   ├── visualization/
│   │   ├── insights/
│   │   └── reports/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── storage/
│   ├── uploads/
│   ├── processed/
│   ├── reports/
│   └── charts/
└── README.md
```
## ScreenShots
<img src="./ScreenShots/DataStat.gif" ref="DataStat">

## 1. Start the backend (Windows PowerShell)

Open a terminal in the project root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

If PowerShell blocks `Activate.ps1`, do not activate the environment. Use the `.venv\Scripts\python.exe` path as shown above.

Backend API documentation: http://127.0.0.1:8000/docs

## 2. Start the frontend

Open a second terminal in the project root:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal, normally http://localhost:5173.

## Analysis workflow

1. Start the backend and frontend.
2. Open DataStat in the browser.
3. Upload a CSV or Excel file.
4. Review the dataset profile and preview.
5. Select preprocessing options and click **Run analysis**.
6. Explore statistical summaries, generated charts and observations.
7. Download the outputs from the Reports section.

## Statistical interpretation notes

- Outliers are **flagged**, not automatically deleted.
- Missing-value handling is explicit and user-selected.
- Correlation is an association measure, not proof of causation.
- Welch's t-test is exploratory and only run when a suitable categorical grouping column is selected with exactly two eligible groups and a numeric target.
- Statistical tests require appropriate study design and assumptions; the application does not make causal claims.
- Automatic chart recommendations are heuristics based on data types and cardinality. Users can interpret and customize the results.

## Storage and privacy

Files are stored locally under `storage/`. This starter implementation is intended for a trusted local machine, not an exposed public server. Do not bind the API to a public network or upload sensitive personal data without adding authentication, authorization, encryption and retention controls.

## Troubleshooting

- **CORS / frontend cannot connect:** Keep the API on `127.0.0.1:8000`. The Vite dev server proxies `/api` requests to it.
- **Excel upload fails:** Ensure backend dependencies installed successfully; `openpyxl` is included.
- **PowerShell activation blocked:** Use the explicit `.venv\Scripts\python.exe` command instead of activating.
- **Port in use:** Change the port in the Uvicorn command or Vite config and update the frontend proxy accordingly.
