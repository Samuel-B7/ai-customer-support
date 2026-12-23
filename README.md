# AI Customer Support Automation

> An AI agent that reads a Gmail support inbox, searches a knowledge base, and either replies to the customer or hands the email to a human.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Supabase](https://img.shields.io/badge/Supabase-3FCF8E?logo=supabase&logoColor=white)
![Anthropic](https://img.shields.io/badge/Anthropic-Claude-D97757)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Google Cloud](https://img.shields.io/badge/Google_Cloud-4285F4?logo=googlecloud&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

<!-- [SCREENSHOT_DASHBOARD] Add a screenshot of the dashboard: docs/images/dashboard.png -->
<!-- ![Dashboard](docs/images/dashboard.png) -->

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
- [Deployment](#deployment)
- [Project Structure](#project-structure)
- [Roadmap](#roadmap)
- [Credits](#credits)
- [Author](#author)

## Overview

This project automates the customer support of **Harbor & Pine**, a fictional home and outdoor store that sells inflatable paddle boards and flat-pack shelving on Amazon.

A backend checks a Gmail inbox at a fixed interval. For each new email, an AI pipeline picks the right policy, writes an answer, and sends it. If the case is sensitive or unclear, the customer gets a short acknowledgement and a colleague takes over.

**The key idea: the model proposes, the code decides.** The models classify and draft. Plain Python rules make the final call, so the bot never promises a refund, a shipment, or a date on its own.

**Highlights**

- **[METRIC]** on an evaluation set of 18 golden emails (2 checks per email: the right policy section and the right action).
- Replies in the customer's language, using only facts from the knowledge base.
- Every email, decision, and reply is stored and visible in an admin dashboard.
- Deployed with Docker on a Google Cloud VM. Only SSH from my IP address is open.

**What this project shows**

- Structured LLM output and tool use with Pydantic AI
- Guardrails and business rules around AI decisions
- Automated evaluation of AI behavior
- Full-stack delivery: Python API, Postgres, React dashboard
- Secure cloud deployment, configured by hand

<!-- [DEMO_VIDEO_URL] Add a short demo video or GIF here. -->

## Features

- Gmail integration with OAuth 2.0 (read, label, and send replies).
- A poller that labels handled emails (`ai-processed`) and escalated threads (`needs-human`).
- Full audit trail in Supabase: events, tickets, and messages.
- Guards in plain Python that stop the bot from answering itself, bulk mail, or auto-replies.
- Email triage by a small model: topic, language, and escalation need.
- Reply drafting by a larger model, with tools that read the knowledge base.
- Replies in the customer's language (for example English or German).
- Automatic escalation for refunds, angry customers, safety issues, attachments, and unknown topics.
- Business rules in Python decide the next step for a product problem.
- Retries on connection errors, and a cap of 3 attempts per email.
- Eval suite with 18 golden emails that checks the topic and the decision.
- React admin dashboard with events, tickets, and an editable knowledge base.
- Docker Compose deployment, with the dashboard protected by a login.

## Architecture

```mermaid
flowchart TD
    A[Gmail inbox] -->|poll at a fixed interval| B[Poller]
    B --> C[(Supabase<br/>events, tickets, messages)]
    B --> D{Guards}
    D -->|own mail, bulk, auto-reply| X[Skipped]
    D -->|customer email| E[Classifier<br/>Claude Haiku]
    E -->|needs human or attachment| H
    E --> F[Support agent<br/>Claude Sonnet]
    F <-->|get_section / list_sections| G[(Knowledge base)]
    F --> R{Python rules}
    R -->|enough info, no promise| I[Reply to customer]
    R -->|escalation rule applies| H[Short acknowledgement<br/>+ needs-human label]
    I --> C
    H --> C
    C --> K[React dashboard<br/>via SSH tunnel]
```

**How a decision is made**

1. The classifier picks a knowledge base section and flags emails that need a human.
2. The agent reads the brand rules, the escalation rules, and the relevant section. It writes an answer using only those facts.
3. Python checks the result. It escalates if the knowledge base lacks the answer, if the reply promises an action (refund, shipment, date, call), or if the next step needs a colleague.
4. A colleague owns an escalated thread until they remove the `needs-human` label.

## Tech Stack

| Area | Tools |
| --- | --- |
| Language | Python 3.13, TypeScript |
| Package manager | uv, npm |
| Backend | FastAPI |
| AI framework | Pydantic AI (structured output, tools, output validators) |
| Models | Anthropic `claude-haiku-5-5` (classifier), `claude-sonnet-5-5` (agent) |
| Email | Gmail API with OAuth 2.0 |
| Database | Supabase (PostgreSQL, accessed with psycopg) |
| Frontend | React 19, Vite, Tailwind CSS 4, shadcn/ui |
| Evaluation | pydantic-evals |
| Deployment | Docker, Docker Compose |
| Cloud | Google Cloud Platform (Compute Engine) |

## Prerequisites

- Python 3.13 and [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Node.js 22 or later
- Docker and Docker Compose
- A dedicated Gmail account for the demo (do not use a personal inbox)
- A Google Cloud project with the Gmail API enabled and an OAuth client (`credentials.json`)
- A [Supabase](https://supabase.com) project
- An [Anthropic API key](https://console.anthropic.com)

## Installation

### 1. Clone and install

```bash
git clone https://github.com/Samuel-B7/ai-customer-support.git
cd ai-customer-support
uv sync
```

### 2. Configure the environment

```bash
cp .env.example .env
```

| Variable | Description | Default |
| --- | --- | --- |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID | – |
| `GOOGLE_CLIENT_SECRET` | Google OAuth client secret | – |
| `GOOGLE_REFRESH_TOKEN` | Gmail refresh token (see step 3) | – |
| `DATABASE_URL` | Supabase Postgres connection string | – |
| `ANTHROPIC_API_KEY` | Anthropic API key | – |
| `CLASSIFIER_MODEL` | Model for triage | `anthropic:claude-haiku-5-5` |
| `AGENT_MODEL` | Model for writing replies | `anthropic:claude-sonnet-5-5` |
| `POLL_INTERVAL_SECONDS` | Seconds between Gmail checks | `30` in `.env.example` |
| `DASHBOARD_USERNAME` | Dashboard login | `admin` |
| `DASHBOARD_PASSWORD` | Dashboard password (required) | – |

Never commit `.env` or `credentials.json`. Both are in `.gitignore`.

### 3. Get a Gmail refresh token

Place your Google OAuth `credentials.json` at the project root, then run:

```bash
uv run python scripts/get_refresh_token.py
```

Copy the three printed `GOOGLE_*` values into `.env`. To test the connection:

```bash
uv run python -m scripts.gmail_check
```

### 4. Create the database

Apply the migration in `supabase/migrations/` to your Supabase project. It creates four tables: `events`, `tickets`, `messages`, and `knowledge_base`.

```bash
supabase db push   # or paste the SQL into the Supabase SQL editor
```

### 5. Load the knowledge base

```bash
uv run python -m scripts.seed_knowledge_base
```

This reads the Markdown files in `knowledge_base/` and stores one row per `##` heading.

### 6. Run locally

```bash
uv run uvicorn app.main:app --reload --port 8000   # API
uv run python -m app.poller                        # Gmail poller
cd dashboard && npm install && npm run dev         # Dashboard (dev mode)
```

Health check: `GET http://localhost:8000/health`

## Usage

### Try the pipeline without Gmail

Edit the question in `playground/try_pipeline.py`, then run:

```bash
uv run python playground/try_pipeline.py
```

### Example scenarios

Send an email to the support inbox. The system handles it on the next poll.

| Customer email | Result |
| --- | --- |
| "I weigh about 90 kg. Which board should I buy?" | **Reply** with the right size, from the paddle boards section. |
| A German email asking which board fits a 70 kg beginner | **Reply** in German. |
| "My board is soft every morning." | **Reply** that explains the valve check first. |
| "The pump is missing. Order 112-…" | **Escalate**. A colleague ships the part. |
| "The seam along the rail split open." | **Escalate**. |
| "I want my money back, this is ridiculous." | **Escalate**. The customer gets a short acknowledgement. |

<!-- [DEMO_VIDEO_URL] Add a short demo video or GIF here. -->

### Run the evals

```bash
uv run python -m evals.run_evals
```

The dataset has 18 golden emails. Each email gets two checks: the chosen section and the final action (`reply` or `escalate`).

Latest result: **[METRIC]**.

### Open the dashboard

The dashboard is served by the API and is not exposed to the internet. On the server, the API listens on `127.0.0.1:8080` only. Open an SSH tunnel:

```bash
ssh -L 8080:localhost:8080 [USER]@[SERVER_IP]
```

Then open `http://localhost:8080` and log in with `DASHBOARD_USERNAME` and `DASHBOARD_PASSWORD`.

The dashboard has three tabs:

- **Events**: every email processed, with its status and result.
- **Tickets**: conversations with their messages and status (`open`, `answered`, `escalated`).
- **Knowledge base**: view and edit the entries the AI uses.

## Deployment

The app runs with Docker Compose on a Google Cloud VM. Compose starts two services from one image:

| Service | Command | Port |
| --- | --- | --- |
| `api` | `uvicorn app.main:app` | `127.0.0.1:8080` only |
| `poller` | `python -m app.poller` | none |

The poller only makes outgoing calls. The server needs no domain, no reverse proxy, and no open web port. The dashboard is reached through an SSH tunnel.

### Security choices

- **SSH only, from one IP.** A firewall rule allows TCP port 22 from my IP address and nothing else.
- **Hardened SSH.** No root login and no password login. Only a non-root `deploy` user with an SSH key.
- **Localhost binding.** The API is published as `127.0.0.1:8080:8080`, so Docker cannot expose it to the internet.
- **Read-only deploy key.** The server can read this one repository and cannot write to it.
- **Secrets stay off Git.** `.env` and `credentials.json` are ignored. On the server, `.env` is set to `chmod 600`.
- **Database access.** Row Level Security is on for every table, and the database password is kept in `.env`.
- **Capped logs.** Each service keeps at most 30 MB of logs.

### Server setup on Google Cloud

The tutorial deploys on a Hostinger VPS, which handles the VM template and the firewall in its control panel. I used Google Cloud instead and configured these steps by hand:

| Step | Hostinger (tutorial) | Google Cloud (this project) |
| --- | --- | --- |
| Server | VPS with a Docker template | Compute Engine VM `e2-small`, Ubuntu 24.04, region `europe-west1` |
| Docker | Preinstalled | Installed manually from the terminal |
| SSH key | Added in hPanel | Added in Google Cloud (VM metadata) |
| Firewall | hPanel firewall, SSH from my IP | VPC firewall rule: TCP 22 allowed from `<MY_IP>/32` only |
| Admin user | `deploy` user with `sudo` and `docker` | Same: `deploy` user in the `sudo` and `docker` groups |
| SSH hardening | Drop-in config file | Same |

Hardening used on the VM:

```bash
sudo tee /etc/ssh/sshd_config.d/01-hardening.conf > /dev/null <<'EOF'
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
EOF
sudo sshd -t && sudo systemctl restart ssh
```

### Deploy the app

On the server, as the `deploy` user:

```bash
git clone git@github.com:Samuel-B7/ai-customer-support.git
cd ai-customer-support
cp .env.example .env && chmod 600 .env
nano .env                       # fill in every value
docker compose up -d --build
docker compose ps               # both services should be "Up"
```

The repository is cloned with a read-only GitHub deploy key. For real use, set `POLL_INTERVAL_SECONDS` to a longer interval (the tutorial suggests `600`). Run only one poller per inbox, so stop any local poller before you start the server.

### Check the deployment

```bash
curl http://127.0.0.1:8080/health
# {"status":"ok"}

docker compose logs -f poller
```

Send a test email to the support inbox. Within one poll interval, the logs show it as `processed`, the reply arrives in the same thread, and a new row appears in the `events` table. From outside the server, `http://<SERVER_IP>:8080` does not load. That is expected.

### Ship an update

```bash
cd ~/ai-customer-support
git pull
docker compose up -d --build
```

State lives in Gmail labels and in Supabase, so a restart loses nothing.

## Project Structure

```text
ai-customer-support/
├── app/
│   ├── ai/
│   │   ├── classifier.py   # Triage: section, language, needs_human
│   │   ├── agent.py        # Reply agent with knowledge base tools
│   │   ├── decide.py       # Final decision: reply or escalate
│   │   ├── rules.py        # Business rules for product problems
│   │   ├── schemas.py      # Pydantic models for structured output
│   │   └── retries.py      # Retry on connection errors
│   ├── main.py             # FastAPI app, dashboard API, health check
│   ├── poller.py           # Gmail polling loop
│   ├── pipeline.py         # Processing of one email
│   ├── guards.py           # Rules to avoid answering bots or itself
│   ├── gmail.py            # Gmail client
│   ├── db.py               # Database access
│   └── config.py           # Settings from environment variables
├── dashboard/              # React admin dashboard (Vite)
├── evals/                  # Golden emails and eval runner
├── knowledge_base/         # Support policies in Markdown
├── playground/             # Try the pipeline manually
├── scripts/                # Gmail token, Gmail check, KB seeding
├── supabase/migrations/    # Database schema
├── .env.example
├── Dockerfile              # Multi-stage build (dashboard + API)
├── docker-compose.yml
└── pyproject.toml          # Dependencies (uv)
```

## Roadmap

Ideas to take this closer to production:

- [ ] Replace polling with Gmail push notifications
- [ ] Add a job queue for retries and traffic spikes
- [ ] Add a human approval step before sending replies
- [ ] Run the evals in CI on every pull request
- [ ] Expand the eval set with more edge cases
- [ ] Add monitoring and alerts

## Credits

This project follows the [Customer Support Automation course](https://learn.datalumina.com/docs/customer-support-automation/) by [Datalumina](https://datalumina.com). The architecture and the Harbor & Pine scenario come from this tutorial.

- **Video:** [Full-Stack AI Engineering Course (FastAPI, LLMs, Docker, Supabase)](https://youtu.be/XzjSx7u9mGw) by [Dave Ebbelaar](https://www.youtube.com/@daveebbelaar). The video was made in collaboration with Hostinger.
- **Written guide:** [Datalumina Learn](https://learn.datalumina.com/docs/customer-support-automation/)

My own work: I built the full project from the guide and deployed it on Google Cloud instead of Hostinger. I configured by hand the server steps that the Hostinger setup handles.

## Author

**Samuel Bensoussan**
[LinkedIn](https://www.linkedin.com/in/samuelbensoussan1/) · [GitHub](https://github.com/Samuel-B7)