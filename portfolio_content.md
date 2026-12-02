# Portfolio Content: Pratyush Chaturvedi

Source content for the Experience and Projects sections of my personal blog. Everything here comes from my resume. Do not add claims, numbers, or technologies that are not listed.

## Profile

- **Name:** Pratyush Chaturvedi
- **Role:** Python Backend Developer
- **Current position:** Advanced Software Developer at Amdocs (Gurugram, India)
- **Location:** Noida, India
- **Email:** pratyushchvd11@gmail.com
- **LinkedIn:** https://www.linkedin.com/in/pratyush-chaturvedi11
- **Tagline:** I build scalable, production-ready backend systems with Python, FastAPI, PostgreSQL, Kafka and Kubernetes.

## About (short bio)

I'm a Python Backend Developer with 7+ years of experience designing and building REST APIs, microservices and automation platforms. Today I work at Amdocs in the Telecom domain, where I'm building an RF Engineering site build automation platform from scratch with async FastAPI microservices, PostgreSQL on Amazon Aurora, Apache Kafka and AI-driven automation.

Before Amdocs, I spent six years at Accenture building automation and backend systems for Airline, Energy and Retail clients. I led the Network Tooling and Automation team, shipped Django and FastAPI applications to Azure Kubernetes Service, and turned slow, manual processes into fast, fully automated pipelines.

I care about clean system design, scalability and robustness, and about automating the boring parts so people can focus on the work that matters.

## Skills

| Category | Skills |
| --- | --- |
| Languages | Python (asyncio, asynchronous programming), SQL |
| Frameworks & Libraries | FastAPI, Django, Flask, SQLAlchemy (ORM), Celery (Beat and Worker), PyTest |
| Databases & Messaging | PostgreSQL, Amazon Aurora PostgreSQL, Microsoft SQL Server, MySQL, NoSQL, Redis, Apache Kafka |
| Cloud & DevOps | AWS, Microsoft Azure, Azure Kubernetes Service (AKS), Kubernetes HPA, Docker, CI/CD, GitHub Actions, Git, GitLab |
| Architecture | System Design, Microservices, Event-Driven Architecture, Event Streaming, Pub/Sub, Scalability, Fault Tolerance, RESTful API Design |
| Data & Automation | Data Migration, Data Synchronization, AI Automation, ETL, SSIS, SSAS, SQL Query Optimization |
| Integrations | REST APIs, Third-Party APIs, ServiceNow, Rundeck, SharePoint |
| Practices & Tools | Agile/Scrum, Jira, OOP, Unit Testing, API Testing, Performance Optimization, Logging |
| Domains | Telecom (RF Engineering), Airline Revenue & Accounting, Energy, Retail |

## Experience

### Advanced Software Developer, Amdocs

Gurugram, India | Sep 2025 – Present

Building an RF Engineering site build automation platform for the Telecom domain, starting from scratch.

- Own system design and develop backend microservices with Python, async FastAPI and SQLAlchemy.
- Migrated 15,000+ records from a third-party application's NoSQL database to Amazon Aurora PostgreSQL (AWS) through APIs, keeping all data in sync for the site build platform.
- Engineered the platform for scalability and robustness using asyncio, Apache Kafka to decouple services, Kubernetes autoscaling (HPA) on AKS, and retries, timeouts and health checks.
- Implemented AI-driven automation for RF site build workflows.
- Deploy services to Azure Kubernetes Service (AKS) through automated CI/CD pipelines.
- Deliver features in Agile/Scrum sprints, planning and tracking user stories in Jira.

Tech: Python, FastAPI, asyncio, SQLAlchemy, PostgreSQL, Amazon Aurora, Apache Kafka, Azure AKS, Kubernetes HPA, CI/CD, Jira

### Application Developer Analyst, Accenture Solutions Pvt. Ltd.

Noida, India | Aug 2019 – Sep 2025

Six years building backend services and automation for Airline, Energy and Retail clients.

- Led the Network Tooling and Automation team, owning Python automation, report pipelines and deployments to Azure Kubernetes Service (AKS).
- Refactored a 600-line CSL reporting script to 300 lines using time and space complexity optimization and structured logging, cutting execution time from 2 hours to under 30 minutes.
- Automated monthly report generation and delivery to SharePoint with Docker, AKS and GitHub Actions, removing all of the manual effort.
- Deployed two major Django applications on Azure AKS, streamlining production releases and improving scalability.
- Built and deployed Python microservices with FastAPI on Azure AKS.
- Integrated REST APIs with Rundeck and ServiceNow to automate incident handling and alerting.
- Served as subject matter expert (SME) for API automation and Python scripting, mentoring team members.

Tech: Python, Django, FastAPI, SQL Server, SSIS, SSAS, Docker, Azure AKS, GitHub Actions, ServiceNow, Rundeck, SharePoint

## Projects

### 1. RF Engineering Site Build Automation

Amdocs | Advanced Software Developer | Sep 2025 – Present
Domain: Telecom

**Overview:** A platform that automates the RF engineering site build process for a Telecom client, built from scratch as a set of async microservices.

**What I built:**

- Designed the system architecture and built the backend as multiple async FastAPI microservices, using SQLAlchemy ORM with Amazon Aurora PostgreSQL.
- Integrated Apache Kafka for event streaming, decoupling microservices and absorbing load spikes.
- Scaled services with the Kubernetes Horizontal Pod Autoscaler on AKS, and improved resilience with retries, timeouts, health checks and structured logging.
- Built an API-based migration of 15,000+ records from a third-party NoSQL source into PostgreSQL, with ongoing synchronization so the platform always works on consistent, up-to-date data.
- Delivered AI automation for the RF site build process, shipped through CI/CD pipelines.

**Highlights:** 15,000+ records migrated and kept in sync · built from scratch · event-driven and autoscaling

**Tech:** Python, FastAPI, asyncio, SQLAlchemy, PostgreSQL, Amazon Aurora (AWS), Apache Kafka, Azure AKS, Kubernetes HPA, CI/CD, Agile/Scrum, Jira

### 2. Retail Client Status Page

Accenture | Full-Stack Python Developer | Jun 2024 – Sep 2025
Domain: Retail

**Overview:** A real-time status dashboard showing live high-severity incidents for a retail client.

**What I built:**

- Developed a real-time incident status dashboard with FastAPI and REST APIs, pulling live Sev1/Sev2 incident data from ServiceNow.
- Implemented event-driven communication with Redis Pub/Sub, and used Celery Beat and Celery Workers to sync incident updates every minute.
- Containerized the application with Docker and owned the full CI/CD pipeline to Azure AKS using GitHub Actions.
- Wrote PyTest unit tests for reliability and code quality, and supported post-deployment enhancements.

**Highlights:** real-time updates every minute · full CI/CD ownership · event-driven with Redis Pub/Sub

**Tech:** Python, FastAPI, REST APIs, ServiceNow, Redis, Celery, Docker, Azure AKS, GitHub Actions, PyTest

### 3. Energy Sector Incident Automation

Accenture | Automation Engineer | Mar 2025 – Jun 2025
Domain: Energy

**Overview:** Automation that resolves recurring ServiceNow incidents without manual work.

**What I built:**

- Built Python scripts that automated ServiceNow incident resolution, reducing SLA breaches by 30%.

**Highlights:** 30% fewer SLA breaches

**Tech:** Python, ServiceNow, REST APIs

### 4. Airline Revenue & Accounting Automation

Accenture | Python Developer | Sep 2019 – Feb 2024
Domain: Airline

**Overview:** Automation pipelines for critical revenue and accounting data in high-volume airline systems.

**What I built:**

- Led Python development for high-volume Airline Revenue and Accounting systems.
- Developed and maintained Django-based automation pipelines for critical revenue file transfers, reducing manual effort by 40%.
- Designed SQL queries and ETL jobs with SSIS and SSAS, improving reporting efficiency.
- Built Python orchestration scripts that increased data accuracy and reduced downtime.

**Highlights:** 40% less manual effort · 4.5 years on a high-volume system

**Tech:** Python, Django, SQL Server, SSIS, SSAS, ETL

### 5. CSL Report Automation (Network Tooling & Automation)

Accenture | Team Lead, Network Tooling and Automation
Domain: Internal tooling

**Overview:** Optimizing and fully automating a slow monthly reporting process.

**What I built:**

- Refactored a 600-line CSL reporting script to 300 lines using time and space complexity optimization and structured logging.
- Cut execution time from 2 hours to under 30 minutes.
- Automated monthly report generation and delivery to SharePoint with Docker, AKS and GitHub Actions, so it now runs with no manual effort.

**Highlights:** 2 hours → under 30 minutes · half the code · zero manual effort

**Tech:** Python, Docker, Azure AKS, GitHub Actions, SharePoint

## Certifications

- Microsoft Certified: Azure Fundamentals (AZ-900)

## Education

- B.Tech in Computer Science, Babu Banarasi Das College of Engineering, Lucknow (2019)

## Languages

- English, Hindi

## Blog post ideas from these projects

- Migrating 15,000+ records from NoSQL to PostgreSQL with APIs, and keeping them in sync
- Building async microservices with FastAPI and SQLAlchemy: lessons from a from-scratch platform
- Using Kafka to decouple microservices and handle load spikes
- Autoscaling FastAPI on AKS with the Kubernetes Horizontal Pod Autoscaler
- Making services robust: retries, timeouts and health checks in practice
- How I cut a reporting job from 2 hours to under 30 minutes
- Real-time dashboards with FastAPI, Redis Pub/Sub and Celery Beat
- Automating ServiceNow incident resolution with Python (and cutting SLA breaches by 30%)
