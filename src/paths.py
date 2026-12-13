import os
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(REPO, "build")
REF = os.path.join(REPO, "ref")
SRC = os.path.join(REPO, "src")
os.makedirs(BUILD, exist_ok=True)
