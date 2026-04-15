from config.getThumbnails import getThumbnails   


extractor = getThumbnails(
    fpk_access_token="59ixRLdFpAErsT2zgcVO"  # optional
)

test_urls = [
    "https://www.facebook.com/reel/2049249135642963/"]


for url in test_urls:
    print(f"\nProcessing: {url}")

    result = extractor.download_thumbnail(url)

    if result["success"]:
        print("✅ Downloaded:", result["saved_to"])
    else:
        print("❌ Error:", result["error"])