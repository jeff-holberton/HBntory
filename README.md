# HBntory
### Project Overview
Built and designed an inventory management system for a fictional retail company with multiple branches.

The system includes two main areas:

1. A Backoffice used by authenticated internal users to manage stock and users.
2. A Client Web Interface where external users can ask questions about products and stock using natural language

## Team Members
* Nick Bath
* Christopher Prendergast
* Felix Harding
* Jeffrey Mori Ubaldini

## Technologies Summary
- SQL
- FASTMCP
- Python
- HTML
- CSS
- JavaScript
- GoogleADK
- Docker
- Groq API (OpenAI)

# Setup and Basic Access
## Setup Instructions
- Create .env to match the .env.example
- Run the following bash command to create a secret key, and place the output into SECRET_KEY=
```
python -c "import secrets; print(secrets.token_urlsafe(32))
```
- Obtain a Groq API key and place into .env
- Follow the following steps to setup the docker container, database, and install all dependencies:
```
./setup.sh
```
- Run the following to start the application:
```
./start.sh
```

## Endpoints
### Backoffice Endpoints
**Common User:**
```
127.0.0.1:8005/user
```
**Admin User:**
```
127.0.0.1:8005/admin
```
### Customer Facing Endpoint
```
127.0.0.1:8005/
```

# Functionality
## Web Application Functionalities
### Customer Application

When accessing the customer endpoint, the user is able to interface with the system with the use of an AI chat agent. They are presented with a chat box in which they are able to ask questions like the following:
1. Provide me with all products available.
2. Show me information on product 35.
3. What products do you have available at branch 1 (Sydney).

### User Application
When accessing the user endpoint, if not authenticated, the user will be prompted to login, which will validate their credentials and redirect to the appropriate endpoint on success. Once correctly authenticated, the user will be able to view all products and their stock available at their branch, being also able to edit product quantity.

### Admin Application
When accessing the admin endpoint, the user will be authenticated as previously stated. Once authenticated, the admin user will be able to view all employees(users), edit their information, create new users, and deactivate them without permanently deleting them.

## Authentication
Authentication was implemented with three levels of security.
1. Unauthenticated: any unauthenticated user will be able to access the customer facing application, being able to retrieve information from the database by talking to the AI chat. They will be blocked from accessing any other endpoints and corresponding APIs.
2. "Commoner": the common user, they will be able to access the customer facing endpoint, as well as the user application. They will be blocked from accessing the admin endpoint, and the corresponding APIs.
3. "Noble": the admin user, they are able to access all endpoints, however, when accessing the user endpoint, they will be in read-only view, not being able to edit stock quantity.

# Technical Decisions and Limitations
## Main Technical Decisions
### REST APIs
REST APIs have been used to implement the /user and /admin endpoints, allowing the logged in user to query the database by invoking the custom API endpoints. These APIs allow javascript to interface with the python flask application.

### External Agent API instead of Local Agent
Our decision on whether to use a locally installed model versus a hosted one was based on portability of the application. The idea was that each member wouldn't have to install the local model so that the application could work, and we could just utilize a free API key, such as Groq.

The main limitation of this decision is that we would run out of tokens very fast, making testing a bit more complicated.

### A server-rendered shell with a JSON API
Our application renders the endpoints on the server, creating tables and filling them by querying local APIs to fetch JSON data.

### GoogleADK Framework
The framework runs the agents. It used LiteLLM to communicate with the model hosted on Groq, executed the agents' MCP tool calls, and kept session information.

## Known Limitations
### Customer
Our customer facing application's main limitation is the inability to make many requests due to token limit provided by the LLM API. Additionally, the only three things a customer may get at the moment are:
- List of all products
- All information about one specific product
- List of all products based on a branch

This rigidity is a constraint of a customer facing chat agent, which ideally would allow a user to ask questions specific questions such as, "Can I get all headphones", or, "Can I get all products under $100".

### User
The user is only allowed to view, and change the quantity of the stock of each item. They don't have functionality to order or add new items. Additionally, the user is not capable of changing their details, as only the admin has this functionality.

### Admin
There is only one admin account, and no new admins are able to be created, as any new users created default to user authentication permissions. The admin is automatically created with the database on setup of the project.
