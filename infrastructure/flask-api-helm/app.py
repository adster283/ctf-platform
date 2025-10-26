import subprocess
from flask import Flask, request, jsonify
import random
import string

app = Flask(__name__)
NAMESPACE = "challenge"

def deploy_chart(chart_name, release_name, values={}):
    cmd = ["helm", "upgrade", "--install", release_name, f"/charts/{chart_name}", "--namespace", NAMESPACE, "--create-namespace"]
    for k, v in values.items():
        cmd.append(f"--set={k}={v}")
    subprocess.run(cmd, check=True)

def delete_chart(release_name):
    subprocess.run(["helm", "uninstall", release_name, "-n", NAMESPACE], check=True)

@app.route("/create-challenge", methods=["POST"])
def create_challenge():
    data = request.json
    challenge_name = data["challenge"]
    token = "".join(random.choices(string.ascii_lowercase + string.digits, k=12))
    release_name = f"{challenge_name}-{token}"
    deploy_chart(challenge_name, release_name, values={"token": token})
    return jsonify({"message": "Challenge deployed", "challenge-name": release_name}), 201

@app.route("/delete-challenge", methods=["POST"])
def delete_challenge():
    data = request.json
    release_name = data["release_name"]
    delete_chart(release_name)
    return jsonify({"message": "Challenge deleted"}), 200

@app.route("/list-challenges", methods=["GET"])
def list_challenges():
    result = subprocess.run(
        ["helm", "list", "--all-namespaces", "-o", "json"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return jsonify({"error": result.stderr.strip()}), 500

    try:
        data = result.stdout
        return data
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
	app.run(host="0.0.0.0", debug=True)
