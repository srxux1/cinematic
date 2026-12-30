import os
import re

gradle_path = "android/app/build.gradle"
run_number = int(os.environ.get("GITHUB_RUN_NUMBER", "1"))
version_name = os.environ.get("APP_VERSION_NAME", f"1.0.{run_number}")

with open(gradle_path, "r", encoding="utf-8") as f:
    text = f.read()

text = re.sub(r"versionCode\s+\d+", f"versionCode {run_number}", text, count=1)
text = re.sub(r'versionName\s+"[^"]+"', f'versionName "{version_name}"', text, count=1)

if "signingConfigs {" not in text and "buildTypes {" in text:
    signing_block = """    signingConfigs {
        release {
            if (System.getenv("KEYSTORE_PATH")) {
                storeFile file(System.getenv("KEYSTORE_PATH"))
                storePassword System.getenv("KEYSTORE_PASSWORD")
                keyAlias System.getenv("KEY_ALIAS")
                keyPassword System.getenv("KEY_PASSWORD")
            }
        }
    }

    buildTypes {"""
    text = text.replace("    buildTypes {", signing_block, 1)
    text = re.sub(
        r"(release\s*\{)",
        r'\1\n            if (System.getenv("KEYSTORE_PATH")) {\n                signingConfig signingConfigs.release\n            }',
        text,
        count=1,
    )

with open(gradle_path, "w", encoding="utf-8") as f:
    f.write(text)

print(f"Updated build.gradle -> versionCode={run_number}, versionName={version_name}")
