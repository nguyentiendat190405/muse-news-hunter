#!/usr/bin/env python3
"""create_script.py — helpers for news scripts (word count + duration estimate).
Real duration is always checked against the TTS mp3 (ffprobe); estimate is
~150 words/min Vietnamese at speed 90. If mp3 > 59s, CUT WORDS — never speed > 100.
Usage: python3 scripts/create_script.py --text-file X [--max-words 150]
"""
import argparse, re

WPM = 150

def count_words(text):
    return len(re.findall(r"\S+", text))

def estimate_seconds(text):
    return count_words(text) / WPM * 60

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text-file", required=True)
    ap.add_argument("--max-words", type=int, default=150)
    args = ap.parse_args()
    text = open(args.text_file, encoding="utf-8").read().strip()
    n = count_words(text)
    print(f"words={n} est_duration={estimate_seconds(text):.1f}s (target 35-59s, max-words={args.max_words})")
    if n > args.max_words:
        print(f"OVER: cut at least {n - args.max_words} words, do not raise TTS speed above 100.")

if __name__ == "__main__":
    main()
