import json
import os
import sys

transcript_path = r"C:\Users\soham_aabvptv\.gemini\antigravity\brain\ba0cb926-09c1-4337-a629-9b91dbc44b75\.system_generated\logs\transcript_full.jsonl"

stream_handler_found = False
detector_found = False

try:
    with open(transcript_path, 'r', encoding='utf-8') as f:
        for line in f:
            data = json.loads(line)
            if data.get("type") == "TOOL_RESPONSE" and data.get("source") == "SYSTEM":
                content = data.get("content", "")
                
                # Check for stream_handler
                if not stream_handler_found and "File Path: `file:///c:/Users/soham_aabvptv/Desktop/MegaProject/camera/stream_handler.py`" in content:
                    print("--- ORIGINAL stream_handler.py ---")
                    lines = content.split("The following code has been modified")[1].split("The above content shows the entire")[0].strip().split('\n')
                    for l in lines:
                        if l.strip():
                            # Remove "1: " prefix
                            parts = l.split(": ", 1)
                            if len(parts) == 2:
                                print(parts[1])
                    print("--- END stream_handler.py ---")
                    stream_handler_found = True
                    
                # Check for detector.py
                if not detector_found and "File Path: `file:///c:/Users/soham_aabvptv/Desktop/MegaProject/vision/detector.py`" in content:
                    print("--- ORIGINAL detector.py ---")
                    lines = content.split("The following code has been modified")[1].split("The above content shows the entire")[0].strip().split('\n')
                    for l in lines:
                        if l.strip():
                            parts = l.split(": ", 1)
                            if len(parts) == 2:
                                print(parts[1])
                    print("--- END detector.py ---")
                    detector_found = True
                    
            if stream_handler_found and detector_found:
                break
except Exception as e:
    print(f"Error: {e}")
