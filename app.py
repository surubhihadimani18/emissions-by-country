import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Global CO₂ Emissions Analytics",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #f6f8fc;
    }

    .hero {
        padding: 20px;
        text-align: center;
        margin-bottom: 10px;
    }

    .hero h1 {
        font-size: 44px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .hero p {
        font-size: 18px;
        color: #666666;
    }

    .insight-box {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #2e8b57;
        margin-bottom: 15px;
        box-shadow: 0px 2px 8px rgba(0,0,0,0.05);
    }

    .section-heading {
        font-size: 28px;
        font-weight: 700;
        margin-top: 15px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    try:

        data = pd.read_csv(
            "GCB2022v27_MtCO2_flat.csv",
            low_memory=False
        )

        return data

    except FileNotFoundError:

        st.error(
            """
            ❌ Dataset not found.

            Make sure the file:

            GCB2022v27_MtCO2_flat.csv

            is in the same folder as app.py.
            """
        )

        st.stop()


df = load_data()


# ============================================================
# DATA CLEANING
# ============================================================

numeric_columns = [
    "Year",
    "Total",
    "Coal",
    "Oil",
    "Gas",
    "Cement",
    "Flaring",
    "Other",
    "Per Capita"
]


for column in numeric_columns:

    if column in df.columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )


df = df.dropna(
    subset=["Country", "Year"]
)


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🌍 CO₂ Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Overview",
        "📈 Global Trends",
        "🌎 Country Analysis",
        "🏭 Emission Sources",
        "🏆 Country Rankings",
        "👤 Per Capita Analysis",
        "💡 Deep Insights"
    ]
)


st.sidebar.markdown("---")

st.sidebar.subheader("🔎 Global Filters")


min_year = int(
    df["Year"].min()
)

max_year = int(
    df["Year"].max()
)


year_range = st.sidebar.slider(
    "Select Year Range",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)


countries = sorted(
    df["Country"]
    .dropna()
    .unique()
)


selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=countries,
    default=[]
)


# ============================================================
# APPLY FILTERS
# ============================================================

filtered_df = df[
    (
        df["Year"] >= year_range[0]
    )
    &
    (
        df["Year"] <= year_range[1]
    )
].copy()


if selected_countries:

    filtered_df = filtered_df[
        filtered_df["Country"]
        .isin(selected_countries)
    ]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_latest_year(data):

    return int(
        data["Year"].max()
    )


def get_country_data(data, country):

    return data[
        data["Country"] == country
    ].sort_values("Year")


# ============================================================
# PAGE 1 - OVERVIEW
# ============================================================

if page == "🏠 Overview":

    st.markdown(
        """
        <div class="hero">

        <h1>🌍 Global CO₂ Emissions Dashboard</h1>

        <p>
        Deep Analysis of Global Carbon Emissions by Country,
        Year and Energy Source
        </p>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")


    total_countries = (
        filtered_df["Country"]
        .nunique()
    )


    total_records = len(
        filtered_df
    )


    latest_year = get_latest_year(
        filtered_df
    )


    latest_data = filtered_df[
        filtered_df["Year"] == latest_year
    ]


    global_emissions = (
        latest_data["Total"]
        .sum()
    )


    col1, col2, col3, col4 = st.columns(4)


    col1.metric(
        "🌎 Countries / Regions",
        f"{total_countries:,}"
    )


    col2.metric(
        "📊 Total Records",
        f"{total_records:,}"
    )


    col3.metric(
        "📅 Latest Year",
        latest_year
    )


    col4.metric(
        "🏭 Latest Total Emissions",
        f"{global_emissions:,.0f} MtCO₂"
    )


    st.markdown("---")


    col1, col2 = st.columns(2)


    with col1:

        global_trend = (
            filtered_df
            .groupby("Year")["Total"]
            .sum()
            .reset_index()
        )


        fig = px.line(
            global_trend,
            x="Year",
            y="Total",
            title="🌍 Global CO₂ Emissions Trend",
            markers=True
        )


        fig.update_layout(
            xaxis_title="Year",
            yaxis_title="Total CO₂ Emissions (MtCO₂)"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )


    with col2:

        latest_top = (
            latest_data
            .groupby("Country")["Total"]
            .sum()
            .reset_index()
            .sort_values(
                "Total",
                ascending=False
            )
            .head(10)
        )


        fig = px.bar(
            latest_top,
            x="Total",
            y="Country",
            orientation="h",
            title=f"🏆 Top CO₂ Emitters ({latest_year})"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )


    st.markdown("---")


    st.subheader(
        "📋 Dataset Preview"
    )


    st.dataframe(
        filtered_df.head(100),
        use_container_width=True,
        height=400
    )


# ============================================================
# PAGE 2 - GLOBAL TRENDS
# ============================================================

elif page == "📈 Global Trends":

    st.title(
        "📈 Global CO₂ Emission Trends"
    )


    global_trend = (
        filtered_df
        .groupby("Year")
        .agg(
            Total_Emissions=(
                "Total",
                "sum"
            ),
            Coal=(
                "Coal",
                "sum"
            ),
            Oil=(
                "Oil",
                "sum"
            ),
            Gas=(
                "Gas",
                "sum"
            ),
            Cement=(
                "Cement",
                "sum"
            )
        )
        .reset_index()
    )


    st.subheader(
        "🌍 Total Global Emissions Over Time"
    )


    fig = px.line(
        global_trend,
        x="Year",
        y="Total_Emissions",
        markers=True,
        title="Global CO₂ Emissions Growth"
    )


    fig.update_layout(
        xaxis_title="Year",
        yaxis_title="CO₂ Emissions (MtCO₂)"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


    st.markdown("---")


    st.subheader(
        "🏭 Emission Sources Over Time"
    )


    source_trend = global_trend.melt(
        id_vars="Year",
        value_vars=[
            "Coal",
            "Oil",
            "Gas",
            "Cement"
        ],
        var_name="Emission Source",
        value_name="CO₂ Emissions"
    )


    fig = px.area(
        source_trend,
        x="Year",
        y="CO₂ Emissions",
        color="Emission Source",
        title="Contribution of Major Emission Sources"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


    st.markdown("---")


    col1, col2 = st.columns(2)


    with col1:

        annual_change = global_trend.copy()


        annual_change["Annual Change"] = (
            annual_change[
                "Total_Emissions"
            ]
            .pct_change()
            * 100
        )


        fig = px.bar(
            annual_change,
            x="Year",
            y="Annual Change",
            title="📊 Year-over-Year Emission Growth (%)"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )


    with col2:

        recent_data = global_trend.tail(30)


        fig = px.line(
            recent_data,
            x="Year",
            y="Total_Emissions",
            markers=True,
            title="📈 Recent 30-Year Emission Trend"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ============================================================
# PAGE 3 - COUNTRY ANALYSIS
# ============================================================

elif page == "🌎 Country Analysis":

    st.title(
        "🌎 Country-Level CO₂ Analysis"
    )


    selected_country = st.selectbox(
        "Select a Country",
        countries
    )


    country_df = get_country_data(
        df,
        selected_country
    )


    country_df = country_df[
        (
            country_df["Year"] >= year_range[0]
        )
        &
        (
            country_df["Year"] <= year_range[1]
        )
    ]


    if len(country_df) == 0:

        st.warning(
            "No data available for this country and year range."
        )

        st.stop()


    latest_country_year = int(
        country_df["Year"].max()
    )


    latest_country = country_df[
        country_df["Year"]
        == latest_country_year
    ].iloc[0]


    max_total = country_df.loc[
        country_df["Total"].idxmax()
    ]


    col1, col2, col3, col4 = st.columns(4)


    col1.metric(
        "📅 Latest Year",
        latest_country_year
    )


    col2.metric(
        "🏭 Latest Emissions",
        f"{latest_country['Total']:,.2f}"
    )


    col3.metric(
        "📈 Peak Emissions",
        f"{max_total['Total']:,.2f}"
    )


    col4.metric(
        "🏆 Peak Year",
        int(max_total["Year"])
    )


    st.markdown("---")


    fig = px.line(
        country_df,
        x="Year",
        y="Total",
        markers=True,
        title=f"📈 CO₂ Emissions Trend - {selected_country}"
    )


    fig.update_layout(
        xaxis_title="Year",
        yaxis_title="CO₂ Emissions (MtCO₂)"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


    st.markdown("---")


    st.subheader(
        "🏭 Emission Source Analysis"
    )


    source_columns = [
        "Coal",
        "Oil",
        "Gas",
        "Cement",
        "Flaring",
        "Other"
    ]


    available_sources = [
        col
        for col in source_columns
        if col in country_df.columns
    ]


    source_data = country_df.melt(
        id_vars="Year",
        value_vars=available_sources,
        var_name="Source",
        value_name="Emissions"
    )


    fig = px.area(
        source_data,
        x="Year",
        y="Emissions",
        color="Source",
        title=f"CO₂ Emission Sources - {selected_country}"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


    st.markdown("---")


    st.subheader(
        "📊 Country Data"
    )


    st.dataframe(
        country_df.sort_values(
            "Year",
            ascending=False
        ),
        use_container_width=True
    )


# ============================================================
# PAGE 4 - EMISSION SOURCES
# ============================================================

elif page == "🏭 Emission Sources":

    st.title(
        "🏭 CO₂ Emission Source Analysis"
    )


    latest_year = get_latest_year(
        filtered_df
    )


    latest_data = filtered_df[
        filtered_df["Year"] == latest_year
    ]


    source_columns = [
        "Coal",
        "Oil",
        "Gas",
        "Cement",
        "Flaring",
        "Other"
    ]


    available_sources = [
        source
        for source in source_columns
        if source in latest_data.columns
    ]


    source_totals = []


    for source in available_sources:

        source_totals.append(
            {
                "Source": source,
                "Emissions": latest_data[
                    source
                ].sum()
            }
        )


    source_summary = pd.DataFrame(
        source_totals
    )


    st.subheader(
        f"🌍 Global Emission Sources ({latest_year})"
    )


    fig = px.pie(
        source_summary,
        names="Source",
        values="Emissions",
        title="Contribution of Different CO₂ Sources"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


    st.markdown("---")


    fig = px.bar(
        source_summary.sort_values(
            "Emissions",
            ascending=False
        ),
        x="Source",
        y="Emissions",
        title="🏭 Emissions by Source"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


    st.markdown("---")


    selected_source = st.selectbox(
        "Select an Emission Source",
        available_sources
    )


    top_source_countries = (
        latest_data
        .groupby("Country")[selected_source]
        .sum()
        .reset_index()
        .sort_values(
            selected_source,
            ascending=False
        )
        .head(15)
    )


    fig = px.bar(
        top_source_countries,
        x=selected_source,
        y="Country",
        orientation="h",
        title=(
            f"Top Countries by "
            f"{selected_source} Emissions ({latest_year})"
        )
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# PAGE 5 - COUNTRY RANKINGS
# ============================================================

elif page == "🏆 Country Rankings":

    st.title(
        "🏆 Global Country Rankings"
    )


    selected_year = st.selectbox(
        "Select Year",
        sorted(
            df["Year"]
            .dropna()
            .unique(),
            reverse=True
        )
    )


    ranking_data = df[
        df["Year"] == selected_year
    ].copy()


    top_n = st.slider(
        "Number of Countries",
        min_value=5,
        max_value=30,
        value=15
    )


    ranking = (
        ranking_data
        .groupby("Country")
        ["Total"]
        .sum()
        .reset_index()
        .sort_values(
            "Total",
            ascending=False
        )
        .head(top_n)
    )


    fig = px.bar(
        ranking,
        x="Total",
        y="Country",
        orientation="h",
        title=f"🏆 Top {top_n} CO₂ Emitting Countries ({selected_year})"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


    st.markdown("---")


    st.subheader(
        "📊 Top Country Ranking Table"
    )


    ranking_display = ranking.copy()

    ranking_display.index = (
        range(
            1,
            len(ranking_display) + 1
        )
    )


    ranking_display.index.name = "Rank"


    st.dataframe(
        ranking_display,
        use_container_width=True
    )


# ============================================================
# PAGE 6 - PER CAPITA ANALYSIS
# ============================================================

elif page == "👤 Per Capita Analysis":

    st.title(
        "👤 Per Capita CO₂ Emissions Analysis"
    )


    selected_year = st.selectbox(
        "Select Analysis Year",
        sorted(
            df["Year"]
            .dropna()
            .unique(),
            reverse=True
        )
    )


    per_capita_df = df[
        df["Year"] == selected_year
    ].copy()


    per_capita_df = per_capita_df.dropna(
        subset=["Per Capita"]
    )


    per_capita_df = per_capita_df[
        per_capita_df["Per Capita"] > 0
    ]


    top_per_capita = (
        per_capita_df
        .sort_values(
            "Per Capita",
            ascending=False
        )
        .head(20)
    )


    fig = px.bar(
        top_per_capita,
        x="Per Capita",
        y="Country",
        orientation="h",
        title=(
            f"🌍 Highest Per Capita CO₂ Emissions "
            f"({selected_year})"
        )
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


    st.markdown("---")


    st.subheader(
        "📊 Total Emissions vs Per Capita Emissions"
    )


    scatter_data = per_capita_df.dropna(
        subset=["Total", "Per Capita"]
    )


    fig = px.scatter(
        scatter_data,
        x="Total",
        y="Per Capita",
        hover_name="Country",
        size="Total",
        title="Country Total CO₂ vs Per Capita CO₂"
    )


    fig.update_layout(
        xaxis_title="Total CO₂ Emissions",
        yaxis_title="Per Capita CO₂"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# PAGE 7 - DEEP INSIGHTS
# ============================================================

elif page == "💡 Deep Insights":

    st.title(
        "💡 Deep Environmental Insights"
    )


    latest_year = get_latest_year(
        filtered_df
    )


    latest_data = filtered_df[
        filtered_df["Year"] == latest_year
    ]


    country_total = (
        latest_data
        .groupby("Country")["Total"]
        .sum()
        .sort_values(
            ascending=False
        )
    )


    source_totals = {
        "Coal": latest_data["Coal"].sum(),
        "Oil": latest_data["Oil"].sum(),
        "Gas": latest_data["Gas"].sum(),
        "Cement": latest_data["Cement"].sum(),
        "Flaring": latest_data["Flaring"].sum(),
        "Other": latest_data["Other"].sum()
    }


    largest_source = max(
        source_totals,
        key=source_totals.get
    )


    first_year = int(
        filtered_df["Year"].min()
    )


    first_year_total = (
        filtered_df[
            filtered_df["Year"] == first_year
        ]["Total"]
        .sum()
    )


    latest_total = (
        latest_data["Total"]
        .sum()
    )


    if first_year_total > 0:

        growth_percentage = (
            (
                latest_total
                -
                first_year_total
            )
            /
            first_year_total
        ) * 100

    else:

        growth_percentage = 0


    insights = []


    if len(country_total) > 0:

        insights.append(
            (
                "🏆 Largest CO₂ Emitter",
                (
                    f"{country_total.index[0]} is the "
                    f"largest emitter in the selected latest year "
                    f"({latest_year}), producing approximately "
                    f"{country_total.iloc[0]:,.0f} MtCO₂."
                )
            )
        )


    insights.append(
        (
            "🏭 Largest Emission Source",
            (
                f"{largest_source} is the largest contributor "
                f"to CO₂ emissions in the latest selected year, "
                f"with approximately "
                f"{source_totals[largest_source]:,.0f} MtCO₂."
            )
        )
    )


    insights.append(
        (
            "📈 Historical Change",
            (
                f"Total emissions changed from "
                f"{first_year_total:,.0f} MtCO₂ in {first_year} "
                f"to {latest_total:,.0f} MtCO₂ in {latest_year}."
            )
        )
    )


    per_capita_data = latest_data.dropna(
        subset=["Per Capita"]
    )


    if len(per_capita_data) > 0:

        top_pc = (
            per_capita_data
            .sort_values(
                "Per Capita",
                ascending=False
            )
            .iloc[0]
        )


        insights.append(
            (
                "👤 Highest Per Capita Emissions",
                (
                    f"{top_pc['Country']} has one of the highest "
                    f"per capita CO₂ emission values in "
                    f"{latest_year}, at approximately "
                    f"{top_pc['Per Capita']:.2f}."
                )
            )
        )


    for title, text in insights:

        st.markdown(
            f"""
            <div class="insight-box">

            <h3>{title}</h3>

            <p>{text}</p>

            </div>
            """,
            unsafe_allow_html=True
        )


    st.markdown("---")


    st.subheader(
        "🎓 Overall Conclusion"
    )


    st.success(
        """
        This dashboard provides a comprehensive view of global
        carbon dioxide emissions across countries and historical years.

        The analysis highlights long-term emission trends, major
        contributing countries, dominant fossil-fuel sources, and
        differences between total and per-capita emissions.

        The interactive dashboard can support environmental research,
        data analysis, academic projects, climate studies, and
        sustainability-focused decision making.
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")


st.markdown(
    """
    <div style="text-align:center; color:gray; padding:15px;">

    🌍 Global CO₂ Emissions Analytics Dashboard

    <br>

    Built with Streamlit • Pandas • Plotly

    </div>
    """,
    unsafe_allow_html=True
)
