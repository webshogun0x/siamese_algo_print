"""
Logger Module
Handles recording of access events and system logs.
"""

import os
import psutil
from datetime import datetime
from config import LOGS_DIR

class Logger:
    @staticmethod
    def log_access(user, score, mse, inference_time, result, comment=""):
        """
        Log an access attempt in a pipe-separated format.
        User | Timestamp | Sim% | MSE | Inf(s) | Mem(MB) | Comment | Result
        """
        LOGS_DIR.mkdir(exist_ok=True)
        today_str = datetime.now().strftime("%Y_%m_%d")
        log_file = LOGS_DIR / f"access_log_{today_str}.txt"
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        memory_used = round(psutil.Process(os.getpid()).memory_info().rss / (1024 ** 2), 2)
        
        log_entry = (
            f"{user} | {timestamp} | {score:.2f} | {mse:.4f} | "
            f"{inference_time:.4f} | {memory_used} | {comment} | {result}\n"
        )
        
        with open(log_file, "a") as f:
            f.write(log_entry)
            
    @staticmethod
    def log_system(level, message):
        """Standard system log"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_file = LOGS_DIR / "system.log"
        with open(log_file, "a") as f:
            f.write(f"[{timestamp}] {level}: {message}\n")
