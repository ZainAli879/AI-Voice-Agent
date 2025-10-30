"""API server for generating LiveKit access tokens."""

from flask import Flask, jsonify, request
from flask_cors import CORS
from livekit import api
from livekit.api.livekit_api import LiveKitAPI
from livekit.protocol.agent_dispatch import CreateAgentDispatchRequest
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# LiveKit credentials from environment variables
LIVEKIT_URL = os.getenv("LIVEKIT_URL")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200


@app.route("/token", methods=["GET"])
def generate_token():
    """Generate a LiveKit access token for a participant."""
    try:
        # Get room name and participant identity from query parameters
        room_name = request.args.get("room", "voice-assistant-room")
        participant_name = request.args.get("username", f"user-{os.urandom(4).hex()}")
        
        # Create access token
        token = api.AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET)
        token.with_identity(participant_name)
        token.with_name(participant_name)
        token.with_grants(
            api.VideoGrants(
                room_join=True,
                room=room_name,
                can_publish=True,
                can_subscribe=True,
            )
        )
        
        jwt_token = token.to_jwt()
        
        return jsonify({
            "token": jwt_token,
            "url": LIVEKIT_URL,
            "room": room_name,
            "username": participant_name
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/start-agent", methods=["POST", "GET"])
async def start_agent():
    """Dispatch the voice agent into the given room using AgentDispatchService."""
    room_name = request.args.get("room", "voice-assistant-room")
    agent_name = request.args.get("agent", "voice-assistant")
    try:
        # Use LiveKitAPI helper which reads creds from env
        async with LiveKitAPI() as lk:
            req = CreateAgentDispatchRequest(
                agent_name=agent_name,
                room=room_name,
                metadata="{}",
            )
            dispatch = await lk.agent_dispatch.create_dispatch(req)
            return jsonify({
                "status": "ok",
                "dispatch_id": dispatch.dispatch_id,
                "room": room_name,
                "agent": agent_name,
            }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    if not all([LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET]):
        print("Error: Missing required environment variables!")
        print("Please set: LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET")
        exit(1)
    
    print(f"Starting API server...")
    print(f"LiveKit URL: {LIVEKIT_URL}")
    app.run(host="0.0.0.0", port=5000, debug=True)
