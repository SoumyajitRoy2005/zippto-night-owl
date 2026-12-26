# Zippto Night Owl — Data Analysis

Round 2 · Data Analyst (Gen AI) · Build

## Goal
Answer the CFO's question: are late-night (00:00–04:00 IST) orders making or losing money?
Zippto launched midnight-to-4 AM delivery in 4 cities 8 weeks ago and waived the delivery fee for a random half of users. This analysis evaluates whether night orders are profitable or burn cash.

## Repository Contents
- zippto_night_owl_analysis.ipynb — Data cleaning, unit economics, 12 business questions, and experiment analysis
- app.py — Interactive Streamlit dashboard (Day 4) - (https://zippto-night-owl-xnccpuqnkpyxh3v2h6rwxr.streamlit.app/)
- requirements.txt — Python dependencies
- report.md — Executive summary and 1-page CFO memo
- stores.csv, riders.csv, cost_sheet.json, cost_rider_by_hour.csv — Metadata and cost inputs
- customers.csv, experiment_assignment.csv — Customer and experiment assignment data

## Data Note
orders.csv (~340k rows) is not stored in this repository due to GitHub's 25MB web-upload limit. It is loaded from the official zippto_night_owl_v1.1.zip dataset when running the notebook.

## Progress Log
- 21 Dec (Day 1): Data loading, cleaning, QA table (M1), Q1, Q10, Q11 — done
- 22 Dec (Day 2): Unit economics (M2), Q2–Q6 — done
- 23 Dec (Day 3): Q7–Q12, experiment readout (M4), answer table — done
- 24 Dec (Day 4): Streamlit dashboard (M5) — done
- 25 Dec (Day 5): CFO memo (M6), AI judgment (M7), report — done
- 26 Dec (Day 6): Final checks and submission — done
