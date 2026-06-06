# Cadence Setup & Getting Started Guide

## Quick Start (5 minutes)

### Prerequisites
- Python 3.11 or higher
- FFmpeg installed
- Groq API key (free tier available at https://console.groq.com)

### Step 1: Install FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**Windows:**
Download from https://ffmpeg.org/download.html or use:
```powershell
choco install ffmpeg
```

### Step 2: Setup Python Environment

```bash
cd /Users/saikrishnapuranam/Downloads/Cadence

# Create virtual environment
python3.11 -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure API Keys

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your Groq API key
# You can use your editor of choice:
# - nano .env
# - code .env
# - vim .env
```

Your `.env` file should look like:
```
GROQ_API_KEY=gsk_your_actual_key_here
CHROMA_DB_PATH=./cadence_chroma_db
DOCS_PATH=./cadence/docs
```

### Step 4: Run the Server

```bash
python main.py
```

You'll see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
Initializing ChromaDB with documents...
Ingested 15 document chunks on startup
```

### Step 5: Test the API

Visit http://localhost:8000/docs in your browser to access the interactive API documentation.

## First Analysis

### Using the Web Interface (Easiest)

1. Go to http://localhost:8000/docs
2. Click "Try it out" on the `/cut` endpoint
3. Fill in the parameters:
   - `video_path`: Path to your video file (e.g., `/Users/you/Videos/sample.mp4`)
   - `genre`: Choose from: `action`, `cinematic`, `vlog`, `documentary`, `sports`, `tutorial`
   - `mood`: Choose from: `energetic`, `calm`, `dramatic`, etc.
4. Click "Execute"
5. See the cut suggestions with timestamps and confidence scores

### Using cURL

```bash
curl -X POST http://localhost:8000/cut \
  -H "Content-Type: application/json" \
  -d '{
    "video_path": "/path/to/your/video.mp4",
    "genre": "action",
    "mood": "energetic"
  }'
```

### Using Python

```python
import requests

response = requests.post(
    "http://localhost:8000/cut",
    json={
        "video_path": "/path/to/your/video.mp4",
        "genre": "cinematic",
        "mood": "dramatic"
    }
)

suggestions = response.json()["suggestions"]
for s in suggestions:
    print(f"{s['timestamp']:.2f}s - {s['reason']} (confidence: {s['confidence']:.0%})")
```

## Understanding the Results

Each cut suggestion includes three pieces of information:

1. **timestamp** (float): The exact second where the cut should occur
2. **reason** (string): Why this cut is suggested (beat alignment, scene change, etc.)
3. **confidence** (float): 0.0-1.0 score indicating how confident the suggestion is

### Example Response

```json
{
  "suggestions": [
    {
      "timestamp": 5.234,
      "reason": "High-energy beat aligned with motion peak and scene transition",
      "confidence": 0.92
    },
    {
      "timestamp": 12.456,
      "reason": "Beat timestamp with above-average energy",
      "confidence": 0.78
    },
    {
      "timestamp": 18.903,
      "reason": "Scene boundary with consistent motion",
      "confidence": 0.65
    }
  ]
}
```

## Programmatic Usage

### Basic Agent API

```python
from cadence.agent.graph import run_agent

# Run the full analysis pipeline
result = run_agent(
    video_path="/path/to/video.mp4",
    genre="action",
    mood="energetic"
)

# Access individual results
beat_analysis = result["beat_analysis"]
video_analysis = result["video_analysis"]
cut_suggestions = result["cut_suggestions"]

print(f"BPM: {beat_analysis.bpm}")
print(f"Detected {len(video_analysis.scenes)} scenes")
print(f"Got {len(cut_suggestions)} cut suggestions")
```

### Individual Analysis Modules

```python
from cadence.analysis.beat import analyze_video_audio
from cadence.analysis.video import analyze_video

# Analyze beats
beat_data = analyze_video_audio("video.mp4")
print(f"BPM: {beat_data.bpm}")
print(f"Beats: {beat_data.beat_times}")

# Analyze video
video_data = analyze_video("video.mp4")
for scene in video_data.scenes:
    print(f"Scene: {scene.start_time:.2f}s - {scene.end_time:.2f}s")
    print(f"  Motion: {scene.motion_energy:.2f}")
    print(f"  Brightness: {scene.brightness:.2f}")
    print(f"  Has faces: {scene.has_faces}")
```

## Examples

Run the included examples script to see all features in action:

```bash
python examples.py
```

This will:
1. Ingest the RAG documents
2. Show beat analysis example
3. Show video analysis example
4. Run the full pipeline
5. Demonstrate programmatic API usage
6. Compare suggestions across different genres

## Configuration

### Environment Variables

Create or edit `.env` to customize:

```bash
# Required
GROQ_API_KEY=your_groq_api_key

# Optional (defaults shown)
CHROMA_DB_PATH=./cadence_chroma_db
DOCS_PATH=./cadence/docs
HOST=127.0.0.1
PORT=8000
```

### RAG Documents

Edit the markdown files in `cadence/docs/` to customize editing rules:

- `genre_rules.md` - Genre-specific cutting patterns
- `music_conventions.md` - Music genre rules
- `editing_style.md` - Personal style preferences

After editing, reingest the documents:

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"docs_dir": "./cadence/docs"}'
```

## Troubleshooting

### Issue: "FFmpeg not found"
**Solution**: Ensure FFmpeg is installed and in your PATH
```bash
ffmpeg -version  # Should show version info
```

### Issue: "GROQ_API_KEY not set"
**Solution**: Add your key to `.env` file
```bash
echo "GROQ_API_KEY=gsk_your_key" >> .env
```

### Issue: "ChromaDB initialization failed"
**Solution**: Delete the ChromaDB directory and restart
```bash
rm -rf cadence_chroma_db
python main.py  # This will reinitialize
```

### Issue: "Video processing takes too long"
**Solution**: Video analysis is optimized but large files take time:
- Beat analysis: 10-30 seconds
- Video analysis: 20-60 seconds
- LLM call: 2-5 seconds

Consider using shorter video clips for testing.

### Issue: "No suggestions returned"
**Possible causes**:
1. Video has no clear audio/beats - try a different video
2. GROQ_API_KEY is missing - set it in `.env`
3. Video format not supported - use MP4, MOV, or AVI

## Advanced Usage

### Custom Genre Rules

Edit `cadence/docs/genre_rules.md` to add your own genre:

```markdown
## YourGenre
- Cut frequency: specific guidance
- Visual preferences
- Audio synchronization rules
```

Then reingest and the system will use these rules.

### Batch Processing

Process multiple videos programmatically:

```python
from pathlib import Path
from cadence.agent.graph import run_agent

video_dir = Path("./videos")
for video_file in video_dir.glob("*.mp4"):
    print(f"Processing {video_file.name}...")
    result = run_agent(
        video_path=str(video_file),
        genre="action",
        mood="energetic"
    )
    suggestions = result["cut_suggestions"]
    print(f"  Found {len(suggestions)} cut points")
```

### Integration with Video Editors

Export suggestions for use in other tools:

```python
import json

result = run_agent("video.mp4", "action", "energetic")
suggestions = result["cut_suggestions"]

# Export as JSON (for custom tools)
with open("cuts.json", "w") as f:
    json.dump([
        {
            "timestamp": s.timestamp,
            "reason": s.reason,
            "confidence": s.confidence
        }
        for s in suggestions
    ], f, indent=2)

# Export as EDL (for some video editors)
with open("cuts.edl", "w") as f:
    for i, s in enumerate(suggestions):
        f.write(f"{i+1:04d} {s.timestamp:.2f}\n")
```

## Performance Optimization

For faster processing on large videos:

1. **Lower video resolution** before processing
2. **Extract just audio** for beat analysis (if you already analyzed video)
3. **Use shorter clips** for testing
4. **Run in parallel** with different genres/moods

Example:
```bash
# Extract audio at lower quality (faster beat detection)
ffmpeg -i video.mp4 -q:a 9 -n audio.mp3

# Then analyze just the audio
python -c "from cadence.analysis.beat import analyze_beats; print(analyze_beats('audio.mp3'))"
```

## Next Steps

1. **Process your first video** - Follow the Quick Start steps
2. **Explore the docs** - Read the RAG documents in `cadence/docs/`
3. **Try different genres/moods** - See how suggestions change
4. **Customize the rules** - Edit the markdown files for your style
5. **Integrate with your workflow** - Use the Python API for automation

## Getting Help

- API Documentation: http://localhost:8000/docs (when server running)
- Code examples: See `examples.py`
- README: See `README.md`
- Issues: Check that FFmpeg, Python 3.11+, and Groq API key are set up

## API Endpoints Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Health check |
| POST | `/ingest` | Ingest RAG documents |
| POST | `/cut` | Generate cut suggestions |

All endpoints are interactive via http://localhost:8000/docs when running.
