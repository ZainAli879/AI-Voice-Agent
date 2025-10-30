# Voice Assistant with LiveKit and Groq

A real-time voice assistant built with LiveKit and Groq's AI models.

## Features

- Real-time voice conversation using LiveKit
- Powered by Groq's fast AI models
- Token generation API for client connections
- Easy to customize and extend

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   - Copy `.env.example` to `.env`
   - Fill in your LiveKit credentials (get them from [LiveKit Cloud](https://cloud.livekit.io/))
   - Add your Groq API key (get it from [Groq Console](https://console.groq.com/))

3. **Start the token server:**
   ```bash
   python api.py
   ```
   This will start a Flask server on `http://localhost:5000`

4. **Start the voice agent:**
   ```bash
   python agent.py dev
   ```

## How to Use

1. Get a token from the API server:
   ```
   GET http://localhost:5000/token?room=my-room&username=john
   ```

2. Use the token to connect a client to LiveKit (you can use the LiveKit web SDK or mobile SDKs)

3. The voice agent will automatically join the room and be ready to talk!

## Environment Variables

- `LIVEKIT_URL`: Your LiveKit server URL (e.g., `wss://your-project.livekit.cloud`)
- `LIVEKIT_API_KEY`: Your LiveKit API key
- `LIVEKIT_API_SECRET`: Your LiveKit API secret
- `GROQ_API_KEY`: Your Groq API key

## Customization

- Edit `prompts.py` to change the agent's personality and instructions
- Modify `agent.py` to add custom logic or features
- Update the model in `agent.py` to use different Groq models

## Files

- `agent.py`: Main voice agent implementation
- `api.py`: Token generation API server
- `prompts.py`: System prompts for the AI agent
- `requirements.txt`: Python dependencies
- `db_driver.py`: (Reserved for database operations if needed)

## Troubleshooting

- Make sure all environment variables are set correctly
- Ensure your LiveKit server is running and accessible
- Check that your Groq API key is valid and has credits
- Look at the logs for detailed error messages
