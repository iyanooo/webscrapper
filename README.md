# UPS + FedEx Website Finder

A powerful Python tool to discover websites that sell UPS and FedEx accounts and labels, with priority given to websites offering both services together.

## 🎯 Features

- **🔍 Dual Search Engines**: Uses Google Custom Search API and DuckDuckGo
- **📊 Priority-Based Search**: Prioritizes websites selling both UPS and FedEx services
- **🎯 Smart Scoring**: Enhanced scoring system with bonus points for combined services
- **⚡ Real-time Results**: Continuous search with immediate output to text files
- **🛡️ Smart Filtering**: Excludes official UPS and FedEx domains
- **📄 Multiple Output Formats**: Text files with detailed analysis

## 🚀 Quick Start

### 1. Clone the Repository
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
# Copy the template
cp config_template.yaml config.yaml

# Edit config.yaml with your API keys
# - Google API Key: https://console.developers.google.com/
# - Search Engine ID: https://cse.google.com/cse/
```

### 4. Run the Finder
```bash
python ups_finder_continuous.py --output results.txt
```

## 📋 Requirements

- Python 3.7+
- Google Custom Search API key
- Google Custom Search Engine ID
- Internet connection

## 🔧 Configuration

### Google Custom Search Setup

1. **Get API Key**:
   - Go to [Google Cloud Console](https://console.developers.google.com/)
   - Enable Custom Search API
   - Create credentials (API Key)

2. **Create Search Engine**:
   - Visit [Google Custom Search Engine](https://cse.google.com/cse/)
   - Create new search engine
   - Set "Sites to search" to `*` (search entire web)
   - Copy the Search Engine ID

3. **Update Config**:
   ```yaml
   google:
     api_key: "your_actual_api_key"
     search_engine_id: "your_actual_search_engine_id"
   ```

## 🎯 Search Strategy

The finder uses a 4-tier priority system:

### Priority 1: Combined UPS + FedEx Services
- "ups fedex accounts labels for sale"
- "ups fedex shipping accounts marketplace"
- "ups fedex labels wholesale reseller"
- *[10 combined service queries]*

### Priority 2: UPS + FedEx Individual Services
- "ups account fedex account for sale"
- "ups labels fedex labels wholesale"
- *[10 individual service queries]*

### Priority 3: FedEx Specific Services
- "fedex account for sale"
- "buy fedex shipping labels"
- *[20 FedEx-specific queries]*

### Priority 4: UPS Specific Services
- "ups account for sale"
- "buy ups shipping labels"
- *[20 UPS-specific queries]*

## 📊 Scoring System

Results are scored based on:

- **Selling Score**: E-commerce indicators (buy, sell, price, etc.)
- **UPS Score**: UPS-specific keywords
- **FedEx Score**: FedEx-specific keywords
- **Combined Score**: UPS+FedEx together (DOUBLE POINTS!)
- **Total Score**: Sum of all scores

### Example Output:
```
Relevance Score: 15 (Selling: 8, UPS: 3, FedEx: 2, Combined: 2)
```

## 🖥️ Windows VPS Deployment

### 1. Install Python
```powershell
# Download Python from python.org
# Or use chocolatey:
choco install python
```

### 2. Clone and Setup
```powershell
git clone https://github.com/yourusername/ups-fedex-finder.git
cd ups-fedex-finder
pip install -r requirements.txt
```

### 3. Configure
```powershell
copy config_template.yaml config.yaml
# Edit config.yaml with your API keys
```

### 4. Run
```powershell
python ups_finder_continuous.py --output results.txt
```

### 5. Run in Background (Windows)
```powershell
# Using PowerShell
Start-Process python -ArgumentList "ups_finder_continuous.py --output results.txt" -WindowStyle Hidden

# Or using Task Scheduler for automatic startup
```

## 📄 Output Format

Results are saved to text files with detailed information:

```
============================================================
Result #1 - 2025-10-01 17:32:26
============================================================
URL: https://example.com/ups-fedex-services
Title: UPS FedEx Shipping Services
Relevance Score: 15 (Selling: 8, UPS: 3, FedEx: 2, Combined: 2)
Prices Found: $50, $100, $250
Contact Emails: contact@example.com
Phone Numbers: (555) 123-4567
Content Length: 15432 characters
============================================================
```

## ⚙️ Command Line Options

```bash
python ups_finder_continuous.py [OPTIONS]

Options:
  --output TEXT     Output text file (default: ups_results.txt)
  --config TEXT     Configuration file (default: config.yaml)
  --help           Show help message
```

## 🛡️ Legal Notice

This tool is for educational and research purposes only. Always verify the legitimacy of any services before making purchases. Users are responsible for complying with all applicable laws and terms of service.

## 📝 License

MIT License - see LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

For issues and questions:
- Create an issue on GitHub
- Check the documentation
- Review the configuration setup

## 🔄 Updates

The finder continuously searches through all queries and saves results in real-time. Press Ctrl+C to stop and save current results.

---

**Happy Finding! 🎯**