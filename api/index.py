from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import yaml

# Load .env file
load_dotenv()

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Default configuration
DEFAULTS = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000",
}


def to_bool(value):
    return str(value).strip().lower() in (
        "true",
        "1",
        "yes",
        "on",
    )


def coerce(key, value):
    if key in ("port", "workers"):
        return int(value)
    elif key == "debug":
        return to_bool(value)
    return str(value)


def load_yaml_config():
    if not os.path.exists("config.development.yaml"):
        return {}

    with open("config.development.yaml", "r") as f:
        data = yaml.safe_load(f) or {}

    cfg = {}
    for k, v in data.items():
        cfg[k] = coerce(k, v)

    return cfg


def load_dotenv_config():
    cfg = {}

    mapping = {
        "APP_PORT": "port",
        "APP_DEBUG": "debug",
        "APP_LOG_LEVEL": "log_level",
        "APP_API_KEY": "api_key",
        "NUM_WORKERS": "workers",
    }

    for env_key, cfg_key in mapping.items():
        value = os.getenv(env_key)
        if value is not None:
            cfg[cfg_key] = coerce(cfg_key, value)

    return cfg


def load_os_env_config():
    cfg = {}

    mapping = {
        "APP_PORT": "port",
        "APP_WORKERS": "workers",
        "APP_DEBUG": "debug",
        "APP_LOG_LEVEL": "log_level",
        "APP_API_KEY": "api_key",
    }

    for env_key, cfg_key in mapping.items():
        value = os.environ.get(env_key)
        if value is not None:
            cfg[cfg_key] = coerce(cfg_key, value)

    return cfg


@app.get("/")
def home():
    return {"message": "FastAPI Config Service is running"}


@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):
    config = DEFAULTS.copy()

    # YAML
    config.update(load_yaml_config())

    # .env
    config.update(load_dotenv_config())

    # OS environment variables
    config.update(load_os_env_config())

    # Query parameter overrides
    for item in set:
        if "=" in item:
            key, value = item.split("=", 1)
            config[key] = coerce(key, value)

    # Mask secret
    config["api_key"] = "****"

    return config