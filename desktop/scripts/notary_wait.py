import os
import subprocess
import time

ID = "a0a4f3d8-7f11-43b1-867a-ae0a504c731d"

while True:
    out = subprocess.run([
        "xcrun", "notarytool", "log", ID,
        "--apple-id", os.environ["NOTARY_APPLE_ID"],
        "--team-id", os.environ["NOTARY_TEAM_ID"],
        "--password", os.environ["NOTARY_APP_SPECIFIC_PW"]
    ], capture_output=True, text=True)
    print(out.stdout)

    if "Accepted" in out.stdout:
        subprocess.run(["xcrun", "stapler", "staple", "dist/PromptOrchestrator.dmg"], check=True)
        subprocess.run(["spctl", "--assess", "dist/PromptOrchestrator.dmg"], check=True)
        subprocess.run(["xcrun", "stapler", "validate", "dist/PromptOrchestrator.dmg"], check=True)
        break

    if "Invalid" in out.stdout:
        break

    time.sleep(300)
