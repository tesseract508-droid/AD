"""
Terminal 24-bit true-color Video-to-ASCII player with foreground segmentation.

Uses OpenCV (cv2) + NumPy + Pillow for decoding, foreground isolation, and
aspect-ratio-preserving rendering on a pure black terminal background.

Segmentation order:
  1. Cached mask file (<video_stem>_mask.npz) if already generated.
  2. rembg (if installed) when building the cache (--backend rembg or auto).
  3. Clean OpenCV fallback: MOG2 background subtraction + morphological cleanup
     (plus automatic border-color/luminance separation for bright backgrounds
     so static silhouettes stay crisp and intact).

Standalone usage:
    python video_to_ascii.py finale.mp4
    python video_to_ascii.py finale.mp4 --no-bg-remove
    python video_to_ascii.py finale.mp4 --build-cache
    python video_to_ascii.py finale.mp4 --mode blocks --loop
"""

import argparse
import os
import sys
import time

# Enable ANSI escape sequences on Windows consoles
if os.name == "nt":
    os.system("")

RESET = "\033[0m"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
CLEAR = "\033[2J\033[H"
HOME = "\033[H"

# Dark -> bright ASCII density ramp (space kept only for masked-out background)
DEFAULT_CHARSET = ".:-=+*#%@█"

# Typical terminal character cell height-to-width ratio
CHAR_ASPECT = 2.0

# Compact cache mask width (height preserves video aspect ratio)
CACHE_MASK_WIDTH = 160


def _import_media_libs():
    try:
        import cv2
        import numpy as np
        from PIL import Image
    except ImportError as exc:
        print(
            f"[Warning] Missing video dependency ({exc.name}). "
            "Install with: python -m pip install opencv-python pillow numpy"
        )
        return None, None, None
    return cv2, np, Image


def _try_import_rembg():
    try:
        from rembg import new_session, remove

        return remove, new_session
    except ImportError:
        return None, None


def get_terminal_size():
    try:
        size = os.get_terminal_size()
        return max(20, size.columns), max(10, size.lines)
    except OSError:
        return 100, 30


def compute_fit_size(src_w, src_h, term_w, term_h, mode="ascii"):
    """
    Compute (cols, rows) that fit inside (term_w, term_h) while preserving
    the source video's visual aspect ratio in character cells.
    """
    if src_w <= 0 or src_h <= 0:
        return term_w, term_h

    avail_h = max(4, term_h - 1)
    avail_w = max(8, term_w)

    if mode == "blocks":
        effective_pixel_rows = avail_h * 2
        scale = min(avail_w / src_w, effective_pixel_rows / src_h)
        out_w = max(1, min(avail_w, int(round(src_w * scale))))
        out_h = max(2, min(effective_pixel_rows, int(round(src_h * scale))))
        if out_h % 2 == 1:
            out_h = max(2, out_h - 1)
        return out_w, out_h

    target_ratio = (src_w / src_h) * CHAR_ASPECT
    if avail_w / avail_h > target_ratio:
        out_h = avail_h
        out_w = max(1, int(round(out_h * target_ratio)))
    else:
        out_w = avail_w
        out_h = max(1, int(round(out_w / target_ratio)))

    return min(avail_w, out_w), min(avail_h, out_h)


def _get_cache_path(video_path):
    stem, _ = os.path.splitext(video_path)
    return f"{stem}_mask.npz"


def _compute_opencv_mask(frame_bgr, bg_subtractor, cv2, np, morph_kernel):
    """
    Compute a clean uint8 foreground mask (0 or 255) using OpenCV MOG2
    combined with border-color background separation and morphological cleanup.
    """
    # 1. Motion mask from MOG2
    mog_mask = bg_subtractor.apply(frame_bgr)
    _, mog_mask = cv2.threshold(mog_mask, 127, 255, cv2.THRESH_BINARY)

    # 2. Border-color distance mask (handles uniform/bright studio backgrounds
    #    where parts of the couple stand still between frames)
    lab = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    h, w = lab.shape[:2]
    band = max(4, min(h, w) // 20)
    border_pixels = np.concatenate(
        [
            lab[:band, :].reshape(-1, 3),
            lab[-band:, :].reshape(-1, 3),
            lab[:, :band].reshape(-1, 3),
            lab[:, -band:].reshape(-1, 3),
        ],
        axis=0,
    )
    bg_color = np.median(border_pixels, axis=0)
    bg_std = np.std(border_pixels[:, 0])

    # Only use color separation when the border looks reasonably uniform/bright
    if bg_std < 55.0:
        dist = np.linalg.norm(lab - bg_color, axis=2)
        thresh = max(36.0, min(58.0, bg_std * 1.15))
        color_mask = (dist > thresh).astype(np.uint8) * 255
        mask = cv2.bitwise_or(mog_mask, color_mask)
    else:
        mask = mog_mask

    # 3. Morphological cleanup to remove noise speckles and fill small holes
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, morph_kernel, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, morph_kernel, iterations=2)
    mask = cv2.GaussianBlur(mask, (5, 5), 0)
    _, mask = cv2.threshold(mask, 110, 255, cv2.THRESH_BINARY)
    return mask


def build_mask_cache(video_path, backend="auto", verbose=True):
    """
    Precompute foreground segmentation masks into <video_stem>_mask.npz.
    Uses rembg when installed and requested/auto; otherwise falls back cleanly
    to OpenCV MOG2 + border-color cleanup.
    """
    cv2, np, Image = _import_media_libs()
    if cv2 is None:
        return None

    remove_fn, new_session_fn = (None, None)
    use_rembg = False
    if backend in ("auto", "rembg"):
        remove_fn, new_session_fn = _try_import_rembg()
        if remove_fn is not None:
            use_rembg = True
        elif backend == "rembg" and verbose:
            print("[Warning] rembg is not installed; falling back to OpenCV MOG2.")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        if verbose:
            print(f"[Warning] Could not open video for masking: {video_path}")
        return None

    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0
    if src_w <= 0 or src_h <= 0:
        cap.release()
        return None

    mask_w = min(CACHE_MASK_WIDTH, src_w)
    mask_h = max(2, int(round(src_h * (mask_w / src_w))))

    if verbose:
        mode_name = "rembg" if use_rembg else "OpenCV MOG2 + border cleanup"
        print(f"Building foreground mask cache ({mode_name}) -> {os.path.basename(_get_cache_path(video_path))} ...")

    session = None
    if use_rembg:
        try:
            session = new_session_fn("u2netp")
        except Exception:
            try:
                session = new_session_fn()
            except Exception as exc:
                if verbose:
                    print(f"[Warning] rembg session failed ({exc}); using OpenCV fallback.")
                use_rembg = False

    bg_subtractor = cv2.createBackgroundSubtractorMOG2(
        history=300, varThreshold=32, detectShadows=False
    )
    morph_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    # Warm up MOG2 on the first few frames for cleaner initial masks
    if not use_rembg:
        for _ in range(min(15, max(1, total))):
            ret, wf = cap.read()
            if not ret:
                break
            small_w = cv2.resize(wf, (mask_w, mask_h), interpolation=cv2.INTER_AREA)
            bg_subtractor.apply(small_w)
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

    masks = []
    idx = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            small = cv2.resize(frame, (mask_w, mask_h), interpolation=cv2.INTER_AREA)

            if use_rembg:
                rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
                pil_in = Image.fromarray(rgb_small)
                alpha_img = remove_fn(pil_in, session=session, only_mask=True)
                mask = np.array(alpha_img.resize((mask_w, mask_h)))
                _, mask = cv2.threshold(mask, 110, 255, cv2.THRESH_BINARY)
            else:
                mask = _compute_opencv_mask(small, bg_subtractor, cv2, np, morph_kernel)

            # Pack boolean mask to keep cache tiny and fast to load
            masks.append(np.packbits((mask > 110).astype(np.uint8)))
            idx += 1
            if verbose and total > 0 and idx % 50 == 0:
                print(f"  processed {idx}/{total} frames...")
    finally:
        cap.release()

    if not masks:
        return None

    cache_path = _get_cache_path(video_path)
    packed = np.stack(masks, axis=0)
    np.savez_compressed(
        cache_path,
        packed=packed,
        shape=np.array([len(masks), mask_h, mask_w], dtype=np.int32),
        backend=np.array("rembg" if use_rembg else "opencv"),
    )
    if verbose:
        size_kb = os.path.getsize(cache_path) / 1024.0
        print(f"Mask cache saved: {cache_path} ({size_kb:.1f} KB, {len(masks)} frames)")
    return cache_path


def _load_mask_cache(cache_path, np):
    if not os.path.isfile(cache_path):
        return None, None
    try:
        data = np.load(cache_path, allow_pickle=False)
        packed = data["packed"]
        shape = tuple(int(v) for v in data["shape"])
        return packed, shape
    except Exception:
        return None, None


def _unpack_mask_frame(packed, shape, frame_idx, np):
    _, mh, mw = shape
    total_bits = mh * mw
    bits = np.unpackbits(packed[frame_idx])[:total_bits]
    return (bits.reshape((mh, mw)) * 255).astype(np.uint8)


def frame_to_ascii(
    rgb_image,
    term_w,
    term_h,
    charset=DEFAULT_CHARSET,
    mode="ascii",
    fg_mask=None,
    silhouette_tint=True,
):
    """
    Convert a resized Pillow RGB image to a centered 24-bit ANSI string.
    If fg_mask (2D uint8 array matching image size) is supplied, pixels outside
    the mask are rendered completely blank (' ') on a pure black background.
    """
    img_w, img_h = rgb_image.size
    pixels = rgb_image.tobytes()
    mask_bytes = None
    if fg_mask is not None:
        mask_bytes = fg_mask.tobytes()

    if mode == "blocks":
        disp_rows = img_h // 2
        pad_top = max(0, (term_h - 1 - disp_rows) // 2)
        pad_left = " " * max(0, (term_w - img_w) // 2)
        stride = img_w * 3

        lines = [""] * pad_top
        for row in range(0, img_h - 1, 2):
            top_off = row * stride
            bot_off = (row + 1) * stride
            tm_off = row * img_w
            bm_off = (row + 1) * img_w
            parts = [pad_left]
            last_fg = None
            last_bg = None
            for col in range(img_w):
                top_on = True if mask_bytes is None else mask_bytes[tm_off + col] > 110
                bot_on = True if mask_bytes is None else mask_bytes[bm_off + col] > 110
                if not top_on and not bot_on:
                    if last_fg is not None or last_bg is not None:
                        parts.append(RESET)
                        last_fg = None
                        last_bg = None
                    parts.append(" ")
                    continue

                ti = top_off + col * 3
                bi = bot_off + col * 3
                if top_on:
                    fg = (pixels[ti], pixels[ti + 1], pixels[ti + 2])
                    if silhouette_tint:
                        lum = (fg[0] * 299 + fg[1] * 587 + fg[2] * 114) // 1000
                        lift = max(0.35, min(1.0, (255 - lum) / 210.0 + 0.45))
                        fg = (int(255 * lift), int(185 * lift), int(218 * lift))
                else:
                    fg = (0, 0, 0)

                if bot_on:
                    bg = (pixels[bi], pixels[bi + 1], pixels[bi + 2])
                    if silhouette_tint:
                        lum = (bg[0] * 299 + bg[1] * 587 + bg[2] * 114) // 1000
                        lift = max(0.35, min(1.0, (255 - lum) / 210.0 + 0.45))
                        bg = (int(255 * lift), int(185 * lift), int(218 * lift))
                else:
                    bg = (0, 0, 0)

                if fg != last_fg or bg != last_bg:
                    parts.append(
                        f"\033[38;2;{fg[0]};{fg[1]};{fg[2]};"
                        f"48;2;{bg[0]};{bg[1]};{bg[2]}m"
                    )
                    last_fg = fg
                    last_bg = bg
                parts.append("▀")
            parts.append(RESET)
            lines.append("".join(parts))

        pad_bottom = max(0, (term_h - 1) - pad_top - disp_rows)
        lines.extend([""] * pad_bottom)
        return "\n".join(lines)

    # True-color ASCII mode
    ramp_len = len(charset) - 1
    pad_top = max(0, (term_h - 1 - img_h) // 2)
    pad_left = " " * max(0, (term_w - img_w) // 2)
    stride = img_w * 3

    lines = [""] * pad_top
    for y in range(img_h):
        row_off = y * stride
        mask_off = y * img_w
        parts = [pad_left]
        last_color = None
        for x in range(img_w):
            if mask_bytes is not None and mask_bytes[mask_off + x] <= 110:
                parts.append(" ")
                continue

            idx = row_off + x * 3
            r = pixels[idx]
            g = pixels[idx + 1]
            b = pixels[idx + 2]
            lum = (r * 299 + g * 587 + b * 114) // 1000

            if mask_bytes is not None:
                # For segmented foreground silhouettes, invert dark silhouettes
                # into bright glowing rose-white shading so they pop on black!
                shade = max(0.30, min(1.0, (255 - lum) / 220.0 + 0.30)) if silhouette_tint else max(0.30, lum / 255.0)
                ch = charset[min(ramp_len, max(1, int(shade * ramp_len)))]
                if silhouette_tint:
                    color = (
                        min(255, int(255 * shade)),
                        min(255, int(175 * shade + 45)),
                        min(255, int(215 * shade + 30)),
                    )
                else:
                    boost = 1.25
                    color = (
                        min(255, int(r * boost + 20)),
                        min(255, int(g * boost + 20)),
                        min(255, int(b * boost + 20)),
                    )
            else:
                if lum < 12:
                    parts.append(" ")
                    continue
                ch = charset[(lum * ramp_len) // 255]
                color = (r, g, b)

            if color != last_color:
                parts.append(f"\033[38;2;{color[0]};{color[1]};{color[2]}m")
                last_color = color
            parts.append(ch)
        parts.append(RESET)
        lines.append("".join(parts))

    pad_bottom = max(0, (term_h - 1) - pad_top - img_h)
    lines.extend([""] * pad_bottom)
    return "\n".join(lines)


def play_video_ascii(
    video_path,
    mode="ascii",
    charset=DEFAULT_CHARSET,
    loop=False,
    max_duration=None,
    manage_terminal=True,
    clear_on_exit=False,
    remove_bg=True,
    silhouette_tint=True,
):
    """
    Play a local video file in the terminal using 24-bit ANSI true color.
    When remove_bg=True (default), isolates foreground subjects onto a pure
    black terminal background using cached masks (or live OpenCV MOG2 fallback).
    """
    if not os.path.isfile(video_path):
        print(f"[Warning] Video file not found: {video_path}")
        return False

    cv2, np, Image = _import_media_libs()
    if cv2 is None or Image is None:
        return False

    packed_masks = None
    mask_shape = None
    bg_subtractor = None
    morph_kernel = None

    if remove_bg:
        cache_path = _get_cache_path(video_path)
        packed_masks, mask_shape = _load_mask_cache(cache_path, np)
        if packed_masks is None:
            # Build lightweight OpenCV cache once if missing so playback stays smooth
            built = build_mask_cache(video_path, backend="auto", verbose=False)
            if built:
                packed_masks, mask_shape = _load_mask_cache(built, np)
        if packed_masks is None:
            # Live fallback (never crashes even if cache write fails)
            bg_subtractor = cv2.createBackgroundSubtractorMOG2(
                history=300, varThreshold=32, detectShadows=False
            )
            morph_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[Warning] Could not open video file: {video_path}")
        return False

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 1.0 or fps > 240.0:
        fps = 24.0
    frame_interval = 1.0 / fps
    resample_filter = getattr(getattr(Image, "Resampling", Image), "BILINEAR")

    sys.stdout.write((HIDE_CURSOR if manage_terminal else "") + CLEAR)
    sys.stdout.flush()

    prev_size = (0, 0)
    overall_start = time.perf_counter()

    try:
        while True:
            playback_start = time.perf_counter()
            frame_index = 0

            while True:
                if max_duration is not None and (time.perf_counter() - overall_start) >= max_duration:
                    return True

                ret, frame = cap.read()
                if not ret:
                    break

                cur_idx = frame_index
                frame_index += 1
                target_time = playback_start + frame_index * frame_interval
                now = time.perf_counter()

                if now - target_time > frame_interval:
                    continue

                term_w, term_h = get_terminal_size()
                if (term_w, term_h) != prev_size:
                    sys.stdout.write(CLEAR)
                    prev_size = (term_w, term_h)

                src_h, src_w = frame.shape[:2]
                out_w, out_h = compute_fit_size(src_w, src_h, term_w, term_h, mode=mode)

                fg_mask = None
                if remove_bg:
                    if packed_masks is not None and mask_shape is not None and cur_idx < mask_shape[0]:
                        raw_mask = _unpack_mask_frame(packed_masks, mask_shape, cur_idx, np)
                        fg_mask = cv2.resize(raw_mask, (out_w, out_h), interpolation=cv2.INTER_NEAREST)
                    elif bg_subtractor is not None:
                        small = cv2.resize(frame, (out_w, out_h), interpolation=cv2.INTER_AREA)
                        fg_mask = _compute_opencv_mask(small, bg_subtractor, cv2, np, morph_kernel)

                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(rgb_frame).resize((out_w, out_h), resample=resample_filter)
                ascii_frame = frame_to_ascii(
                    pil_img,
                    term_w,
                    term_h,
                    charset=charset,
                    mode=mode,
                    fg_mask=fg_mask,
                    silhouette_tint=silhouette_tint,
                )

                sys.stdout.write(HOME + ascii_frame)
                sys.stdout.flush()

                sleep_time = target_time - time.perf_counter()
                if sleep_time > 0:
                    time.sleep(sleep_time)

            if not loop:
                break

            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

        return True

    except KeyboardInterrupt:
        return True
    finally:
        cap.release()
        if clear_on_exit:
            sys.stdout.write(CLEAR)
        if manage_terminal:
            sys.stdout.write(SHOW_CURSOR + RESET + "\n")
        else:
            sys.stdout.write(RESET)
        sys.stdout.flush()


def main():
    parser = argparse.ArgumentParser(
        description="Play a local video file as 24-bit ANSI true-color ASCII art with background removal."
    )
    parser.add_argument("video", help="Path to the input video file (e.g., finale.mp4)")
    parser.add_argument(
        "--mode",
        choices=("ascii", "blocks"),
        default="ascii",
        help="Rendering mode: 'ascii' (default) or 'blocks' (half-block high resolution)",
    )
    parser.add_argument(
        "--charset",
        default=DEFAULT_CHARSET,
        help="ASCII density ramp ordered from dark to bright",
    )
    parser.add_argument(
        "--loop",
        action="store_true",
        help="Loop playback until Ctrl+C",
    )
    parser.add_argument(
        "--max-duration",
        type=float,
        default=None,
        help="Stop playback after this many seconds",
    )
    parser.add_argument(
        "--no-bg-remove",
        action="store_true",
        help="Disable foreground background removal",
    )
    parser.add_argument(
        "--natural-color",
        action="store_true",
        help="Use original RGB foreground colors instead of warm pink-white silhouettes",
    )
    parser.add_argument(
        "--build-cache",
        action="store_true",
        help="Precompute and save the compressed foreground mask cache (<stem>_mask.npz)",
    )
    parser.add_argument(
        "--backend",
        choices=("auto", "rembg", "opencv"),
        default="auto",
        help="Segmentation backend when building the cache (default: auto)",
    )
    args = parser.parse_args()

    video_path = args.video
    if not os.path.isabs(video_path) and not os.path.isfile(video_path):
        script_relative = os.path.join(os.path.dirname(os.path.abspath(__file__)), video_path)
        if os.path.isfile(script_relative):
            video_path = script_relative

    if args.build_cache:
        cache_path = build_mask_cache(video_path, backend=args.backend, verbose=True)
        sys.exit(0 if cache_path else 1)

    ok = play_video_ascii(
        video_path,
        mode=args.mode,
        charset=args.charset,
        loop=args.loop,
        max_duration=args.max_duration,
        remove_bg=not args.no_bg_remove,
        silhouette_tint=not args.natural_color,
    )
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
