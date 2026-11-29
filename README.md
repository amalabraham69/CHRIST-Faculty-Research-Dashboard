# CHRIST University Faculty Distribution & Research Analytics Dashboard

A Streamlit dashboard that presents an overview of faculty distribution, academic profiles, teaching experience and research contributions.

## Features

- KPI cards for faculty count, departments, publications and citations
- Faculty distribution by department, designation and campus
- Teaching experience and academic qualification charts
- Faculty joining-year trend
- Publication composition and department-level research comparisons
- Publication-versus-citation scatter plot
- Department comparison and faculty research tables

The dashboard is intentionally an overview: it has no data-entry forms, prediction features or complex application workflows. Plotly charts provide interactive hover details, zooming and legend controls.

## Files

```text
CHRIST_Faculty_Dashboard/
├── app.py
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml
└── data/
    └── faculty_research_analytics.csv
```

## Run locally

1. Install Python 3.10 or later.
2. Open a terminal in this folder.
3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start Streamlit:

   ```bash
   streamlit run app.py
   ```

## Deploy on Streamlit Community Cloud

1. Push this folder to a GitHub repository.
2. In Streamlit Community Cloud, create a new app from that repository.
3. Select `app.py` as the main file.
4. Deploy.

## Dataset note

The `Data_Status` column is omitted from the dashboard copy. The supplied dataset itself is marked as simulated/illustrative, so the application retains a small transparency note and does not present its figures as verified official university statistics.
