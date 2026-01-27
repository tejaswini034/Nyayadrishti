# Nyayadrishti 
**Judicial Case Management & Analytics Platform**

Nyayadrishti is a **data-driven judicial intelligence platform** designed to improve transparency, efficiency, and decision-making within the Indian judicial ecosystem. Built as part of the **Code4Change Hackathon (ISDM)**, the platform reimagines how judicial data—particularly from sources like the **National Judicial Data Grid (NJDG)**—can be structured, analyzed, and presented for meaningful use by judges, lawyers, and the general public.

Judicial data in India exists at a massive scale, but:

* Is often presented in **cluttered, aggregate-heavy formats**
* Makes it difficult to identify **bottlenecks**, **long-pending cases**, or **performance trends**
* Lacks role-specific views for judges, lawyers, and citizens
* Provides limited analytical or predictive support

Nyayadrishti addresses these gaps by restructuring case data and layering analytics, anomaly detection, and prediction logic on top of it.

---

## What Nyayadrishti Does

### Core Capabilities

* Case lifecycle analytics across stages and timelines
* Court and judge performance analysis
* Bottleneck and anomaly detection in pending cases
* Predictive timelines for case disposal and next hearings
* Role-based dashboards for judges and lawyers
* Public-facing access to high-level judicial insights

---

## Frontend Overview

### Key Responsibilities

* Present complex judicial analytics in an **intuitive, non-overwhelming UI**
* Provide **role-based navigation** (public, judge, lawyer)
* Enable interactive exploration of trends, funnels, and timelines
* Support search by **CNR**, **judge**, and **lawyer**
* Display predictions, anomalies, and alerts in a human-readable form

### Major Frontend Sections

* **Home (Public):** High-level judicial statistics and system overview
* **Analytics Dashboard:**

  * Case funnel analysis
  * Case lifecycle timelines
  * Court performance trends
  * Filing year vs average disposal time
  * Stage transition visualisations
* **Anomaly Detection:** Identification of long-pending cases, inactivity, and procedural stagnation
* **Predictions:** Estimated disposal timelines and next hearing predictions
* **Judge Dashboard:** Case overview, alerts, scheduling insights
* **Lawyer Dashboard:** Case tracking, reminders, notes, and calendar
* **Search:** Unified search across cases, judges, and lawyers

### Frontend Tech Stack

* **Next.js (App Router)**
* **React**
* **TypeScript**
* **Tailwind CSS v4**
* **Lucide Icons**
* **Fetch-based API integration**

---

## Backend Overview

### Key Responsibilities

* Authenticate users (judges and lawyers)
* Serve structured case and hearing data
* Compute analytics and performance metrics
* Detect anomalies using rule-based logic
* Generate explainable predictions
* Enforce role-based access control
* Provide export and search functionality

### Major Backend Modules

* **Authentication & Authorization**

  * OAuth2 password flow
  * JWT-based stateless authentication
  * Role-based access (judge/lawyer)
* **Cases & Hearings**

  * Case retrieval by CNR
  * Hearing history and scheduling
* **Analytics**

  * Case funnel analysis
  * Stage duration analysis
  * Court performance metrics
  * Filing year vs disposal trends
  * Stage transition (Sankey-style) data
* **Anomaly Detection**

  * Long pending cases
  * Frequent adjournments
  * Long inactivity periods
  * Stage stagnation
  * Reopened case analysis
* **Predictions**

  * Disposal time estimation
  * Next hearing prediction
  * Bottleneck risk identification
* **Search**

  * Case search by CNR
  * Judge and lawyer performance lookup
* **Exports**

  * PDF export for cases, judges, and lawyers
* **Alerts**

  * Role-specific alerts for judges and lawyers

### Backend Tech Stack

* **FastAPI**
* **Python**
* **SQLAlchemy**
* **PostgreSQL**
* **JWT (JSON Web Tokens)**
* **OAuth2 (Password Flow)**

---

## Frontend–Backend Integration Flow

1. Frontend -> HTTP requests to backend REST APIs
2. Backend authenticates requests using JWT tokens
3. Role-based data is returned depending on user permissions
4. Frontend renders analytics, predictions, and alerts dynamically

---

## User Roles & Use Cases

### Judges

* Monitor pending and disposed cases
* Identify bottlenecks and long-pending matters
* View performance trends
* Receive alerts for anomalies
* Schedule and prioritize hearings

### Lawyers

* Track their cases and hearing timelines
* Receive reminders and alerts
* Add notes and manage calendars
* Understand case progress and expected timelines

### General Public

* View high-level judicial statistics
* Search cases by CNR
* Gain transparency into judicial performance trends

---

## Requirements & Setup

### System Requirements

* Node.js (18+ recommended)
* Python (3.10+ recommended)
* PostgreSQL
* Git

### Frontend Setup

```bash
cd frontend
npm install
npm run dev #to run the frontend
```

### Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate on Windows #on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload #to run the backend
```

### Environment Variables
(See `.env.example` )

---

## Project Status

* **Secured 3rd place at Code4Change Hackathon (ISDM)**
* Ongoing improvements planned:

  * Better validation and edge-case handling
  * Update predictions logic - Advanced analytics and ML-based forecasting
  * UI/UX refinements
  * Production hardening
  * Create a 'client' user (instead of only judge and lawyer)
  * Multilingual support

## Team

* Tejaswini Ponnada
* Keerthana Ramesh Velan
* Lingareddy Swanditha
