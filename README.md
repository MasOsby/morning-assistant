# Morning Assistant

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Ollama](https://img.shields.io/badge/AI-Ollama-black)
![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi-red)
![Tests](https://img.shields.io/badge/Tests-26%20Passing-brightgreen)
![Version](https://img.shields.io/badge/Version-1.0-blue)

A self-hosted, AI-powered personal morning assistant that generates personalized daily briefings using local large language models, task data, and technology news.

Designed to run autonomously on a Raspberry Pi 5, the application delivers daily briefings through Telegram without relying on paid LLM APIs.

## Motivation

This project explores how local large language models can be integrated into practical, reliable software systems while maintaining control over personal data and infrastructure.

Rather than relying entirely on an LLM, the application combines AI-assisted decision-making with deterministic Python logic, structured output validation, and fault-tolerant execution.

## Features

- **AI-powered task prioritization:** Ranks pending tasks based on urgency and importance.
- **Personalized productivity suggestions:** Generates actionable recommendations based on daily priorities.
- **Technology news aggregation:** Retrieves headlines through Hacker News RSS.
- **Telegram integration:** Delivers formatted daily briefings directly to a mobile device.
- **Local AI inference:** Uses Ollama and Qwen3 without paid inference APIs.
- **Automated scheduling:** Executes daily through systemd timers.
- **Local backups:** Stores generated briefings for later retrieval.
- **Fault tolerance:** Provides deterministic fallback behavior when AI or news services are unavailable.
- **Automated testing:** Includes 26 automated tests covering core functionality and failure scenarios.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Ollama | Local LLM inference |
| Qwen3 1.7B | Task prioritization and productivity suggestions |
| Telegram Bot API | Briefing delivery |
| Hacker News RSS | Technology news retrieval |
| JSON Schema | Structured AI output |
| unittest | Automated testing |
| systemd | Scheduling and service management |
| Raspberry Pi 5 | Self-hosted deployment |
| Git and GitHub | Version control |

## System Architecture

```mermaid
flowchart TD
    A[systemd Timer] --> B[Application Orchestrator]
    B --> C[Task Retrieval]
    B --> D[News Retrieval]
    C --> E[Local LLM - Ollama]
    E --> F[Response Validation]
    E -->|Request Failure| G[Deterministic Fallback]
    F -->|Validated Results| H[Briefing Formatter]
    F -->|Invalid Response Exception| G
    G --> H
    D --> H
    H --> I[Local Backup]
    I --> J[Telegram Delivery]
```

The application separates data retrieval, AI inference, validation, formatting, storage, and delivery into independent modules.

The LLM is responsible for prioritizing tasks and generating a productivity suggestion. Python handles data retrieval, deadline calculations, validation, formatting, and message delivery.

## Project Structure

```text
morning-assistant/
├── main.py
├── config.py
├── llm.py
├── validators.py
├── formatter.py
├── telegram_bot.py
├── storage.py
├── tools/
│   ├── __init__.py
│   ├── tasks.py
│   └── news.py
├── tests/
│   ├── __init__.py
│   └── test_main.py
├── tasks.example.json
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Runtime files such as personal tasks, credentials, virtual environments, and generated briefings are excluded from version control.

## Example Briefing

```text
☀️ Good morning!
Saturday, December 5, 2026

📋 TODAY'S PRIORITIES

1. Complete project documentation
   Priority: High
   Due today

2. Review networking concepts
   Priority: Medium
   Due in 3 days

3. Prepare for upcoming meeting
   Priority: Medium
   Due in 5 days

💡 PRODUCTIVITY TIP

Set aside focused time to complete your
project documentation before other tasks.

📰 TECHNOLOGY HEADLINES

• Latest technology headline
  [Article URL]
```

## Reliability and Fault Tolerance

The application is designed to continue providing useful output when individual external services fail.

| Failure Scenario | Application Behavior |
|---|---|
| Ollama unavailable | Uses deterministic task prioritization |
| Invalid AI task indices | Removes invalid and duplicate selections |
| Incomplete AI task selections | Fills missing selections from pending tasks |
| Missing productivity suggestion | Generates a fallback suggestion |
| News retrieval failure | Retries before continuing without headlines |
| No pending tasks | Skips unnecessary AI inference |
| Telegram delivery failure | Preserves the local briefing and logs the failure |

Structured AI responses are enforced through JSON Schema and further validated by the application before being used.

## Installation

### Prerequisites

- Python 3.11 or compatible version
- Ollama
- Telegram bot token and chat ID
- Linux with systemd for automated scheduling

### 1. Clone the repository

```bash
git clone https://github.com/MasOsby/morning-assistant.git
cd morning-assistant
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Ollama

Install Ollama using the instructions at https://ollama.com.

Download the model:

```bash
ollama pull qwen3:1.7b
```

Ensure the Ollama server is running locally at:

```text
http://localhost:11434
```

### 5. Configure environment variables

```bash
cp .env.example .env
chmod 600 .env
```

Populate the following variables with your Telegram credentials:

```dotenv
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

Never commit the populated `.env` file.

### 6. Configure task data

```bash
cp tasks.example.json tasks.json
```

Tasks use the following JSON structure:

```json
[
    {
        "name": "Complete project documentation",
        "due": "2027-01-15",
        "priority": "high",
        "completed": false
    }
]
```

### 7. Run the application

```bash
python main.py
```

The application generates a briefing, saves a local copy, and attempts to deliver it through Telegram.

## Automated Testing

The project includes 26 automated tests covering:

- Deadline formatting
- AI response validation
- Duplicate and invalid task indices
- Deterministic fallback prioritization
- Briefing generation
- News retrieval and retry behavior
- Telegram delivery orchestration
- Local briefing storage

Run the complete test suite:

```bash
python -m unittest discover -v
```

Expected result:

```text
Ran 26 tests

OK
```

External service dependencies are mocked where appropriate, allowing the test suite to run without contacting Telegram, Ollama, or the news provider.

## Deployment

The application is hosted on a Raspberry Pi 5 with 8 GB of RAM.

A systemd service executes the Python application, while a systemd timer schedules daily execution at 7:00 AM.

This enables unattended operation without requiring an active terminal session.

### Service Configuration

Example `/etc/systemd/system/morning-agent.service`:

```ini
[Unit]
Description=Morning Assistant
After=network-online.target ollama.service
Wants=network-online.target

[Service]
Type=oneshot
User=YOUR_USERNAME
WorkingDirectory=/home/YOUR_USERNAME/morning-assistant
ExecStart=/home/YOUR_USERNAME/morning-assistant/.venv/bin/python /home/YOUR_USERNAME/morning-assistant/main.py
TimeoutStartSec=600
```

Replace the username and project paths with the appropriate values for your system.

### Timer Configuration

Example `/etc/systemd/system/morning-agent.timer`:

```ini
[Unit]
Description=Run Morning Assistant Daily

[Timer]
OnCalendar=*-*-* 07:00:00
Persistent=true
Unit=morning-agent.service

[Install]
WantedBy=timers.target
```

Enable automated execution:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now morning-agent.timer
```

View execution logs:

```bash
journalctl -u morning-agent.service
```

Check scheduled execution:

```bash
systemctl list-timers morning-agent.timer
```

## Roadmap

### V1 — AI-Assisted Automation

- [x] Local LLM integration
- [x] Structured AI responses
- [x] Response validation
- [x] Deterministic fallback behavior
- [x] Telegram integration
- [x] Automated scheduling
- [x] Logging and local backups
- [x] Modular application architecture
- [x] Automated testing
- [x] Final post-refactor deployment verification

### V2 — Agentic Personal Assistant

- [ ] LLM-directed tool calling
- [ ] Agent decision-making loop
- [ ] Calendar integration
- [ ] External task management integration
- [ ] Weather-aware recommendations
- [ ] Wardrobe recommendation integration
- [ ] Two-way Telegram communication
- [ ] Expanded agent guardrails and tool permissions

## Project Goals

- Explore practical applications of locally hosted AI.
- Develop reliable software around nondeterministic AI components.
- Maintain control over personal data and infrastructure.
- Build an extensible foundation for future agentic systems.
- Minimize recurring operational costs.

## Author

Developed as an independent software engineering and applied AI project.

GitHub: [MasOsby](https://github.com/MasOsby)
