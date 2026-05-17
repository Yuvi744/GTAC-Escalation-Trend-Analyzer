# GTAC Escalation Trend Analyzer

## Overview

The GTAC Escalation Trend Analyzer is a Python-based analytics project designed to identify escalation patterns in automotive technical hotline operations.

This project uses synthetic support-ticket data to analyze which vehicle module groups are driving GTAC escalations, how escalation patterns change over time, and where operational leaders may need to focus coaching, documentation improvements, or deeper L2/L3 technical alignment.

The project is inspired by real-world automotive diagnostic support workflows but uses only synthetic data. No confidential, proprietary, customer, dealer, VIN, or employer-specific data is included.

## Business Problem

Technical hotline teams handle a high volume of diagnostic support cases across multiple vehicle systems. Some cases require escalation to advanced diagnostic or engineering teams when the issue cannot be resolved at the first level of support.

Without structured trend reporting, leaders may struggle to identify:

- Which module groups generate the most GTAC escalations
- Which modules have high escalation rates relative to total contact volume
- Which issue types are repeatedly escalated
- Which vehicles or contacts show repeat escalation behavior
- Which cases are aging or stuck in unresolved status
- Where L1 documentation, coaching, or technical review should be improved

This project converts raw ticket-style data into actionable operational insights.

## Key Questions Answered

This analysis answers:

1. Which module groups have the highest GTAC escalation volume?
2. Which module groups have the highest escalation rate?
3. What are the top GTAC escalation reasons?
4. How are GTAC escalations trending week over week?
5. Which VINs show repeat support contact or repeat escalation patterns?
6. Which GTAC cases remain open and aged?
7. Where should leadership focus L1 coaching, documentation updates, or L2/L3 escalation review?

## Dataset

The dataset is synthetic and modeled after an automotive technical hotline workflow.

Example fields include:

- Contact ID
- VIN
- Created Date
- Closed Date
- Module Group
- Issue Category
- Priority
- Analyst
- Escalated to GTAC
- GTAC Escalation Date
- GTAC Reason
- Days to Escalate
- Case Age
- Status
- Region

## Module Groups

The synthetic dataset includes common automotive support module groups such as:

- APIM
- TCU
- ECG
- IPMA
- CNVS
- IPC
- FSA

## Tools and Technologies

- Python
- Pandas
- Matplotlib
- Seaborn
- OpenPyXL
- Excel reporting
- Data cleaning
- Operational analytics
- Trend analysis

## Project Features

- Loads and cleans synthetic support-ticket data
- Filters GTAC-escalated contacts
- Calculates escalation volume by module group
- Calculates GTAC escalation rate by module group
- Tracks weekly escalation trends
- Identifies top GTAC escalation reasons
- Summarizes priority distribution
- Detects repeat VIN patterns
- Identifies open aged GTAC cases
- Exports results to an Excel workbook
- Generates chart outputs for reporting

## Output Files

The script generates:

```text
outputs/gtac_escalation_summary.xlsx
