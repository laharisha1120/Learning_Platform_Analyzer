# Online Learning Platform Data Analyzer

## Project Overview

The **Learning Platform Analyzer** is a Python-based data analysis application designed to analyze online learning platform data, including course enrolments, learner progress and course completion patterns.

The application collects or reads learning data from JSON files or an API, validates and cleans the records, performs data analysis and generates useful reports to understand course popularity and learner performance.

The project demonstrates Python programming, API integration, JSON processing, Pandas-based data analysis, data validation, logging and unit testing.

## Project Objectives

- Collect and process online learning platform data.
- Read learning information from JSON files and API sources.
- Validate learner details, email-like fields and required IDs.
- Identify missing, invalid and inconsistent records.
- Analyze course enrolments and learner completion patterns.
- Identify popular courses and calculate completion statistics.
- Generate cleaned datasets and analytical reports.
- Maintain logs of processing errors and invalid records.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core programming language |
| JSON | Input and output data handling |
| Requests | API communication |
| Pandas | Data cleaning and analysis |
| Regular Expressions | Email and data validation |
| Logging | Error tracking and processing logs |
| Unittest | Automated testing |
| Matplotlib | Data visualization, if enabled |

## Project Features

### Data Collection
- Reads learning platform information from JSON files.
- Supports API-based data collection through the API client.
- Handles input data for courses, learners, enrolments and progress.

### Data Validation
- Validates required course and learner IDs.
- Checks email-like fields.
- Handles missing and inconsistent values.
- Identifies invalid records and logs processing errors.

### Data Processing
- Parses course, learner, enrolment and progress information.
- Cleans and organizes the collected data.
- Handles duplicate and inconsistent records.
- Uses Python functions and data-processing operations.

### Data Analysis
- Calculates course enrolment statistics.
- Identifies popular courses.
- Calculates learner completion rates.
- Uses Pandas groupby operations for analytical summaries.
- Generates course rankings and completion reports.

### Reports and Outputs
- Saves cleaned data to CSV or JSON files.
- Generates analytical reports.
- Maintains processing logs.
- Stores generated outputs in the output directory.

### Unit Testing
- Tests data loading and processing.
- Tests analytical calculations.
- Tests validation functionality.
- Handles invalid and empty input scenarios.

## Project Structure

```text
Learning_Platform_Analyzer/
│
├── data/
│   └── Input JSON datasets
│
├── output/
│   └── Generated reports and cleaned data
│
├── scripts/
│   └── Supporting scripts
│
├── src/
│   └── learning/
│       ├── __init__.py
│       ├── analysis.py
│       ├── api_client.py
│       ├── charts.py
│       ├── loader.py
│       ├── logger.py
│       ├── report.py
│       └── validation.py
│
├── tests/
│   ├── test_analysis.py
│   ├── test_loader.py
│   └── test_validation.py
│
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

## Installation and Setup

### Prerequisites

- Python 3.10 or above
- Visual Studio Code
- Git (for version control)

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Navigate to the Project Directory

```bash
cd Learning_Platform_Analyzer
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

## How to Run the Project

Execute the following command from the project root directory:

```bash
python main.py
```

The application processes the available learning platform data and generates the corresponding analytical results and reports.

## Running Unit Tests

Run the following command to execute the automated test suite:

```bash
python -m unittest discover -s tests -v
```

The test suite covers data loading, analytical calculations and data validation.

## Input and Output

### Input Data

The application works with learning platform information such as:

- Course details
- Learner information
- Course enrolments
- Learner progress
- Completion information

Input data can be provided through JSON files or a supported API source.

### Generated Outputs

The application generates relevant outputs, including:

- Cleaned learning datasets
- Course enrolment summaries
- Course popularity rankings
- Learner completion statistics
- Analytical reports
- Processing logs
- Charts, if enabled

Generated files are stored in the `output/` directory.

## Error Handling and Validation

The application handles different data-related errors, including:

- Invalid JSON input
- Missing course IDs
- Duplicate enrolments
- Progress values below 0 or above 100
- Missing or inconsistent fields
- Empty datasets
- API or data-loading errors

Logging is used to record processing errors and invalid records.

## Conclusion

The **Learning Platform Analyzer** provides a structured approach to understanding online learning platform data. By combining Python, JSON, API communication, Pandas and automated testing, the application helps analyze course popularity and learner completion patterns.

This project demonstrates practical skills in data collection, data validation, data cleaning, analytics, reporting, error handling and software testing.

---

**Project:** Learning Platform Analyzer  
**Language:** Python  
**Repository:** GitHub
