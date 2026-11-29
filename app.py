from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ------------------------------------------------------------
# Page setup and theme
# ------------------------------------------------------------
st.set_page_config(
    page_title="CHRIST University | Faculty & Research Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        html, body, [class*="css"]  { font-family: 'Inter', sans-serif; }
        .stApp { background: #090b12; color: #eef0f7; }
        [data-testid="stHeader"] { background: rgba(9,11,18,0.92); }
        [data-testid="stToolbar"] { right: 1rem; }
        .block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1600px; }
        h1, h2, h3 { letter-spacing: -0.035em; }
        .dashboard-kicker { color: #a9aebe; font-size: 0.78rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; }
        .dashboard-title { color: #f6f7fb; font-size: clamp(1.65rem, 2.6vw, 2.25rem); font-weight: 800; line-height: 1.10; margin: .25rem 0 .35rem 0; }
        .dashboard-subtitle { color: #a5a9b7; font-size: .94rem; margin-bottom: 1rem; }
        .section-title { color: #f3f4f8; font-size: 1.15rem; font-weight: 700; margin: .35rem 0 .15rem 0; }
        .section-caption { color: #8f95a5; font-size: .83rem; margin-bottom: .65rem; }
        .metric-card {
            background: linear-gradient(145deg, #111522 0%, #0d111b 100%);
            border: 1px solid #272d3d; border-radius: 14px; padding: 17px 18px 15px 18px;
            min-height: 122px; box-shadow: 0 7px 22px rgba(0,0,0,.12);
        }
        .metric-label { color: #a6acbc; font-size: .78rem; font-weight: 600; margin-bottom: 9px; }
        .metric-value { color: #f5f6fa; font-size: clamp(1.55rem, 2.2vw, 2rem); font-weight: 800; line-height: 1.05; }
        .metric-note { color: #7f8799; font-size: .74rem; margin-top: 8px; }
        .panel {
            background: #0d111b; border: 1px solid #252b39; border-radius: 14px;
            padding: 14px 16px 8px 16px; margin-bottom: 12px;
        }
        .small-note { color: #8b91a0; font-size: .73rem; }
        div[data-testid="stDataFrame"] { border: 1px solid #262c3a; border-radius: 10px; overflow: hidden; }
        hr { border-color: #242a38; }
        footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------
# Load and validate the supplied dataset
# ------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "faculty_research_analytics.csv"

REQUIRED_COLUMNS = [
    "Faculty_ID", "Faculty_Name", "Campus", "School", "Department",
    "Designation", "Employment_Type", "Highest_Qualification",
    "Specialization", "Years_of_Experience", "Year_of_Joining",
    "Journal_Publications", "Conference_Publications", "Book_Chapters",
    "Books_Authored", "Total_Publications", "Citation_Count", "Research_Projects",
]

@st.cache_data

def load_data(file_path: Path) -> pd.DataFrame:
    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {file_path}. Keep the CSV inside the project's data folder."
        )
    data = pd.read_csv(file_path)
    # Data_Status is intentionally excluded from the dashboard dataset.
    data = data.drop(columns=["Data_Status"], errors="ignore")
    data.columns = data.columns.str.strip()
    for column in data.select_dtypes(include="object").columns:
        data[column] = data[column].astype("string").str.strip()
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing_columns:
        raise ValueError("Missing required dataset columns: " + ", ".join(missing_columns))
    numeric_columns = [
        "Years_of_Experience", "Year_of_Joining", "Journal_Publications",
        "Conference_Publications", "Book_Chapters", "Books_Authored",
        "Total_Publications", "Citation_Count", "Research_Projects",
    ]
    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    data = data.dropna(subset=REQUIRED_COLUMNS).copy()
    return data

try:
    df = load_data(DATA_PATH)
except Exception as error:
    st.error(f"Unable to load the faculty dataset: {error}")
    st.stop()


# ------------------------------------------------------------
# Derived fields used only for grouping and chart presentation
# ------------------------------------------------------------
experience_bins = [-1, 5, 10, 15, 20, 25, np.inf]
experience_labels = ["0–5 years", "6–10 years", "11–15 years", "16–20 years", "21–25 years", "26+ years"]
df["Experience_Group"] = pd.cut(
    df["Years_of_Experience"], bins=experience_bins, labels=experience_labels
)

publication_columns = [
    "Journal_Publications", "Conference_Publications", "Book_Chapters", "Books_Authored"
]
publication_labels = ["Journal articles", "Conference papers", "Book chapters", "Books authored"]

faculty_count = len(df)
department_count = df["Department"].nunique()
total_publications = int(df["Total_Publications"].sum())
total_citations = int(df["Citation_Count"].sum())
total_projects = int(df["Research_Projects"].sum())
avg_experience = df["Years_of_Experience"].mean()


# ------------------------------------------------------------
# Shared Plotly styling
# ------------------------------------------------------------
PALETTE = ["#7774f5", "#20b89a", "#f08a3c", "#d85b9e", "#4aa3df", "#c59b35", "#66c2a5", "#b08bed"]
PLOT_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#d9dce6", size=11),
    margin=dict(l=8, r=12, t=12, b=8),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=10)),
    hoverlabel=dict(bgcolor="#171c29", bordercolor="#363d50", font=dict(color="#f5f6fa")),
)

def apply_layout(fig: go.Figure, height: int = 340, **kwargs) -> go.Figure:
    fig.update_layout(**PLOT_LAYOUT, height=height, **kwargs)
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#2a3040", tickfont=dict(color="#aeb4c2"))
    fig.update_yaxes(gridcolor="#252b39", zeroline=False, linecolor="#2a3040", tickfont=dict(color="#aeb4c2"))
    return fig


def section_heading(title: str, description: str) -> None:
    st.markdown(f"<div class='section-title'>{title}</div><div class='section-caption'>{description}</div>", unsafe_allow_html=True)


def metric_card(label: str, value: str, note: str) -> None:
    st.markdown(
        f"<div class='metric-card'><div class='metric-label'>{label}</div>"
        f"<div class='metric-value'>{value}</div><div class='metric-note'>{note}</div></div>",
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# Header and overview metrics
# ------------------------------------------------------------
st.markdown("<div class='dashboard-kicker'>CHRIST University · Academic Analytics</div>", unsafe_allow_html=True)
st.markdown("<div class='dashboard-title'>Faculty Distribution &amp;<br>Research Analytics</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='dashboard-subtitle'>An overview of faculty strength, academic profiles, teaching experience and research contributions.</div>",
    unsafe_allow_html=True,
)

kpi_cols = st.columns(4, gap="medium")
with kpi_cols[0]:
    metric_card("TOTAL FACULTY", f"{faculty_count:,}", f"Across {df['Campus'].nunique()} campuses")
with kpi_cols[1]:
    metric_card("DEPARTMENTS", f"{department_count:,}", f"Across {df['School'].nunique()} schools")
with kpi_cols[2]:
    metric_card("TOTAL PUBLICATIONS", f"{total_publications:,}", f"{total_publications / max(faculty_count, 1):.1f} per faculty on average")
with kpi_cols[3]:
    metric_card("TOTAL CITATIONS", f"{total_citations:,}", f"{total_projects:,} research projects recorded")

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)


# ------------------------------------------------------------
# Section 1: Faculty distribution
# ------------------------------------------------------------
st.markdown("---")
section_heading("Faculty distribution", "Explore how faculty strength is distributed across departments, designations and campuses.")
left, right = st.columns([1.45, 1], gap="large")

with left:
    dept_counts = df["Department"].value_counts().head(15).sort_values(ascending=True).reset_index()
    dept_counts.columns = ["Department", "Faculty"]
    fig = px.bar(
        dept_counts, x="Faculty", y="Department", orientation="h",
        text="Faculty", color="Faculty", color_continuous_scale=["#343b76", "#7774f5"],
        hover_data={"Faculty": True, "Department": True},
    )
    fig.update_traces(textposition="outside", cliponaxis=False, marker_line_width=0)
    fig.update_coloraxes(showscale=False)
    fig.update_layout(yaxis=dict(title=None, tickfont=dict(size=9)), xaxis=dict(title="Number of faculty", rangemode="tozero"), bargap=0.22)
    apply_layout(fig, height=480)
    section_heading("Faculty by department", "15 departments with the highest faculty counts")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

with right:
    designation_counts = df["Designation"].value_counts().reset_index()
    designation_counts.columns = ["Designation", "Faculty"]
    fig = px.pie(
        designation_counts, names="Designation", values="Faculty", hole=0.64,
        color_discrete_sequence=PALETTE, custom_data=["Faculty"],
    )
    fig.update_traces(
        textposition="outside", textinfo="label+percent",
        hovertemplate="%{label}<br>Faculty: %{value}<br>Share: %{percent}<extra></extra>",
        marker=dict(line=dict(color="#0d111b", width=3)),
    )
    fig.update_layout(showlegend=False, annotations=[dict(text=f"{faculty_count}<br><span style='font-size:10px'>Faculty</span>", x=0.5, y=0.5, showarrow=False, font=dict(size=22, color="#f5f6fa"))])
    apply_layout(fig, height=310)
    section_heading("Faculty by designation", "Composition of academic designations")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

    campus_counts = df["Campus"].value_counts().reset_index()
    campus_counts.columns = ["Campus", "Faculty"]
    campus_counts = campus_counts.sort_values("Faculty", ascending=True)
    fig = px.bar(
        campus_counts, x="Faculty", y="Campus", orientation="h", color="Campus",
        color_discrete_sequence=PALETTE, text="Faculty",
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(showlegend=False, xaxis_title="Number of faculty", yaxis_title=None, yaxis=dict(tickfont=dict(size=10)), bargap=0.28)
    apply_layout(fig, height=300)
    section_heading("Faculty by campus", "Faculty headcount across the six campuses")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


# ------------------------------------------------------------
# Section 2: Experience and academic profile
# ------------------------------------------------------------
st.markdown("---")
section_heading("Teaching experience & academic profile", "Understand the experience profile and qualifications represented in the faculty dataset.")
exp_left, exp_right = st.columns(2, gap="large")

with exp_left:
    exp_counts = (
        df["Experience_Group"].value_counts(sort=False).reindex(experience_labels, fill_value=0)
        .rename_axis("Experience").reset_index(name="Faculty")
    )
    fig = px.bar(exp_counts, x="Experience", y="Faculty", color="Experience", color_discrete_sequence=PALETTE, text="Faculty")
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="Number of faculty")
    apply_layout(fig, height=345)
    section_heading("Teaching experience distribution", "Faculty grouped by completed years of experience")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

with exp_right:
    exp_designation = (
        df.groupby("Designation", observed=False)["Years_of_Experience"].mean()
        .sort_values().reset_index(name="Average Experience")
    )
    fig = px.bar(
        exp_designation, x="Average Experience", y="Designation", orientation="h",
        color="Designation", color_discrete_sequence=PALETTE, text_auto=".1f",
    )
    fig.update_layout(showlegend=False, xaxis_title="Average years of experience", yaxis_title=None)
    apply_layout(fig, height=345)
    section_heading("Average experience by designation", "Mean teaching experience for each academic designation")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

qual_left, qual_right = st.columns([1, 1], gap="large")
with qual_left:
    qual_counts = df["Highest_Qualification"].value_counts().reset_index()
    qual_counts.columns = ["Qualification", "Faculty"]
    fig = px.pie(qual_counts, names="Qualification", values="Faculty", hole=0.55, color_discrete_sequence=PALETTE)
    fig.update_traces(textposition="outside", textinfo="label+percent", marker=dict(line=dict(color="#0d111b", width=3)))
    fig.update_layout(showlegend=False)
    apply_layout(fig, height=320)
    section_heading("Highest qualification", "Faculty distribution by highest recorded qualification")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

with qual_right:
    joining = df["Year_of_Joining"].value_counts().sort_index().rename_axis("Year").reset_index(name="Faculty")
    fig = px.area(joining, x="Year", y="Faculty", markers=True)
    fig.update_traces(line=dict(color="#7774f5", width=3), fillcolor="rgba(119,116,245,0.18)", marker=dict(size=6))
    fig.update_layout(xaxis_title="Year of joining", yaxis_title="Faculty recruited")
    apply_layout(fig, height=320)
    section_heading("Faculty joining pattern", "Number of faculty by recorded year of joining")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


# ------------------------------------------------------------
# Section 3: Research analytics
# ------------------------------------------------------------
st.markdown("---")
section_heading("Research & publication analytics", "Compare publication types, department-level research output and citation activity.")
research_left, research_right = st.columns([1, 1], gap="large")

with research_left:
    publication_totals = pd.DataFrame({
        "Publication type": publication_labels,
        "Publications": [int(df[column].sum()) for column in publication_columns],
    })
    fig = px.pie(
        publication_totals, names="Publication type", values="Publications", hole=0.60,
        color_discrete_sequence=PALETTE,
    )
    fig.update_traces(textposition="outside", textinfo="label+percent", marker=dict(line=dict(color="#0d111b", width=3)))
    fig.update_layout(showlegend=False, annotations=[dict(text=f"{total_publications:,}<br><span style='font-size:10px'>Publications</span>", x=0.5, y=0.5, showarrow=False, font=dict(size=20, color="#f5f6fa"))])
    apply_layout(fig, height=360)
    section_heading("Publication type composition", "Share of journal, conference, book chapter and authored-book output")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

with research_right:
    dept_research = (
        df.groupby("Department", as_index=False)
        .agg(Publications=("Total_Publications", "sum"), Citations=("Citation_Count", "sum"), Projects=("Research_Projects", "sum"))
        .sort_values("Publications", ascending=False).head(12).sort_values("Publications", ascending=True)
    )
    fig = px.bar(
        dept_research, x="Publications", y="Department", orientation="h", color="Publications",
        color_continuous_scale=["#285f70", "#20b89a"], text="Publications",
        hover_data={"Citations": ":,", "Projects": True},
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_coloraxes(showscale=False)
    fig.update_layout(yaxis_title=None, xaxis_title="Total publications")
    apply_layout(fig, height=360)
    section_heading("Top departments by publications", "12 departments with the highest combined publication output")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

scatter = px.scatter(
    df, x="Total_Publications", y="Citation_Count", color="Designation",
    size="Research_Projects", size_max=17, hover_name="Faculty_Name",
    hover_data={"Department": True, "Campus": True, "Total_Publications": True, "Citation_Count": True, "Research_Projects": True},
    color_discrete_sequence=PALETTE,
)
scatter.update_layout(xaxis_title="Total publications", yaxis_title="Citation count", legend_title="Designation")
apply_layout(scatter, height=410)
section_heading("Publication output vs citations", "Each point represents one faculty record; bubble size reflects recorded research projects")
st.plotly_chart(scatter, use_container_width=True, config={"displaylogo": False})


# ------------------------------------------------------------
# Section 4: Department comparison and faculty records
# ------------------------------------------------------------
st.markdown("---")
section_heading("Department comparison", "A consolidated view of faculty strength and research contributions by department.")
department_table = (
    df.groupby("Department", as_index=False)
    .agg(
        Faculty=("Faculty_ID", "nunique"),
        Publications=("Total_Publications", "sum"),
        Citations=("Citation_Count", "sum"),
        Research_Projects=("Research_Projects", "sum"),
        Average_Experience=("Years_of_Experience", "mean"),
    )
    .sort_values(["Faculty", "Publications"], ascending=False)
)
display_department_table = department_table.copy()
display_department_table["Average_Experience"] = display_department_table["Average_Experience"].round(1)
display_department_table.columns = ["Department", "Faculty", "Publications", "Citations", "Research projects", "Avg. experience (years)"]
st.dataframe(display_department_table, use_container_width=True, hide_index=True, height=430)

st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
section_heading("Faculty research highlights", "Faculty records ranked by total publications, with citations and project counts.")
top_faculty = (
    df.sort_values(["Total_Publications", "Citation_Count"], ascending=False)
    [["Faculty_Name", "Department", "Designation", "Total_Publications", "Citation_Count", "Research_Projects"]]
    .head(15).copy()
)
top_faculty.columns = ["Faculty member", "Department", "Designation", "Publications", "Citations", "Research projects"]
st.dataframe(top_faculty, use_container_width=True, hide_index=True, height=430)


# ------------------------------------------------------------
# Footer and data transparency
# ------------------------------------------------------------
st.markdown("---")
st.markdown(
    "<div class='small-note'>Academic demonstration dashboard. The supplied dataset is illustrative and is not verified official CHRIST University faculty data. "
    "Charts are interactive: hover for details, use the legend to show or hide series, and zoom where available.</div>",
    unsafe_allow_html=True,
)
