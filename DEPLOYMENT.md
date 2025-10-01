# VPS Deployment Guide

## Quick Setup on VPS

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/ups-fedex-finder.git
cd ups-fedex-finder
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Keys
```bash
cp config_template.yaml config.yaml
nano config.yaml  # Edit with your API keys
```

### 4. Run the Finder
```bash
python ups_finder_continuous.py --output results.txt
```

### 5. Run in Background (Linux)
```bash
# Using nohup
nohup python ups_finder_continuous.py --output results.txt > output.log 2>&1 &

# Using screen
screen -S ups_finder
python ups_finder_continuous.py --output results.txt
# Press Ctrl+A, then D to detach

# Using tmux
tmux new-session -d -s ups_finder 'python ups_finder_continuous.py --output results.txt'
```

### 6. Monitor Results
```bash
# Watch results in real-time
tail -f results.txt

# Check if process is running
ps aux | grep ups_finder_continuous
```

### 7. Stop the Process
```bash
# Find and kill the process
ps aux | grep ups_finder_continuous
kill [PID]

# Or if using screen/tmux
screen -r ups_finder  # then Ctrl+C
tmux attach -t ups_finder  # then Ctrl+C
```

## Configuration

Edit `config.yaml` with your API keys:

```yaml
google:
  api_key: "YOUR_GOOGLE_API_KEY"
  search_engine_id: "YOUR_SEARCH_ENGINE_ID"

duckduckgo:
  enabled: true
  max_results_per_query: 10

search:
  max_results: 50
  delay_between_requests: 1
  timeout: 10
```

## API Setup

1. **Google API Key**: https://console.developers.google.com/
2. **Search Engine ID**: https://cse.google.com/cse/

## Results

Results are saved to the specified output file with detailed information about each website found, including:
- URL and title
- Relevance scores (Selling, UPS, FedEx, Combined)
- Pricing information
- Contact details
- Content analysis
