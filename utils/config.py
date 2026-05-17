import os
import sys
import json

def get_base_path():
    """
    Returns the absolute path to the directory containing the main executable or script.
    Ensures relative pathing works whether running from source or as a compiled .exe.
    """
    if getattr(sys, 'frozen', False):
        # Running as a compiled executable (e.g., via PyInstaller)
        return os.path.dirname(sys.executable)
    else:
        # Running in a standard Python development environment
        # Assuming config.py is in a 'utils' folder, we go up one level to the root project dir
        current_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.dirname(current_dir)

class SettingsHandler:
    def __init__(self, filename="settings.json"):
        self.filepath = os.path.join(get_base_path(), filename)
        self.settings = {}
        self.load()

    def load(self):
        """Loads settings from the JSON file if it exists."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    self.settings = json.load(f)
            except Exception as e:
                print(f"Error loading settings: {e}")
                self.settings = {}
        else:
            self.settings = {}

    def get(self, key, default=None):
        return self.settings.get(key, default)

    def set(self, key, value):
        self.settings[key] = value
        self.save()

    def save(self):
        """Saves current settings to the JSON file."""
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=4)
        except Exception as e:
            print(f"Error saving settings: {e}")
