"""
make_kit.py — the admin builds the public "Subnet kit" folder that bands download from Soulseek.

In:  the scripts, the guides, the logos, the welcome texts in kit/, and the AI model from the
     Hugging Face cache (run classify.py once, so the model is on this computer).
Out: ~/Desktop/Subnet/1 PUBLIC - share this on Soulseek/Subnet kit/ — everything a band needs, offline, with SHA256SUMS.txt.
Why: a band should not need a website or a company to get the tool. The model is in the kit, so
     the band downloads it from a peer, and the fingerprints show that nobody changed a file.
Never: no contact list, email, band.txt or data/out file goes into this folder.

Run: uv run --no-project python kit/make_kit.py
"""

import hashlib
import os
import shutil
import sys
import zipfile

KIT = os.path.expanduser("~/Desktop/Subnet/1 PUBLIC - share this on Soulseek/Subnet kit")  # public, next to the private folder
MODEL_CACHE = os.path.expanduser("~/.cache/huggingface/hub/models--mlx-community--gemma-4-e4b-it-4bit/snapshots")

# Only the scripts a band runs. The study helpers, baseline.py (it uses a paid API) and the plugin stay out.
SCRIPTS = ["settings.py", "band.py", "messages.py", "extract.py", "filter.py", "bodies.py", "prompt.py",
           "classify.py", "colleagues.py", "review_server.py", "review_page.html", "export.py"]
ASSETS = ["banner.txt", "subnet.png", "subnet_banner.png"]
GUIDES = ["BAND_GUIDE.md", "HAVING_ISSUES.md"]


def find_model():
    if not os.path.isdir(MODEL_CACHE) or len(os.listdir(MODEL_CACHE)) == 0:
        sys.exit("The model is not on this computer. Run classify.py once, then run make_kit.py again.")
    return os.path.join(MODEL_CACHE, sorted(os.listdir(MODEL_CACHE))[-1])


def copy_files(names, source_folder, target_folder):
    os.makedirs(target_folder, exist_ok=True)
    for name in names:
        # copy() follows the links in the Hugging Face cache, so the real file is copied.
        shutil.copy(os.path.join(source_folder, name), os.path.join(target_folder, name))


def write_readme():
    with open("assets/banner.txt", encoding="utf-8") as file:
        banner = file.read().rstrip("\n")
    with open("kit/README.txt", encoding="utf-8") as file:
        text = file.read().replace("__BANNER__", banner)
    with open(os.path.join(KIT, "README.txt"), "w", encoding="utf-8") as file:
        file.write(text)


def fingerprint(path):
    # Read in pieces of 1 MB, so the 4 GB model file does not have to fit in memory.
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        piece = file.read(1024 * 1024)
        while piece:
            digest.update(piece)
            piece = file.read(1024 * 1024)
    return digest.hexdigest()


def write_fingerprints():
    lines = []
    for folder, subfolders, files in os.walk(KIT):
        subfolders.sort()
        for name in sorted(files):
            path = os.path.join(folder, name)
            relative = os.path.relpath(path, KIT)
            if relative != "SHA256SUMS.txt" and name != ".DS_Store":
                lines.append(f"{fingerprint(path)}  {relative}\n")
    with open(os.path.join(KIT, "SHA256SUMS.txt"), "w", encoding="utf-8") as file:
        file.writelines(lines)
    return fingerprint(os.path.join(KIT, "SHA256SUMS.txt"))


def write_start_zip():
    # Soulseek loses the "can run" mark of a file, but a zip keeps it. One double-click on the zip gives a
    # run.command that opens with a double-click, so nobody needs Terminal.
    info = zipfile.ZipInfo("run.command")
    info.external_attr = 0o100755 << 16  # a normal file that can run
    with open("run.command", "rb") as file:
        content = file.read()
    with zipfile.ZipFile(os.path.join(KIT, "Start Subnet.zip"), "w") as archive:
        archive.writestr(info, content)


def main():
    model = find_model()
    if os.path.exists(KIT):
        shutil.rmtree(KIT)  # start clean, so no old or private file stays in the folder
    copy_files(SCRIPTS, "scripts", os.path.join(KIT, "scripts"))
    copy_files(ASSETS, "assets", os.path.join(KIT, "assets"))
    copy_files(GUIDES, ".", KIT)
    write_start_zip()
    copy_files(["START_HERE.html"], "kit", KIT)
    copy_files(sorted(os.listdir(model)), model, os.path.join(KIT, "model"))
    shutil.copy("kit/APACHE-2.0.txt", os.path.join(KIT, "model", "LICENSE.txt"))
    write_readme()
    print("Computing fingerprints (the model takes a few seconds)...")
    summary = write_fingerprints()
    print(f"Kit ready in '{KIT}'. Share this folder in Soulseek.")
    print(f"Post this fingerprint of SHA256SUMS.txt in the room, so bands can check it:\n  {summary}")


main()
