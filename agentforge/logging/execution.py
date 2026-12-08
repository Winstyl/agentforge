import time
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path
import json

class ExecutionLog(BaseModel):
    agent_name: str
    task: str
    provider: str
    model: str
    start_time: str
    duration: float
    success: bool
    error_details: Optional[str] = None

class Logger:
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

    def log_execution(self, log_entry: ExecutionLog):
        filename = f"execution_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(self.log_dir / filename, 'w') as f:
            f.write(log_entry.model_dump_json(indent=2))

    def get_history(self) -> List[Dict[str, Any]]:
        history = []
        for log_file in self.log_dir.glob("*.json"):
            try:
                with open(log_file, 'r') as f:
                    history.append(json.load(f))
            except Exception:
                continue
        return sorted(history, key=lambda x: x['start_time'], reverse=True)

from pydantic import BaseModel
