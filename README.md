pip install -r requirements.txt
docker compose -f API_DOCKER/docker-compose.yml up --build
python3 product_mcp_server/mcp_server.py
**open new terminal**
python -m backoffice.utils.create_table
python3 main.py
