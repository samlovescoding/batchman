# Quick Start Guide

## 🚀 Run Your Batch Job

```bash
python main.py
```

That's it! The system will:

- Read all lines from `input.txt`
- Process each through Ollama with your prompt
- Save results to `output.jsonl` (line numbers match exactly)
- Log any errors to `errors.log`
- Show live progress with ETA

## 📊 Optimize Performance

```bash
python benchmark.py
```

This will test different worker counts and recommend the best setting for your system.

## 📁 Files

- **main.py** - Main processor with parallel workers
- **config.py** - All configuration settings
- **benchmark.py** - Performance testing tool
- **prompt.txt** - Your prompt template (use `{INPUT}` placeholder)
- **input.txt** - Your input data (one line per item)
- **output.jsonl** - Results (one JSON per line)
- **errors.log** - Error log with line numbers

## ⚙️ Key Settings (config.py)

```python
OLLAMA_MODEL = "gemma3:1b"       # Your model
PARALLEL_WORKERS = 5             # Concurrent workers (optimize with benchmark!)
```

## 📈 Progress Display

```
┌─ Progress:  58.82% [10/17] │ Avg Response: 1.85s │ Elapsed: 0:00:18 │ ETA: 0:00:13 ┐
```

Shows:

- **Progress %** - Completion percentage
- **[10/17]** - Current/Total items
- **Avg Response** - Average LLM response time
- **Elapsed** - Time since start
- **ETA** - Estimated time remaining

## 💡 Performance Tips

1. **Run benchmark first**: `python benchmark.py`
2. **Use optimal workers**: Apply benchmark recommendation to config.py
3. **Small models = more workers**: 1b-3b models can handle 10-20 workers
4. **Large models = fewer workers**: 7b+ models work best with 3-10 workers
5. **Monitor your system**: Watch CPU/RAM usage during processing

## ✅ Features

- ✨ **Parallel processing** with configurable workers
- 📊 **Real-time progress** with detailed metrics
- 🎯 **Line preservation** - output line N = input line N
- 🛡️ **Error handling** - JSON parsing errors logged separately
- ⚡ **Performance** - Test different worker counts
- 🔍 **Smart JSON extraction** - Handles extra text around JSON

## 🎯 Your Music Classification Task

Already configured! Your setup:

- **Input**: File paths (one per line)
- **Prompt**: Music metadata extraction
- **Output**: JSON with artist, album, year, track_number, track_name
- **Model**: gemma3:1b (fast and efficient for this task)

Just run: `python main.py`

---

**Need more details?** See USAGE_GUIDE.md or README.md
