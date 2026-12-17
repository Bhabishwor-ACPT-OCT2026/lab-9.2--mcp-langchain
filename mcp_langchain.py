import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
print("OPENAI_API_KEY loaded:", bool(api_key))

sandbox_path = Path("sandbox_docs").resolve()
print("Sandbox path exists:", sandbox_path.exists())
print("Sandbox absolute path:", sandbox_path)