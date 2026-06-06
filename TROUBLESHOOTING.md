# Cadence Troubleshooting Guide

## Common Issues and Solutions

### Installation & Setup

#### ❌ "Python 3.11 not found"
```bash
# Check Python version
python3 --version

# If you have multiple versions:
python3.11 --version

# Or install Python 3.11:
brew install python@3.11  # macOS
sudo apt install python3.11  # Ubuntu/Debian
```

**Solution**: Use `python3.11` explicitly in all commands.

---

#### ❌ "FFmpeg command not found"
```bash
# Check if FFmpeg is installed
ffmpeg -version

# Install it:
brew install ffmpeg  # macOS
sudo apt install ffmpeg  # Ubuntu/Debian
choco install ffmpeg  # Windows (if using Chocolatey)
```

**Solution**: Ensure FFmpeg is in your system PATH.

---

#### ❌ "pip install fails with dependency conflicts"

```bash
# Create fresh virtual environment
rm -rf venv
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies one by one
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

**Solution**: Clear pip cache and reinstall, or use a fresh venv.

---

### API Server Issues

#### ❌ "Address already in use" (port 8000 taken)

```bash
# Find what's using port 8000
lsof -i :8000

# Kill the process (careful!)
kill -9 <PID>

# Or use a different port:
# Edit .env and set PORT=8001
# Then run: python main.py
```

**Solution**: Free the port or use a different one.

---

#### ❌ "ModuleNotFoundError: No module named 'cadence'"

Make sure you're:
1. Running from the project root directory
2. In the virtual environment (see `(venv)` in terminal)
3. In the correct directory:

```bash
pwd  # Should show: .../Downloads/Cadence
ls cadence/  # Should list the subdirectories

# If paths are wrong:
cd /Users/saikrishnapuranam/Downloads/Cadence
```

**Solution**: Run commands from the project root with venv activated.

---

#### ❌ "GROQ_API_KEY not found"

```bash
# Verify .env exists
ls -la .env

# Check if it's being read
cat .env | grep GROQ_API_KEY

# If empty or missing:
echo "GROQ_API_KEY=gsk_your_key_here" >> .env

# Restart the server
# Ctrl+C to stop
# python main.py to restart
```

**Solution**: Add your GROQ_API_KEY to the `.env` file. Get a free key at https://console.groq.com

---

### Video Processing Issues

#### ❌ "Video file not found"

```bash
# Check if file exists
ls -lh /path/to/video.mp4

# Use absolute path
cd /path/to/videos
pwd  # Copy this path
# Then use full path: /Users/username/Videos/myvideo.mp4
```

**Solution**: Use absolute paths, verify file exists with `ls`.

---

#### ❌ "Unsupported video format"

Supported formats: MP4, MOV, AVI, MKV (with audio)

```bash
# Check video format
ffmpeg -i your_video.mp4

# Convert if needed:
ffmpeg -i input.mkv -c:v libx264 -c:a aac output.mp4
```

**Solution**: Ensure video has audio and is in a supported format. FFmpeg can convert.

---

#### ❌ "No audio stream in video"

```bash
# Check audio streams
ffmpeg -i video.mp4 2>&1 | grep "Audio"

# If no audio, you can't analyze beats
# Add silent audio track if needed:
ffmpeg -i video.mp4 -f lavfi -i anullsrc=r=22050:cl=mono -shortest output.mp4
```

**Solution**: Video must have an audio stream for beat analysis.

---

#### ❌ "Processing takes forever" (> 3 minutes)

```bash
# For large or high-res videos, this is normal
# To speed up:

# 1. Use a shorter video segment:
ffmpeg -i long_video.mp4 -t 60 short_video.mp4  # First 60 seconds

# 2. Lower the resolution:
ffmpeg -i high_res.mp4 -vf scale=1280:720 low_res.mp4

# 3. Re-encode to smaller file size:
ffmpeg -i large.mp4 -crf 23 small.mp4
```

**Solution**: Processing time depends on video length/resolution. Shorter is faster.

---

### ChromaDB Issues

#### ❌ "ChromaDB initialization failed"

```bash
# Delete existing ChromaDB
rm -rf cadence_chroma_db

# Restart server - it will reinitialize
python main.py
```

**Solution**: Delete the corrupted ChromaDB directory.

---

#### ❌ "No documents ingested"

```bash
# Check if docs directory exists
ls -la cadence/docs/

# Should show:
# editing_style.md
# genre_rules.md
# music_conventions.md

# If missing, verify they were created:
ls /Users/saikrishnapuranam/Downloads/Cadence/cadence/docs/
```

**Solution**: Ensure all three markdown files are in `cadence/docs/`.

---

### LLM API Issues

#### ❌ "Groq API rate limited"

```bash
# You're making too many requests
# Wait a bit, then try again
# For production, implement request throttling

# Check your usage:
# https://console.groq.com/usage
```

**Solution**: Groq has rate limits. Spread requests over time.

---

#### ❌ "Groq API returns error"

```bash
# Check your API key is valid
echo $GROQ_API_KEY

# Test with curl:
curl -X POST https://api.groq.com/test \
  -H "Authorization: Bearer $GROQ_API_KEY"

# Check Groq status:
# https://status.groq.com/
```

**Solution**: Verify API key is correct and Groq is running.

---

#### ❌ "No LLM suggestions, only fallback"

This is normal if:
1. GROQ_API_KEY is missing
2. LLM failed to parse JSON
3. API is unreachable

```bash
# Check logs for error details
# If using /dev/null redirect, remove it to see logs
python main.py 2>&1 | tee server.log

# Search for "Error in llm_node"
grep -i "error" server.log
```

**Solution**: System falls back to correlation analysis which is still useful.

---

### API Request Issues

#### ❌ "400 Bad Request"

```bash
# Check your JSON syntax
# Example request:
curl -X POST http://localhost:8000/cut \
  -H "Content-Type: application/json" \
  -d '{
    "video_path": "/full/path/to/video.mp4",
    "genre": "action",
    "mood": "energetic"
  }'

# Common mistakes:
# - Missing quotes around paths
# - Invalid genre/mood strings
# - Typos in field names
```

**Solution**: Validate JSON at https://jsonlint.com/

---

#### ❌ "422 Validation Error"

```json
// Error shows which field is invalid
// Example: 
{
  "detail": [
    {
      "loc": ["body", "genre"],
      "msg": "value is not a valid enumeration member"
    }
  ]
}
```

**Solution**: Check field values. For genre, use: action, cinematic, vlog, documentary, sports, or tutorial.

---

#### ❌ "500 Internal Server Error"

```bash
# Check server logs
# Look for error messages:

# 1. Video processing error:
# Likely: invalid video file or permissions

# 2. LLM processing error:
# Likely: GROQ_API_KEY issue

# 3. Database error:
# Likely: ChromaDB corruption (delete and restart)
```

**Solution**: Check server logs and see specific error message.

---

### Performance Issues

#### ❌ "API is slow"

Typical timings:
- Beat analysis: 10-30 seconds
- Video analysis: 20-60 seconds
- LLM refinement: 2-5 seconds
- **Total: 40-100 seconds**

```bash
# To diagnose:
time python main.py

# To speed up, try:
# 1. Shorter video
# 2. Lower resolution
# 3. More powerful computer
# 4. Use production deployment with multiple workers
```

**Solution**: This is expected. Use shorter videos for faster results.

---

#### ❌ "High CPU/Memory usage"

```bash
# Monitor resource usage
top -p $(pgrep -f "python main.py")

# Or use htop
htop

# To reduce usage:
# 1. Process fewer videos
# 2. Use production deployment with process limits
# 3. Run on more powerful hardware
```

**Solution**: Video processing is resource-intensive. Use appropriate hardware.

---

### Development Issues

#### ❌ "Hot reload not working"

```bash
# Make sure you're running with reload enabled:
python main.py

# If it's not reloading, check:
# 1. You edited the file and saved it
# 2. The file is in the watched directory (cadence/)
# 3. No syntax errors in your changes
```

**Solution**: Verify file was saved and has no syntax errors.

---

#### ❌ "Import errors"

```bash
# Check Python path:
python -c "import sys; print('\\n'.join(sys.path))"

# Make sure venv is activated:
which python  # Should show venv path

# Reinstall package in editable mode:
pip install -e .
```

**Solution**: Ensure venv is active and package is installed.

---

### Docker Issues

#### ❌ "Docker build fails"

```bash
# Check Docker is running:
docker --version

# Try building with verbose output:
docker build --verbose -t cadence:latest .

# Check for FFmpeg issues (most common):
# - Linux base image must include ffmpeg
# - Verify Dockerfile has: RUN apt-get install -y ffmpeg
```

**Solution**: Ensure FFmpeg is installed in Dockerfile.

---

#### ❌ "Container exits immediately"

```bash
# Check logs
docker logs <container_id>

# Common issues:
# 1. Missing environment variables
# 2. Port already in use
# 3. Permission issues

# Run with debug
docker run -it cadence:latest bash
```

**Solution**: Check docker logs for specific error.

---

## Debug Mode

### Enable Verbose Logging

```python
# Add to main.py before running:
import logging
logging.basicConfig(level=logging.DEBUG)
```

Then run:
```bash
python main.py 2>&1 | tee debug.log
```

---

### Test Individual Components

```python
# Test beat analysis
from cadence.analysis.beat import analyze_video_audio
beats = analyze_video_audio("test.mp4")
print(beats)

# Test video analysis
from cadence.analysis.video import analyze_video
video = analyze_video("test.mp4")
print(video)

# Test RAG retrieval
from cadence.rag.retriever import retrieve_context
docs = retrieve_context("action energetic")
print(docs)
```

---

## Getting Help

1. **Check logs**: `tail -f server.log`
2. **Visit API docs**: http://localhost:8000/docs (when running)
3. **Run examples**: `python examples.py`
4. **Read documentation**: SETUP.md, README.md, API_REFERENCE.md
5. **Check this guide**: You're reading it!

## System Requirements

- **CPU**: 2+ cores recommended
- **RAM**: 4GB minimum, 8GB+ recommended
- **Storage**: 2GB for project + database
- **Disk I/O**: SSD recommended for faster processing

## Still Having Issues?

1. Start fresh:
   ```bash
   rm -rf venv cadence_chroma_db
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Verify all components:
   ```bash
   python -c "import librosa; print('✓ librosa')"
   python -c "import cv2; print('✓ opencv')"
   python -c "import fastapi; print('✓ fastapi')"
   python -c "import chromadb; print('✓ chromadb')"
   python -c "import groq; print('✓ groq')"
   ffmpeg -version | head -1
   ```

3. Run the examples:
   ```bash
   python examples.py
   ```

4. Check configuration:
   ```bash
   cat .env
   python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('GROQ_API_KEY', 'NOT SET'))"
   ```
