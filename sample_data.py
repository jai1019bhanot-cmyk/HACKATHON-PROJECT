"""Synthetic client brief and candidate profiles (no real PII)."""
from __future__ import annotations

JD_TEXT = """Senior Backend Engineer (Python) - Northwind Labs
Location: Remote (India / EU time zones)

About the role
Northwind Labs builds payment infrastructure for online marketplaces. You will own core services end to end, from design to on-call.

Must have:
- 5+ years of professional backend experience
- Python and FastAPI
- PostgreSQL
- AWS and Docker
- REST APIs and microservices

Nice to have:
- Kubernetes
- Redis or Kafka
- Terraform
- pytest
"""

CANDIDATES = [
    {"id": "d1", "name": "Aarav Mehta", "text": """Aarav Mehta
Senior Backend Engineer | Python, FastAPI, AWS
Pune, India

Summary
Backend engineer building high-throughput payment APIs. Led a monolith-to-microservices migration on AWS.

Experience
Lumen Payments - Senior Backend Engineer
March 2021 - Present
Own FastAPI microservices handling 3M requests/day on AWS (ECS, RDS PostgreSQL, Redis). Mentor four engineers. Introduced pytest contract tests and Docker-based CI.

Cobalt Systems - Backend Engineer
June 2018 - February 2021
Built REST APIs in Python and Django, PostgreSQL schema design, Celery workers.

Education
B.Tech, Computer Science - State Technical University (2014 - 2018)"""},
    {"id": "d2", "name": "Sofia Lindqvist", "text": """Sofia Lindqvist
Backend Lead | Python, Kubernetes, Terraform
Stockholm, Sweden

Summary
Backend lead who ships reliable services on AWS and mentors teams through on-call.

Experience
Orbit Cloud - Backend Lead
January 2022 - Present
Lead a team of five building FastAPI microservices on AWS with Docker, Kubernetes and Terraform. PostgreSQL tuning, Kafka event pipelines, pytest everywhere.

Northlake Software - Backend Developer
September 2019 - December 2021
Django and FastAPI REST APIs, PostgreSQL, Docker, Redis caching.

Education
MSc Computer Science - Northern University (2017 - 2019)"""},
    {"id": "d3", "name": "Rohan Das", "text": """Rohan Das
Backend Engineer | Open-source maintainer
Kolkata, India

Summary
Self-taught engineer. Left college in the second year to work full time. Maintainer of asyncpool, an async task library with 4.2k GitHub stars and 60+ contributors.

Experience
Quanta Labs - Backend Engineer
February 2021 - Present
Python and FastAPI services on AWS, Docker, PostgreSQL, Redis, Kafka consumers, microservices, REST APIs, pytest.

Independent Contractor - Python Developer
August 2019 - January 2021
Built REST APIs and data pipelines for three startups.

Education
Self-taught. Completed open online courses in algorithms and distributed systems."""},
    {"id": "d4", "name": "Elena Petrova", "text": """Elena Petrova
Senior Backend Engineer | Python, PostgreSQL, AWS
Sofia, Bulgaria

Summary
Senior engineer with deep PostgreSQL and AWS experience. Took a 14-month career break for family reasons; renewed AWS Solutions Architect certification during that time.

Experience
Nimbus Retail - Backend Engineer
November 2024 - Present
FastAPI services, PostgreSQL, Docker, AWS Lambda and ECS, REST APIs, microservices, pytest.

Helix Data - Senior Backend Engineer
January 2016 - August 2023
Designed Python microservices, PostgreSQL data models, Docker, AWS, Kubernetes, Terraform, REST APIs.

Education
Bachelor of Science in Computer Science - Balkan Technical University"""},
    {"id": "d5", "name": "Kenji Watanabe", "text": """Kenji Watanabe
Backend Developer | Python, Flask
Osaka, Japan

Summary
Backend developer working on internal tools and customer-facing REST APIs.

Experience
Sakura Apps - Backend Developer
September 2022 - Present
Python and Flask REST APIs, MySQL, some PostgreSQL, deployed on shared servers. Basic Docker usage.

Tokyo Webworks - Junior Developer
March 2021 - August 2022
PHP and Python scripts, REST integrations.

Education
B.Sc Information Science - Kansai University of Technology"""},
    {"id": "d6", "name": "Maya Okafor", "text": """Maya Okafor
Frontend Engineer | React, TypeScript
Lagos, Nigeria

Summary
Frontend engineer focused on design systems and accessible interfaces.

Experience
Brightpath Digital - Frontend Engineer
April 2023 - Present
React, TypeScript, CSS, Storybook, small Node scripts for tooling.

Pixel Harbor - Web Developer
June 2021 - March 2023
JavaScript, HTML and CSS sites for local businesses.

Education
B.Sc Computer Science - Coastal University"""},
    {"id": "d7", "name": "Daniel Cruz", "text": """Daniel Cruz
Backend Engineer | Python, FastAPI, AWS
Lisbon, Portugal

Summary
Fast-learning backend engineer who enjoys early-stage product work.

Experience
Fintra - Backend Engineer
January 2026 - Present
FastAPI, PostgreSQL, Docker, AWS, microservices.

Zeta Cart - Backend Engineer
March 2025 - December 2025
Python REST APIs, PostgreSQL, Docker, AWS ECS, pytest.

Paybridge - Backend Engineer
June 2024 - February 2025
FastAPI microservices, Redis, Docker.

Datanest - Software Engineer
October 2023 - May 2024
Python, PostgreSQL, REST APIs, AWS.

Appforge - Software Engineer
January 2022 - September 2023
Python, Django, PostgreSQL, Docker.

Education
B.Tech Computer Engineering - Atlantic Institute of Technology"""},
    {"id": "d8", "name": "Priya Nair", "text": """Priya Nair
Junior Java Developer
Kochi, India

Summary
Recent graduate with one year of experience in Java Spring applications.

Experience
Kerala Soft Solutions - Software Engineer
July 2025 - Present
Java, Spring Boot, MySQL, internal admin tools.

Education
B.Tech Computer Science - Malabar Institute of Technology"""},
]
