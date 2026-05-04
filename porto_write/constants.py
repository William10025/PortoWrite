import os

APP_NAME = "PortoWrite"
APP_VERSION = "0.3.0-beta"

# Edition controls feature availability. Values: "free" | "pro" | "commercial"
# Enforcement is not yet implemented — beta ships with all features unlocked.
APP_EDITION = "pro"

_config_dir = os.path.join(os.path.expanduser("~"), ".portowrite")
os.makedirs(_config_dir, exist_ok=True)

SETTINGS_FILE = os.path.join(_config_dir, "settings.json")
LICENCE_FILE  = os.path.join(_config_dir, "licence.json")
USER_DICT_FILE = os.path.join(_config_dir, "user_dict.txt")
_base_dir = os.path.dirname(os.path.dirname(__file__))
LOG_FILE_DETAILED = os.path.join(_base_dir, "portowrite_debug.log")
LOG_FILE_LIGHT = os.path.join(_base_dir, "portowrite.log")

DICTIONARIES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dictionaries")

PROJECTS_DIR = os.path.join(os.path.expanduser("~"), "PortoWrite", "Projects")
os.makedirs(PROJECTS_DIR, exist_ok=True)

DEFAULT_FONT = "Georgia"
DEFAULT_FONT_SIZE = 12
DEFAULT_LOG_LEVEL = "light"
DEFAULT_MAX_BACKUPS = 10

KINDLE_FONTS = [
    "Bookerly", 
    "Caecilia", 
    "Helvetica", 
    "Georgia", 
    "Times New Roman", 
    "Arial", 
    "Courier", 
    "Courier New", 
    "Trebuchet MS", 
    "Vollkorn", 
    "Amazon Ember"
]

SUPPORTED_EXTENSIONS = {
    ".epub": "ePub Document",
    ".md":   "Markdown Document",
    ".docx": "Word Document",
}

# Custom QTextFormat property for storing style names
STYLE_NAME_PROPERTY = 0x1001
DROP_CAP_PROPERTY = 0x20001
