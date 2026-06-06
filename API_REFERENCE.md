# Cadence API Quick Reference

## Base URL
```
http://localhost:8000
```

## Documentation
- **Interactive Docs**: http://localhost:8000/docs
- **OpenAPI Schema**: http://localhost:8000/openapi.json

---

## Endpoints

### 1. Health Check

**Endpoint**: `GET /health`

**Purpose**: Verify API is running

**cURL Example**:
```bash
curl http://localhost:8000/health
```

**Response** (200):
```json
{
  "status": "healthy"
}
```

---

### 2. Ingest Documents

**Endpoint**: `POST /ingest`

**Purpose**: Ingest RAG documents into ChromaDB

**Request Body**:
```json
{
  "docs_dir": "./cadence/docs"
}
```

**Parameters**:
- `docs_dir` (string, optional): Directory containing .md and .txt files
  - Default: `./cadence/docs`

**cURL Example**:
```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"docs_dir": "./cadence/docs"}'
```

**Response** (200):
```json
{
  "status": "success",
  "doc_count": 15
}
```

**Response** (500):
```json
{
  "detail": "Error message describing what went wrong"
}
```

---

### 3. Generate Cut Suggestions

**Endpoint**: `POST /cut`

**Purpose**: Analyze video and generate cut point suggestions

**Request Body**:
```json
{
  "video_path": "/path/to/video.mp4",
  "genre": "action",
  "mood": "energetic"
}
```

**Parameters**:
- `video_path` (string, required): Full path to video file
  - Supported formats: MP4, MOV, AVI, MKV (with audio stream)
- `genre` (string, required): Genre of content
  - Options: `action`, `cinematic`, `vlog`, `documentary`, `sports`, `tutorial`
- `mood` (string, required): Mood/tone of content
  - Examples: `energetic`, `calm`, `dramatic`, `intense`, `playful`, `suspenseful`

**cURL Example**:
```bash
curl -X POST http://localhost:8000/cut \
  -H "Content-Type: application/json" \
  -d '{
    "video_path": "/Users/you/Videos/sample.mp4",
    "genre": "action",
    "mood": "energetic"
  }'
```

**Response** (200):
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

**Response** (404):
```json
{
  "detail": "Video file not found: /path/to/video.mp4"
}
```

**Response** (500):
```json
{
  "detail": "Error message describing processing failure"
}
```

**Processing Time**:
- Typical: 40-100 seconds for a 5-minute video
- Varies based on video resolution and complexity

---

## Request Examples

### Python (requests library)

```python
import requests
import json

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())

# Ingest documents
response = requests.post(
    "http://localhost:8000/ingest",
    json={"docs_dir": "./cadence/docs"}
)
print(f"Ingested {response.json()['doc_count']} documents")

# Get cut suggestions
response = requests.post(
    "http://localhost:8000/cut",
    json={
        "video_path": "/Users/you/Videos/sample.mp4",
        "genre": "action",
        "mood": "energetic"
    }
)

suggestions = response.json()["suggestions"]
for s in suggestions:
    print(f"Cut at {s['timestamp']:.2f}s - {s['reason']} ({s['confidence']:.0%})")
```

### JavaScript/Node.js (fetch)

```javascript
// Health check
const health = await fetch('http://localhost:8000/health');
console.log(await health.json());

// Get cut suggestions
const response = await fetch('http://localhost:8000/cut', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    video_path: '/path/to/video.mp4',
    genre: 'cinematic',
    mood: 'dramatic'
  })
});

const data = await response.json();
data.suggestions.forEach(s => {
  console.log(`${s.timestamp.toFixed(2)}s: ${s.reason} (${(s.confidence * 100).toFixed(0)}%)`);
});
```

### Bash with jq

```bash
# Get cut suggestions and extract just timestamps
curl -s -X POST http://localhost:8000/cut \
  -H "Content-Type: application/json" \
  -d '{
    "video_path": "/path/to/video.mp4",
    "genre": "action",
    "mood": "energetic"
  }' | jq '.suggestions[] | "\(.timestamp) \(.reason)"'

# Output:
# 5.234 "High-energy beat aligned with motion peak and scene transition"
# 12.456 "Beat timestamp with above-average energy"
# 18.903 "Scene boundary with consistent motion"
```

---

## Response Fields

### CutSuggestion

```json
{
  "timestamp": 5.234,
  "reason": "Description of why this is a cut point",
  "confidence": 0.92
}
```

- **timestamp** (float): Cut point in seconds from video start
- **reason** (string): Explanation of the cut suggestion
- **confidence** (float): Confidence score from 0.0 to 1.0
  - 0.9+ : Very strong (multiple signals align)
  - 0.7-0.9 : Strong (two signals align)
  - 0.5-0.7 : Moderate (one primary signal)
  - <0.5 : Weak (fallback suggestion)

---

## Error Handling

### Common Status Codes

| Status | Meaning | Example |
|--------|---------|---------|
| 200 | Success | Request processed successfully |
| 404 | Not Found | Video file path doesn't exist |
| 422 | Validation Error | Missing required field or invalid format |
| 500 | Server Error | Processing failed (check video format, permissions) |

### Example Error Response

```json
{
  "detail": "Video file not found: /Users/you/Videos/missing.mp4"
}
```

---

## Performance Characteristics

### Processing Stages

1. **Beat Analysis** (10-30 sec)
   - Extract audio from video
   - Detect BPM and beat timestamps
   - Calculate energy per beat

2. **Video Analysis** (20-60 sec)
   - Detect scene boundaries
   - Analyze motion energy
   - Measure brightness
   - Detect faces

3. **RAG Retrieval** (< 1 sec)
   - Query ChromaDB for relevant rules

4. **Correlation** (< 1 sec)
   - Cross-correlate beat and video signals
   - Generate cut candidates

5. **LLM Refinement** (2-5 sec)
   - Call Groq API
   - Refine suggestions

**Total**: ~40-100 seconds for typical video

### Optimization Tips

- Process shorter clips for faster results
- Re-use beat analysis if video hasn't changed
- Batch queries to reduce API calls
- Pre-process video to lower resolution if possible

---

## Genre and Mood Options

### Genres

- `action` - Fast-paced, energetic content
- `cinematic` - Narrative-driven, measured cuts
- `vlog` - Casual, conversational content
- `documentary` - Factual, narrative-driven
- `sports` - Fast action, highlight moments
- `tutorial` - Instructional, step-by-step

### Mood Examples

- Energetic/Intense/High-energy
- Calm/Peaceful/Relaxing
- Dramatic/Suspenseful/Intense
- Playful/Lighthearted/Comedic
- Serious/Professional/Formal
- Dark/Moody/Ambient
- Uplifting/Inspiring/Motivational

---

## Integration Guide

### Real-time Monitoring

```python
import requests
import time

def monitor_video_processing(video_path, genre, mood):
    print(f"Starting analysis of {video_path}...")
    start_time = time.time()
    
    response = requests.post(
        "http://localhost:8000/cut",
        json={
            "video_path": video_path,
            "genre": genre,
            "mood": mood
        }
    )
    
    elapsed = time.time() - start_time
    suggestions = response.json()["suggestions"]
    
    print(f"Completed in {elapsed:.1f}s")
    print(f"Found {len(suggestions)} cut points")
    
    return suggestions
```

### Batch Processing

```python
import os
from pathlib import Path

video_dir = Path("./videos")

results = {}
for video_file in sorted(video_dir.glob("*.mp4")):
    print(f"Processing {video_file.name}...")
    response = requests.post("http://localhost:8000/cut", json={
        "video_path": str(video_file),
        "genre": "action",
        "mood": "energetic"
    })
    results[video_file.name] = response.json()["suggestions"]

# Export results
with open("results.json", "w") as f:
    json.dump(results, f, indent=2, default=str)
```

---

## Rate Limiting

No built-in rate limiting currently. For production use:
- Implement queue management
- Add request throttling
- Consider async processing for large batches

---

## Support

- **Issues**: Check that:
  - Server is running (`python main.py`)
  - Video file exists and is readable
  - GROQ_API_KEY is set in `.env`
  - FFmpeg is installed

- **Docs**: Visit http://localhost:8000/docs when server is running
