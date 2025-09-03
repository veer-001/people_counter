import json
import os
from datetime import datetime
from config import Config

def ensure_data_dir():
    """Create data directory if it doesn't exist"""
    if not os.path.exists(Config.DATA_DIR):
        os.makedirs(Config.DATA_DIR)

def load_history():
    """Load history from JSON file with error handling"""
    ensure_data_dir()
    
    if not os.path.exists(Config.HISTORY_FILE) or os.path.getsize(Config.HISTORY_FILE) == 0:
        return {"total_count": 0, "visits": []}
    
    try:
        with open(Config.HISTORY_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {"total_count": 0, "visits": []}

def save_history(data):
    """Save history to JSON file"""
    ensure_data_dir()
    with open(Config.HISTORY_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def update_history(count):
    """Update history with current count"""
    history = load_history()
    

    if "total_count" not in history:
        history["total_count"] = 0
    if "visits" not in history:
        history["visits"] = []
    
 
    history["total_count"] = max(history["total_count"], count)
    history["visits"].append({
        "timestamp": datetime.now().isoformat(),
        "count": count
    })
    history["visits"] = history["visits"][-100:]
    
    save_history(history)