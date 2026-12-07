import json
from pathlib import Path
from main import app
Path(__file__).with_name('openapi.json').write_text(json.dumps(app.openapi(),ensure_ascii=False,indent=2),encoding='utf-8')
