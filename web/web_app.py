from flask import Flask, render_template, jsonify, request
from ai_service.run_agents import run_agents
import asyncio

app = Flask(__name__)


@app.route("/")
def index():
	return render_template("customer_index.html")

@app.route("/chat", methods={"POST"})
def chat():
	data = request.get_json(silent=True) or {}
	message = str(data.get("message", "")).strip()

	if not message:
		return jsonify({"error": "Message is required"}), 400

	try:
		reply = asyncio.run(run_agents(message))
	except Exception:
		app.logger.exception("Agent failed")
		return jsonify({"error": "The assistant is unavailable"}), 502
	return jsonify({"reply": reply})

if __name__ == "__main__":
	app.run(debug=True, port=8005)