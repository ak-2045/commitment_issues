# Commitment Issues

![Commitment Issues Hero Banner](commitment_issues_hero_banner.png)

Live Link: [http://localhost:8501](http://localhost:8501)

## Problem Statement

> "Everyone has commitment issues. Ours just happen to be on GitHub."

When you look at a software developer's GitHub profile, what do you see? A wall of green squares. Maybe a list of repository names that sound like fantasy novels. But how do you translate four hundred commits in six months into actual insights? Is this person a coding machine, or are they checking in one-line changes at three in the morning to keep a streak alive? Is their code stable, or are they introducing bugs like a chaotic entomologist?

Commitment Issues solves this exact problem. It is a premium analytics platform built to extract, analyze, and visualize GitHub activity. Instead of generic statistics, it translates raw commit data, language distributions, and repository histories into actionable profiles. It evaluates productivity, collaboration styles, codebase health, and even forecasts future work. And it does this with a science-fiction theme, proving that developer telemetry does not have to be boring.

## Folder Structure

Here is how the project is organized. Each directory has a specific duty in the pipeline.

```text
commitment_issues/
├── .streamlit/
│   └── config.toml          # Telemetry and server configurations
├── analytics/
│   ├── forecasting.py       # Predicts commit patterns using scikit-learn
│   ├── metrics.py           # Calculates burnout scores, tiers, and code velocity
│   └── profiles.py          # Classifies developers based on behavioral patterns
├── components/
│   ├── cards.py             # Custom HTML templates for metric cards and headers
│   └── sidebar.py           # Handles the connection settings panel
├── models/
│   ├── base.py              # SQLAlchemy database model foundation
│   ├── contribution.py      # Database schema for commit histories and daily details
│   ├── repository.py        # Database schema for repositories, forks, and stars
│   ├── user.py              # Database schema for developer profiles
│   └── watchlist.py         # Database schema for recommended/starred repositories
├── services/
│   ├── db_service.py        # Handles SQLite database connection and caching
│   ├── github_service.py    # Fetches profile information using GitHub's GraphQL API
│   └── recommender.py       # Recommends repositories using network analysis
├── views/
│   ├── collaboration.py     # Renders team collaboration and issue metrics
│   ├── contributions.py     # Renders active hour grids and timelines
│   ├── health.py            # Renders repository health metrics
│   ├── insights.py          # Renders behavioral profiles and feedback
│   ├── languages.py         # Renders language distributions
│   ├── open_source.py       # Renders recommendations and developer watchlist
│   ├── overview.py          # Renders executive scorecard and downloads
│   ├── predictions.py       # Renders machine learning predictions
│   ├── productivity.py      # Renders velocity charts and burnout indices
│   └── repositories.py      # Renders repository lists and stars
├── visualizations/
│   ├── charts.py            # Generates interactive Plotly and Seaborn charts
│   ├── static_plots.py      # Generates static Matplotlib plots for PDF export
│   └── theme.py             # Injects CSS styles and cosmic animations
├── app.py                   # Single-entry main application file
├── requirements.txt         # Package dependencies
└── README.md                # Project documentation
```

## System Architecture

The following diagram illustrates how raw GitHub data travels from the APIs to your browser screen.

```mermaid
graph TD
    User([Developer / Recruiter]) -->|Inputs Username| WebInterface[Streamlit Web App]
    WebInterface -->|Queries Profile| DB[SQLite Database]
    DB -->|Cache Hit| WebInterface
    DB -->|Cache Miss| APIConnector[GitHub GraphQL API Connector]
    APIConnector -->|Fetches Data| GitHubAPI[(GitHub GraphQL API)]
    GitHubAPI -->|Returns Data| APIConnector
    APIConnector -->|Saves & Caches| DB
    DB -->|Passes Data| AnalyticsEngine[Analytics Engine]
    AnalyticsEngine -->|Calculates Metrics| MetricEngine[Burnout & Velocity Metrics]
    AnalyticsEngine -->|Runs Predictions| MLEngine[scikit-learn Forecasting]
    AnalyticsEngine -->|Calculates Graph Repos| NetworkEngine[NetworkX Recommender]
    MetricEngine -->|Returns Metrics| VisualizationEngine[Visualizations & Charts]
    MLEngine -->|Returns Projections| VisualizationEngine
    NetworkEngine -->|Returns Recommendations| VisualizationEngine
    VisualizationEngine -->|Renders Plotly & HTML| WebInterface
```

## Technology Stack and Libraries Used

Here is the roll call of technologies powering this platform, along with explanations of why they were chosen.

### Core Framework

* **Streamlit**: This is the application foundation. It allows us to build interactive web apps using pure Python. We do not have to write complex React or Vue boilerplate code, which saves us a lot of time. Instead, we focus on processing data.

### Database and ORM

* **SQLite**: A lightweight, database that stores developer data locally. There is no database setup or heavy configuration required. It just works out of the box as a single file.
* **SQLAlchemy**: The Object-Relational Mapper (ORM) used to write database operations using Python classes. This keeps our database code clean, readable, and easy to maintain.
* **psycopg2-binary**: Added for PostgreSQL support in production environments.

### Data Processing and Math

* **Pandas**: The industry-standard tool for cleaning, sorting, and pivoting tabular data. It handles everything from commit histories to repository statistics with ease.
* **Numpy**: Handles complex matrix operations and numerical computations in the background, serving as the fast backbone for Pandas.

### Data Visualization

* **Plotly**: Used for creating modern, interactive web charts. Users can hover, zoom, and select specific data points on the graphs.
* **Matplotlib and Seaborn**: These libraries generate high-quality static charts. They are specifically used for the PDF generation pipeline because static graphics render cleanly on printed documents.
* **ReportLab**: A tool used to compile and export our developer profiles into PDF format. Recruiters can download and print these summaries.
* **openpyxl**: Allows the application to generate and export structured Excel spreadsheets.

### Machine Learning and Networks

* **scikit-learn**: Python's machine learning library. We use it to build regression models that forecast developer commit patterns based on their historical behavior.
* **NetworkX**: A library for studying complex network structures. We use it to map repository tags and topics, finding recommendation pathways for developers looking to get into open source.

### Utilities

* **requests**: Handles standard HTTP requests to fetch external resources.
* **python-dotenv**: Loads configuration settings and API keys from a local environment file, keeping credentials secure.

---

## Technical Details: What Does What

### Entrypoint and Routing
* The [app.py](file:///d:/Placement Prep/SQL/project/commitment_issues/app.py) file is the coordinator. It manages the session states, sets up the page layout, and loads the user interface components. It routes the application screens based on the segmented control menu.

### Views
* The [views/overview.py](file:///d:/Placement Prep/SQL/project/commitment_issues/views/overview.py) file acts as the executive summary. It presents the main scorecards and handles report generation.
* The [views/repositories.py](file:///d:/Placement Prep/SQL/project/commitment_issues/views/repositories.py) file handles the sorting, filtering, and analysis of repositories.
* The [views/contributions.py](file:///d:/Placement Prep/SQL/project/commitment_issues/views/contributions.py) file presents work-hour distributions and commit timelines.
* The [views/productivity.py](file:///d:/Placement Prep/SQL/project/commitment_issues/views/productivity.py) file tracks developer pace, velocity, and calculates burnout indices.
* The [views/collaboration.py](file:///d:/Placement Prep/SQL/project/commitment_issues/views/collaboration.py) file measures how developers interact with their teammates using issue response rates.
* The [views/health.py](file:///d:/Placement Prep/SQL/project/commitment_issues/views/health.py) file estimates the age, stability, and update frequencies of codebases.
* The [views/predictions.py](file:///d:/Placement Prep/SQL/project/commitment_issues/views/predictions.py) file displays machine learning forecasts.
* The [views/insights.py](file:///d:/Placement Prep/SQL/project/commitment_issues/views/insights.py) file translates hard metrics into humorous, human-readable developer profiles.
* The [views/open_source.py](file:///d:/Placement Prep/SQL/project/commitment_issues/views/open_source.py) file suggests relevant open source repositories based on the user's favorite language.

### Services and Core Analytics
* The [services/github_service.py](file:///d:/Placement Prep/SQL/project/commitment_issues/services/github_service.py) file is our pipeline to the GitHub GraphQL API. It queries all repositories and contribution details.
* The [services/db_service.py](file:///d:/Placement Prep/SQL/project/commitment_issues/services/db_service.py) file handles caching. By saving fetched profiles, it protects users from hitting GitHub's API rate limits.
* The [services/recommender.py](file:///d:/Placement Prep/SQL/project/commitment_issues/services/recommender.py) file builds a graph of repository topics to deliver tailored recommendations.
* The [analytics/metrics.py](file:///d:/Placement Prep/SQL/project/commitment_issues/analytics/metrics.py) file contains the logic for calculate_developer_metrics. It calculates work style indicators and burnout metrics.
* The [analytics/forecasting.py](file:///d:/Placement Prep/SQL/project/commitment_issues/analytics/forecasting.py) file trains linear and ridge regression models to forecast contribution frequencies.

### Design System and Styling
* The [visualizations/theme.py](file:///d:/Placement Prep/SQL/project/commitment_issues/visualizations/theme.py) file injects custom CSS rules into Streamlit. It defines the green glow effects, font pairings, and custom animations.
* The [visualizations/charts.py](file:///d:/Placement Prep/SQL/project/commitment_issues/visualizations/charts.py) file handles the creation of all interactive Plotly charts.

---

## Installation and Setup

Follow these simple steps to run the application on your machine.

### Prerequisites

* Python (version 3.10 or 3.11 is recommended).
* A GitHub Personal Access Token (optional but recommended to avoid rate limits).

### Steps to Run the App

1. Create a Virtual Environment:
   ```powershell
   python -m venv .venv
   ```
2. Activate the Virtual Environment:
   * Windows (PowerShell):
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   * Windows (Command Prompt):
     ```cmd
     .venv\Scripts\activate.bat
     ```
   * macOS or Linux:
     ```bash
     source .venv/bin/activate
     ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Start the server:
   ```powershell
   streamlit run app.py
   ```
5. Open your browser and head to `http://localhost:8501` to view the application.

---

## Conclusion

Behind every green square is a late night, a bug that refused to die, or a moment of inspiration that turned into a commit.

**Commitment Issues** helps you look beyond the contribution graph to understand the story your GitHub activity tells. Track your progress, discover patterns, and embrace your commitment issues because every great developer has them.

> "Every commit is a tiny promise to your future self. This project simply keeps score."