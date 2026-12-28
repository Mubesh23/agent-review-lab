"""Verify local dependencies before spending inference budget."""
import os, shutil, subprocess
def preflight():
    missing = [item for item in ('docker','codex','curl') if not shutil.which(item)]
    missing += [item for item in ('PILOT_MODEL','PILOT_IMAGE') if not os.getenv(item)]
    if missing:
        raise SystemExit('Missing: ' + ', '.join(missing))
    subprocess.run(['codex','login','status'],check=True,timeout=15)
    image = os.environ['PILOT_IMAGE']
    if not ('@sha256:' in image or image.startswith('sha256:')):
        raise SystemExit('Pin PILOT_IMAGE by digest or Docker image ID')
    from runner import isolated
    if isolated('def run(x): return x',42) != [True,42]:
        raise SystemExit('Container smoke test failed')
    print('Prerequisites checked. No model calls made.')
if __name__ == '__main__':
    preflight()
