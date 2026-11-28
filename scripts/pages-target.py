"""Select an explicitly supported Pages mount without changing authored config."""
import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlsplit


def target(url):
    parsed = urlsplit(url)
    targets = {
        ("sluglang.github.io", "/ssg"): "site-github.toml",
        ("ssg.sluglang.org", ""): "site.toml",
    }
    key = (parsed.netloc, parsed.path.rstrip("/"))
    if (parsed.scheme not in ("http", "https") or key not in targets
            or parsed.query or parsed.fragment or url != parsed.geturl()
            or parsed.path not in (key[1], key[1] + "/")):
        raise ValueError("Pages must use https://sluglang.github.io/ssg/ or https://ssg.sluglang.org/")
    return {"config": targets[key], "base_path": key[1],
            "canonical": "https://" + key[0] + key[1] + "/"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    args = parser.parse_args()
    try:
        selected = target(args.url)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(selected, sort_keys=True))
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with Path(output).open("a") as stream:
            for key, value in sorted(selected.items()):
                stream.write(f"{key}={value}\n")
