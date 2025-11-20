#!/usr/bin/env python3
"""
快速、稳健的超大文件 MD5 计算脚本。

用法:
    python md5_large.py /path/to/large.file --chunk 16777216

可选依赖:
    pip install tqdm
"""
import argparse
import hashlib
import os
import time
import sys

def human_size(n):
    for unit in ['B','KB','MB','GB','TB']:
        if n < 1024.0:
            return f"{n:3.2f}{unit}"
        n /= 1024.0
    return f"{n:.2f}PB"

def md5_file(path, chunk_size=16*1024*1024, show_progress=True):
    file_size = os.path.getsize(path)
    h = hashlib.md5()
    t0 = time.time()
    read = 0

    use_tqdm = False
    if show_progress:
        try:
            from tqdm import tqdm
            pbar = tqdm(total=file_size, unit='B', unit_scale=True, desc='MD5', ncols=80)
            use_tqdm = True
        except Exception:
            use_tqdm = False

    with open(path, 'rb') as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
            read += len(chunk)
            if use_tqdm:
                pbar.update(len(chunk))
            elif show_progress:
                # simple text progress (updates every ~1s)
                now = time.time()
                # print percentage occasionally
                pct = read / file_size * 100 if file_size else 0
                sys.stdout.write(f"\rRead {human_size(read)}/{human_size(file_size)} ({pct:5.2f}%)")
                sys.stdout.flush()
    if use_tqdm:
        pbar.close()
    elif show_progress:
        sys.stdout.write("\n")

    t1 = time.time()
    elapsed = t1 - t0
    speed = file_size / elapsed if elapsed > 0 else 0
    return h.hexdigest(), elapsed, speed

def main():
    p = argparse.ArgumentParser(description="Compute MD5 of very large file")
    p.add_argument("file", help="Path to file")
    p.add_argument("--chunk", type=int, default=16*1024*1024,
                   help="Chunk size in bytes (default 16MB). Try 8MB/16MB/32MB for best results.")
    p.add_argument("--no-progress", action="store_true", help="Disable progress display")
    args = p.parse_args()

    path = args.file
    if not os.path.isfile(path):
        print("File not found:", path)
        return

    md5, elapsed, speed = md5_file(path, chunk_size=args.chunk, show_progress=not args.no_progress)
    print(f"MD5: {md5}")
    print(f"Size: {human_size(os.path.getsize(path))}")
    print(f"Time: {elapsed:.2f} s, Throughput: {human_size(speed)}/s")

if __name__ == "__main__":
    main()
