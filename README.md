# HBntory


## Project Overview
Built and designed an inventory management system for a fictional retail company with multiple branches.

The system includes two main areas:

1. A Backoffice used by authenticated internal users to manage stock and users.
2. A Client Web Interface where external users can ask questions about products and stock using natural language

## Team Members
* Nick Bath
* Christopher Prendergast
* Felix Harding
* Jeffery Mori Ubaldini
* Anthropic Claude

## Architecture Summary
- SQL
- FASTMCP
- Python
- HTML
- CSS
- JavaScript
- GoogleADK
- Docker
- Groq API (OpenAI)

## Setup Instructions #
- pip install -r requirements.txt
- docker compose -f API_DOCKER/docker-compose.yml up --build
- **open new terminal**
- python -m product_mcp_server.mcp_server
- **open new terminal**
- python -m backoffice.utils.create_table
- python3 main.py

## Client Web Interface
Navigate to: **127.0.0.1:8005**

Use the text box and send button/enter key to ask any of the below questions:
1. Provide me with all products avaliable.
2. Show me information on product 35.
3. What products do you have avaliable at branch 1 (Sydney).

## Backoffice
**Common User:**

127.0.0.1:8005/user

**Admin User:**

127.0.0.1:8005/admin


## Main Technical Decisions
- REST API instead of websockets
- External Agent API instead of Local Agent
- A server-rendered shell with a JSON API
- GoogleADK Framework


## Known Limitations
- tokens
- ai stupid

## Optional Features Implemented
- 