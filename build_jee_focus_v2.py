#!/usr/bin/env python3
"""
JEE Focus v2 — Complete Offline Android Studio Project & ZIP Generator
======================================================================
Generates:
  1. ./JEEFocusTracker/                    (Ready-to-open Android Studio project)
  2. ./JEEFocusTracker_v2_AndroidStudio.zip (Packaged ZIP archive)

Features Included:
  - Class 11th + 12th PCM Syllabus + Custom Chapters/Topics
  - Daily Planner (1-10 chapters/day), Choose Chapters & Balanced Randomize
  - Sequential Revision -> PYQ Practice -> Completed checkboxes
  - Daily Commitment Lock-in (+50 pts/chapter completed, -100 pts/chapter missed)
  - Negative Points Debt & Recovery (debt carries past midnight; positive resets to 0)
  - Timestamp-accurate Study Timer (Stopwatch + Countdown, 1 min = +1 pt)
  - Native Opal-Style App Blocker (AccessibilityService) + Strict Mode + Overlay
  - ExamGOAL Offline PDF Vault & Native PdfRenderer Viewer with 3-Hr Exam Timer
  - Past Year Papers (2012-2026) for JEE Mains & JEE Advanced + Score History
  - Native Android JSON Backup Export & Import (100% Offline, zero INTERNET permission)

Usage:
  python3 build_jee_focus_v2.py
"""

import os
import struct
import zlib
import zipfile
from pathlib import Path

ROOT_DIR = Path("JEEFocusTracker")
ZIP_NAME = Path("JEEFocusTracker_v2_AndroidStudio.zip")


def make_shield_icon_png(size: int) -> bytes:
    """
    Generates a crisp RGBA PNG launcher icon (dark background, indigo shield,
    emerald checkmark) using only Python's standard library (zlib + struct).
    """
    bg = (11, 13, 17, 255)
    indigo = (99, 102, 241, 255)
    emerald = (16, 185, 129, 255)

    def inside_shield(nx: float, ny: float, scale: float) -> bool:
        x = abs(nx - 0.5) / scale
        y = (ny - 0.5) / scale
        if y < -0.32 or y > 0.36:
            return False
        if y < -0.18:
            # Top angled roof of shield
            max_x = 0.28 * (y + 0.32) / 0.14
            return x <= max_x
        if y <= 0.06:
            return x <= 0.28
        # Bottom tapered curve
        t = (y - 0.06) / 0.30
        max_x = 0.28 * (1.0 - t * t * 0.92)
        return x <= max_x

    def dist_to_segment(px, py, ax, ay, bx, by) -> float:
        vx, vy = bx - ax, by - ay
        wx, wy = px - ax, py - ay
        c1 = vx * wx + vy * wy
        if c1 <= 0.0:
            return ((px - ax) ** 2 + (py - ay) ** 2) ** 0.5
        c2 = vx * vx + vy * vy
        if c2 <= c1:
            return ((px - bx) ** 2 + (py - by) ** 2) ** 0.5
        b = c1 / c2
        proj_x, proj_y = ax + b * vx, ay + b * vy
        return ((px - proj_x) ** 2 + (py - proj_y) ** 2) ** 0.5

    raw_rows = bytearray()
    for py in range(size):
        raw_rows.append(0)  # PNG filter type 0 (None)
        ny = (py + 0.5) / size
        for px in range(size):
            nx = (px + 0.5) / size
            d1 = dist_to_segment(nx, ny, 0.41, 0.52, 0.48, 0.59)
            d2 = dist_to_segment(nx, ny, 0.48, 0.59, 0.61, 0.44)
            if min(d1, d2) <= 0.036:
                r, g, b, a = emerald
            elif inside_shield(nx, ny, 1.0) and not inside_shield(nx, ny, 0.74):
                r, g, b, a = indigo
            else:
                r, g, b, a = bg
            raw_rows.extend((r, g, b, a))

    def png_chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=9)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", idat)
        + png_chunk(b"IEND", b"")
    )


# ============================================================================
# EMBEDDED OFFLINE ANDROID WEBVIEW UI (assets/index.html)
# ============================================================================
ASSETS_INDEX_HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>JEE Focus</title>
  <style>
    :root {
      --bg: #0B0D11;
      --surface: #141820;
      --surface-2: #1B212D;
      --border: #252D3D;
      --text: #F3F5F8;
      --muted: #8E9AB0;
      --indigo: #6366F1;
      --indigo-soft: rgba(99, 102, 241, 0.16);
      --emerald: #10B981;
      --emerald-soft: rgba(16, 185, 129, 0.15);
      --rose: #F43F5E;
      --rose-soft: rgba(244, 63, 94, 0.15);
      --amber: #F59E0B;
      --amber-soft: rgba(245, 158, 11, 0.15);
      --phys: #38BDF8;
      --chem: #A78BFA;
      --math: #FB923C;
      --radius: 14px;
    }

    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }

    html, body {
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Roboto", "Segoe UI", sans-serif;
      font-size: 14px;
      line-height: 1.45;
      overscroll-behavior: none;
    }

    .app-shell {
      width: 100%;
      max-width: 540px;
      min-height: 100vh;
      margin: 0 auto;
      background: var(--bg);
      padding-bottom: 84px;
    }

    /* Sticky Top Bar */
    .topbar {
      position: sticky;
      top: 0;
      z-index: 30;
      background: rgba(11, 13, 17, 0.96);
      border-bottom: 1px solid var(--border);
      padding: 12px 15px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }
    .brand { font-size: 17px; font-weight: 800; letter-spacing: -0.02em; }
    .brand span { color: var(--indigo); }
    .status-pills { display: flex; align-items: center; gap: 6px; }
    .pill {
      font-size: 11px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      color: var(--text);
      white-space: nowrap;
      cursor: pointer;
    }
    .pill.pts { color: var(--emerald); border-color: rgba(16,185,129,0.4); background: var(--emerald-soft); }
    .pill.debt { color: var(--rose); border-color: rgba(244,63,94,0.45); background: var(--rose-soft); }
    .pill.locked { color: var(--rose); border-color: rgba(244,63,94,0.38); background: var(--rose-soft); }
    .pill.unlocked { color: var(--amber); border-color: rgba(245,158,11,0.4); background: var(--amber-soft); }

    /* Tabs */
    .tab-pane { display: none; padding: 14px 14px 20px; }
    .tab-pane.active { display: block; }

    /* Cards & Layout */
    .section-label {
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      margin: 14px 2px 8px;
    }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 14px;
      margin-bottom: 12px;
    }
    .card.commit-ready {
      border-color: rgba(99, 102, 241, 0.55);
      background: linear-gradient(180deg, rgba(99,102,241,0.11), var(--surface));
    }
    .card.commit-active {
      border-color: rgba(16, 185, 129, 0.45);
      background: linear-gradient(180deg, rgba(16,185,129,0.09), var(--surface));
    }
    .card.debt-card {
      border-color: rgba(244, 63, 94, 0.55);
      background: linear-gradient(180deg, rgba(244,63,94,0.13), var(--surface));
    }
    .card-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 10px;
    }
    .card-title { font-size: 14px; font-weight: 700; color: var(--text); }
    .muted { color: var(--muted); font-size: 12px; }
    .row { display: flex; align-items: center; gap: 8px; }
    .row-between { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
    .wrap { flex-wrap: wrap; }

    /* Buttons */
    .btn, button {
      font-family: inherit;
      cursor: pointer;
      border-radius: 10px;
      font-weight: 600;
      font-size: 13px;
      padding: 9px 13px;
      color: var(--text);
      background: var(--surface-2);
      border: 1px solid var(--border);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      text-decoration: none;
      transition: opacity 0.15s, transform 0.08s;
    }
    .btn:active, button:active { transform: scale(0.98); }
    .btn-primary { background: var(--indigo); border-color: var(--indigo); color: #fff; }
    .btn-emerald { background: var(--emerald); border-color: var(--emerald); color: #052217; }
    .btn-rose { background: var(--rose-soft); border-color: rgba(244,63,94,0.45); color: var(--rose); }
    .btn-amber { background: var(--amber-soft); border-color: rgba(245,158,11,0.45); color: var(--amber); }
    .btn-secondary { background: var(--surface-2); border-color: var(--border); color: var(--text); }
    .btn-outline { background: transparent; border-color: var(--border); color: var(--muted); }
    .btn-sm { padding: 7px 11px; font-size: 12px; border-radius: 9px; }
    .btn-xs { padding: 5px 9px; font-size: 11px; border-radius: 8px; }
    .btn-full { width: 100%; }
    button:disabled, .btn:disabled { opacity: 0.42; cursor: not-allowed; }

    /* Inputs */
    input[type="text"], input[type="number"], select, textarea {
      width: 100%;
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 9px 11px;
      font-family: inherit;
      font-size: 13px;
      outline: none;
    }
    input:focus, select:focus, textarea:focus { border-color: var(--indigo); }
    textarea { min-height: 92px; resize: vertical; }

    /* Tags */
    .tag {
      display: inline-flex;
      align-items: center;
      font-size: 10.5px;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 6px;
      background: var(--surface-2);
      color: var(--muted);
      letter-spacing: 0.02em;
    }
    .tag-Physics { color: var(--phys); background: rgba(56,189,248,0.14); }
    .tag-Chemistry { color: var(--chem); background: rgba(167,139,250,0.14); }
    .tag-Mathematics { color: var(--math); background: rgba(251,146,60,0.14); }
    .tag-emerald { color: var(--emerald); background: var(--emerald-soft); }
    .tag-rose { color: var(--rose); background: var(--rose-soft); }
    .tag-indigo { color: #A5B4FC; background: var(--indigo-soft); }

    /* Progress Bar */
    .progress-track {
      width: 100%;
      height: 7px;
      border-radius: 999px;
      background: var(--bg);
      overflow: hidden;
      border: 1px solid var(--border);
    }
    .progress-fill {
      height: 100%;
      background: var(--emerald);
      border-radius: 999px;
      transition: width 0.25s ease;
    }

    /* Stepper */
    .stepper {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--bg);
      padding: 4px;
      border-radius: 10px;
      border: 1px solid var(--border);
    }
    .stepper button { width: 30px; height: 30px; padding: 0; font-size: 15px; border-radius: 7px; }
    .stepper span { min-width: 24px; text-align: center; font-weight: 700; }

    /* Today Chapter Cards */
    .chap-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 13px;
      padding: 12px;
      margin-bottom: 10px;
    }
    .chap-card.done { border-color: rgba(16,185,129,0.48); background: rgba(16,185,129,0.05); }
    .chap-name { font-weight: 600; font-size: 14px; margin: 6px 0 9px; cursor: pointer; }
    .steps-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }
    .step-btn {
      padding: 9px 5px;
      font-size: 11px;
      border-radius: 9px;
      background: var(--bg);
      border: 1px solid var(--border);
      color: var(--muted);
    }
    .step-btn.checked {
      background: var(--emerald-soft);
      border-color: rgba(16,185,129,0.5);
      color: var(--emerald);
    }

    /* Segmented */
    .segmented {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 4px;
      background: var(--bg);
      padding: 4px;
      border-radius: 11px;
      border: 1px solid var(--border);
      margin-bottom: 12px;
    }
    .segmented button { background: transparent; border: none; color: var(--muted); padding: 8px; }
    .segmented button.active { background: var(--surface-2); color: var(--text); border: 1px solid var(--border); }

    /* Clock */
    .clock-display {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 42px;
      font-weight: 800;
      text-align: center;
      letter-spacing: 0.03em;
      margin: 10px 0 6px;
    }

    /* Chips */
    .chips { display: flex; gap: 6px; overflow-x: auto; padding-bottom: 6px; scrollbar-width: none; }
    .chips::-webkit-scrollbar { display: none; }
    .chip {
      white-space: nowrap;
      padding: 6px 11px;
      border-radius: 999px;
      font-size: 12px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      color: var(--muted);
    }
    .chip.active { background: var(--indigo-soft); border-color: var(--indigo); color: var(--text); }

    /* Syllabus & App Rows */
    .syl-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 11px 12px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      margin-bottom: 8px;
    }
    .syl-item.done { border-color: rgba(16,185,129,0.45); }

    /* Custom Switch */
    .switch {
      width: 44px;
      height: 24px;
      border-radius: 999px;
      background: #2B3447;
      border: 1px solid var(--border);
      padding: 2px;
      position: relative;
      flex-shrink: 0;
      transition: background 0.2s;
    }
    .switch::after {
      content: "";
      position: absolute;
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: #fff;
      top: 2px;
      left: 2px;
      transition: transform 0.2s;
    }
    .switch.on { background: var(--indigo); border-color: var(--indigo); }
    .switch.on.strict-sw { background: var(--rose); border-color: var(--rose); }
    .switch.on::after { transform: translateX(20px); }

    .perm-row, .app-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 9px 0;
      border-bottom: 1px solid var(--border);
    }
    .perm-row:last-child, .app-row:last-child { border-bottom: none; }
    .app-list-box {
      max-height: 280px;
      overflow-y: auto;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 11px;
      padding: 2px 10px;
    }
    .app-icon-dot {
      width: 30px;
      height: 30px;
      border-radius: 8px;
      background: var(--surface-2);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      margin-right: 9px;
      font-size: 14px;
      font-weight: 700;
      color: var(--indigo);
      flex-shrink: 0;
    }

    /* Stat Grid & Vault Box */
    .stat-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; }
    .stat-box {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 11px;
      padding: 11px;
      text-align: center;
    }
    .stat-val { font-size: 20px; font-weight: 800; }
    .stat-lbl { font-size: 11px; color: var(--muted); margin-top: 2px; }
    .vault-box {
      background: var(--bg);
      border: 1px dashed var(--border);
      border-radius: 12px;
      padding: 12px;
    }
    .vault-box.has-file { border-style: solid; border-color: rgba(16,185,129,0.45); }

    /* Bottom Nav */
    .bottom-nav {
      position: fixed;
      bottom: 0;
      left: 50%;
      transform: translateX(-50%);
      width: 100%;
      max-width: 540px;
      z-index: 40;
      background: rgba(14, 17, 23, 0.98);
      border-top: 1px solid var(--border);
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      padding: 6px 4px 10px;
    }
    .nav-btn {
      background: transparent;
      border: none;
      color: var(--muted);
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 3px;
      padding: 5px 2px;
      font-size: 10.5px;
      font-weight: 600;
    }
    .nav-btn .ico { font-size: 17px; line-height: 1; }
    .nav-btn.active { color: var(--indigo); }

    /* Modals */
    .modal-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      z-index: 70;
      background: rgba(0, 0, 0, 0.80);
      align-items: flex-end;
      justify-content: center;
    }
    .modal-backdrop.open { display: flex; }
    .modal-sheet {
      width: 100%;
      max-width: 540px;
      max-height: 88vh;
      overflow-y: auto;
      background: var(--surface);
      border-top: 1px solid var(--border);
      border-radius: 18px 18px 0 0;
      padding: 16px;
    }
    .modal-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 12px;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--border);
    }

    /* Toast */
    .toast {
      position: fixed;
      bottom: 84px;
      left: 50%;
      transform: translateX(-50%);
      background: #1F2636;
      color: #fff;
      border: 1px solid var(--border);
      padding: 9px 14px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      z-index: 95;
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.2s;
      max-width: 90vw;
      text-align: center;
    }
    .toast.show { opacity: 1; }
  </style>
</head>
<body>
  <div class="app-shell">
    <!-- STICKY TOP BAR -->
    <header class="topbar">
      <div class="brand">JEE <span>Focus</span></div>
      <div class="status-pills">
        <div class="pill pts" id="top-pts-pill" onclick="switchTab('focus')">0 pts</div>
        <div class="pill locked" id="top-blocker-pill" onclick="switchTab('focus')">Locked</div>
      </div>
    </header>

    <!-- ==================== TAB 1: TODAY ==================== -->
    <section class="tab-pane active" id="pane-today">
      <div class="card debt-card" id="penalty-banner" style="display:none;">
        <div class="row-between">
          <div>
            <div style="font-weight:700; color:var(--rose); font-size:13px;">Midnight Commitment Penalty</div>
            <div class="muted" id="penalty-banner-text" style="color:var(--text); margin-top:4px;"></div>
          </div>
          <button class="btn-xs btn-secondary" onclick="dismissPenaltyNotice()">OK</button>
        </div>
      </div>

      <div class="card">
        <div class="row-between">
          <div>
            <div style="font-weight:700; font-size:15px;">Today's Plan</div>
            <div class="muted" id="today-date"></div>
          </div>
          <div class="stepper" id="daily-stepper-wrap" title="Chapters per day (1 to 10)">
            <button onclick="changeDailyTarget(-1)">−</button>
            <span id="daily-target-val">2</span>
            <button onclick="changeDailyTarget(1)">+</button>
          </div>
        </div>

        <div style="margin-top:12px;">
          <div class="row-between" style="margin-bottom:6px;">
            <span class="muted" id="today-prog-text">0 of 0 completed</span>
            <span class="muted" id="today-study-badge">Studied: 0m</span>
          </div>
          <div class="progress-track"><div class="progress-fill" id="today-prog-bar" style="width:0%"></div></div>
        </div>

        <div class="row" id="today-draft-actions" style="margin-top:12px;">
          <button class="btn btn-primary btn-full" onclick="randomizeToday()">Randomize (<span id="rand-count-lbl">2</span>)</button>
          <button class="btn btn-secondary btn-full" onclick="openChooseModal()">Choose Chapters</button>
        </div>
      </div>

      <div id="today-commitment-area"></div>
      <div id="today-chapters-list"></div>
    </section>

    <!-- ==================== TAB 2: FOCUS ==================== -->
    <section class="tab-pane" id="pane-focus">
      <!-- Study Timer -->
      <div class="card">
        <div class="card-header">
          <div class="card-title">Study Timer</div>
          <span class="tag tag-emerald">1 min = +1 pt</span>
        </div>

        <div class="segmented">
          <button class="active" id="mode-stopwatch" onclick="setStudyMode('stopwatch')">Stopwatch</button>
          <button id="mode-countdown" onclick="setStudyMode('countdown')">Countdown</button>
        </div>

        <div id="countdown-presets" style="display:none; margin-bottom:10px;">
          <div class="row wrap">
            <button class="btn-xs btn-secondary" onclick="setCountdownMins(25)">25m</button>
            <button class="btn-xs btn-secondary" onclick="setCountdownMins(45)">45m</button>
            <button class="btn-xs btn-secondary" onclick="setCountdownMins(60)">60m</button>
            <button class="btn-xs btn-secondary" onclick="setCountdownMins(90)">90m</button>
            <input type="number" id="custom-countdown-input" min="1" max="360" placeholder="Custom min" style="width:105px; padding:5px 8px; font-size:12px;" onchange="applyCustomCountdown()">
          </div>
        </div>

        <div class="clock-display" id="study-clock">00:00:00</div>
        <div class="muted" id="study-next-pt-hint" style="text-align:center; margin-bottom:7px;">0 / 60s toward next +1 pt</div>
        <div class="progress-track" style="margin-bottom:12px;">
          <div class="progress-fill" id="study-pt-bar" style="width:0%; background:var(--indigo);"></div>
        </div>

        <div class="row">
          <button class="btn btn-emerald btn-full" id="btn-study-toggle" onclick="toggleStudyTimer()">Start Studying</button>
          <button class="btn btn-secondary" onclick="resetStudyTimer()">Reset</button>
        </div>
      </div>

      <!-- Points Vault -->
      <div class="card" id="points-vault-card">
        <div class="card-header">
          <div class="card-title">Points Vault</div>
          <span class="muted" id="midnight-countdown">Resets in --:--:--</span>
        </div>

        <div id="debt-alert-box" style="display:none; background:var(--rose-soft); border:1px solid rgba(244,63,94,0.45); border-radius:10px; padding:10px; margin-bottom:10px;">
          <div style="font-weight:700; color:var(--rose); font-size:13px;" id="debt-alert-title">Point Debt Active</div>
          <div class="muted" id="debt-alert-desc" style="color:var(--text); margin-top:3px;"></div>
        </div>

        <div class="stat-grid" style="margin-bottom:10px;">
          <div class="stat-box">
            <div class="stat-val" id="vault-pts-val" style="color:var(--emerald);">0</div>
            <div class="stat-lbl" id="vault-pts-lbl">Available Points</div>
          </div>
          <div class="stat-box">
            <div class="stat-val" id="vault-study-val">0m</div>
            <div class="stat-lbl">Today (+<span id="vault-earned-val">0</span> / −<span id="vault-spent-val">0</span>)</div>
          </div>
        </div>

        <div id="unlock-active-banner" style="display:none; background:var(--amber-soft); border:1px solid rgba(245,158,11,0.45); border-radius:10px; padding:9px; margin-bottom:10px; text-align:center;">
          <div style="font-weight:700; color:var(--amber); font-size:13px;">Blocked Apps Temporarily Unlocked</div>
          <div class="muted" style="color:var(--text); margin-top:2px;">Re-locks automatically in <strong id="unlock-rem-clock">00:00</strong></div>
        </div>

        <div class="muted" style="margin-bottom:9px;">
          Trade <strong>10 pts = 1 min</strong> of unblock. Unused positive points reset at 12:00 AM midnight; negative debt carries over until paid back to 0.
        </div>
        <div class="row wrap">
          <button class="btn-sm btn-primary" id="btn-trade-1" onclick="tradePoints(1)">1 min (10 pts)</button>
          <button class="btn-sm btn-primary" id="btn-trade-3" onclick="tradePoints(3)">3 min (30 pts)</button>
          <button class="btn-sm btn-primary" id="btn-trade-5" onclick="tradePoints(5)">5 min (50 pts)</button>
          <button class="btn-sm btn-primary" id="btn-trade-10" onclick="tradePoints(10)">10 min (100 pts)</button>
        </div>
      </div>

      <!-- Distraction-Free App Blocker -->
      <div class="card">
        <div class="card-header">
          <div class="card-title">Distraction-Free App Blocker</div>
          <span class="tag tag-rose" id="blocker-count-tag">0 blocked</span>
        </div>

        <div class="vault-box" style="border-style:solid; margin-bottom:10px;">
          <div class="perm-row">
            <div>
              <div style="font-weight:700; font-size:12.5px;">Accessibility Service</div>
              <div class="muted" style="font-size:11px;">Required to detect & block selected apps</div>
            </div>
            <button class="btn-xs btn-primary" id="perm-acc-btn" onclick="openNativeAcc()">Enable</button>
          </div>
          <div class="perm-row">
            <div>
              <div style="font-weight:700; font-size:12.5px;">Display Over Other Apps</div>
              <div class="muted" style="font-size:11px;">Instant lock screen over blocked apps</div>
            </div>
            <button class="btn-xs btn-primary" id="perm-ovl-btn" onclick="openNativeOvl()">Enable</button>
          </div>
          <button class="btn btn-outline btn-xs btn-full" style="margin-top:6px;" onclick="openNativeAppInfo()">
            Open App Info (Android 13+ Allow Restricted Settings)
          </button>
        </div>

        <div class="perm-row">
          <div>
            <div style="font-weight:700; font-size:13px;">App Blocker Active</div>
            <div class="muted" style="font-size:11.5px;">Blocks selected apps whenever locked</div>
          </div>
          <button class="switch on" id="sw-blocker" onclick="toggleBlockerMaster()"></button>
        </div>

        <div class="perm-row" style="margin-bottom:10px;">
          <div style="padding-right:10px;">
            <div style="font-weight:700; font-size:13px; color:var(--rose);">Strict Mode</div>
            <div class="muted" style="font-size:11.5px;">Blocks Settings / Accessibility / Uninstall bypass & locks toggles while blocked. Trade 10 usable pts or wait for midnight to change.</div>
          </div>
          <button class="switch strict-sw" id="sw-strict" onclick="toggleStrictMode()"></button>
        </div>

        <input type="text" id="app-search" placeholder="Search installed apps to block..." oninput="renderBlockerCard()" style="margin-bottom:8px;">
        <div class="app-list-box" id="blocked-apps-list"></div>
      </div>
    </section>

    <!-- ==================== TAB 3: SYLLABUS & PYQS ==================== -->
    <section class="tab-pane" id="pane-syllabus">
      <div class="card">
        <div class="card-header">
          <div class="card-title">11th + 12th Syllabus & PYQs</div>
          <button class="btn-xs btn-primary" onclick="openAddChapterModal()">+ Add Chapter</button>
        </div>
        <input type="text" id="syl-search" placeholder="Search chapters or topics..." oninput="renderSyllabus()" style="margin-bottom:8px;">
        <div class="chips" id="syl-subject-chips">
          <button class="chip active" onclick="setSylFilter('subject','All',this)">All Subjects</button>
          <button class="chip" onclick="setSylFilter('subject','Physics',this)">Physics</button>
          <button class="chip" onclick="setSylFilter('subject','Chemistry',this)">Chemistry</button>
          <button class="chip" onclick="setSylFilter('subject','Mathematics',this)">Mathematics</button>
        </div>
        <div class="chips" id="syl-class-chips">
          <button class="chip active" onclick="setSylFilter('cls','All',this)">11th + 12th</button>
          <button class="chip" onclick="setSylFilter('cls','11th',this)">Class 11th</button>
          <button class="chip" onclick="setSylFilter('cls','12th',this)">Class 12th</button>
          <button class="chip" onclick="setSylFilter('status','Pending',this)">Pending</button>
          <button class="chip" onclick="setSylFilter('status','Completed',this)">Completed</button>
        </div>
      </div>
      <div id="syl-list"></div>
    </section>

    <!-- ==================== TAB 4: PAST PAPERS (2012-2026) ==================== -->
    <section class="tab-pane" id="pane-papers">
      <div class="card">
        <div class="card-header">
          <div class="card-title">Past Year Papers (2012–2026)</div>
          <span class="tag tag-emerald">ExamGOAL Vault</span>
        </div>

        <div class="segmented">
          <button class="active" id="paper-tab-mains" onclick="setPaperExam('Mains')">JEE Mains</button>
          <button id="paper-tab-adv" onclick="setPaperExam('Advanced')">JEE Advanced</button>
        </div>

        <div class="row" style="margin-bottom:10px;">
          <div style="flex:1;">
            <div class="muted" style="margin-bottom:4px;">Year</div>
            <select id="paper-year" onchange="populateShifts()"></select>
          </div>
          <div style="flex:2;">
            <div class="muted" style="margin-bottom:4px;">Day & Shift / Paper</div>
            <select id="paper-shift" onchange="updatePaperVaultUI()"></select>
          </div>
        </div>

        <div class="vault-box" id="shift-vault-box" style="margin-bottom:10px;">
          <div class="row-between" style="margin-bottom:6px;">
            <div style="font-weight:700; font-size:13px;" id="shift-pdf-status">No local PDF attached yet</div>
            <span class="tag tag-emerald" id="shift-pdf-badge" style="display:none;">Offline Ready</span>
          </div>
          <div class="muted" style="margin-bottom:9px;">Download this shift PDF from ExamGOAL once, then attach it permanently to solve offline with a pinned 3-hour timer.</div>
          <div class="row">
            <button class="btn btn-sm btn-primary btn-full" id="btn-examgoal-paper">1. ExamGOAL PDFs</button>
            <button class="btn btn-sm btn-emerald btn-full" id="btn-attach-shift-pdf">2. Attach PDF</button>
          </div>
        </div>

        <button class="btn btn-emerald btn-full" id="btn-start-exam">Start 3-Hr Exam Mode</button>
      </div>

      <div class="card" id="inline-exam-card">
        <div class="card-header">
          <div class="card-title" id="inline-exam-title">Exam Shift Timer</div>
          <span class="muted">3 Hours</span>
        </div>
        <div class="clock-display" id="inline-exam-clock" style="font-size:36px;">03:00:00</div>
        <div class="row" style="margin-bottom:12px;">
          <button class="btn btn-primary btn-full" id="btn-inline-exam-toggle" onclick="toggleInlineExamTimer()">Start Timer</button>
          <button class="btn btn-secondary" onclick="resetInlineExamTimer()">Reset</button>
        </div>

        <div style="border-top:1px solid var(--border); padding-top:11px;">
          <div class="muted" style="margin-bottom:7px;">Log Attempt Score (+4 / −1 or Custom Total):</div>
          <div class="row" style="margin-bottom:8px;">
            <input type="number" id="score-correct" placeholder="Correct" min="0" max="90">
            <input type="number" id="score-wrong" placeholder="Wrong" min="0" max="90">
            <input type="number" id="score-custom" placeholder="Total" min="-100" max="400">
          </div>
          <button class="btn btn-sm btn-secondary btn-full" onclick="savePaperAttempt()">Save Attempt to History</button>
        </div>
      </div>
    </section>

    <!-- ==================== TAB 5: STATS & BACKUP ==================== -->
    <section class="tab-pane" id="pane-stats">
      <div class="card" style="text-align:center;">
        <div class="card-header">
          <div class="card-title">Overall JEE Mastery</div>
          <span class="tag tag-emerald" id="stats-streak-tag">0 day streak</span>
        </div>
        <svg width="132" height="132" viewBox="0 0 120 120" style="margin:6px auto; display:block;">
          <circle cx="60" cy="60" r="50" fill="none" stroke="#1E2534" stroke-width="10"></circle>
          <circle id="stats-ring" cx="60" cy="60" r="50" fill="none" stroke="#10B981" stroke-width="10"
                  stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="314.16"
                  transform="rotate(-90 60 60)"></circle>
          <text x="60" y="57" text-anchor="middle" fill="#F3F5F8" font-size="22" font-weight="800" id="stats-pct">0%</text>
          <text x="60" y="74" text-anchor="middle" fill="#8E9AB0" font-size="10.5" id="stats-frac">0 / 0</text>
        </svg>
        <div id="stats-subjects" style="text-align:left; margin-top:10px;"></div>
      </div>

      <div class="stat-grid" style="margin-bottom:12px;">
        <div class="stat-box">
          <div class="stat-val" id="stats-lifetime">0h 0m</div>
          <div class="stat-lbl">Lifetime Study</div>
        </div>
        <div class="stat-box">
          <div class="stat-val" id="stats-pdfs">0</div>
          <div class="stat-lbl">Offline PDFs Stored</div>
        </div>
      </div>

      <div class="section-label">Recent Paper Attempts</div>
      <div class="card" id="stats-attempts"></div>

      <div class="section-label">Offline Backup (JSON)</div>
      <div class="card">
        <div class="row">
          <button class="btn btn-secondary btn-full" onclick="exportBackupJson()">Export JSON</button>
          <button class="btn btn-secondary btn-full" onclick="importBackupJson()">Import JSON</button>
        </div>
      </div>
    </section>

    <!-- BOTTOM NAV -->
    <nav class="bottom-nav">
      <button class="nav-btn active" data-tab="today" onclick="switchTab('today')"><span class="ico">✓</span>Today</button>
      <button class="nav-btn" data-tab="focus" onclick="switchTab('focus')"><span class="ico">◷</span>Focus</button>
      <button class="nav-btn" data-tab="syllabus" onclick="switchTab('syllabus')"><span class="ico">☰</span>Syllabus</button>
      <button class="nav-btn" data-tab="papers" onclick="switchTab('papers')"><span class="ico">▤</span>Papers</button>
      <button class="nav-btn" data-tab="stats" onclick="switchTab('stats')"><span class="ico">◎</span>Stats</button>
    </nav>
  </div>

  <!-- MODALS -->
  <div class="modal-backdrop" id="modal-commit">
    <div class="modal-sheet">
      <div class="modal-header">
        <div style="font-weight:700; font-size:15px;">Start Today's Commitment?</div>
        <button class="btn-xs btn-secondary" onclick="closeModal('modal-commit')">Cancel</button>
      </div>
      <div class="muted" style="margin-bottom:10px;">Once locked in, these chapters become your fixed goal until 12:00 AM midnight:</div>
      <div id="commit-modal-list" style="margin-bottom:10px;"></div>
      <div class="stat-grid" style="margin-bottom:10px;">
        <div class="stat-box">
          <div class="stat-val" id="commit-modal-gain" style="color:var(--emerald); font-size:17px;">+0 pts</div>
          <div class="stat-lbl">+50 pts / completed</div>
        </div>
        <div class="stat-box">
          <div class="stat-val" id="commit-modal-risk" style="color:var(--rose); font-size:17px;">−0 pts</div>
          <div class="stat-lbl">−100 pts / missed</div>
        </div>
      </div>
      <div class="muted" style="font-size:11.5px; margin-bottom:12px;">
        If your balance drops below 0 from missed chapters, earned points first pay your debt back to 0 before you can trade them to unlock apps.
      </div>
      <button class="btn btn-emerald btn-full" onclick="confirmStartCommitment()">Lock Goal & Start Commitment</button>
    </div>
  </div>

  <div class="modal-backdrop" id="modal-choose">
    <div class="modal-sheet">
      <div class="modal-header">
        <div style="font-weight:700;">Choose Today's Chapters (max <span id="choose-max-lbl">2</span>)</div>
        <button class="btn-xs btn-secondary" onclick="closeModal('modal-choose')">Done</button>
      </div>
      <input type="text" id="choose-search" placeholder="Search chapters..." oninput="renderChooseList()" style="margin-bottom:10px;">
      <div id="choose-list"></div>
    </div>
  </div>

  <div class="modal-backdrop" id="modal-add-chap">
    <div class="modal-sheet">
      <div class="modal-header">
        <div style="font-weight:700;">Add Chapter / Topic</div>
        <button class="btn-xs btn-secondary" onclick="closeModal('modal-add-chap')">Close</button>
      </div>
      <div class="muted" style="margin-bottom:5px;">Subject</div>
      <select id="new-chap-sub" style="margin-bottom:10px;">
        <option value="Physics">Physics</option>
        <option value="Chemistry">Chemistry</option>
        <option value="Mathematics">Mathematics</option>
      </select>
      <div class="muted" style="margin-bottom:5px;">Class</div>
      <select id="new-chap-cls" style="margin-bottom:10px;">
        <option value="11th">11th</option>
        <option value="12th">12th</option>
      </select>
      <div class="muted" style="margin-bottom:5px;">Chapter or Custom Topic Name</div>
      <input type="text" id="new-chap-title" placeholder="e.g., Rotational Dynamics — Rolling Motion" style="margin-bottom:12px;">
      <button class="btn btn-primary btn-full" onclick="saveNewChapter()">Add to Syllabus</button>
    </div>
  </div>

  <div class="modal-backdrop" id="modal-ws">
    <div class="modal-sheet">
      <div class="modal-header">
        <div>
          <div id="ws-title" style="font-weight:700; font-size:15px;">Chapter</div>
          <div id="ws-meta" class="muted"></div>
        </div>
        <button class="btn-xs btn-secondary" onclick="closeModal('modal-ws')">Close</button>
      </div>

      <div class="muted" style="margin-bottom:6px;">Formula Sheet & Revision Notes (Auto-saved offline)</div>
      <textarea id="ws-notes" placeholder="Key formulas, exceptions, mistakes to remember..." oninput="saveWorkspaceNotes()" style="margin-bottom:12px;"></textarea>

      <div class="segmented">
        <button class="active" id="ws-tab-mains" onclick="setWorkspaceExam('Mains')">JEE Mains PYQs</button>
        <button id="ws-tab-adv" onclick="setWorkspaceExam('Advanced')">JEE Advanced PYQs</button>
      </div>

      <div class="vault-box" style="margin-bottom:12px;">
        <div class="row-between" style="margin-bottom:6px;">
          <div style="font-weight:700; font-size:12.5px;" id="ws-pdf-status">No PDF attached</div>
          <button class="btn-xs btn-emerald" id="btn-ws-open-pdf" style="display:none;">Open Offline PDF</button>
        </div>
        <div class="row">
          <button class="btn btn-xs btn-primary btn-full" id="btn-ws-examgoal">1. ExamGOAL PDFs</button>
          <button class="btn btn-xs btn-secondary btn-full" id="btn-ws-attach">2. Attach PDF</button>
        </div>
      </div>

      <div class="row-between" style="margin-bottom:8px;">
        <div style="font-weight:700; font-size:13px;" id="ws-pyq-heading">Bookmarked JEE Mains PYQs</div>
        <button class="btn-xs btn-primary" id="btn-toggle-pyq-form">+ Add PYQ</button>
      </div>

      <div id="ws-pyq-form" class="card" style="display:none; background:var(--bg);">
        <input type="text" id="pyq-year-in" placeholder="Year / Shift (e.g., 2024 Jan 27 S1)" style="margin-bottom:8px;">
        <textarea id="pyq-q-in" placeholder="Question statement..." style="margin-bottom:8px;"></textarea>
        <input type="text" id="pyq-ans-in" placeholder="Answer / Key shortcut" style="margin-bottom:8px;">
        <button class="btn btn-sm btn-emerald btn-full" onclick="saveCustomPyq()">Save PYQ</button>
      </div>

      <div id="ws-pyq-list"></div>
    </div>
  </div>

  <div class="toast" id="toast"></div>

  <script>
    const DEFAULT_SYLLABUS = [
      // Physics 11th
      ['Physics','11th','Units, Dimensions & Errors'],
      ['Physics','11th','Kinematics (1D & 2D Motion)'],
      ['Physics','11th','Laws of Motion & Friction'],
      ['Physics','11th','Work, Energy & Power'],
      ['Physics','11th','Centre of Mass & Collisions'],
      ['Physics','11th','Rotational Motion'],
      ['Physics','11th','Gravitation'],
      ['Physics','11th','Mechanical Properties of Solids'],
      ['Physics','11th','Fluid Mechanics'],
      ['Physics','11th','Thermal Properties & Calorimetry'],
      ['Physics','11th','Kinetic Theory of Gases'],
      ['Physics','11th','Thermodynamics (Physics)'],
      ['Physics','11th','Simple Harmonic Motion (SHM)'],
      ['Physics','11th','Waves & Sound'],
      // Physics 12th
      ['Physics','12th','Electrostatics & Gauss Law'],
      ['Physics','12th','Capacitors & Dielectrics'],
      ['Physics','12th','Current Electricity'],
      ['Physics','12th','Moving Charges & Magnetism'],
      ['Physics','12th','Magnetism & Matter'],
      ['Physics','12th','Electromagnetic Induction (EMI)'],
      ['Physics','12th','Alternating Current (AC)'],
      ['Physics','12th','Electromagnetic Waves'],
      ['Physics','12th','Ray Optics & Optical Instruments'],
      ['Physics','12th','Wave Optics'],
      ['Physics','12th','Dual Nature of Radiation & Matter'],
      ['Physics','12th','Atoms & Nuclei'],
      ['Physics','12th','Semiconductors & Electronic Devices'],
      ['Physics','12th','Experimental Physics'],
      // Chemistry 11th
      ['Chemistry','11th','Some Basic Concepts (Mole Concept)'],
      ['Chemistry','11th','Structure of Atom'],
      ['Chemistry','11th','Classification of Elements & Periodicity'],
      ['Chemistry','11th','Chemical Bonding & Molecular Structure'],
      ['Chemistry','11th','Chemical Thermodynamics'],
      ['Chemistry','11th','Chemical Equilibrium'],
      ['Chemistry','11th','Ionic Equilibrium'],
      ['Chemistry','11th','Redox Reactions'],
      ['Chemistry','11th','p-Block Elements (Group 13 & 14)'],
      ['Chemistry','11th','General Organic Chemistry (GOC)'],
      ['Chemistry','11th','Isomerism'],
      ['Chemistry','11th','Hydrocarbons'],
      ['Chemistry','11th','Purification & Characterisation of Organic Compounds'],
      // Chemistry 12th
      ['Chemistry','12th','Solutions & Colligative Properties'],
      ['Chemistry','12th','Electrochemistry'],
      ['Chemistry','12th','Chemical Kinetics'],
      ['Chemistry','12th','d- and f-Block Elements'],
      ['Chemistry','12th','Coordination Compounds'],
      ['Chemistry','12th','p-Block Elements (Group 15–18)'],
      ['Chemistry','12th','Haloalkanes & Haloarenes'],
      ['Chemistry','12th','Alcohols, Phenols & Ethers'],
      ['Chemistry','12th','Aldehydes, Ketones & Carboxylic Acids'],
      ['Chemistry','12th','Amines'],
      ['Chemistry','12th','Biomolecules'],
      ['Chemistry','12th','Principles Related to Practical Chemistry'],
      // Mathematics 11th
      ['Mathematics','11th','Sets, Relations & Functions'],
      ['Mathematics','11th','Trigonometric Functions & Equations'],
      ['Mathematics','11th','Complex Numbers'],
      ['Mathematics','11th','Quadratic Equations'],
      ['Mathematics','11th','Permutations & Combinations'],
      ['Mathematics','11th','Binomial Theorem'],
      ['Mathematics','11th','Sequences & Series'],
      ['Mathematics','11th','Straight Lines'],
      ['Mathematics','11th','Circles'],
      ['Mathematics','11th','Parabola'],
      ['Mathematics','11th','Ellipse & Hyperbola'],
      ['Mathematics','11th','Limits & Derivatives'],
      ['Mathematics','11th','Statistics'],
      // Mathematics 12th
      ['Mathematics','12th','Relations & Functions (12th)'],
      ['Mathematics','12th','Inverse Trigonometric Functions'],
      ['Mathematics','12th','Matrices'],
      ['Mathematics','12th','Determinants'],
      ['Mathematics','12th','Continuity & Differentiability'],
      ['Mathematics','12th','Application of Derivatives (AOD)'],
      ['Mathematics','12th','Indefinite Integration'],
      ['Mathematics','12th','Definite Integration'],
      ['Mathematics','12th','Area Under Curves'],
      ['Mathematics','12th','Differential Equations'],
      ['Mathematics','12th','Vector Algebra'],
      ['Mathematics','12th','Three Dimensional (3D) Geometry'],
      ['Mathematics','12th','Probability']
    ];

    const STORE_KEY = 'jee_focus_apk_v2';
    let nativeInstalledApps = [];
    let nativeAccEnabled = false;
    let nativeOvlEnabled = false;

    function isNative() { return typeof window.AndroidBridge !== 'undefined'; }

    function todayKey() {
      const d = new Date();
      return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    }

    function esc(s) {
      return String(s || '').replace(/[&<>"']/g, m => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
      }[m]));
    }

    function fmtHMS(sec) {
      sec = Math.max(0, Math.floor(sec || 0));
      const h = Math.floor(sec / 3600);
      const m = Math.floor((sec % 3600) / 60);
      const s = sec % 60;
      return String(h).padStart(2, '0') + ':' + String(m).padStart(2, '0') + ':' + String(s).padStart(2, '0');
    }

    function fmtMS(sec) {
      sec = Math.max(0, Math.floor(sec || 0));
      const m = Math.floor(sec / 60);
      const s = sec % 60;
      return String(m).padStart(2, '0') + ':' + String(s).padStart(2, '0');
    }

    function showToast(msg) {
      if (!msg) return;
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.classList.add('show');
      clearTimeout(window._toastT);
      window._toastT = setTimeout(() => el.classList.remove('show'), 2700);
    }

    function openModal(id) { document.getElementById(id).classList.add('open'); }
    function closeModal(id) {
      document.getElementById(id).classList.remove('open');
      if (id === 'modal-ws') activeWsId = null;
    }

    function buildDefaultState() {
      return {
        lastDate: todayKey(),
        dailyTarget: 2,
        todayIds: [],
        streak: 0,
        lastStreakDate: null,
        points: 0,
        earnedToday: 0,
        spentToday: 0,
        studiedTodaySec: 0,
        lifetimeStudySec: 0,
        unlockUntil: 0,
        blockerActive: true,
        strictMode: false,
        blockedApps: [],
        commitment: { active: false, chapterIds: [], rewardedIds: [], date: todayKey() },
        lastPenaltyNotice: null,
        chapters: DEFAULT_SYLLABUS.map((c, i) => ({
          id: 'ch_' + (i + 1),
          subject: c[0],
          cls: c[1],
          title: c[2],
          rev: false,
          pyq: false,
          done: false,
          notes: '',
          pdfMeta: { Mains: null, Advanced: null },
          pyqs: { Mains: [], Advanced: [] }
        })),
        shiftPdfs: {},
        attempts: []
      };
    }

    function loadState() {
      try {
        const raw = localStorage.getItem(STORE_KEY);
        if (!raw) return buildDefaultState();
        const p = JSON.parse(raw);
        if (!p || !Array.isArray(p.chapters) || !p.chapters.length) return buildDefaultState();
        if (!p.commitment) p.commitment = { active: false, chapterIds: [], rewardedIds: [], date: todayKey() };
        if (!p.shiftPdfs) p.shiftPdfs = {};
        if (!p.attempts) p.attempts = [];
        return p;
      } catch (e) {
        return buildDefaultState();
      }
    }

    let state = loadState();
    function saveState() {
      try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) {}
    }

    /* ==================== NATIVE BRIDGE ==================== */
    function openNativeAcc() { if (isNative()) window.AndroidBridge.openAccessibilitySettings(); }
    function openNativeOvl() { if (isNative()) window.AndroidBridge.openOverlaySettings(); }
    function openNativeAppInfo() { if (isNative()) window.AndroidBridge.openAppInfoSettings(); }
    function openExamGoalUrl(url) {
      if (isNative()) window.AndroidBridge.openExternalUrl(url);
      else window.open(url, '_blank');
    }

    function syncFromNative() {
      if (!isNative()) return;
      try {
        flushStudyTimerDelta();
        const ns = JSON.parse(window.AndroidBridge.getNativeStateJson());
        state.points = Number(ns.points) || 0;
        state.earnedToday = Number(ns.earnedToday) || 0;
        state.spentToday = Number(ns.spentToday) || 0;
        state.studiedTodaySec = Number(ns.studiedTodaySec) || 0;
        state.lifetimeStudySec = Number(ns.lifetimeStudySec) || 0;
        state.unlockUntil = Number(ns.unlockUntilMs) || 0;
        state.blockerActive = !!ns.blockerActive;
        state.strictMode = !!ns.strictMode;
        if (Array.isArray(ns.blockedApps)) state.blockedApps = ns.blockedApps;
        state.lastPenaltyNotice = ns.lastPenaltyNotice || null;
        nativeAccEnabled = !!window.AndroidBridge.isAccessibilityEnabled();
        nativeOvlEnabled = !!window.AndroidBridge.isOverlayPermissionGranted();

        if (state.lastDate !== ns.lastResetDate) {
          state.lastDate = ns.lastResetDate || todayKey();
          state.todayIds = [];
          state.commitment = { active: false, chapterIds: [], rewardedIds: [], date: state.lastDate };
        }

        const pdfMap = JSON.parse(window.AndroidBridge.getPdfVaultJson() || '{}');
        Object.keys(pdfMap).forEach(k => {
          if (k.startsWith('ch_')) {
            const parts = k.split('_');
            const exam = parts.pop();
            const cid = parts.slice(1).join('_');
            const ch = state.chapters.find(c => c.id === cid);
            if (ch) {
              if (!ch.pdfMeta) ch.pdfMeta = { Mains: null, Advanced: null };
              ch.pdfMeta[exam] = pdfMap[k];
            }
          } else {
            state.shiftPdfs[k] = pdfMap[k];
          }
        });

        if (!nativeInstalledApps.length) {
          nativeInstalledApps = JSON.parse(window.AndroidBridge.getInstalledAppsJson() || '[]');
        }
        saveState();
        renderAll();
      } catch (e) {}
    }

    window.syncFromNative = syncFromNative;

    window.onNativePdfAttached = function(vaultKey, fileName) {
      if (vaultKey.startsWith('ch_')) {
        const parts = vaultKey.split('_');
        const exam = parts.pop();
        const cid = parts.slice(1).join('_');
        const ch = state.chapters.find(c => c.id === cid);
        if (ch) {
          if (!ch.pdfMeta) ch.pdfMeta = { Mains: null, Advanced: null };
          ch.pdfMeta[exam] = fileName;
        }
        saveState();
        renderWorkspaceExamArea();
        renderSyllabus();
        renderStats();
        showToast('Chapter PDF saved offline to vault!');
      } else {
        state.shiftPdfs[vaultKey] = fileName;
        saveState();
        updatePaperVaultUI();
        renderStats();
        showToast('Shift PDF saved offline to vault!');
      }
    };

    window.onNativeBackupImported = function(jsonText) {
      try {
        const d = JSON.parse(jsonText);
        if (!d || !Array.isArray(d.chapters)) throw new Error('Invalid');
        state.chapters = d.chapters;
        state.attempts = Array.isArray(d.attempts) ? d.attempts : [];
        state.streak = Number(d.streak) || 0;
        state.lastStreakDate = d.lastStreakDate || null;
        state.dailyTarget = Number(d.dailyTarget) || 2;
        saveState();
        renderAll();
        showToast('Backup imported successfully!');
      } catch (e) {
        showToast('Invalid JSON backup file.');
      }
    };

    /* ==================== NAV & CLOCKS ==================== */
    function switchTab(tab) {
      document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
      document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
      const pane = document.getElementById('pane-' + tab);
      const nav = document.querySelector('.nav-btn[data-tab="' + tab + '"]');
      if (pane) pane.classList.add('active');
      if (nav) nav.classList.add('active');

      if (tab === 'today') renderToday();
      if (tab === 'focus') { renderFocusVault(); renderBlockerCard(); }
      if (tab === 'syllabus') renderSyllabus();
      if (tab === 'papers') updatePaperVaultUI();
      if (tab === 'stats') renderStats();
    }
    window.switchTab = switchTab;

    function isUnlockedNow() { return (state.unlockUntil || 0) > Date.now(); }
    function isStrictControlLocked() {
      return state.strictMode && state.blockerActive && state.blockedApps.length > 0 && !isUnlockedNow();
    }

    function updateMidnightClock() {
      if (isNative() && state.lastDate !== todayKey()) {
        syncFromNative();
      }
      const now = new Date();
      const mid = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1, 0, 0, 0);
      const secLeft = Math.max(0, Math.floor((mid - now) / 1000));
      const mc = document.getElementById('midnight-countdown');
      if (mc) mc.textContent = 'Resets in ' + fmtHMS(secLeft);

      const banner = document.getElementById('unlock-active-banner');
      if (isUnlockedNow()) {
        const remSec = Math.ceil((state.unlockUntil - Date.now()) / 1000);
        banner.style.display = 'block';
        document.getElementById('unlock-rem-clock').textContent = fmtMS(remSec);
      } else {
        banner.style.display = 'none';
      }
      renderTopBar();
    }

    function renderTopBar() {
      const ptsPill = document.getElementById('top-pts-pill');
      ptsPill.textContent = state.points + ' pts';
      ptsPill.className = state.points < 0 ? 'pill debt' : 'pill pts';

      const blkPill = document.getElementById('top-blocker-pill');
      if (isUnlockedNow()) {
        const remSec = Math.ceil((state.unlockUntil - Date.now()) / 1000);
        blkPill.textContent = 'Unlocked ' + fmtMS(remSec);
        blkPill.className = 'pill unlocked';
      } else if (state.blockerActive && state.blockedApps.length > 0) {
        blkPill.textContent = state.strictMode ? 'Strict Lock' : 'Locked';
        blkPill.className = 'pill locked';
      } else {
        blkPill.textContent = 'Blocker Idle';
        blkPill.className = 'pill';
      }
    }

    /* ==================== TAB 1: TODAY & DAILY COMMITMENT ==================== */
    function dismissPenaltyNotice() {
      state.lastPenaltyNotice = null;
      if (isNative()) window.AndroidBridge.clearPenaltyNotice();
      saveState();
      renderToday();
    }

    function changeDailyTarget(delta) {
      if (state.commitment.active) {
        showToast('Today\'s commitment is locked until midnight.');
        return;
      }
      state.dailyTarget = Math.min(10, Math.max(1, state.dailyTarget + delta));
      saveState();
      renderToday();
    }

    function shuffleArr(arr) {
      const a = arr.slice();
      for (let i = a.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        const tmp = a[i]; a[i] = a[j]; a[j] = tmp;
      }
      return a;
    }

    function randomizeToday() {
      if (state.commitment.active) {
        showToast('Commitment already active for today.');
        return;
      }
      const n = state.dailyTarget;
      const pending = state.chapters.filter(c => !c.done);
      const pool = pending.length >= n ? pending : state.chapters;
      const bySub = {
        Physics: shuffleArr(pool.filter(c => c.subject === 'Physics')),
        Chemistry: shuffleArr(pool.filter(c => c.subject === 'Chemistry')),
        Mathematics: shuffleArr(pool.filter(c => c.subject === 'Mathematics'))
      };
      const subs = shuffleArr(['Physics', 'Chemistry', 'Mathematics']);
      const picked = [];
      let guard = 0;
      while (picked.length < n && guard < 120) {
        const s = subs[guard % 3];
        if (bySub[s].length) picked.push(bySub[s].pop().id);
        guard++;
      }
      state.todayIds = picked;
      saveState();
      renderToday();
      showToast('Randomized ' + picked.length + ' balanced chapters. Start Commitment when ready!');
    }

    function openCommitModal() {
      if (state.commitment.active) return;
      const ids = state.todayIds;
      if (!ids.length) { showToast('Randomize or choose chapters first.'); return; }
      document.getElementById('commit-modal-gain').textContent = '+' + (ids.length * 50) + ' pts';
      document.getElementById('commit-modal-risk').textContent = '−' + (ids.length * 100) + ' pts';
      document.getElementById('commit-modal-list').innerHTML = ids.map(id => {
        const c = state.chapters.find(x => x.id === id);
        if (!c) return '';
        return '<div style="padding:7px 10px; background:var(--bg); border:1px solid var(--border); border-radius:9px; margin-bottom:6px; display:flex; align-items:center; gap:8px;">' +
          '<span class="tag tag-' + c.subject + '">' + c.subject + '</span>' +
          '<span style="font-size:13px; font-weight:600;">' + esc(c.title) + '</span>' +
        '</div>';
      }).join('');
      openModal('modal-commit');
    }

    function confirmStartCommitment() {
      const ids = state.todayIds.slice();
      if (!ids.length) return;
      const alreadyDone = ids.filter(id => {
        const ch = state.chapters.find(x => x.id === id);
        return ch && ch.done;
      });
      state.commitment = {
        active: true,
        chapterIds: ids,
        rewardedIds: alreadyDone.slice(),
        date: todayKey()
      };
      if (isNative()) {
        window.AndroidBridge.syncCommitment(true, ids.join(','), alreadyDone.join(','));
      }
      saveState();
      closeModal('modal-commit');
      renderToday();
      showToast('Commitment locked for ' + ids.length + ' chapter' + (ids.length > 1 ? 's' : '') + '!');
    }

    function updateStreak() {
      const t = todayKey();
      if (state.lastStreakDate === t) return;
      const y = new Date();
      y.setDate(y.getDate() - 1);
      const yKey = y.getFullYear() + '-' + String(y.getMonth() + 1).padStart(2, '0') + '-' + String(y.getDate()).padStart(2, '0');
      state.streak = state.lastStreakDate === yKey ? (state.streak || 0) + 1 : 1;
      state.lastStreakDate = t;
    }

    function toggleStep(id, step) {
      const c = state.chapters.find(x => x.id === id);
      if (!c) return;
      const wasDone = !!c.done;

      if (step === 'rev') {
        c.rev = !c.rev;
        if (!c.rev) { c.pyq = false; c.done = false; }
      } else if (step === 'pyq') {
        if (!c.rev && !c.pyq) c.rev = true;
        c.pyq = !c.pyq;
        if (!c.pyq) c.done = false;
      } else if (step === 'done') {
        c.done = !c.done;
        if (c.done) { c.rev = true; c.pyq = true; updateStreak(); }
      }

      if (state.commitment.active && state.commitment.chapterIds.includes(id)) {
        const alreadyRewarded = state.commitment.rewardedIds.includes(id);
        if (c.done && !wasDone && !alreadyRewarded) {
          state.commitment.rewardedIds.push(id);
          state.points += 50;
          state.earnedToday += 50;
          if (isNative()) window.AndroidBridge.adjustCommitmentPoints(50);
          showToast('Committed chapter completed! +50 pts (Balance: ' + state.points + ' pts)');
        } else if (!c.done && wasDone && alreadyRewarded) {
          state.commitment.rewardedIds = state.commitment.rewardedIds.filter(x => x !== id);
          state.points -= 50;
          state.earnedToday = Math.max(0, state.earnedToday - 50);
          if (isNative()) window.AndroidBridge.adjustCommitmentPoints(-50);
          showToast('Chapter unchecked: −50 pts revoked (Balance: ' + state.points + ' pts)');
        }
        if (isNative()) {
          const completedCommitted = state.commitment.chapterIds.filter(cid => {
            const ch = state.chapters.find(x => x.id === cid);
            return ch && ch.done;
          });
          window.AndroidBridge.syncCommitment(true, state.commitment.chapterIds.join(','), completedCommitted.join(','));
        }
      }

      saveState();
      renderToday();
      renderFocusVault();
      renderTopBar();
    }

    function removeToday(id) {
      if (state.commitment.active) {
        showToast('Cannot remove chapters after starting commitment.');
        return;
      }
      state.todayIds = state.todayIds.filter(x => x !== id);
      saveState();
      renderToday();
    }

    function renderToday() {
      document.getElementById('today-date').textContent = new Date().toLocaleDateString(undefined, {
        weekday: 'short', month: 'short', day: 'numeric', year: 'numeric'
      });
      document.getElementById('daily-target-val').textContent = state.dailyTarget;
      document.getElementById('rand-count-lbl').textContent = state.dailyTarget;
      document.getElementById('today-study-badge').textContent = 'Studied: ' + Math.floor(state.studiedTodaySec / 60) + 'm';

      const pb = document.getElementById('penalty-banner');
      if (state.lastPenaltyNotice) {
        pb.style.display = 'block';
        document.getElementById('penalty-banner-text').textContent = state.lastPenaltyNotice;
      } else {
        pb.style.display = 'none';
      }

      const locked = !!state.commitment.active;
      document.getElementById('daily-stepper-wrap').style.display = locked ? 'none' : 'inline-flex';
      document.getElementById('today-draft-actions').style.display = locked ? 'none' : 'flex';

      const activeIds = locked ? state.commitment.chapterIds : state.todayIds;
      const chs = activeIds.map(id => state.chapters.find(c => c.id === id)).filter(Boolean);
      const doneCnt = chs.filter(c => c.done).length;
      document.getElementById('today-prog-text').textContent = doneCnt + ' of ' + chs.length + ' completed';
      document.getElementById('today-prog-bar').style.width = chs.length ? Math.round((doneCnt / chs.length) * 100) + '%' : '0%';

      const commitArea = document.getElementById('today-commitment-area');
      if (locked) {
        const rem = Math.max(0, chs.length - doneCnt);
        const earnedSoFar = state.commitment.rewardedIds.length * 50;
        const atRisk = rem * 100;
        commitArea.innerHTML =
          '<div class="card commit-active">' +
            '<div class="row-between">' +
              '<span style="font-weight:700; color:var(--emerald); font-size:13px;">DAILY COMMITMENT ACTIVE</span>' +
              '<span class="tag tag-indigo">' + doneCnt + '/' + chs.length + ' Done</span>' +
            '</div>' +
            '<div style="display:flex; justify-content:space-between; font-size:12.5px; margin-top:7px;">' +
              '<span>Earned: <strong style="color:var(--emerald);">+' + earnedSoFar + ' pts</strong></span>' +
              '<span>At Risk (Midnight): <strong style="color:' + (atRisk > 0 ? 'var(--rose)' : 'var(--emerald)') + ';">' + (atRisk > 0 ? '−' + atRisk + ' pts' : '0 pts (Safe!)') + '</strong></span>' +
            '</div>' +
          '</div>';
      } else if (chs.length > 0) {
        commitArea.innerHTML =
          '<div class="card commit-ready">' +
            '<div class="row-between" style="margin-bottom:6px;">' +
              '<span style="font-weight:700; font-size:13px;">Like these ' + chs.length + ' chapter' + (chs.length > 1 ? 's' : '') + '?</span>' +
              '<span class="tag tag-indigo">Ready to Commit</span>' +
            '</div>' +
            '<div class="muted" style="margin-bottom:10px;">Lock these as today\'s goal: <strong style="color:var(--emerald);">+50 pts/ch</strong> when completed, <strong style="color:var(--rose);">−100 pts/ch</strong> if missed at midnight.</div>' +
            '<button class="btn btn-emerald btn-full" onclick="openCommitModal()">Start Commitment (' + chs.length + ' Chapter' + (chs.length > 1 ? 's' : '') + ')</button>' +
          '</div>';
      } else {
        commitArea.innerHTML = '';
      }

      const listEl = document.getElementById('today-chapters-list');
      if (!chs.length) {
        listEl.innerHTML =
          '<div class="card" style="text-align:center; padding:26px 14px;">' +
            '<div style="font-weight:700; margin-bottom:5px;">No chapters scheduled for today</div>' +
            '<div class="muted">Tap <strong>Randomize</strong> until you like the chapters (or <strong>Choose Chapters</strong>), then start your daily commitment.</div>' +
          '</div>';
        return;
      }

      listEl.innerHTML = chs.map(c => {
        const badge = locked
          ? (c.done ? '<span class="tag tag-emerald">+50 pts</span>' : '<span class="tag tag-rose">Goal • −100 if missed</span>')
          : '';
        return '<div class="chap-card ' + (c.done ? 'done' : '') + '">' +
          '<div class="row-between">' +
            '<div class="row wrap">' +
              '<span class="tag tag-' + c.subject + '">' + c.subject + '</span>' +
              '<span class="tag">' + c.cls + '</span>' + badge +
            '</div>' +
            '<div class="row">' +
              '<button class="btn-xs btn-secondary" onclick="openWorkspace(\'' + c.id + '\')">PYQs</button>' +
              (locked ? '' : '<button class="btn-xs btn-secondary" onclick="removeToday(\'' + c.id + '\')">✕</button>') +
            '</div>' +
          '</div>' +
          '<div class="chap-name" onclick="openWorkspace(\'' + c.id + '\')">' + esc(c.title) + '</div>' +
          '<div class="steps-grid">' +
            '<button class="step-btn ' + (c.rev ? 'checked' : '') + '" onclick="toggleStep(\'' + c.id + '\',\'rev\')">' + (c.rev ? '✓ ' : '1. ') + 'Revision</button>' +
            '<button class="step-btn ' + (c.pyq ? 'checked' : '') + '" onclick="toggleStep(\'' + c.id + '\',\'pyq\')">' + (c.pyq ? '✓ ' : '2. ') + 'PYQ Pract.</button>' +
            '<button class="step-btn ' + (c.done ? 'checked' : '') + '" onclick="toggleStep(\'' + c.id + '\',\'done\')">' + (c.done ? '✓ ' : '3. ') + 'Completed</button>' +
          '</div>' +
        '</div>';
      }).join('');
    }

    function openChooseModal() {
      if (state.commitment.active) { showToast('Commitment is locked until midnight.'); return; }
      document.getElementById('choose-max-lbl').textContent = state.dailyTarget;
      document.getElementById('choose-search').value = '';
      renderChooseList();
      openModal('modal-choose');
    }

    function renderChooseList() {
      const q = document.getElementById('choose-search').value.trim().toLowerCase();
      const filtered = state.chapters.filter(c =>
        !q || c.title.toLowerCase().includes(q) || c.subject.toLowerCase().includes(q) || c.cls.toLowerCase().includes(q)
      );
      document.getElementById('choose-list').innerHTML = filtered.map(c => {
        const sel = state.todayIds.includes(c.id);
        return '<div class="syl-item ' + (sel ? 'done' : '') + '" onclick="toggleChoose(\'' + c.id + '\')">' +
          '<div>' +
            '<div class="row" style="margin-bottom:4px;"><span class="tag tag-' + c.subject + '">' + c.subject + '</span><span class="tag">' + c.cls + '</span></div>' +
            '<div style="font-weight:600; font-size:13px;">' + esc(c.title) + '</div>' +
          '</div>' +
          '<button class="btn-xs ' + (sel ? 'btn-emerald' : 'btn-secondary') + '">' + (sel ? 'Added' : 'Add') + '</button>' +
        '</div>';
      }).join('');
    }

    function toggleChoose(id) {
      if (state.todayIds.includes(id)) {
        state.todayIds = state.todayIds.filter(x => x !== id);
      } else {
        if (state.todayIds.length >= state.dailyTarget) {
          showToast('Daily limit is ' + state.dailyTarget + ' chapters.');
          return;
        }
        state.todayIds.push(id);
      }
      saveState();
      renderChooseList();
      renderToday();
    }

    /* ==================== TAB 2: TIMESTAMP-ACCURATE STUDY TIMER ==================== */
    let timerMode = 'stopwatch';
    let countdownMins = 25;
    let studyRunning = false;
    let studyElapsed = 0;
    let studySecTowardPt = 0;
    let studyLastTickMs = 0;
    let studyInterval = null;

    function setStudyMode(mode) {
      flushStudyTimerDelta();
      timerMode = mode;
      studyRunning = false;
      clearInterval(studyInterval);
      studyElapsed = 0;
      document.getElementById('mode-stopwatch').classList.toggle('active', mode === 'stopwatch');
      document.getElementById('mode-countdown').classList.toggle('active', mode === 'countdown');
      document.getElementById('countdown-presets').style.display = mode === 'countdown' ? 'block' : 'none';
      renderStudyClock();
    }

    function setCountdownMins(m) {
      countdownMins = Math.max(1, Math.min(360, Number(m) || 25));
      studyRunning = false;
      clearInterval(studyInterval);
      studyElapsed = 0;
      renderStudyClock();
    }

    function applyCustomCountdown() {
      const val = parseInt(document.getElementById('custom-countdown-input').value, 10);
      if (val > 0) setCountdownMins(val);
    }

    function flushStudyTimerDelta() {
      if (!studyRunning || !studyLastTickMs) return;
      const now = Date.now();
      let deltaSec = Math.floor((now - studyLastTickMs) / 1000);
      if (deltaSec <= 0) return;
      studyLastTickMs += deltaSec * 1000;

      if (timerMode === 'countdown') {
        const remaining = Math.max(0, countdownMins * 60 - studyElapsed);
        if (deltaSec >= remaining) {
          deltaSec = remaining;
          studyRunning = false;
          clearInterval(studyInterval);
          showToast('Countdown study session complete!');
        }
      }

      if (deltaSec > 0) {
        studyElapsed += deltaSec;
        studySecTowardPt += deltaSec;
        state.studiedTodaySec += deltaSec;
        state.lifetimeStudySec += deltaSec;

        const earnedPts = Math.floor(studySecTowardPt / 60);
        studySecTowardPt = studySecTowardPt % 60;

        if (earnedPts > 0) {
          state.points += earnedPts;
          state.earnedToday += earnedPts;
          if (isNative()) window.AndroidBridge.addStudyTick(earnedPts, earnedPts * 60);
          showToast('+' + earnedPts + ' pt earned! Balance: ' + state.points + ' pts');
        }
        saveState();
      }
    }

    function renderStudyClock() {
      const disp = timerMode === 'countdown' ? Math.max(0, countdownMins * 60 - studyElapsed) : studyElapsed;
      document.getElementById('study-clock').textContent = fmtHMS(disp);
      document.getElementById('study-next-pt-hint').textContent = state.points < 0
        ? studySecTowardPt + ' / 60s toward +1 pt (reduces debt to ' + (state.points + 1) + ' pts)'
        : studySecTowardPt + ' / 60s toward next +1 pt';
      document.getElementById('study-pt-bar').style.width = Math.round((studySecTowardPt / 60) * 100) + '%';

      const btn = document.getElementById('btn-study-toggle');
      btn.textContent = studyRunning ? 'Pause Study Timer' : 'Start Studying';
      btn.className = studyRunning ? 'btn btn-amber btn-full' : 'btn btn-emerald btn-full';
    }

    function toggleStudyTimer() {
      if (studyRunning) {
        flushStudyTimerDelta();
        studyRunning = false;
        clearInterval(studyInterval);
      } else {
        studyRunning = true;
        studyLastTickMs = Date.now();
        clearInterval(studyInterval);
        studyInterval = setInterval(() => {
          flushStudyTimerDelta();
          renderStudyClock();
          renderFocusVault();
        }, 1000);
      }
      renderStudyClock();
    }

    function resetStudyTimer() {
      flushStudyTimerDelta();
      studyRunning = false;
      clearInterval(studyInterval);
      studyElapsed = 0;
      renderStudyClock();
    }

    function renderFocusVault() {
      const card = document.getElementById('points-vault-card');
      const debtBox = document.getElementById('debt-alert-box');
      const ptsVal = document.getElementById('vault-pts-val');
      const ptsLbl = document.getElementById('vault-pts-lbl');
      const bal = state.points;

      ptsVal.textContent = bal;
      if (bal < 0) {
        card.classList.add('debt-card');
        debtBox.style.display = 'block';
        ptsVal.style.color = 'var(--rose)';
        ptsLbl.textContent = 'Point Debt (Pay to 0)';
        document.getElementById('debt-alert-title').textContent = 'Negative Balance: ' + bal + ' pts';
        document.getElementById('debt-alert-desc').textContent =
          'Earn ' + Math.abs(bal) + ' pts (Study Timer or committed chapters) to reach 0 before points become usable.';
      } else {
        card.classList.remove('debt-card');
        debtBox.style.display = 'none';
        ptsVal.style.color = 'var(--emerald)';
        ptsLbl.textContent = 'Available Points';
      }

      document.getElementById('vault-study-val').textContent = Math.floor(state.studiedTodaySec / 60) + 'm';
      document.getElementById('vault-earned-val').textContent = state.earnedToday;
      document.getElementById('vault-spent-val').textContent = state.spentToday;

      document.getElementById('btn-trade-1').disabled = bal < 10;
      document.getElementById('btn-trade-3').disabled = bal < 30;
      document.getElementById('btn-trade-5').disabled = bal < 50;
      document.getElementById('btn-trade-10').disabled = bal < 100;

      renderStudyClock();
      renderTopBar();
    }

    function tradePoints(mins) {
      const cost = mins * 10;
      if (state.points < 0) {
        showToast('Point debt active (' + state.points + ' pts). Clear debt to 0 first.');
        return;
      }
      if (state.points < cost) {
        showToast('Need ' + cost + ' pts (you have ' + state.points + ' pts). Study more!');
        return;
      }
      if (isNative()) {
        if (!window.AndroidBridge.tradePoints(mins)) {
          showToast('Not enough positive points to unlock.');
          return;
        }
        syncFromNative();
        showToast('Unlocked apps for ' + mins + ' min (−' + cost + ' pts)!');
      }
    }

    function renderBlockerCard() {
      const accBtn = document.getElementById('perm-acc-btn');
      accBtn.textContent = nativeAccEnabled ? 'Active' : 'Enable';
      accBtn.className = nativeAccEnabled ? 'btn-xs btn-emerald' : 'btn-xs btn-primary';

      const ovlBtn = document.getElementById('perm-ovl-btn');
      ovlBtn.textContent = nativeOvlEnabled ? 'Granted' : 'Enable';
      ovlBtn.className = nativeOvlEnabled ? 'btn-xs btn-emerald' : 'btn-xs btn-primary';

      document.getElementById('sw-blocker').classList.toggle('on', !!state.blockerActive);
      document.getElementById('sw-strict').classList.toggle('on', !!state.strictMode);
      document.getElementById('blocker-count-tag').textContent = state.blockedApps.length + ' blocked';

      const q = document.getElementById('app-search').value.trim().toLowerCase();
      const apps = nativeInstalledApps.filter(a => !q || a.name.toLowerCase().includes(q) || a.id.toLowerCase().includes(q));
      document.getElementById('blocked-apps-list').innerHTML = apps.map(a => {
        const on = state.blockedApps.includes(a.id);
        const letter = (a.name || 'A').charAt(0).toUpperCase();
        return '<div class="app-row">' +
          '<div style="display:flex; align-items:center; min-width:0;">' +
            '<span class="app-icon-dot">' + esc(letter) + '</span>' +
            '<div style="min-width:0;">' +
              '<div style="font-weight:600; font-size:13px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">' + esc(a.name) + '</div>' +
              '<div class="muted" style="font-size:10.5px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">' + esc(a.id) + '</div>' +
            '</div>' +
          '</div>' +
          '<button class="switch ' + (on ? 'on' : '') + '" onclick="toggleBlockedApp(\'' + esc(a.id) + '\')"></button>' +
        '</div>';
      }).join('') || '<div class="muted" style="padding:12px; text-align:center;">No matching apps found.</div>';
      renderTopBar();
    }

    function toggleBlockerMaster() {
      if (state.blockerActive && isStrictControlLocked()) {
        showToast('Strict Mode Active! Trade 10 pts (1m unlock) or wait until midnight.');
        return;
      }
      const next = !state.blockerActive;
      if (isNative() && !window.AndroidBridge.setBlockerActive(next)) {
        showToast('Strict Mode Active! Cannot disable until unlocked or midnight.');
        return;
      }
      state.blockerActive = next;
      saveState();
      renderBlockerCard();
    }

    function toggleStrictMode() {
      if (state.strictMode && isStrictControlLocked()) {
        showToast('Strict Mode Active! Trade 10 pts (1m unlock) or wait until midnight.');
        return;
      }
      const next = !state.strictMode;
      if (isNative() && !window.AndroidBridge.setStrictMode(next)) {
        showToast('Strict Mode Active! Cannot disable until unlocked or midnight.');
        return;
      }
      state.strictMode = next;
      saveState();
      renderBlockerCard();
      showToast(state.strictMode ? 'Strict Mode enabled: Bypass & toggle lock active.' : 'Strict Mode disabled.');
    }

    function toggleBlockedApp(pkg) {
      if (state.blockedApps.includes(pkg) && isStrictControlLocked()) {
        showToast('Strict Mode Active! Cannot remove blocked app until unlocked or midnight.');
        return;
      }
      if (isNative()) {
        if (!window.AndroidBridge.toggleBlockedApp(pkg)) {
          showToast('Strict Mode Active! Cannot remove blocked app until unlocked or midnight.');
          return;
        }
        syncFromNative();
      }
    }

    /* ==================== TAB 3: SYLLABUS & WORKSPACE ==================== */
    let sylFilter = { subject: 'All', cls: 'All', status: 'All' };
    let activeWsId = null;
    let activeWsExam = 'Mains';

    function setSylFilter(key, val, btn) {
      if (key === 'subject') {
        sylFilter.subject = val;
        document.querySelectorAll('#syl-subject-chips .chip').forEach(c => c.classList.remove('active'));
        btn.classList.add('active');
      } else {
        sylFilter.cls = 'All';
        sylFilter.status = 'All';
        sylFilter[key] = val;
        document.querySelectorAll('#syl-class-chips .chip').forEach(c => c.classList.remove('active'));
        btn.classList.add('active');
      }
      renderSyllabus();
    }

    function renderSyllabus() {
      const q = document.getElementById('syl-search').value.trim().toLowerCase();
      const filtered = state.chapters.filter(c => {
        if (sylFilter.subject !== 'All' && c.subject !== sylFilter.subject) return false;
        if (sylFilter.cls !== 'All' && c.cls !== sylFilter.cls) return false;
        if (sylFilter.status === 'Pending' && c.done) return false;
        if (sylFilter.status === 'Completed' && !c.done) return false;
        if (q && !c.title.toLowerCase().includes(q) && !c.subject.toLowerCase().includes(q)) return false;
        return true;
      });
      const el = document.getElementById('syl-list');
      if (!filtered.length) {
        el.innerHTML = '<div class="card muted" style="text-align:center;">No chapters match your filters.</div>';
        return;
      }
      el.innerHTML = filtered.map(c => {
        const mPdf = c.pdfMeta && c.pdfMeta.Mains;
        const aPdf = c.pdfMeta && c.pdfMeta.Advanced;
        return '<div class="syl-item ' + (c.done ? 'done' : '') + '">' +
          '<div style="flex:1; min-width:0; cursor:pointer;" onclick="openWorkspace(\'' + c.id + '\')">' +
            '<div class="row wrap" style="margin-bottom:4px;">' +
              '<span class="tag tag-' + c.subject + '">' + c.subject + '</span>' +
              '<span class="tag">' + c.cls + '</span>' +
              (mPdf ? '<span class="tag tag-emerald">Mains PDF</span>' : '') +
              (aPdf ? '<span class="tag tag-emerald">Adv PDF</span>' : '') +
            '</div>' +
            '<div style="font-weight:600; font-size:13.5px;">' + esc(c.title) + '</div>' +
          '</div>' +
          '<div class="row">' +
            '<button class="btn-xs btn-secondary" onclick="openWorkspace(\'' + c.id + '\')">PYQs</button>' +
            '<button class="btn-xs ' + (c.done ? 'btn-emerald' : 'btn-secondary') + '" onclick="toggleStep(\'' + c.id + '\',\'done\'); renderSyllabus();">' + (c.done ? '✓' : '○') + '</button>' +
          '</div>' +
        '</div>';
      }).join('');
    }

    function openAddChapterModal() {
      document.getElementById('new-chap-title').value = '';
      openModal('modal-add-chap');
    }

    function saveNewChapter() {
      const subject = document.getElementById('new-chap-sub').value;
      const cls = document.getElementById('new-chap-cls').value;
      const title = document.getElementById('new-chap-title').value.trim();
      if (!title) { showToast('Enter a chapter or topic name.'); return; }
      state.chapters.unshift({
        id: 'ch_custom_' + Date.now(),
        subject, cls, title,
        rev: false, pyq: false, done: false,
        notes: '', pdfMeta: { Mains: null, Advanced: null },
        pyqs: { Mains: [], Advanced: [] }
      });
      saveState();
      closeModal('modal-add-chap');
      renderSyllabus();
      showToast('Chapter added to syllabus!');
    }

    function openWorkspace(id) {
      const c = state.chapters.find(x => x.id === id);
      if (!c) return;
      activeWsId = id;
      activeWsExam = 'Mains';
      document.getElementById('ws-title').textContent = c.title;
      document.getElementById('ws-meta').textContent = c.subject + ' • Class ' + c.cls;
      document.getElementById('ws-notes').value = c.notes || '';
      document.getElementById('ws-pyq-form').style.display = 'none';
      setWorkspaceExam('Mains');
      openModal('modal-ws');
    }

    function saveWorkspaceNotes() {
      const c = state.chapters.find(x => x.id === activeWsId);
      if (!c) return;
      c.notes = document.getElementById('ws-notes').value;
      saveState();
    }

    function setWorkspaceExam(exam) {
      activeWsExam = exam;
      document.getElementById('ws-tab-mains').classList.toggle('active', exam === 'Mains');
      document.getElementById('ws-tab-adv').classList.toggle('active', exam === 'Advanced');
      document.getElementById('ws-pyq-heading').textContent = 'Bookmarked JEE ' + exam + ' PYQs';
      renderWorkspaceExamArea();
    }

    function renderWorkspaceExamArea() {
      const c = state.chapters.find(x => x.id === activeWsId);
      if (!c) return;
      const url = activeWsExam === 'Mains'
        ? 'https://pdf.questions.examgoal.com/past-years/jee/jee-main'
        : 'https://pdf.questions.examgoal.com/past-years/jee/jee-advanced';
      document.getElementById('btn-ws-examgoal').onclick = () => openExamGoalUrl(url);

      const key = 'ch_' + c.id + '_' + activeWsExam;
      document.getElementById('btn-ws-attach').onclick = () => {
        if (isNative()) window.AndroidBridge.pickPdfForKey(key);
      };

      const meta = c.pdfMeta && c.pdfMeta[activeWsExam];
      const openBtn = document.getElementById('btn-ws-open-pdf');
      document.getElementById('ws-pdf-status').textContent = meta ? 'Offline: ' + meta : 'No PDF attached';
      if (meta && isNative()) {
        openBtn.style.display = 'inline-flex';
        openBtn.onclick = () => window.AndroidBridge.openVaultPdf(key, c.title + ' • ' + activeWsExam + ' PYQs', false);
      } else {
        openBtn.style.display = 'none';
      }

      const list = (c.pyqs && c.pyqs[activeWsExam]) || [];
      const listEl = document.getElementById('ws-pyq-list');
      if (!list.length) {
        listEl.innerHTML = '<div class="muted" style="text-align:center; padding:12px;">No bookmarked ' + activeWsExam + ' PYQs yet. Attach an ExamGOAL PDF above or add tricky questions here.</div>';
        return;
      }
      listEl.innerHTML = list.map(p =>
        '<div class="card" style="background:var(--bg);">' +
          '<div class="row-between" style="margin-bottom:6px;">' +
            '<span class="tag tag-emerald">' + esc(p.year) + '</span>' +
            '<button class="btn-xs btn-secondary" onclick="deleteCustomPyq(' + p.id + ')">✕</button>' +
          '</div>' +
          '<div style="font-size:13px; white-space:pre-wrap;">' + esc(p.q) + '</div>' +
          (p.ans ? '<div class="muted" style="color:var(--emerald); margin-top:6px;"><strong>Ans:</strong> ' + esc(p.ans) + '</div>' : '') +
        '</div>'
      ).join('');
    }

    function saveCustomPyq() {
      const c = state.chapters.find(x => x.id === activeWsId);
      if (!c) return;
      const year = document.getElementById('pyq-year-in').value.trim() || ('JEE ' + activeWsExam);
      const q = document.getElementById('pyq-q-in').value.trim();
      const ans = document.getElementById('pyq-ans-in').value.trim();
      if (!q) { showToast('Enter a question first.'); return; }
      if (!c.pyqs) c.pyqs = { Mains: [], Advanced: [] };
      c.pyqs[activeWsExam].unshift({ id: Date.now(), year, q, ans });
      saveState();
      document.getElementById('pyq-year-in').value = '';
      document.getElementById('pyq-q-in').value = '';
      document.getElementById('pyq-ans-in').value = '';
      document.getElementById('ws-pyq-form').style.display = 'none';
      renderWorkspaceExamArea();
    }

    function deleteCustomPyq(pid) {
      const c = state.chapters.find(x => x.id === activeWsId);
      if (!c || !c.pyqs) return;
      c.pyqs[activeWsExam] = c.pyqs[activeWsExam].filter(p => p.id !== pid);
      saveState();
      renderWorkspaceExamArea();
    }

    /* ==================== TAB 4: PAST PAPERS (2012-2026) ==================== */
    let paperExam = 'Mains';
    let inlineExamSec = 3 * 3600;
    let inlineExamRunning = false;
    let inlineExamInt = null;

    function shiftsFor(exam, year) {
      if (exam === 'Advanced') return ['Paper 1 (Morning • 3 hrs)', 'Paper 2 (Afternoon • 3 hrs)'];
      if (year >= 2022) {
        const jan = year === 2024 ? [27, 29, 30, 31, 1] : [22, 23, 24, 28, 29, 30, 31];
        const apr = [2, 3, 4, 5, 6, 7, 8, 9];
        const out = [];
        jan.forEach(d => {
          const m = d === 1 ? 'Feb' : 'Jan';
          out.push('Session 1 • ' + d + ' ' + m + ' Shift 1');
          out.push('Session 1 • ' + d + ' ' + m + ' Shift 2');
        });
        apr.forEach(d => {
          out.push('Session 2 • ' + d + ' Apr Shift 1');
          out.push('Session 2 • ' + d + ' Apr Shift 2');
        });
        return out;
      }
      if (year === 2021) {
        return ['Feb 24 S1','Feb 24 S2','Feb 25 S1','Feb 25 S2','Feb 26 S1','Feb 26 S2','Mar 16 S1','Mar 16 S2','Mar 17 S1','Mar 17 S2','Mar 18 S1','Mar 18 S2','Jul 20 S1','Jul 20 S2','Jul 25 S1','Jul 25 S2','Aug 26 S1','Aug 26 S2','Aug 31 S1','Sep 1 S2'];
      }
      if (year === 2020) {
        return ['Jan 7 S1','Jan 7 S2','Jan 8 S1','Jan 8 S2','Jan 9 S1','Jan 9 S2','Sep 2 S1','Sep 2 S2','Sep 3 S1','Sep 3 S2','Sep 4 S1','Sep 4 S2','Sep 5 S1','Sep 5 S2','Sep 6 S1','Sep 6 S2'];
      }
      if (year === 2019) {
        return ['Jan 9 S1','Jan 9 S2','Jan 10 S1','Jan 10 S2','Jan 11 S1','Jan 11 S2','Jan 12 S1','Jan 12 S2','Apr 8 S1','Apr 8 S2','Apr 9 S1','Apr 9 S2','Apr 10 S1','Apr 10 S2','Apr 12 S1','Apr 12 S2'];
      }
      return ['Offline Main Paper', 'Online CBT Shift 1', 'Online CBT Shift 2', 'Online CBT Shift 3'];
    }

    function initPapersTab() {
      const ySel = document.getElementById('paper-year');
      ySel.innerHTML = '';
      for (let y = 2026; y >= 2012; y--) {
        const o = document.createElement('option');
        o.value = String(y);
        o.textContent = String(y);
        ySel.appendChild(o);
      }
      populateShifts();
    }

    function setPaperExam(exam) {
      paperExam = exam;
      document.getElementById('paper-tab-mains').classList.toggle('active', exam === 'Mains');
      document.getElementById('paper-tab-adv').classList.toggle('active', exam === 'Advanced');
      populateShifts();
    }

    function populateShifts() {
      const y = parseInt(document.getElementById('paper-year').value, 10) || 2026;
      const list = shiftsFor(paperExam, y);
      document.getElementById('paper-shift').innerHTML = list.map(s => '<option value="' + esc(s) + '">' + esc(s) + '</option>').join('');
      updatePaperVaultUI();
    }

    function getShiftKey() {
      return ('paper_' + paperExam + '_' + document.getElementById('paper-year').value + '_' + document.getElementById('paper-shift').value).replace(/[^a-zA-Z0-9_-]/g, '_');
    }

    function updatePaperVaultUI() {
      const url = paperExam === 'Mains'
        ? 'https://pdf.questions.examgoal.com/past-years/year-wise/jee/jee-main'
        : 'https://pdf.questions.examgoal.com/past-years/year-wise/jee/jee-advanced';
      document.getElementById('btn-examgoal-paper').onclick = () => openExamGoalUrl(url);
      document.getElementById('btn-attach-shift-pdf').onclick = () => {
        if (isNative()) window.AndroidBridge.pickPdfForKey(getShiftKey());
      };

      const key = getShiftKey();
      const name = state.shiftPdfs[key];
      document.getElementById('shift-pdf-status').textContent = name ? 'Offline: ' + name : 'No local PDF attached yet';
      document.getElementById('shift-pdf-badge').style.display = name ? 'inline-flex' : 'none';
      document.getElementById('shift-vault-box').classList.toggle('has-file', !!name);
      document.getElementById('inline-exam-title').textContent = 'JEE ' + paperExam + ' ' + document.getElementById('paper-year').value + ' • ' + document.getElementById('paper-shift').value;
    }

    function toggleInlineExamTimer() {
      inlineExamRunning = !inlineExamRunning;
      document.getElementById('btn-inline-exam-toggle').textContent = inlineExamRunning ? 'Pause Timer' : 'Resume Timer';
      clearInterval(inlineExamInt);
      if (inlineExamRunning) {
        inlineExamInt = setInterval(() => {
          if (inlineExamSec > 0) {
            inlineExamSec--;
            document.getElementById('inline-exam-clock').textContent = fmtHMS(inlineExamSec);
          } else {
            inlineExamRunning = false;
            clearInterval(inlineExamInt);
            showToast('3-Hour Exam Finished!');
          }
        }, 1000);
      }
    }

    function resetInlineExamTimer() {
      inlineExamRunning = false;
      clearInterval(inlineExamInt);
      inlineExamSec = 3 * 3600;
      document.getElementById('inline-exam-clock').textContent = '03:00:00';
      document.getElementById('btn-inline-exam-toggle').textContent = 'Start Timer';
    }

    function savePaperAttempt() {
      const corr = parseInt(document.getElementById('score-correct').value, 10) || 0;
      const wrong = parseInt(document.getElementById('score-wrong').value, 10) || 0;
      const customRaw = document.getElementById('score-custom').value.trim();
      const score = customRaw !== '' ? parseInt(customRaw, 10) : (corr * 4 - wrong);

      state.attempts.unshift({
        id: Date.now(),
        exam: paperExam,
        year: document.getElementById('paper-year').value,
        shift: document.getElementById('paper-shift').value,
        score, correct: corr, wrong,
        date: todayKey()
      });
      saveState();
      document.getElementById('score-correct').value = '';
      document.getElementById('score-wrong').value = '';
      document.getElementById('score-custom').value = '';
      renderStats();
      showToast('Saved paper score: ' + score);
    }

    /* ==================== TAB 5: STATS & BACKUP ==================== */
    function renderStats() {
      const total = state.chapters.length;
      const done = state.chapters.filter(c => c.done).length;
      const pct = total ? Math.round((done / total) * 100) : 0;

      document.getElementById('stats-pct').textContent = pct + '%';
      document.getElementById('stats-frac').textContent = done + ' / ' + total;
      document.getElementById('stats-streak-tag').textContent = (state.streak || 0) + ' day streak';
      document.getElementById('stats-ring').setAttribute('stroke-dashoffset', String(314.16 - (314.16 * pct / 100)));

      const colors = { Physics: 'var(--phys)', Chemistry: 'var(--chem)', Mathematics: 'var(--math)' };
      document.getElementById('stats-subjects').innerHTML = ['Physics', 'Chemistry', 'Mathematics'].map(sub => {
        const all = state.chapters.filter(c => c.subject === sub);
        const d = all.filter(c => c.done).length;
        const p = all.length ? Math.round((d / all.length) * 100) : 0;
        return '<div style="margin-bottom:9px;">' +
          '<div class="row-between" style="margin-bottom:4px;"><span style="font-weight:600; font-size:12px;">' + sub + '</span><span class="muted">' + d + '/' + all.length + ' (' + p + '%)</span></div>' +
          '<div class="progress-track"><div class="progress-fill" style="width:' + p + '%; background:' + colors[sub] + ';"></div></div>' +
        '</div>';
      }).join('');

      const lifeMin = Math.floor((state.lifetimeStudySec || 0) / 60);
      document.getElementById('stats-lifetime').textContent = Math.floor(lifeMin / 60) + 'h ' + (lifeMin % 60) + 'm';

      let pdfCount = Object.keys(state.shiftPdfs || {}).length;
      state.chapters.forEach(c => {
        if (c.pdfMeta && c.pdfMeta.Mains) pdfCount++;
        if (c.pdfMeta && c.pdfMeta.Advanced) pdfCount++;
      });
      document.getElementById('stats-pdfs').textContent = String(pdfCount);

      const attEl = document.getElementById('stats-attempts');
      if (!state.attempts.length) {
        attEl.innerHTML = '<div class="muted">No paper attempts logged yet.</div>';
      } else {
        attEl.innerHTML = state.attempts.slice(0, 12).map(a =>
          '<div class="row-between" style="padding:7px 0; border-bottom:1px solid var(--border);">' +
            '<div>' +
              '<div style="font-weight:600; font-size:12.5px;">JEE ' + esc(a.exam) + ' ' + esc(a.year) + ' • ' + esc(a.shift) + '</div>' +
              '<div class="muted">' + esc(a.date) + ' • +' + a.correct + ' / −' + a.wrong + '</div>' +
            '</div>' +
            '<span class="tag tag-emerald" style="font-size:12px;">' + a.score + '</span>' +
          '</div>'
        ).join('');
      }
    }

    function exportBackupJson() {
      const fname = 'jee_focus_backup_' + todayKey() + '.json';
      const jsonStr = JSON.stringify(state, null, 2);
      if (isNative() && window.AndroidBridge.exportBackupJson) {
        window.AndroidBridge.exportBackupJson(fname, jsonStr);
      }
    }

    function importBackupJson() {
      if (isNative() && window.AndroidBridge.importBackupJson) {
        window.AndroidBridge.importBackupJson();
      }
    }

    function renderAll() {
      renderTopBar();
      renderToday();
      renderFocusVault();
      renderBlockerCard();
      renderSyllabus();
      updatePaperVaultUI();
      renderStats();
    }

    document.addEventListener('DOMContentLoaded', () => {
      initPapersTab();
      syncFromNative();
      renderAll();
      updateMidnightClock();
      setInterval(updateMidnightClock, 1000);

      document.addEventListener('visibilitychange', () => {
        if (!document.hidden) {
          flushStudyTimerDelta();
          syncFromNative();
        }
      });

      document.getElementById('btn-start-exam').onclick = () => {
        const key = getShiftKey();
        const label = 'JEE ' + paperExam + ' ' + document.getElementById('paper-year').value + ' • ' + document.getElementById('paper-shift').value;
        if (isNative() && state.shiftPdfs[key]) {
          window.AndroidBridge.openVaultPdf(key, label, true);
        } else {
          resetInlineExamTimer();
          toggleInlineExamTimer();
          showToast('3-Hr Exam Shift Timer started below!');
          document.getElementById('inline-exam-card').scrollIntoView({ behavior: 'smooth' });
        }
      };

      document.getElementById('btn-toggle-pyq-form').onclick = () => {
        const f = document.getElementById('ws-pyq-form');
        f.style.display = f.style.display === 'none' ? 'block' : 'none';
      };
    });
  </script>
</body>
</html>
'''


# ============================================================================
# ANDROID STUDIO PROJECT TEXT FILES
# ============================================================================
TEXT_FILES = {
    "gradle.properties": r'''org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.enableJetifier=false
kotlin.code.style=official
android.nonTransitiveRClass=true
''',

    "build.gradle.kts": r'''plugins {
    id("com.android.application") version "8.5.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
}
''',

    "settings.gradle.kts": r'''pluginManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("com\\.android.*")
                includeGroupByRegex("com\\.google.*")
                includeGroupByRegex("androidx.*")
            }
        }
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "JEEFocusTracker"
include(":app")
''',

    "gradle/wrapper/gradle-wrapper.properties": r'''distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\://services.gradle.org/distributions/gradle-8.7-bin.zip
networkTimeout=10000
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
''',

    ".github/workflows/build-apk.yml": r'''name: Build JEE Focus v2 APK
on:
  push:
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          java-version: "17"
          distribution: "temurin"
      - uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: "8.7"
      - name: Build Debug APK
        run: gradle assembleDebug --no-daemon
      - uses: actions/upload-artifact@v4
        with:
          name: JEE-Focus-v2-APK
          path: app/build/outputs/apk/debug/app-debug.apk
''',

    "README.md": r'''# JEE Focus v2 — Offline Android App

100% offline JEE preparation tracker, Study Timer, Daily Commitment (+50/-100 pts & negative debt), ExamGOAL Offline PDF Vault, and native Opal-style App Blocker with Strict Mode.

## Build APK
- **Android Studio:** Open the `JEEFocusTracker` folder -> **Build -> Build Bundle(s) / APK(s) -> Build APK(s)**.
- **Output:** `app/build/outputs/apk/debug/app-debug.apk`

## Android 13 / 14 / 15 Accessibility Setup
1. Open **JEE Focus -> Focus tab -> Open App Info** (or Settings -> Apps -> JEE Focus).
2. Tap the **3-dot menu** (top-right) -> **Allow restricted settings**.
3. Return to **Focus tab**, enable **Accessibility Service** (*JEE Focus App Blocker*) and **Display Over Other Apps**.
''',

    "app/build.gradle.kts": r'''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.jeefocus.tracker"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.jeefocus.tracker"
        minSdk = 26
        targetSdk = 34
        versionCode = 2
        versionName = "2.0.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
        debug {
            isDebuggable = true
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.google.android.material:material:1.12.0")
    implementation("androidx.recyclerview:recyclerview:1.3.2")
    implementation("androidx.webkit:webkit:1.11.0")
}
''',

    "app/proguard-rules.pro": r'''-keepclassmembers class com.jeefocus.tracker.MainActivity$WebAppBridge {
    @android.webkit.JavascriptInterface <methods>;
}
''',

    "app/src/main/AndroidManifest.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <uses-permission
        android:name="android.permission.QUERY_ALL_PACKAGES"
        tools:ignore="QueryAllPackagesPermission" />
    <uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />
    <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />

    <queries>
        <intent>
            <action android:name="android.intent.action.MAIN" />
            <category android:name="android.intent.category.LAUNCHER" />
        </intent>
    </queries>

    <application
        android:allowBackup="true"
        android:icon="@mipmap/ic_launcher"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:label="@string/app_name"
        android:supportsRtl="true"
        android:theme="@style/Theme.JEEFocus">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTop"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <activity
            android:name=".BlockedOverlayActivity"
            android:exported="false"
            android:excludeFromRecents="true"
            android:launchMode="singleTask"
            android:taskAffinity=""
            android:theme="@style/Theme.JEEFocus.Overlay" />

        <activity
            android:name=".PdfViewerActivity"
            android:exported="false"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:theme="@style/Theme.JEEFocus" />

        <service
            android:name=".AppBlockerService"
            android:exported="false"
            android:label="@string/accessibility_service_label"
            android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE">
            <intent-filter>
                <action android:name="android.accessibilityservice.AccessibilityService" />
            </intent-filter>
            <meta-data
                android:name="android.accessibilityservice"
                android:resource="@xml/accessibility_service_config" />
        </service>

        <receiver
            android:name=".MidnightResetReceiver"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.DATE_CHANGED" />
                <action android:name="android.intent.action.TIME_SET" />
                <action android:name="android.intent.action.BOOT_COMPLETED" />
                <action android:name="com.jeefocus.tracker.ACTION_MIDNIGHT_RESET" />
            </intent-filter>
        </receiver>

    </application>
</manifest>
''',

    "app/src/main/res/values/colors.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="bg_dark">#0B0D11</color>
    <color name="surface_dark">#141820</color>
    <color name="border_dark">#242A36</color>
    <color name="text_primary">#F3F5F8</color>
    <color name="text_secondary">#94A0B4</color>
    <color name="accent_indigo">#6366F1</color>
    <color name="accent_emerald">#10B981</color>
    <color name="accent_rose">#F43F5E</color>
    <color name="accent_amber">#F59E0B</color>
</resources>
''',

    "app/src/main/res/values/strings.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">JEE Focus</string>
    <string name="accessibility_service_label">JEE Focus App Blocker</string>
    <string name="accessibility_service_description">Detects when selected distracting apps open and blocks them until you trade earned study points. Enforces Strict Mode and daily commitment stakes 100% offline.</string>
</resources>
''',

    "app/src/main/res/values/themes.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.JEEFocus" parent="Theme.Material3.Dark.NoActionBar">
        <item name="android:statusBarColor">@color/bg_dark</item>
        <item name="android:navigationBarColor">@color/bg_dark</item>
        <item name="android:windowBackground">@color/bg_dark</item>
    </style>

    <style name="Theme.JEEFocus.Overlay" parent="Theme.Material3.Dark.NoActionBar">
        <item name="android:statusBarColor">@color/bg_dark</item>
        <item name="android:navigationBarColor">@color/bg_dark</item>
        <item name="android:windowBackground">@color/bg_dark</item>
        <item name="android:windowShowWallpaper">false</item>
    </style>
</resources>
''',

    "app/src/main/res/xml/accessibility_service_config.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged|typeWindowContentChanged"
    android:accessibilityFeedbackType="feedbackGeneric"
    android:accessibilityFlags="flagRetrieveInteractiveWindows|flagReportViewIds"
    android:canRetrieveWindowContent="true"
    android:description="@string/accessibility_service_description"
    android:notificationTimeout="120"
    android:settingsActivity="com.jeefocus.tracker.MainActivity" />
''',

    "app/src/main/res/drawable/ic_launcher_background.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:fillColor="#0B0D11" android:pathData="M0,0h108v108h-108z" />
</vector>
''',

    "app/src/main/res/drawable/ic_launcher_foreground.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#6366F1"
        android:pathData="M54,24 L78,36 L78,56 C78,70 67,81 54,86 C41,81 30,70 30,56 L30,36 Z" />
    <path
        android:fillColor="#0B0D11"
        android:pathData="M54,31 L71,40 L71,55 C71,65 63,74 54,78 C45,74 37,65 37,55 L37,40 Z" />
    <path
        android:fillColor="#10B981"
        android:pathData="M46,55 L52,61 L64,47 L61,44 L52,55 L49,52 Z" />
</vector>
''',

    "app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
''',

    "app/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
''',

    "app/src/main/res/layout/activity_blocked_overlay.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@color/bg_dark"
    android:gravity="center"
    android:orientation="vertical"
    android:padding="28dp">

    <TextView
        android:id="@+id/tvShieldBadge"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:background="#1E2230"
        android:paddingHorizontal="14dp"
        android:paddingVertical="6dp"
        android:text="DISTRACTION BLOCKED"
        android:textColor="@color/accent_rose"
        android:textSize="12sp"
        android:textStyle="bold"
        android:letterSpacing="0.08" />

    <TextView
        android:id="@+id/tvBlockedTitle"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginTop="20dp"
        android:gravity="center"
        android:text="Stay Focused on JEE"
        android:textColor="@color/text_primary"
        android:textSize="26sp"
        android:textStyle="bold" />

    <TextView
        android:id="@+id/tvBlockedSubtitle"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="10dp"
        android:gravity="center"
        android:text="This app is locked. Study to earn points (1 min = 1 pt) and trade 10 pts for 1 min of unblock."
        android:textColor="@color/text_secondary"
        android:textSize="14sp"
        android:lineSpacingExtra="4dp" />

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="28dp"
        android:background="@color/surface_dark"
        android:gravity="center"
        android:orientation="vertical"
        android:padding="20dp">

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="AVAILABLE POINTS TODAY"
            android:textColor="@color/text_secondary"
            android:textSize="11sp"
            android:letterSpacing="0.08" />

        <TextView
            android:id="@+id/tvOverlayPoints"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="6dp"
            android:text="0 pts"
            android:textColor="@color/accent_emerald"
            android:textSize="32sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/tvOverlayResetNote"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="4dp"
            android:gravity="center"
            android:text="Resets automatically at midnight"
            android:textColor="@color/text_secondary"
            android:textSize="12sp" />
    </LinearLayout>

    <Button
        android:id="@+id/btnTradeOneMin"
        android:layout_width="match_parent"
        android:layout_height="52dp"
        android:layout_marginTop="22dp"
        android:backgroundTint="@color/accent_indigo"
        android:text="Trade 10 pts -> Unlock 1 min"
        android:textAllCaps="false"
        android:textColor="#FFFFFF"
        android:textSize="15sp"
        android:textStyle="bold" />

    <Button
        android:id="@+id/btnOpenStudyTimer"
        android:layout_width="match_parent"
        android:layout_height="52dp"
        android:layout_marginTop="10dp"
        android:backgroundTint="@color/accent_emerald"
        android:text="Open Study Timer (+1 pt / min)"
        android:textAllCaps="false"
        android:textColor="#0B0D11"
        android:textSize="15sp"
        android:textStyle="bold" />

    <Button
        android:id="@+id/btnGoHome"
        android:layout_width="match_parent"
        android:layout_height="48dp"
        android:layout_marginTop="10dp"
        android:backgroundTint="@color/surface_dark"
        android:text="Go Back to Home Screen"
        android:textAllCaps="false"
        android:textColor="@color/text_secondary"
        android:textSize="14sp" />

</LinearLayout>
''',

    "app/src/main/res/layout/activity_pdf_viewer.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@color/bg_dark"
    android:orientation="vertical">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:background="@color/surface_dark"
        android:gravity="center_vertical"
        android:orientation="horizontal"
        android:paddingHorizontal="12dp"
        android:paddingVertical="10dp">

        <Button
            android:id="@+id/btnPdfBack"
            android:layout_width="wrap_content"
            android:layout_height="38dp"
            android:backgroundTint="#232938"
            android:minWidth="0dp"
            android:paddingHorizontal="12dp"
            android:text="Back"
            android:textAllCaps="false"
            android:textColor="@color/text_primary"
            android:textSize="13sp" />

        <LinearLayout
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_marginHorizontal="10dp"
            android:layout_weight="1"
            android:orientation="vertical">

            <TextView
                android:id="@+id/tvPdfTitle"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:ellipsize="end"
                android:maxLines="1"
                android:text="Offline PDF"
                android:textColor="@color/text_primary"
                android:textSize="14sp"
                android:textStyle="bold" />

            <TextView
                android:id="@+id/tvPdfPageCount"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="Loading pages..."
                android:textColor="@color/text_secondary"
                android:textSize="11sp" />
        </LinearLayout>

        <Button
            android:id="@+id/btnPdfZoom"
            android:layout_width="wrap_content"
            android:layout_height="38dp"
            android:backgroundTint="#232938"
            android:minWidth="0dp"
            android:paddingHorizontal="10dp"
            android:text="1.0x"
            android:textAllCaps="false"
            android:textColor="@color/text_primary"
            android:textSize="12sp" />
    </LinearLayout>

    <LinearLayout
        android:id="@+id/examTimerBar"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:background="#1A1628"
        android:gravity="center_vertical"
        android:orientation="horizontal"
        android:paddingHorizontal="14dp"
        android:paddingVertical="8dp"
        android:visibility="gone">

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="EXAM TIMER"
            android:textColor="@color/accent_amber"
            android:textSize="11sp"
            android:textStyle="bold"
            android:letterSpacing="0.06" />

        <TextView
            android:id="@+id/tvExamTimerClock"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_marginStart="12dp"
            android:layout_weight="1"
            android:fontFamily="monospace"
            android:text="03:00:00"
            android:textColor="@color/text_primary"
            android:textSize="18sp"
            android:textStyle="bold" />

        <Button
            android:id="@+id/btnExamTimerToggle"
            android:layout_width="wrap_content"
            android:layout_height="34dp"
            android:backgroundTint="@color/accent_indigo"
            android:minWidth="0dp"
            android:paddingHorizontal="12dp"
            android:text="Pause"
            android:textAllCaps="false"
            android:textColor="#FFFFFF"
            android:textSize="12sp" />
    </LinearLayout>

    <androidx.recyclerview.widget.RecyclerView
        android:id="@+id/rvPdfPages"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:clipToPadding="false"
        android:padding="8dp" />

</LinearLayout>
''',

    "app/src/main/res/layout/item_pdf_page.xml": r'''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginBottom="10dp"
    android:background="@color/surface_dark"
    android:orientation="vertical"
    android:padding="4dp">

    <TextView
        android:id="@+id/tvPageLabel"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:paddingHorizontal="6dp"
        android:paddingVertical="3dp"
        android:text="Page 1"
        android:textColor="@color/text_secondary"
        android:textSize="11sp" />

    <HorizontalScrollView
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:fillViewport="true"
        android:scrollbars="horizontal">

        <ImageView
            android:id="@+id/ivPdfPage"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:adjustViewBounds="true"
            android:background="#FFFFFF"
            android:contentDescription="PDF Page"
            android:scaleType="fitCenter" />
    </HorizontalScrollView>

</LinearLayout>
''',

    "app/src/main/java/com/jeefocus/tracker/FocusRepository.kt": r'''package com.jeefocus.tracker

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.max

class FocusRepository(context: Context) {

    private val prefs = context.getSharedPreferences("jee_focus_prefs", Context.MODE_PRIVATE)

    companion object {
        private const val KEY_POINTS = "points"
        private const val KEY_EARNED_TODAY = "earned_today"
        private const val KEY_SPENT_TODAY = "spent_today"
        private const val KEY_STUDIED_TODAY_SEC = "studied_today_sec"
        private const val KEY_LIFETIME_SEC = "lifetime_sec"
        private const val KEY_UNLOCK_UNTIL = "unlock_until_ms"
        private const val KEY_BLOCKER_ACTIVE = "blocker_active"
        private const val KEY_STRICT_MODE = "strict_mode"
        private const val KEY_BLOCKED_APPS = "blocked_apps"
        private const val KEY_LAST_DATE = "last_reset_date"
        private const val KEY_COMMIT_ACTIVE = "commit_active"
        private const val KEY_COMMIT_CHAPTERS = "commit_chapters"
        private const val KEY_COMMIT_COMPLETED = "commit_completed"
        private const val KEY_PENALTY_NOTICE = "penalty_notice"
    }

    fun todayKey(): String = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date())

    var points: Int
        get() = prefs.getInt(KEY_POINTS, 0)
        set(v) = prefs.edit().putInt(KEY_POINTS, v).apply()

    var earnedToday: Int
        get() = prefs.getInt(KEY_EARNED_TODAY, 0)
        set(v) = prefs.edit().putInt(KEY_EARNED_TODAY, v).apply()

    var spentToday: Int
        get() = prefs.getInt(KEY_SPENT_TODAY, 0)
        set(v) = prefs.edit().putInt(KEY_SPENT_TODAY, v).apply()

    var studiedTodaySec: Long
        get() = prefs.getLong(KEY_STUDIED_TODAY_SEC, 0L)
        set(v) = prefs.edit().putLong(KEY_STUDIED_TODAY_SEC, v).apply()

    var lifetimeStudySec: Long
        get() = prefs.getLong(KEY_LIFETIME_SEC, 0L)
        set(v) = prefs.edit().putLong(KEY_LIFETIME_SEC, v).apply()

    var unlockUntilMs: Long
        get() = prefs.getLong(KEY_UNLOCK_UNTIL, 0L)
        set(v) = prefs.edit().putLong(KEY_UNLOCK_UNTIL, v).apply()

    var blockerActive: Boolean
        get() = prefs.getBoolean(KEY_BLOCKER_ACTIVE, true)
        set(v) = prefs.edit().putBoolean(KEY_BLOCKER_ACTIVE, v).apply()

    var strictMode: Boolean
        get() = prefs.getBoolean(KEY_STRICT_MODE, false)
        set(v) = prefs.edit().putBoolean(KEY_STRICT_MODE, v).apply()

    var blockedApps: Set<String>
        get() = prefs.getStringSet(KEY_BLOCKED_APPS, emptySet())?.toSet() ?: emptySet()
        set(v) = prefs.edit().putStringSet(KEY_BLOCKED_APPS, v.toSet()).apply()

    var lastResetDate: String
        get() = prefs.getString(KEY_LAST_DATE, todayKey()) ?: todayKey()
        set(v) = prefs.edit().putString(KEY_LAST_DATE, v).apply()

    var commitActive: Boolean
        get() = prefs.getBoolean(KEY_COMMIT_ACTIVE, false)
        set(v) = prefs.edit().putBoolean(KEY_COMMIT_ACTIVE, v).apply()

    var commitChapters: Set<String>
        get() = prefs.getStringSet(KEY_COMMIT_CHAPTERS, emptySet())?.toSet() ?: emptySet()
        set(v) = prefs.edit().putStringSet(KEY_COMMIT_CHAPTERS, v.toSet()).apply()

    var commitCompleted: Set<String>
        get() = prefs.getStringSet(KEY_COMMIT_COMPLETED, emptySet())?.toSet() ?: emptySet()
        set(v) = prefs.edit().putStringSet(KEY_COMMIT_COMPLETED, v.toSet()).apply()

    var lastPenaltyNotice: String
        get() = prefs.getString(KEY_PENALTY_NOTICE, "") ?: ""
        set(v) = prefs.edit().putString(KEY_PENALTY_NOTICE, v).apply()

    fun isUnlockedNow(): Boolean = unlockUntilMs > System.currentTimeMillis()

    fun isStrictControlLocked(): Boolean =
        strictMode && blockerActive && blockedApps.isNotEmpty() && !isUnlockedNow()

    fun checkAndRunMidnightReset(): Boolean {
        val today = todayKey()
        if (lastResetDate != today) {
            performMidnightRollover(today)
            return true
        }
        return false
    }

    private fun performMidnightRollover(newDate: String) {
        var missed = 0
        var penalty = 0
        if (commitActive) {
            val incomplete = commitChapters - commitCompleted
            missed = incomplete.size
            penalty = missed * 100
        }

        val afterPenalty = points - penalty
        // Positive surplus expires at midnight; negative debt carries over until paid back to 0
        val nextBalance = if (afterPenalty < 0) afterPenalty else 0

        val notice = if (missed > 0) {
            "Missed " + missed + " committed chapter" + (if (missed > 1) "s" else "") +
                " at midnight (-" + penalty + " pts). Current balance: " + nextBalance + " pts."
        } else {
            ""
        }

        prefs.edit()
            .putInt(KEY_POINTS, nextBalance)
            .putInt(KEY_EARNED_TODAY, 0)
            .putInt(KEY_SPENT_TODAY, 0)
            .putLong(KEY_STUDIED_TODAY_SEC, 0L)
            .putLong(KEY_UNLOCK_UNTIL, 0L)
            .putBoolean(KEY_COMMIT_ACTIVE, false)
            .putStringSet(KEY_COMMIT_CHAPTERS, emptySet())
            .putStringSet(KEY_COMMIT_COMPLETED, emptySet())
            .putString(KEY_PENALTY_NOTICE, notice)
            .putString(KEY_LAST_DATE, newDate)
            .apply()
    }

    fun addStudyTick(earnedPts: Int, secDelta: Long) {
        checkAndRunMidnightReset()
        points += earnedPts
        earnedToday += earnedPts
        studiedTodaySec += secDelta
        lifetimeStudySec += secDelta
    }

    fun syncCommitment(active: Boolean, chapterIds: Set<String>, completedIds: Set<String>) {
        checkAndRunMidnightReset()
        commitActive = active
        commitChapters = chapterIds
        commitCompleted = completedIds
    }

    fun adjustCommitmentPoints(delta: Int) {
        checkAndRunMidnightReset()
        points += delta
        earnedToday = max(0, earnedToday + delta)
    }

    fun tradePointsForMinutes(minutes: Int): Boolean {
        checkAndRunMidnightReset()
        val cost = minutes * 10
        if (minutes <= 0 || points < 0 || points < cost) return false
        points -= cost
        spentToday += cost
        val base = max(System.currentTimeMillis(), unlockUntilMs)
        unlockUntilMs = base + minutes * 60_000L
        return true
    }

    fun getStateJson(): String {
        checkAndRunMidnightReset()
        val obj = JSONObject()
        obj.put("points", points)
        obj.put("earnedToday", earnedToday)
        obj.put("spentToday", spentToday)
        obj.put("studiedTodaySec", studiedTodaySec)
        obj.put("lifetimeStudySec", lifetimeStudySec)
        obj.put("unlockUntilMs", unlockUntilMs)
        obj.put("blockerActive", blockerActive)
        obj.put("strictMode", strictMode)
        obj.put("commitActive", commitActive)
        obj.put("lastResetDate", lastResetDate)
        obj.put("lastPenaltyNotice", lastPenaltyNotice)
        val arr = JSONArray()
        blockedApps.forEach { arr.put(it) }
        obj.put("blockedApps", arr)
        return obj.toString()
    }
}
''',

    "app/src/main/java/com/jeefocus/tracker/MidnightResetReceiver.kt": r'''package com.jeefocus.tracker

import android.app.AlarmManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import java.util.Calendar

class MidnightResetReceiver : BroadcastReceiver() {

    companion object {
        const val ACTION_MIDNIGHT_RESET = "com.jeefocus.tracker.ACTION_MIDNIGHT_RESET"

        fun scheduleNextMidnight(context: Context) {
            val am = context.getSystemService(Context.ALARM_SERVICE) as AlarmManager
            val intent = Intent(context, MidnightResetReceiver::class.java).apply {
                action = ACTION_MIDNIGHT_RESET
            }
            val pi = PendingIntent.getBroadcast(
                context,
                1001,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            val cal = Calendar.getInstance().apply {
                add(Calendar.DAY_OF_YEAR, 1)
                set(Calendar.HOUR_OF_DAY, 0)
                set(Calendar.MINUTE, 0)
                set(Calendar.SECOND, 5)
                set(Calendar.MILLISECOND, 0)
            }
            try {
                am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, cal.timeInMillis, pi)
            } catch (_: Exception) {
                am.set(AlarmManager.RTC_WAKEUP, cal.timeInMillis, pi)
            }
        }
    }

    override fun onReceive(context: Context, intent: Intent?) {
        FocusRepository(context).checkAndRunMidnightReset()
        scheduleNextMidnight(context)
    }
}
''',

    "app/src/main/java/com/jeefocus/tracker/AppBlockerService.kt": r'''package com.jeefocus.tracker

import android.accessibilityservice.AccessibilityService
import android.content.Intent
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo

class AppBlockerService : AccessibilityService() {

    private var lastTriggerMs = 0L

    private val settingsPackages = setOf(
        "com.android.settings",
        "com.google.android.packageinstaller",
        "com.android.packageinstaller",
        "com.miui.securitycenter",
        "com.samsung.android.lool"
    )

    private val strictKeywords = listOf(
        "accessibility",
        "jee focus",
        "force stop",
        "uninstall",
        "app info",
        "deactivate"
    )

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        val pkg = event?.packageName?.toString() ?: return
        if (pkg == packageName || pkg == "com.android.systemui") return

        val repo = FocusRepository(this)
        repo.checkAndRunMidnightReset()

        if (!repo.blockerActive || repo.isUnlockedNow()) return

        val blocked = repo.blockedApps
        if (blocked.isEmpty()) return

        if (blocked.contains(pkg)) {
            triggerBlock(pkg, false)
            return
        }

        if (repo.strictMode && settingsPackages.contains(pkg)) {
            val root = rootInActiveWindow
            if (root != null && containsStrictBypassText(root, 0)) {
                triggerBlock("Android Settings", true)
            }
        }
    }

    private fun containsStrictBypassText(node: AccessibilityNodeInfo, depth: Int): Boolean {
        if (depth > 8) return false
        val txt = (node.text?.toString() ?: "") + " " + (node.contentDescription?.toString() ?: "")
        val lower = txt.lowercase()
        for (kw in strictKeywords) {
            if (lower.contains(kw)) return true
        }
        for (i in 0 until node.childCount) {
            val child = node.getChild(i) ?: continue
            if (containsStrictBypassText(child, depth + 1)) return true
        }
        return false
    }

    private fun triggerBlock(targetLabel: String, isStrictGuard: Boolean) {
        val now = System.currentTimeMillis()
        if (now - lastTriggerMs < 700L) return
        lastTriggerMs = now

        performGlobalAction(GLOBAL_ACTION_HOME)

        val intent = Intent(this, BlockedOverlayActivity::class.java).apply {
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
            putExtra("target_label", targetLabel)
            putExtra("is_strict_guard", isStrictGuard)
        }
        startActivity(intent)
    }

    override fun onInterrupt() {}
}
''',

    "app/src/main/java/com/jeefocus/tracker/BlockedOverlayActivity.kt": r'''package com.jeefocus.tracker

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat

class BlockedOverlayActivity : AppCompatActivity() {

    private lateinit var repo: FocusRepository

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_blocked_overlay)
        repo = FocusRepository(this)
        bindUi()
    }

    override fun onResume() {
        super.onResume()
        bindUi()
    }

    private fun bindUi() {
        repo.checkAndRunMidnightReset()
        val isStrict = intent.getBooleanExtra("is_strict_guard", false)
        val rawTarget = intent.getStringExtra("target_label") ?: "Selected App"
        val appLabel = resolveAppLabel(rawTarget)

        val tvBadge = findViewById<TextView>(R.id.tvShieldBadge)
        val tvTitle = findViewById<TextView>(R.id.tvBlockedTitle)
        val tvSub = findViewById<TextView>(R.id.tvBlockedSubtitle)
        val tvPts = findViewById<TextView>(R.id.tvOverlayPoints)
        val tvNote = findViewById<TextView>(R.id.tvOverlayResetNote)
        val btnTrade = findViewById<Button>(R.id.btnTradeOneMin)
        val btnTimer = findViewById<Button>(R.id.btnOpenStudyTimer)
        val btnHome = findViewById<Button>(R.id.btnGoHome)

        tvBadge.text = if (isStrict) "STRICT MODE GUARD" else "DISTRACTION BLOCKED"
        tvTitle.text = appLabel + " is Locked"
        tvSub.text = if (isStrict) {
            "Strict Mode blocks bypassing via Settings, Accessibility or Uninstall while apps are locked."
        } else {
            "Stay focused on JEE. Study to earn points (1 min = 1 pt) and trade 10 pts for 1 min of unblock."
        }

        val pts = repo.points
        tvPts.text = pts.toString() + " pts"

        if (pts < 0) {
            tvPts.setTextColor(ContextCompat.getColor(this, R.color.accent_rose))
            tvNote.text = "Point debt active — study or complete committed chapters to reach 0 first"
            tvNote.setTextColor(ContextCompat.getColor(this, R.color.accent_rose))
            btnTrade.isEnabled = false
            btnTrade.alpha = 0.45f
            btnTrade.text = "In Debt (" + pts + " pts) — Study to Recover"
        } else if (pts < 10) {
            tvPts.setTextColor(ContextCompat.getColor(this, R.color.accent_emerald))
            tvNote.text = "Resets automatically at midnight"
            tvNote.setTextColor(ContextCompat.getColor(this, R.color.text_secondary))
            btnTrade.isEnabled = false
            btnTrade.alpha = 0.45f
            btnTrade.text = "Need 10 pts -> Unlock 1 min"
        } else {
            tvPts.setTextColor(ContextCompat.getColor(this, R.color.accent_emerald))
            tvNote.text = "Resets automatically at midnight"
            tvNote.setTextColor(ContextCompat.getColor(this, R.color.text_secondary))
            btnTrade.isEnabled = true
            btnTrade.alpha = 1.0f
            btnTrade.text = "Trade 10 pts -> Unlock 1 min"
        }

        btnTrade.setOnClickListener {
            if (repo.tradePointsForMinutes(1)) {
                Toast.makeText(this, "Unlocked for 1 minute (-10 pts)", Toast.LENGTH_SHORT).show()
                finish()
            } else {
                Toast.makeText(this, "Earn at least 10 positive points first!", Toast.LENGTH_SHORT).show()
            }
        }

        btnTimer.setOnClickListener {
            val i = Intent(this, MainActivity::class.java).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
                putExtra("open_tab", "focus")
            }
            startActivity(i)
            finish()
        }

        btnHome.setOnClickListener {
            val home = Intent(Intent.ACTION_MAIN).apply {
                addCategory(Intent.CATEGORY_HOME)
                flags = Intent.FLAG_ACTIVITY_NEW_TASK
            }
            startActivity(home)
            finish()
        }
    }

    private fun resolveAppLabel(pkgOrName: String): String {
        return try {
            val info = packageManager.getApplicationInfo(pkgOrName, 0)
            packageManager.getApplicationLabel(info).toString()
        } catch (_: Exception) {
            pkgOrName
        }
    }
}
''',

    "app/src/main/java/com/jeefocus/tracker/PdfVaultManager.kt": r'''package com.jeefocus.tracker

import android.content.Context
import android.net.Uri
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream

class PdfVaultManager(private val context: Context) {

    private val prefs = context.getSharedPreferences("jee_pdf_vault", Context.MODE_PRIVATE)
    private val vaultDir: File = File(context.filesDir, "pdf_vault").apply {
        if (!exists()) mkdirs()
    }

    private fun sanitize(key: String): String =
        key.replace(Regex("[^a-zA-Z0-9._-]"), "_")

    fun savePdfFromUri(key: String, uri: Uri, displayName: String): Boolean {
        return try {
            val dest = File(vaultDir, sanitize(key) + ".pdf")
            context.contentResolver.openInputStream(uri)?.use { input ->
                FileOutputStream(dest).use { output ->
                    input.copyTo(output)
                }
            } ?: return false
            prefs.edit().putString(key, displayName).apply()
            true
        } catch (_: Exception) {
            false
        }
    }

    fun getPdfFile(key: String): File? {
        val f = File(vaultDir, sanitize(key) + ".pdf")
        return if (f.exists()) f else null
    }

    fun getAllMetaJson(): String {
        val obj = JSONObject()
        for ((k, v) in prefs.all) {
            if (v is String && getPdfFile(k) != null) {
                obj.put(k, v)
            }
        }
        return obj.toString()
    }
}
''',

    "app/src/main/java/com/jeefocus/tracker/PdfViewerActivity.kt": r'''package com.jeefocus.tracker

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.pdf.PdfRenderer
import android.os.Bundle
import android.os.CountDownTimer
import android.os.ParcelFileDescriptor
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import java.io.File
import java.util.Locale

class PdfViewerActivity : AppCompatActivity() {

    private var fileDescriptor: ParcelFileDescriptor? = null
    private var pdfRenderer: PdfRenderer? = null
    private var zoomFactor = 1.0f
    private var examRemainingMs = 3L * 60L * 60L * 1000L
    private var examRunning = false
    private var countDownTimer: CountDownTimer? = null
    private lateinit var rvPages: RecyclerView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_pdf_viewer)

        rvPages = findViewById(R.id.rvPdfPages)
        rvPages.layoutManager = LinearLayoutManager(this)

        val pdfPath = intent.getStringExtra("pdf_path")
        val title = intent.getStringExtra("pdf_title") ?: "Offline PDF"
        val withExamTimer = intent.getBooleanExtra("with_exam_timer", false)

        findViewById<TextView>(R.id.tvPdfTitle).text = title
        findViewById<Button>(R.id.btnPdfBack).setOnClickListener { finish() }

        val btnZoom = findViewById<Button>(R.id.btnPdfZoom)
        btnZoom.setOnClickListener {
            zoomFactor = when {
                zoomFactor < 1.4f -> 1.5f
                zoomFactor < 1.9f -> 2.0f
                else -> 1.0f
            }
            btnZoom.text = String.format(Locale.US, "%.1fx", zoomFactor)
            rvPages.adapter?.notifyDataSetChanged()
        }

        if (withExamTimer) {
            setupExamTimer()
        }

        if (pdfPath.isNullOrEmpty() || !File(pdfPath).exists()) {
            Toast.makeText(this, "PDF file not found in offline vault.", Toast.LENGTH_LONG).show()
            finish()
            return
        }

        try {
            fileDescriptor = ParcelFileDescriptor.open(File(pdfPath), ParcelFileDescriptor.MODE_READ_ONLY)
            pdfRenderer = PdfRenderer(fileDescriptor!!)
            val count = pdfRenderer!!.pageCount
            findViewById<TextView>(R.id.tvPdfPageCount).text = count.toString() + " pages • Offline Vault"
            rvPages.adapter = PdfPageAdapter(pdfRenderer!!)
        } catch (e: Exception) {
            Toast.makeText(this, "Could not open PDF: " + e.message, Toast.LENGTH_LONG).show()
            finish()
        }
    }

    private fun setupExamTimer() {
        val bar = findViewById<LinearLayout>(R.id.examTimerBar)
        val tvClock = findViewById<TextView>(R.id.tvExamTimerClock)
        val btnToggle = findViewById<Button>(R.id.btnExamTimerToggle)
        bar.visibility = View.VISIBLE

        fun startTimer() {
            countDownTimer?.cancel()
            examRunning = true
            btnToggle.text = "Pause"
            countDownTimer = object : CountDownTimer(examRemainingMs, 1000L) {
                override fun onTick(millisUntilFinished: Long) {
                    examRemainingMs = millisUntilFinished
                    val totalSec = millisUntilFinished / 1000L
                    val h = totalSec / 3600L
                    val m = (totalSec % 3600L) / 60L
                    val s = totalSec % 60L
                    tvClock.text = String.format(Locale.US, "%02d:%02d:%02d", h, m, s)
                }
                override fun onFinish() {
                    examRunning = false
                    tvClock.text = "00:00:00"
                    Toast.makeText(this@PdfViewerActivity, "3-Hour Exam Time Up!", Toast.LENGTH_LONG).show()
                }
            }.start()
        }

        btnToggle.setOnClickListener {
            if (examRunning) {
                countDownTimer?.cancel()
                examRunning = false
                btnToggle.text = "Resume"
            } else {
                startTimer()
            }
        }
        startTimer()
    }

    override fun onDestroy() {
        super.onDestroy()
        countDownTimer?.cancel()
        try { pdfRenderer?.close() } catch (_: Exception) {}
        try { fileDescriptor?.close() } catch (_: Exception) {}
    }

    inner class PdfPageAdapter(private val renderer: PdfRenderer) :
        RecyclerView.Adapter<PdfPageAdapter.PageVH>() {

        inner class PageVH(view: View) : RecyclerView.ViewHolder(view) {
            val tvLabel: TextView = view.findViewById(R.id.tvPageLabel)
            val ivPage: ImageView = view.findViewById(R.id.ivPdfPage)
        }

        override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): PageVH {
            val v = LayoutInflater.from(parent.context).inflate(R.layout.item_pdf_page, parent, false)
            return PageVH(v)
        }

        override fun getItemCount(): Int = renderer.pageCount

        override fun onBindViewHolder(holder: PageVH, position: Int) {
            holder.tvLabel.text = "Page " + (position + 1) + " of " + renderer.pageCount
            try {
                val page = renderer.openPage(position)
                val screenW = resources.displayMetrics.widthPixels
                val targetW = (screenW * zoomFactor).toInt().coerceIn(600, 2400)
                val scale = targetW.toFloat() / page.width.toFloat()
                val targetH = (page.height * scale).toInt().coerceAtLeast(100)
                val bmp = Bitmap.createBitmap(targetW, targetH, Bitmap.Config.ARGB_8888)
                Canvas(bmp).drawColor(Color.WHITE)
                page.render(bmp, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                page.close()
                holder.ivPage.setImageBitmap(bmp)
            } catch (_: Exception) {
                holder.ivPage.setImageBitmap(null)
            }
        }

        override fun onViewRecycled(holder: PageVH) {
            super.onViewRecycled(holder)
            holder.ivPage.setImageBitmap(null)
        }
    }
}
''',

    "app/src/main/java/com/jeefocus/tracker/MainActivity.kt": r'''package com.jeefocus.tracker

import android.annotation.SuppressLint
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import android.provider.OpenableColumns
import android.provider.Settings
import android.text.TextUtils
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import org.json.JSONArray
import org.json.JSONObject

class MainActivity : AppCompatActivity() {

    private lateinit var webView: WebView
    private lateinit var repo: FocusRepository
    private lateinit var pdfVault: PdfVaultManager
    private var pendingPdfVaultKey: String? = null
    private var pendingBackupJson: String? = null

    private val pdfPickerLauncher = registerForActivityResult(
        ActivityResultContracts.OpenDocument()
    ) { uri: Uri? ->
        val key = pendingPdfVaultKey ?: return@registerForActivityResult
        if (uri == null) return@registerForActivityResult
        val fileName = resolveFileName(uri)
        val ok = pdfVault.savePdfFromUri(key, uri, fileName)
        if (ok) {
            val safeKey = JSONObject.quote(key)
            val safeName = JSONObject.quote(fileName)
            webView.post {
                webView.evaluateJavascript(
                    "window.onNativePdfAttached && window.onNativePdfAttached(" + safeKey + "," + safeName + ")",
                    null
                )
            }
        } else {
            Toast.makeText(this, "Could not save PDF offline.", Toast.LENGTH_SHORT).show()
        }
    }

    private val backupExportLauncher = registerForActivityResult(
        ActivityResultContracts.CreateDocument("application/json")
    ) { uri: Uri? ->
        val data = pendingBackupJson ?: return@registerForActivityResult
        if (uri == null) return@registerForActivityResult
        try {
            contentResolver.openOutputStream(uri)?.use { out ->
                out.write(data.toByteArray(Charsets.UTF_8))
            }
            Toast.makeText(this, "Backup JSON saved!", Toast.LENGTH_SHORT).show()
        } catch (_: Exception) {
            Toast.makeText(this, "Could not save backup file.", Toast.LENGTH_SHORT).show()
        }
    }

    private val backupImportLauncher = registerForActivityResult(
        ActivityResultContracts.OpenDocument()
    ) { uri: Uri? ->
        if (uri == null) return@registerForActivityResult
        try {
            val content = contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() }
                ?: return@registerForActivityResult
            val safeJson = JSONObject.quote(content)
            webView.post {
                webView.evaluateJavascript(
                    "window.onNativeBackupImported && window.onNativeBackupImported(" + safeJson + ")",
                    null
                )
            }
        } catch (_: Exception) {
            Toast.makeText(this, "Could not read backup file.", Toast.LENGTH_SHORT).show()
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        repo = FocusRepository(this)
        pdfVault = PdfVaultManager(this)
        repo.checkAndRunMidnightReset()
        MidnightResetReceiver.scheduleNextMidnight(this)

        webView = WebView(this).apply {
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.allowFileAccess = true
            settings.databaseEnabled = true
            webViewClient = WebViewClient()
            webChromeClient = WebChromeClient()
            addJavascriptInterface(WebAppBridge(), "AndroidBridge")
            loadUrl("file:///android_asset/index.html")
        }
        setContentView(webView)

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (webView.canGoBack()) webView.goBack() else finish()
            }
        })
    }

    override fun onResume() {
        super.onResume()
        repo.checkAndRunMidnightReset()
        webView.post {
            webView.evaluateJavascript("window.syncFromNative && window.syncFromNative()", null)
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        if (intent.getStringExtra("open_tab") == "focus") {
            webView.post {
                webView.evaluateJavascript("window.switchTab && window.switchTab('focus')", null)
            }
        }
    }

    private fun resolveFileName(uri: Uri): String {
        var name = "attached.pdf"
        contentResolver.query(uri, null, null, null, null)?.use { c ->
            val idx = c.getColumnIndex(OpenableColumns.DISPLAY_NAME)
            if (idx >= 0 && c.moveToFirst()) name = c.getString(idx) ?: name
        }
        return name
    }

    private fun checkAccessibilityEnabled(): Boolean {
        val expected = packageName + "/" + AppBlockerService::class.java.name
        val enabled = Settings.Secure.getString(
            contentResolver,
            Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES
        ) ?: return false
        val splitter = TextUtils.SimpleStringSplitter(':')
        splitter.setString(enabled)
        while (splitter.hasNext()) {
            val s = splitter.next()
            if (s.equals(expected, ignoreCase = true) ||
                s.equals(packageName + "/.AppBlockerService", ignoreCase = true)
            ) return true
        }
        return false
    }

    inner class WebAppBridge {

        @JavascriptInterface
        fun getNativeStateJson(): String = repo.getStateJson()

        @JavascriptInterface
        fun getPdfVaultJson(): String = pdfVault.getAllMetaJson()

        @JavascriptInterface
        fun getInstalledAppsJson(): String {
            val pm = packageManager
            val mainIntent = Intent(Intent.ACTION_MAIN, null).apply {
                addCategory(Intent.CATEGORY_LAUNCHER)
            }
            val apps = pm.queryIntentActivities(mainIntent, PackageManager.MATCH_ALL)
                .map { it.activityInfo.packageName to it.loadLabel(pm).toString() }
                .distinctBy { it.first }
                .filter { it.first != packageName }
                .sortedBy { it.second.lowercase() }

            val arr = JSONArray()
            for ((pkg, label) in apps) {
                val obj = JSONObject()
                obj.put("id", pkg)
                obj.put("name", label)
                arr.put(obj)
            }
            return arr.toString()
        }

        @JavascriptInterface
        fun addStudyTick(earnedPts: Int, secDelta: Long) {
            repo.addStudyTick(earnedPts, secDelta)
        }

        @JavascriptInterface
        fun syncCommitment(active: Boolean, chapterIdsCsv: String, completedIdsCsv: String) {
            val chSet = chapterIdsCsv.split(",").filter { it.isNotBlank() }.toSet()
            val doneSet = completedIdsCsv.split(",").filter { it.isNotBlank() }.toSet()
            repo.syncCommitment(active, chSet, doneSet)
        }

        @JavascriptInterface
        fun adjustCommitmentPoints(delta: Int) {
            repo.adjustCommitmentPoints(delta)
        }

        @JavascriptInterface
        fun clearPenaltyNotice() {
            repo.lastPenaltyNotice = ""
        }

        @JavascriptInterface
        fun tradePoints(mins: Int): Boolean = repo.tradePointsForMinutes(mins)

        @JavascriptInterface
        fun setBlockerActive(active: Boolean): Boolean {
            if (!active && repo.isStrictControlLocked()) return false
            repo.blockerActive = active
            return true
        }

        @JavascriptInterface
        fun setStrictMode(strict: Boolean): Boolean {
            if (!strict && repo.isStrictControlLocked()) return false
            repo.strictMode = strict
            return true
        }

        @JavascriptInterface
        fun toggleBlockedApp(pkg: String): Boolean {
            val cur = repo.blockedApps.toMutableSet()
            if (cur.contains(pkg)) {
                if (repo.isStrictControlLocked()) return false
                cur.remove(pkg)
            } else {
                cur.add(pkg)
            }
            repo.blockedApps = cur
            return true
        }

        @JavascriptInterface
        fun isAccessibilityEnabled(): Boolean = checkAccessibilityEnabled()

        @JavascriptInterface
        fun isOverlayPermissionGranted(): Boolean = Settings.canDrawOverlays(this@MainActivity)

        @JavascriptInterface
        fun openAccessibilitySettings() {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
        }

        @JavascriptInterface
        fun openOverlaySettings() {
            val i = Intent(
                Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                Uri.parse("package:" + packageName)
            )
            startActivity(i)
        }

        @JavascriptInterface
        fun openAppInfoSettings() {
            val i = Intent(
                Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                Uri.parse("package:" + packageName)
            )
            startActivity(i)
        }

        @JavascriptInterface
        fun openExternalUrl(url: String) {
            try {
                startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
            } catch (_: Exception) {}
        }

        @JavascriptInterface
        fun pickPdfForKey(vaultKey: String) {
            pendingPdfVaultKey = vaultKey
            runOnUiThread {
                pdfPickerLauncher.launch(arrayOf("application/pdf"))
            }
        }

        @JavascriptInterface
        fun openVaultPdf(vaultKey: String, title: String, withExamTimer: Boolean) {
            val f = pdfVault.getPdfFile(vaultKey) ?: return
            val i = Intent(this@MainActivity, PdfViewerActivity::class.java).apply {
                putExtra("pdf_path", f.absolutePath)
                putExtra("pdf_title", title)
                putExtra("with_exam_timer", withExamTimer)
            }
            startActivity(i)
        }

        @JavascriptInterface
        fun exportBackupJson(fileName: String, jsonContent: String) {
            pendingBackupJson = jsonContent
            runOnUiThread {
                backupExportLauncher.launch(fileName)
            }
        }

        @JavascriptInterface
        fun importBackupJson() {
            runOnUiThread {
                backupImportLauncher.launch(arrayOf("application/json", "*/*"))
            }
        }
    }
}
''',

    "app/src/main/assets/index.html": ASSETS_INDEX_HTML,
}


def build_project() -> None:
    """Writes all text and binary icon files to ./JEEFocusTracker and packages a ZIP."""
    try:
        written_files = []

        # 1. Write all source, XML, Gradle, and HTML asset files
        for rel_path, content in TEXT_FILES.items():
            full_path = ROOT_DIR / rel_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding="utf-8", newline="\n")
            written_files.append(full_path)

        # 2. Generate crisp mipmap PNG icons for hdpi, xhdpi, xxhdpi
        icon_specs = [
            ("app/src/main/res/mipmap-hdpi", 72),
            ("app/src/main/res/mipmap-xhdpi", 96),
            ("app/src/main/res/mipmap-xxhdpi", 144),
        ]
        for folder, px in icon_specs:
            png_bytes = make_shield_icon_png(px)
            for fname in ("ic_launcher.png", "ic_launcher_round.png"):
                icon_path = ROOT_DIR / folder / fname
                icon_path.parent.mkdir(parents=True, exist_ok=True)
                icon_path.write_bytes(png_bytes)
                written_files.append(icon_path)

        # 3. Package everything into JEEFocusTracker_v2_AndroidStudio.zip
        with zipfile.ZipFile(ZIP_NAME, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fpath in sorted(written_files):
                arcname = fpath.as_posix()
                zf.write(fpath, arcname=arcname)

        print(f"[OK] Generated Android Studio project folder: {ROOT_DIR.resolve()}")
        print(f"[OK] Packaged ZIP archive ({len(written_files)} files): {ZIP_NAME.resolve()}")
    except Exception as exc:
        print(f"[ERROR] Failed to build JEE Focus project: {exc}")
        raise


if __name__ == "__main__":
    build_project()