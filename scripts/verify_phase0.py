"""Verify Phase 0 artifacts only; no dependencies, network, or model calls."""
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DIRECTORIES = (
    'app/api', 'app/services', 'app/schemas', 'app/utils',
    'frontend/css', 'frontend/js', 'frontend/assets', 'data', 'prompts',
    'workflows', 'scripts', 'outputs', 'tests', 'docs/screenshots',
    'docs/prompt_experiments',
)
FILES = (
    'AGENTS.md', 'README.md', 'requirements.txt', '.env.example', '.gitignore',
    'docs/PROJECT_SPEC.md', 'docs/ARCHITECTURE.md', 'docs/DESIGN_GUIDELINES.md',
    'docs/DEVELOPMENT_LOG.md', 'docs/AI_USAGE_LOG.md', 'docs/TEST_REPORT.md',
    'docs/PROGRESS.md', 'docs/ENVIRONMENT.md', 'docs/SKILLS_AUDIT.md',
    'docs/EVIDENCE_GUIDE.md', 'docs/PHASE0_PLAN.md', 'docs/commands.txt',
)


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args],
                          capture_output=True, text=True)


def main():
    checks = []

    def record(name, ok, detail='', blocked=False):
        checks.append({'check': name, 'status': 'blocked' if blocked else
                       ('passed' if ok else 'failed'), 'detail': detail})

    for name in DIRECTORIES:
        record('directory:' + name, (ROOT / name).is_dir())
    for name in FILES:
        path = ROOT / name
        record('file:' + name, path.is_file() and path.stat().st_size > 0)
        if path.is_file():
            try:
                content = path.read_text(encoding='utf-8-sig')
                record('utf8:' + name, '\ufffd' not in content)
            except UnicodeError as error:
                record('utf8:' + name, False, str(error))

    env = (ROOT / '.env.example').read_text(encoding='utf-8')
    values = [line.split('=', 1)[1].strip() for line in env.splitlines()
              if line.strip() and not line.lstrip().startswith('#')]
    record('blank external configuration', bool(values) and not any(values))
    record('no future application implementation',
           not (ROOT / 'app/main.py').exists()
           and not (ROOT / 'frontend/index.html').exists())
    spec = (ROOT / 'docs/PROJECT_SPEC.md').read_text(encoding='utf-8')
    for token in ['FastAPI', 'Vanilla JavaScript', 'Pydantic', 'JSON', 'iAI',
                  'GPT', 'ComfyUI', 'SDXL', 'Playwright', 'RTX 4060']:
        record('spec technology:' + token, token in spec)

    repo = git('rev-parse', '--show-toplevel')
    record('git repository at workspace root',
           repo.returncode == 0 and Path(repo.stdout.strip()).resolve() == ROOT,
           repo.stderr.strip(), blocked=repo.returncode != 0)
    # --no-index tests patterns even when the managed environment blocks git init.
    for name in ['.env', '.env.production', '.venv/x', 'node_modules/x',
                 'outputs/private.json', 'model.safetensors',
                 'docs/evidence_private/secret.txt', 'private.key']:
        result = git('check-ignore', '--no-index', name)
        record('ignored:' + name, result.returncode == 0, result.stderr.strip(),
               blocked=repo.returncode != 0)
    for name in ['.env.example', 'docs/PROJECT_SPEC.md', 'outputs/.gitkeep']:
        result = git('check-ignore', '--no-index', name)
        record('trackable:' + name, result.returncode == 1, result.stderr.strip(),
               blocked=repo.returncode != 0)

    failed = sum(item['status'] == 'failed' for item in checks)
    blocked = sum(item['status'] == 'blocked' for item in checks)
    print(json.dumps({'checks': checks, 'total': len(checks),
                      'passed': len(checks) - failed - blocked,
                      'failed': failed, 'blocked': blocked},
                     ensure_ascii=True, indent=2))
    return 1 if failed or blocked else 0


if __name__ == '__main__':
    sys.exit(main())
