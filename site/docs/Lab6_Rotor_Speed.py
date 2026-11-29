"""Lab 6 | automatic signed rotor speed and reverse-rotation check from a fixed-camera video.

The program samples the image brightness on a ring (an ellipse in the image) that the vanes sweep through, in
every frame. A rotating vane pattern shifts along the ring; the shift between frames gives the angular speed and
its SIGN, so a change of direction is detected automatically. Static parts of the image (glass reflections,
background) are removed first.

Camera: fixed (tripod), ABOVE the rotor looking down at it (straight down or obliquely, 30-90 degrees), so the
vane tips trace an ellipse in the image. A side view cannot give the direction.

Step 1 - find the ring (once per camera position):
    python Lab6_Rotor_Speed.py my_movie.mov --show-frame 12
  writes my_movie_frame.png with a pixel grid. Read the centre of the hub and the horizontal and vertical half-sizes
  of the ellipse traced by the vane tips (rx, ry), and the tilt of the ellipse in degrees (usually 0).
  With a screen and mouse you can instead click points on the vane-tip circle:  --pick 12

Step 2 - measure:
    python Lab6_Rotor_Speed.py my_movie.mov --ellipse 812 1305 140 60 0 --on 5.2 --off 245.3

  --on/--off  file times (s) of lamp ON and OFF, read in the movie player
  --t0/--t1   analysis interval in file time (default: whole file)
  --capture-fps  real capture rate if the file is slow motion (e.g. 240 for a 240 fps phone slo-mo)
  --forward   auto (direction while the lamp is on), cw or ccw (as seen by the camera)

Tall-bulb reversal team only. For S0a, S0b (R1, 45 and 33 1/3 rpm) and S0c, S0d (R2), use the ID on the bulb and the file time when the platter stops:
    python Lab6_Rotor_Speed.py S0a_phone.mov --ellipse 812 1305 140 60 0 --off 71.4 --spin --platter-rpm 45 --session "Tue PM" --group 5 --bulb 7 --run S0a
  fits the coast-down with (G) gas drag only, w = w0 exp(-t/tau), and (F) gas drag + pivot friction,
  w = (w0 + wc) exp(-t/tau) - wc until it stops; reports both and which one the data prefer (BIC).
Labels --session --group --bulb --run: every analysis appends one row to Lab6_class_results.csv (submit this file).

Output: <movie>_speed.csv (time, signed rpm, quality), <movie>_speed.png (speed history and ring kymograph)
and <movie>_summary.txt (steady speed before OFF, decay, stop or reversal time, fastest reverse rpm, reverse turns).
ALWAYS confirm a reported reversal by looking at the original frames.

Requires: python -m pip install numpy scipy matplotlib opencv-python
"""
import argparse
import json
import math
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.ndimage import uniform_filter1d

NANG = 360                       # samples around the ring (1 degree)
RADII = (0.55, 0.75, 0.92)       # fractions of the vane-tip ellipse
MAXSHIFT = 40                    # degrees; 4 vanes repeat every 90 deg, so |shift| must stay below 45
LAGS = (1, 2, 4, 8, 16, 32, 64)


def open_video(path):
    cap = cv.VideoCapture(str(path))
    if not cap.isOpened():
        raise SystemExit(f"cannot open {path}")
    return cap


def show_frame(path, t, out):
    cap = open_video(path); cap.set(cv.CAP_PROP_POS_MSEC, 1000 * t); ok, f = cap.read()
    if not ok: raise SystemExit("cannot read that frame")
    g = f.copy(); h, w = g.shape[:2]
    step = 50 if max(h, w) < 2000 else 100
    for x in range(0, w, step):
        cv.line(g, (x, 0), (x, h), (0, 255, 255) if x % (2 * step) == 0 else (0, 160, 160), 1)
        if x % (2 * step) == 0: cv.putText(g, str(x), (x + 2, 14), 0, 0.45, (0, 255, 255), 1)
    for y in range(0, h, step):
        cv.line(g, (0, y), (w, y), (0, 255, 255) if y % (2 * step) == 0 else (0, 160, 160), 1)
        if y % (2 * step) == 0: cv.putText(g, str(y), (2, y - 2), 0, 0.45, (0, 255, 255), 1)
    cv.imwrite(str(out), g); print(f"wrote {out}  ({w} x {h} px). Read the hub centre and the ellipse half-sizes.")


def pick(path, t):
    cap = open_video(path); cap.set(cv.CAP_PROP_POS_MSEC, 1000 * t); ok, f = cap.read()
    pts = []
    def cb(ev, x, y, *_):
        if ev == cv.EVENT_LBUTTONDOWN:
            pts.append((x, y)); cv.circle(f, (x, y), 4, (0, 0, 255), -1); cv.imshow("click vane-tip circle, q=done", f)
    cv.imshow("click vane-tip circle, q=done", f); cv.setMouseCallback("click vane-tip circle, q=done", cb)
    while cv.waitKey(50) & 0xFF != ord("q"): pass
    cv.destroyAllWindows()
    if len(pts) < 5: raise SystemExit("need at least 5 points")
    (cx, cy), (a, b), ang = cv.fitEllipse(np.array(pts, np.float32))
    e = [round(cx, 1), round(cy, 1), round(a / 2, 1), round(b / 2, 1), round(ang, 1)]
    print("--ellipse", *e); return e


def ring_maps(cx, cy, rx, ry, tilt_deg):
    phi = np.deg2rad(np.arange(NANG))
    A = np.deg2rad(tilt_deg); ca, sa = math.cos(A), math.sin(A)
    mx, my = [], []
    for f in RADII:
        X = rx * f * np.cos(phi); Y = ry * f * np.sin(phi)
        mx.append(cx + X * ca - Y * sa); my.append(cy + X * sa + Y * ca)
    return np.array(mx, np.float32), np.array(my, np.float32)


def read_profiles(path, ell, t0, t1, cfps, anchor=None, search=60):
    """ring profiles per frame. anchor = (x, y, w, h): a fixed, textured patch (bulb base, foot, table mark) in the
    first analysed frame; if given, small camera shifts are followed by template matching."""
    cap = open_video(path)
    ffps = cap.get(cv.CAP_PROP_FPS) or 30.0
    n_total = int(cap.get(cv.CAP_PROP_FRAME_COUNT) or 0)
    mx, my = ring_maps(*ell)
    i0 = int(round(t0 * ffps)); cap.set(cv.CAP_PROP_POS_FRAMES, i0)
    P, T, bad, D = [], [], [], []
    tmpl = None
    cx_, cy_ = 0.0, 0.0                                  # last good shift: the search follows a hand-held camera
    i = i0
    while True:
        ok, f = cap.read()
        if not ok: break
        tf = i / ffps
        if t1 is not None and tf > t1: break
        g = cv.cvtColor(f, cv.COLOR_BGR2GRAY).astype(np.float32)
        dx = dy = 0.0; good = True
        if anchor is not None:
            x, y, w, h = map(int, anchor)
            if tmpl is None: tmpl = g[y:y + h, x:x + w].copy()
            xs, ys = int(round(x + cx_)), int(round(y + cy_))
            X0, Y0 = max(0, xs - search), max(0, ys - search)
            reg = g[Y0:min(g.shape[0], ys + h + search), X0:min(g.shape[1], xs + w + search)]
            R = cv.matchTemplate(reg, tmpl, cv.TM_CCOEFF_NORMED)
            _, mv, _, (px, py) = cv.minMaxLoc(R)
            good = mv > 0.6
            sx = sy = 0.0
            if 0 < px < R.shape[1] - 1:
                a, b, c = R[py, px - 1], R[py, px], R[py, px + 1]; sx = 0.5 * (a - c) / (a - 2 * b + c - 1e-12)
            if 0 < py < R.shape[0] - 1:
                a, b, c = R[py - 1, px], R[py, px], R[py + 1, px]; sy = 0.5 * (a - c) / (a - 2 * b + c - 1e-12)
            dx, dy = X0 + px + sx - x, Y0 + py + sy - y
            if good: cx_, cy_ = dx, dy
        P.append(cv.remap(g, mx + np.float32(dx), my + np.float32(dy), cv.INTER_LINEAR)); T.append(i)
        bad.append(not good); D.append((dx, dy))
        i += 1
    if not P: raise SystemExit("no frames read")
    P = np.array(P)                                      # (frames, radii, 360)
    bad = np.array(bad)
    for k in np.flatnonzero(bad):                        # frames where the anchor was lost: copy the previous one
        P[k] = P[k - 1] if k > 0 else P[k]
    read_profiles.bad = bad; read_profiles.shift = np.array(D)
    T = np.array(T, float)
    t_file = T / ffps                                    # time in the file (player time)
    dt_phys = 1.0 / (cfps if cfps else ffps)             # physical time per frame
    return P, t_file, dt_phys, ffps, n_total


def prepare(P, dt, bg_window_s=4.0):
    """remove the static image (moving mean over bg_window) and normalise each ring sample."""
    w = max(3, int(round(bg_window_s / dt)))
    Q = P - uniform_filter1d(P, w, axis=0, mode="nearest")
    Q -= Q.mean(2, keepdims=True)
    Q /= (np.sqrt((Q ** 2).mean(2, keepdims=True)) + 1e-3)
    return Q


BAD = None


def shifts(Q, L):
    """circular cross-correlation of frame i+L against frame i (sum over radii); shift in degrees, quality."""
    F = np.fft.rfft(Q, axis=2)
    C = np.fft.irfft(np.conj(F[:-L]) * F[L:], n=NANG, axis=2).sum(1) / (NANG * Q.shape[1])
    C = np.roll(C, MAXSHIFT, axis=1)[:, :2 * MAXSHIFT + 1]          # lags -MAXSHIFT..+MAXSHIFT
    k = np.argmax(C, 1); k = np.clip(k, 1, 2 * MAXSHIFT - 1)
    y0, y1, y2 = C[np.arange(len(k)), k - 1], C[np.arange(len(k)), k], C[np.arange(len(k)), k + 1]
    d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2 - 1e-12)
    s = (k - MAXSHIFT) + np.clip(d, -0.5, 0.5)
    if BAD is not None:
        y1 = np.where(BAD[:-L] | BAD[L:], 0.0, y1)
    return s, y1


def speed_series(Q, t, dt, win_s=1.0, hop_s=0.25, qmin=0.15):
    est = {}
    for L in LAGS:
        if L < len(Q) // 3:
            s, q = shifts(Q, L); est[L] = (s, q)
    tc = np.arange(t[0] + win_s / 2, t[-1] - win_s / 2, hop_s)
    out = []
    for c in tc:
        m0 = (t >= c - win_s / 2) & (t < c + win_s / 2)
        guess = None; best = None
        for L in LAGS:                                   # smallest lag first: unambiguous direction
            if L not in est: continue
            s, q = est[L]; m = m0[:len(s)]
            if m.sum() < 3 or np.median(q[m]) < qmin: continue
            sm = float(np.median(s[m]))
            if guess is None or abs(guess) * L < 25:      # expected shift well inside +-45 deg
                guess = sm / L; best = (L, sm, float(np.median(q[m])))
            else:
                break
        if guess is None:
            out.append((c, np.nan, 0.0, 0)); continue
        L, sm, qs = best
        rpm = sm / L / dt / 6.0                           # deg/s -> rpm ; + = pattern moves to larger phi
        out.append((c, rpm, qs, L))
    return refine_period(Q, t, dt, np.array(out), win_s)


def refine_period(Q, t, dt, S, win_s):
    """Unbiased speed from the repeat time of the ring pattern.  The shift estimate above gives the sign and a first
    speed, but tall vanes seen obliquely change shape around the ring and bias it (about +10% in tests).  Four equal
    vanes make the ring pattern repeat exactly every 90 deg of rotation, whatever its shape: find the frame lag with
    the best (zero-shift) similarity near the expected repeat and use speed = k * 90 deg / repeat time."""
    X = Q.reshape(len(Q), -1); X = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-9); n = len(X)
    S = S.copy()
    for row in S:
        c, r = row[0], row[1]
        if not np.isfinite(r) or abs(r) < 0.5: continue
        f90 = 15.0 / abs(r) / dt                          # frames per 90 deg
        k = max(1, int(np.ceil(6.0 / f90)))               # use k quarter turns so that the repeat spans >= 6 frames
        Lg = k * f90
        if Lg > n / 3 or Lg * dt > 30: continue
        i = np.where((t >= c - win_s / 2) & (t < c + win_s / 2))[0]
        lags = np.arange(max(2, int(0.78 * Lg)), int(np.ceil(1.28 * Lg)) + 2)
        i = i[i + lags[-1] < n]
        if BAD is not None: i = i[~BAD[i]]
        if len(i) < 3: continue
        cc = np.array([np.mean(np.einsum("ij,ij->i", X[i], X[i + L])) for L in lags])
        j = int(np.argmax(cc))
        if j == 0 or j == len(lags) - 1 or cc[j] < 0.3: continue      # no clear repeat: keep the shift estimate
        d = 0.5 * (cc[j - 1] - cc[j + 1]) / (cc[j - 1] - 2 * cc[j] + cc[j + 1] - 1e-12)
        Lb = lags[j] + float(np.clip(d, -0.5, 0.5))
        row[1] = np.sign(r) * k * 15.0 / (Lb * dt)
    return S


def analyse(S, t_on, t_off, fwd, noise_rpm=1.0):
    t, r = S[:, 0], S[:, 1]
    ok = np.isfinite(r)
    if fwd == "auto":
        on = ok & (t < (t_off if t_off is not None else t[-1])) & (np.abs(r) > 3)
        if not on.any() and t_off is not None:            # no lamp-on part (e.g. spin test): first 3 s after OFF
            on = ok & (t > t_off) & (t < t_off + 3) & (np.abs(r) > 2)
        sgn = np.sign(np.median(r[on])) if on.any() else 1.0
    else:
        sgn = 1.0 if fwd == "cw" else -1.0              # + phi is clockwise on the screen (image y points down)
    rf = sgn * r
    res = {"forward_is": "clockwise on screen" if sgn > 0 else "counterclockwise on screen"}
    if t_off is None: return rf, res
    pre = ok & (t > t_off - 30) & (t < t_off - 1)
    if pre.any(): res["steady_rpm_last_30s_before_off"] = round(float(np.median(rf[pre])), 1)
    post = ok & (t > t_off)
    tt, rr = t[post] - t_off, rf[post]
    if len(tt) == 0: return rf, res
    from scipy.ndimage import median_filter
    rr = np.where(np.isfinite(rr), rr, 0.0)
    rs = median_filter(rr, 5, mode="nearest")          # light smoothing (about 1 s) for extrema
    thr = max(noise_rpm, 3 * float(np.nanstd(rf[ok & (t > t_off) & (np.abs(rf) < 2)])) if (ok & (t > t_off) & (np.abs(rf) < 2)).sum() > 5 else noise_rpm)
    neg = rr < -thr
    run = np.convolve(neg.astype(int), np.ones(8, int), "valid") == 8      # 8 windows ~ 2 s sustained
    if run.any():
        i = int(np.argmax(run))
        j = i
        while j > 0 and rr[j - 1] < 0: j -= 1
        if j > 0:
            a, b = rr[j - 1], rr[j]; tz = tt[j - 1] + (tt[j] - tt[j - 1]) * a / (a - b)
        else:
            tz = tt[j]
        res["reversal"] = "sustained reverse rotation"
        res["reversal_time_s_after_off"] = round(float(tz), 1)
        res["fastest_reverse_rpm"] = round(float(rs[tt >= tz].min()), 1)
        neg_part = np.where((tt >= tz) & (rr < 0), rr, 0.0)
        res["reverse_turns"] = round(float(-np.trapezoid(neg_part, tt) / 60.0), 2)
    else:
        res["reversal"] = "none detected (check the frames for brief recoil)"
    still = np.abs(rr) < thr
    k = np.convolve(still.astype(int), np.ones(40, int), "valid") == 40      # 10 s still
    if k.any(): res["first_still_10s_from_s_after_off"] = round(float(tt[int(np.argmax(k))]), 1)
    res["last_time_analysed_s_after_off"] = round(float(tt[-1]), 1)
    i3 = np.argmin(np.abs(tt - 3.0)); r3 = rs[i3]
    pos = (tt > 3) & (tt < 25) & (rs > max(3 * thr, 0.25 * r3))      # well above noise: about 1.4 decay times
    if r3 > 0 and pos.sum() > 8:
        sl = np.polyfit(tt[pos], np.log(rs[pos]), 1)[0]
        res["decay_time_after_off_s"] = round(float(-1 / sl), 1) if sl < 0 else None
        res["decay_fit_interval_s"] = [round(float(tt[pos][0]), 1), round(float(tt[pos][-1]), 1)]
    res["noise_threshold_rpm"] = round(float(thr), 2)
    return rf, res


def spin_models(t, w0, tau, wc):
    """dark spin-down after the platter stops: I dw/dt = -D w - tau_c (pivot friction), w >= 0 until it stops.
    wc = tau_c / D (rpm); wc = 0 is pure gas drag (exponential)."""
    return np.maximum((w0 + wc) * np.exp(-t / tau) - wc, 0.0)


def fit_spin(tt, rr, thr):
    """Fit the dark spin-down with (G) gas drag only and (F) gas drag + pivot friction; compare with BIC."""
    from scipy.optimize import least_squares
    out = {}
    ok = np.isfinite(rr) & (tt > 1.0)                    # skip the first second (platter braking)
    t, w = tt[ok], rr[ok]
    if len(t) < 15 or np.nanmax(np.abs(w)) < 3 * thr:
        out["spin_fit"] = "not enough data"; return out
    slow = np.convolve((np.abs(w) < thr).astype(int), np.ones(12, int), "valid") == 12      # about 3 s still
    tend = t[int(np.argmax(slow))] + 8.0 if slow.any() else t[-1]
    m = t <= tend; t, w = t[m], w[m]
    if np.median(w[:6]) < 0: w = -w                     # no lamp: the spin direction is whatever the platter gave
    w0g = float(np.clip(np.median(w[:4]), 1.0, 999.0))
    rG = least_squares(lambda q: q[0] * np.exp(-t / q[1]) - w, [w0g, 30.0], bounds=([0, 0.5], [1000, 5000]))
    rF = least_squares(lambda q: spin_models(t, q[0], q[1], q[2]) - w, [w0g, 60.0, 0.3 * w0g],
                       bounds=([0, 0.5, 0], [1000, 5000, 2000]))
    n = len(t)
    bic = lambda r, k: n * np.log(max(np.sum(r.fun ** 2), 1e-12) / n) + k * np.log(n)
    bG, bF = bic(rG, 2), bic(rF, 3)
    w0, tau, wc = rF.x
    out.update(spin_start_rpm=round(float(w0), 1),
               exp_only_decay_time_s=round(float(rG.x[1]), 1), exp_only_rms_rpm=round(float(np.sqrt(np.mean(rG.fun ** 2))), 2),
               gas_drag_time_s=round(float(tau), 1), pivot_friction_speed_rpm=round(float(wc), 1),
               pivot_friction_decel_rpm_per_s=round(float(wc / tau), 3),
               friction_model_rms_rpm=round(float(np.sqrt(np.mean(rF.fun ** 2))), 2),
               stop_time_model_s=round(float(tau * np.log1p(w0 / wc)), 1) if wc > 1e-6 else None,
               stop_time_seen_s=round(float(t[int(np.argmax(slow))]), 1) if slow.any() else None,
               delta_BIC_exp_minus_friction=round(float(bG - bF), 1),
               preferred_model="gas drag + pivot friction" if bG - bF > 6 else ("gas drag only" if bF - bG > 2 else "undecided"),
               spin_fit_interval_s=[round(float(t[0]), 1), round(float(t[-1]), 1)])
    fit_spin.curves = (t, rG.x, rF.x)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--show-frame", type=float, metavar="T")
    ap.add_argument("--pick", type=float, metavar="T")
    ap.add_argument("--ellipse", type=float, nargs=5, metavar=("CX", "CY", "RX", "RY", "TILT"))
    ap.add_argument("--t0", type=float, default=0.0); ap.add_argument("--t1", type=float)
    ap.add_argument("--on", type=float); ap.add_argument("--off", type=float)
    ap.add_argument("--capture-fps", type=float)
    ap.add_argument("--forward", default="auto", choices=["auto", "cw", "ccw"])
    ap.add_argument("--window", type=float, default=1.0, help="averaging window (s)")
    ap.add_argument("--anchor", type=float, nargs=4, metavar=("X", "Y", "W", "H"),
                    help="fixed textured patch (e.g. the bulb base) used to follow small camera shifts")
    ap.add_argument("--spin", action="store_true",
                    help="dark spin test: --off is the moment the platter stops; fits gas drag and pivot friction")
    for k in ("session", "group", "bulb", "run"):
        ap.add_argument(f"--{k}", default="", help=f"{k} label, copied into Lab6_class_results.csv")
    ap.add_argument("--platter-rpm", default="", help="platter speed in rpm (tall team: 45 for S0a, S0c; 33.33 for S0b, S0d)")
    a = ap.parse_args()
    v = Path(a.video); stem = v.with_suffix("")
    if a.show_frame is not None:
        show_frame(v, a.show_frame, f"{stem}_frame.png"); return
    ell = pick(v, a.pick) if a.pick is not None else a.ellipse
    if ell is None: raise SystemExit("give --ellipse (see --show-frame) or --pick")
    global BAD
    print("reading frames ..."); P, tf, dt, ffps, n = read_profiles(v, ell, a.t0, a.t1, a.capture_fps, a.anchor)
    BAD = read_profiles.bad
    if a.anchor is not None:
        sh = read_profiles.shift
        print(f"camera shift followed: max |dx| {np.abs(sh[:, 0]).max():.1f} px, |dy| {np.abs(sh[:, 1]).max():.1f} px;"
              f" anchor lost in {BAD.mean() * 100:.1f}% of frames")
    scale = (1.0 / dt) / ffps                            # physical seconds per file second = ffps*dt
    t = tf[0] + (tf - tf[0]) * ffps * dt                 # physical time, starting at the file time of t0
    Q = prepare(P, dt)
    S = speed_series(Q, t, dt, a.window)
    to_phys = lambda x: None if x is None else tf[0] + (x - tf[0]) * ffps * dt
    rf, res = analyse(S, to_phys(a.on), to_phys(a.off), a.forward)
    toff = to_phys(a.off)
    if a.spin:
        if toff is None: raise SystemExit("--spin needs --off = file time when the platter stops")
        for k in ("reversal", "reversal_time_s_after_off", "fastest_reverse_rpm", "reverse_turns", "decay_time_after_off_s",
                  "decay_fit_interval_s", "steady_rpm_last_30s_before_off"):
            res.pop(k, None)
        post = np.isfinite(rf) & (S[:, 0] > toff)
        res.update(fit_spin(S[post, 0] - toff, rf[post], res.get("noise_threshold_rpm", 1.0)))
    if a.anchor is not None: res["anchor_lost_percent"] = round(float(BAD.mean() * 100), 1)
    res.update(video=v.name, ellipse=ell, file_fps=round(ffps, 3), physical_fps=round(1 / dt, 3),
               interval_file_s=[round(float(tf[0]), 2), round(float(tf[-1]), 2)],
               kind="dark spin" if a.spin else "lamp run", session=a.session, group=a.group, bulb=a.bulb, run=a.run,
               platter_rpm=a.platter_rpm)
    # one row per analysed movie, appended to the class table (same columns for every group)
    cols = ["session", "group", "bulb", "run", "kind", "platter_rpm", "video", "steady_rpm_last_30s_before_off",
            "decay_time_after_off_s", "reversal_time_s_after_off", "fastest_reverse_rpm", "reverse_turns",
            "first_still_10s_from_s_after_off", "spin_start_rpm", "gas_drag_time_s", "pivot_friction_speed_rpm",
            "pivot_friction_decel_rpm_per_s", "exp_only_decay_time_s", "delta_BIC_exp_minus_friction", "preferred_model",
            "stop_time_seen_s", "noise_threshold_rpm", "physical_fps", "ellipse"]
    new = not Path("Lab6_class_results.csv").exists()
    with open("Lab6_class_results.csv", "a", newline="") as f:
        import csv as _csv
        wr = _csv.writer(f)
        if new: wr.writerow(cols)
        wr.writerow([" ".join(map(str, res.get(c, ""))) if isinstance(res.get(c), list) else res.get(c, "") for c in cols])
    with open(f"{stem}_speed.csv", "w") as f:
        f.write("t_s,t_since_off_s,rpm_forward,rpm_clockwise_on_screen,quality,lag_frames\n")
        for (tc, r, q, L), r2 in zip(S, rf):
            f.write(f"{tc:.3f},{'' if toff is None else f'{tc - toff:.3f}'},{'' if np.isnan(r2) else f'{r2:.2f}'},"
                    f"{'' if np.isnan(r) else f'{r:.2f}'},{q:.3f},{int(L)}\n")
    json.dump(res, open(f"{stem}_summary.txt", "w"), indent=1)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 1, figsize=(10, 7.5), gridspec_kw=dict(height_ratios=[1.3, 1]))
    x0 = toff if toff is not None else 0.0
    ax[0].plot(S[:, 0] - x0, rf, "o-", ms=2.5, lw=1)
    ax[0].axhline(0, color="k", lw=0.8)
    if toff is not None: ax[0].axvline(0, color="r", ls="--", lw=1, label="platter stops" if a.spin else "lamp OFF")
    if a.spin and hasattr(fit_spin, "curves"):
        ts, qG, qF = fit_spin.curves; tt_ = np.linspace(0, ts[-1], 300)
        ax[0].plot(tt_, qG[0] * np.exp(-tt_ / qG[1]), "c--", lw=1.6, label=f"gas drag only: tau {qG[1]:.0f} s")
        ax[0].plot(tt_, spin_models(tt_, *qF), "k-", lw=1.6,
                   label=f"gas drag + pivot friction: tau {qF[1]:.0f} s, wc {qF[2]:.0f} rpm")
    if a.on is not None: ax[0].axvline(to_phys(a.on) - x0, color="g", ls="--", lw=1, label="lamp ON")
    if "reversal_time_s_after_off" in res:
        ax[0].axvline(res["reversal_time_s_after_off"], color="m", ls=":", lw=1.5,
                      label=f"reversal {res['reversal_time_s_after_off']} s")
    ax[0].set_ylabel("rotor speed [rpm], forward +"); ax[0].grid(alpha=.3); ax[0].legend(loc="upper right")
    ax[0].set_title(v.name)
    K = Q[:, -1, :].T
    step = max(1, len(t) // 3000)
    ax[1].imshow(K[:, ::step], aspect="auto", cmap="gray", extent=[t[0] - x0, t[-1] - x0, 360, 0])
    ax[1].set_ylabel("angle on ring [deg]"); ax[1].set_xlabel(("time since the platter stopped [s]" if a.spin else "time since lamp OFF [s]") if toff is not None else "time [s]")
    ax[1].set_title("ring kymograph: stripes slope one way = forward, the other way = reverse", fontsize=9)
    fig.tight_layout(); fig.savefig(f"{stem}_speed.png", dpi=130)
    print(json.dumps(res, indent=1)); print(f"wrote {stem}_speed.csv, {stem}_speed.png, {stem}_summary.txt")


if __name__ == "__main__":
    main()
