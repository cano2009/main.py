#!/usr/bin/env python3
"""
Find who you follow on Instagram who does NOT follow you back.

How to use:
  1. Download your data from Instagram:
       Settings -> Accounts Center -> Your information and permissions
       -> Download your information -> Some of your information
       -> "Followers and following" -> Format: JSON -> Request.
     Instagram emails you a zip. Unzip it.
  2. Find these two files inside (names may vary slightly):
       followers_1.json   (sometimes followers.json)
       following.json
  3. Run:
       python3 non_followers.py followers_1.json following.json
     Outputs:
       non_followers.csv   -- username + profile link, open in a spreadsheet
       non_followers.txt   -- plain list of profile links

This script only READS your files. It does not log in or unfollow anyone.
You do the unfollowing yourself in the Instagram app.
"""

import csv
import json
import sys
from pathlib import Path


def extract_usernames(data):
    """Pull the set of usernames out of an Instagram export file.

    Handles both shapes Instagram uses:
      - followers: a top-level list of entries
      - following: a dict with key 'relationships_following' holding the list
    Each entry has a 'string_list_data' list whose items carry 'value'
    (the username) and 'href' (the profile URL).
    """
    if isinstance(data, dict):
        # following.json wraps the list under this key; fall back to any list value.
        entries = data.get("relationships_following")
        if entries is None:
            for value in data.values():
                if isinstance(value, list):
                    entries = value
                    break
        entries = entries or []
    else:
        entries = data  # followers file is already a list

    users = {}
    for entry in entries:
        for item in entry.get("string_list_data", []):
            name = item.get("value")
            if name:
                users[name] = item.get("href") or f"https://www.instagram.com/{name}"
    return users


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 non_followers.py <followers.json> <following.json>")
        sys.exit(1)

    followers_path, following_path = sys.argv[1], sys.argv[2]

    followers = extract_usernames(load(followers_path))
    following = extract_usernames(load(following_path))

    # People you follow but who are NOT in your followers.
    not_following_back = {
        name: url for name, url in following.items() if name not in followers
    }

    ordered = sorted(not_following_back.items(), key=lambda kv: kv[0].lower())

    out_dir = Path(followers_path).resolve().parent
    csv_path = out_dir / "non_followers.csv"
    txt_path = out_dir / "non_followers.txt"

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["username", "profile_url"])
        for name, url in ordered:
            writer.writerow([name, url])

    with open(txt_path, "w", encoding="utf-8") as f:
        for _, url in ordered:
            f.write(url + "\n")

    print(f"You follow:            {len(following)}")
    print(f"Followers:             {len(followers)}")
    print(f"Don't follow you back: {len(ordered)}")
    print()
    print(f"Wrote {csv_path}")
    print(f"Wrote {txt_path}")


if __name__ == "__main__":
    main()
