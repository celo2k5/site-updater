# Website Auto-Updater

A Python script that automatically monitors websites for changes and generates detailed diff reports highlighting what has changed.

## Features

- **Automatic Change Detection**: Monitors websites and detects when content changes
- **HTML Diff Reports**: Generates visual side-by-side comparisons showing additions, deletions, and modifications
- **Configurable Monitoring**: Support for multiple websites with custom headers and settings
- **Content Backup**: Automatically saves previous versions for comparison
- **Logging**: Comprehensive logging with both file and console output
- **Hash-based Detection**: Efficient content comparison using SHA-256 hashes

## Installation

1. Clone or download this project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

Edit `config.json` to add your websites:

```json
{
  "websites": [
    {
      "url": "https://example.com",
      "headers": {
        "User-Agent": "Website-Updater/1.0"
      }
    }
  ],
  "output_dir": "reports",
  "backup_dir": "backups",
  "check_interval": 3600
}
```

### Configuration Options

- `websites`: Array of website objects to monitor
  - `url`: Website URL to monitor
  - `headers`: Optional HTTP headers (useful for authentication or user-agent)
- `output_dir`: Directory where diff reports are saved
- `backup_dir`: Directory where previous content is stored
- `check_interval`: Time between checks in seconds (for scheduled runs)

## Usage

### Basic Usage

Run the script to check all configured websites:

```bash
python site_updater.py
```

### Create Sample Configuration

Generate a sample configuration file:

```bash
python site_updater.py --init
```

### Custom Configuration File

Use a different configuration file:

```bash
python site_updater.py --config my_config.json
```

## Output

The script creates several directories and files:

- `reports/`: HTML diff reports showing changes (timestamped)
- `backups/`: Previous versions of website content
- `hashes/`: Content hashes for efficient comparison
- `site_updater.log`: Detailed log file

### Diff Reports

When changes are detected, an HTML report is generated showing:
- **Green highlights**: Added content
- **Red highlights**: Removed content  
- **Yellow highlights**: Modified content
- Line-by-line comparison with context

## Example Workflow

1. **First Run**: The script fetches current content and stores it as baseline
2. **Subsequent Runs**: Compares current content with stored baseline
3. **Changes Detected**: Generates HTML diff report and updates baseline
4. **No Changes**: Logs that no changes were found

## Automation

### Cron Job (Linux/Mac)

Add to crontab to run every hour:
```bash
0 * * * * cd /path/to/siteupdater && python site_updater.py
```

### Task Scheduler (Windows)

Create a scheduled task to run `python site_updater.py` at your desired interval.

## Error Handling

The script includes comprehensive error handling for:
- Network connectivity issues
- Invalid URLs
- File system permissions
- Malformed configuration files

## Logging

Logs are written to both:
- Console output (real-time feedback)
- `site_updater.log` file (persistent record)

Log levels include:
- INFO: Normal operation and change detection
- WARNING: Non-critical issues (missing config, etc.)
- ERROR: Critical failures (network issues, etc.)

## Requirements

- Python 3.6+
- requests library (see requirements.txt)

## License

MIT License - feel free to use and modify for your needs.
