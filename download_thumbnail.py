import os
import time
import pandas as pd
from tqdm import tqdm
from config.getThumbnails import getThumbnails   
import os
from datetime import datetime
import json


# =========================
# CONFIG
# =========================
INPUT_FILE = "test_run.xlsx"
SAVE_FOLDER = "UL_PH"
MAX_RETRY = 3



def load_data(file_path):
    if file_path.lower().endswith(".csv"):
        df = pd.read_csv(file_path, skiprows=4)
    else:
        df = pd.read_excel(file_path, skiprows=4)

    return df


def safe_download(extractor, url, max_retry=3):
    for attempt in range(max_retry):
        try:
            result = extractor.download_thumbnail(url, SAVE_FOLDER)

            if result["success"]:
                return result

            raise Exception(result.get("error", "Unknown error"))

        except Exception as e:
            if attempt < max_retry - 1:
                time.sleep(3)
                return {
                    "success": False,
                    "error": str(e),
                    "url": url
                }

def convert_facebook_reels(row):
    url = row.get("Link", "")
    profile_id = row.get("Profile Id", "")
    message_id= row.get("Message-ID", "")

    if pd.isna(url):
        return url

    url = str(url).strip()

    if "facebook.com" in url and "reel" in url:
        try:
            parts = message_id.split("_")
            post_id = parts[-1] if parts[-1] else parts[-2]

            if profile_id and post_id:
                return f"https://www.facebook.com/{profile_id}/posts/{post_id}"
        except Exception:
            return url

    return url

def main():
    os.makedirs(SAVE_FOLDER, exist_ok=True)

    df = load_data(INPUT_FILE)
    df["Link"] = df.apply(convert_facebook_reels, axis=1)

    if "Link" not in df.columns:
        raise ValueError("Column 'Link' not found in file")

    extractor = getThumbnails(
        fpk_access_token=os.getenv("FPK_Token"),timeout=10)

    results = []

    for url in tqdm(df["Link"].dropna(), desc="Downloading thumbnails"):
        url = str(url).strip()

        filename = extractor._generate_filename(url)

        if filename:
            filepath = os.path.join(SAVE_FOLDER, filename)
            if os.path.exists(filepath):
                results.append({
                    "url": url,
                    "status": "skipped",
                    "file": filepath
                })
                continue
            
        result = safe_download(extractor, url, MAX_RETRY)

        if result["success"]:
            results.append({
                "url": url,
                "status": "downloaded",
                "file": result["saved_to"]
            })
        else:
            results.append({
                "url": url,
                "status": "failed",
                "error": result.get("error")
            })

    os.makedirs("logs", exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"logs/log_{timestamp}.txt"

    with open(log_file, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"\nLog saved: {log_file}")


if __name__ == "__main__":
    main()