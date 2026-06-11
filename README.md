# CuePoint - AI-Powered Video Editor

An intelligent video editing system that analyzes audio beats and video content to suggest precise cut points. Built with FastAPI, LangGraph, and advanced computer vision/audio processing.

## Features

- **Beat Analysis**: Detects BPM, beat timestamps, onsets, and energy envelopes using librosa
- **Video Analysis**: Identifies scenes, motion energy, brightness, and face detection using PySceneDetect and OpenCV
- **RAG Pipeline**: Retrieves editing context from a searchable knowledge base (ChromaDB)
- **LangGraph Agent**: Orchestrates parallel analysis and correlates signals to generate cut candidates
- **LLM Integration**: Uses Groq's API to refine cut suggestions based on genre, mood, and editing conventions
- **REST API**: Simple endpoints for ingestion and cut generation

## Tech Stack

- Python 3.11+
- FastAPI & Uvicorn
- LangChain & LangGraph
- ChromaDB (local vector store)
- librosa (beat detection)
- PySceneDetect & OpenCV (video analysis)
- Groq API (LLM)
- Pydantic (validation)

## Project Structure

```
CuePoint/
├── main.py                      # FastAPI entry point
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
├── CuePoint/
│   ├── api/
│   │   ├── routes.py           # /ingest and /cut endpoints
│   │   └── schemas.py          # Pydantic models
│   ├── analysis/
│   │   ├── beat.py             # Beat and onset detection
│   │   └── video.py            # Scene and motion analysis
│   ├── rag/
│   │   ├── ingest.py           # Document ingestion
│   │   └── retriever.py        # Context retrieval
│   ├── agent/
│   │   ├── graph.py            # LangGraph definition
│   │   ├── nodes.py            # Graph nodes
│   │   └── state.py            # Shared state schema
│   └── docs/                   # RAG source documents
│       ├── genre_rules.md
│       ├── music_conventions.md
│       └── editing_style.md
```

## Setup Instructions

### 1. Clone and Navigate

```bash
cd /Users/saikrishnapuranam/Downloads/CuePoint
```

### 2. Create Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your Groq API key:
```
GROQ_API_KEY=your_groq_api_key_here
CHROMA_DB_PATH=./CuePoint_chroma_db
DOCS_PATH=./CuePoint/docs
```

### 5. Run the Server

```bash
python main.py
```

The API will be available at `http://localhost:8000`

- Docs: `http://localhost:8000/docs`
- OpenAPI schema: `http://localhost:8000/openapi.json`

## API Usage

### Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{"status": "healthy"}
```

### Ingest Documents

Documents are automatically ingested on first startup, but you can trigger manual ingestion:

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"docs_dir": "./CuePoint/docs"}'
```

Response:
```json
{"status": "success", "doc_count": 15}
```

### Generate Cut Suggestions

```bash
curl -X POST http://localhost:8000/cut \
  -H "Content-Type: application/json" \
  -d '{
    "video_path": "/path/to/video.mp4",
    "genre": "action",
    "mood": "energetic"
  }'
```

Response:
```json
{
  "suggestions": [
    {
      "timestamp": 5.23,
      "reason": "Beat alignment with high motion scene",
      "confidence": 0.92
    },
    {
      "timestamp": 12.45,
      "reason": "Scene boundary with motion energy peak",
      "confidence": 0.85
    }
  ]
}
```

## Agent Pipeline

The LangGraph agent runs these nodes in sequence:

1. **Parallel Stage**: Beat and video analysis run simultaneously
2. **RAG Retrieval**: Fetches relevant editing context based on genre/mood
3. **Correlation**: Cross-correlates beat timestamps, scene boundaries, and motion energy
4. **LLM Refinement**: Uses Groq API to suggest final cut points

## Environment Variables

- `GROQ_API_KEY`: Your Groq API key (required for LLM functionality)
- `CHROMA_DB_PATH`: Path to ChromaDB storage (default: `./CuePoint_chroma_db`)
- `DOCS_PATH`: Path to RAG documents (default: `./CuePoint/docs`)
- `HOST`: API server host (default: `127.0.0.1`)
- `PORT`: API server port (default: `8000`)

## Key Features

### Beat Analysis
- Detects BPM using onset strength estimation
- Identifies beat timestamps
- Finds onset/transient points
- Computes per-beat energy values

### Video Analysis
- Scene detection using content-based boundaries
- Per-scene motion energy computation
- Brightness analysis
- Face detection with Haar Cascade

### Cut Candidate Generation
- Combines beat timestamps with high energy
- Uses scene boundaries as natural cut points
- Incorporates motion energy peaks
- Ranks by signal strength

### LLM Refinement
- Builds context-aware prompt with all analysis data
- Sends to Groq's llama-3.3-70b model
- Parses JSON response for structured suggestions
- Falls back to correlation analysis if LLM fails

## Error Handling

- Audio extraction failures return empty beat analysis
- Video processing errors don't crash the system
- Missing RAG context falls back to candidates
- LLM failures use correlation results as fallback
- All timestamps are validated and sorted

## Sample Editing Rules

The system includes three categories of editing knowledge:

1. **Genre Rules** (action, cinematic, vlog, etc.)
   - Cutting frequency recommendations
   - Visual preference patterns
   - When to avoid cuts

2. **Music Conventions** (hip-hop, EDM, pop, etc.)
   - Beat alignment strategies
   - Rhythm-based cutting rules
   - Genre-specific timing patterns

3. **Personal Style Guide**
   - Minimum shot length (1.5s)
   - Motion energy thresholds (0.7+)
   - Face expression handling
   - Confidence scoring guidelines

## Performance Notes

- First run processes documents into ChromaDB (~1-2 minutes)
- Subsequent runs retrieve from local vector DB (< 1 second)
- Beat analysis: 10-30 seconds depending on video length
- Video analysis: 20-60 seconds (frame sampling optimization)
- LLM inference: 2-5 seconds via Groq API

## Troubleshooting

### FFmpeg not found
```bash
brew install ffmpeg  # macOS
apt-get install ffmpeg  # Ubuntu/Debian
```

### Missing Groq API Key
The system will still work but skip LLM refinement. Suggestions will be based purely on correlation analysis.

### ChromaDB Errors
Delete `./CuePoint_chroma_db` and restart to reinitialize.

### Video Format Issues
Ensure video is in a common format (MP4, MOV, AVI) with audio stream present.

## Future Enhancements

- Support for additional LLM providers
- Custom editing rule training
- Batch video processing
- WebUI for cut preview
- Export to video editing software
- A/B testing framework for suggestions

## License

MIT License
