import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

with open(DATA_DIR / "set1_cards.json", "r", encoding="utf-8") as f:
    cards_data = json.load(f)
with open(DATA_DIR / "set1_starter_decks.json", "r", encoding="utf-8") as f:
    starters_data = json.load(f)

all_raw_cards = []
for c in cards_data["cards"]:
    cc = dict(c); cc["_set_code"] = "S1"; all_raw_cards.append(cc)
s2_cards_file = DATA_DIR / "set2_cards.json"
if s2_cards_file.exists():
    with open(s2_cards_file, "r", encoding="utf-8") as f:
        s2_cards_data = json.load(f)
    for c in s2_cards_data["cards"]:
        cc = dict(c); cc["_set_code"] = "S2"; all_raw_cards.append(cc)
re1_cards_file = DATA_DIR / "re1_cards.json"
if re1_cards_file.exists():
    with open(re1_cards_file, "r", encoding="utf-8") as f:
        re1_cards_data = json.load(f)
    for c in re1_cards_data["cards"]:
        cc = dict(c); cc["_set_code"] = "RE1"; all_raw_cards.append(cc)

all_raw_starters = list(starters_data["decks"])
s2_starters_file = DATA_DIR / "set2_starter_decks.json"
if s2_starters_file.exists():
    with open(s2_starters_file, "r", encoding="utf-8") as f:
        all_raw_starters.extend(json.load(f)["decks"])

cards_compact = [{
    "id": c["id"], "num": c["number"], "set": c["_set_code"], "is_god": bool(c.get("is_god")),
    "name": c["full_name"], "cost": c["cost"], "atk": c["atk"],
    "type": c["card_type"], "kw": c.get("keywords") or [],
    "text": c.get("text") or "", "orig": c.get("original_text") or "",
    "note": c.get("v13_note") or c.get("rebalance_note") or "",
    "flavor": c.get("flavor") or "",
    "deck_rules": c.get("deck_rules") or {},
    "aliases": c.get("aliases") or [],
} for c in all_raw_cards]

starters_compact = [{
    "id": d["id"], "name": d["name"], "archetype": d["archetype"],
    "desc": d["description"], "god_id": d["god_card"]["card_id"],
    "cards": [[x["card_id"], x["count"]] for x in d["cards"]],
} for d in all_raw_starters]

cards_json = json.dumps(cards_compact, ensure_ascii=False)
starters_json = json.dumps(starters_compact, ensure_ascii=False)
APP_VERSION = "v1.6"
total_cards_str = str(len(cards_compact))

html_template = r'''<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>クトゥルフTCG — 禁断の祭壇オンライン (Set1+Set2+RE1 __APP_VERSION__)</title>
  <script src="https://cdn.tailwindcss.com/3.4.17"></script>
  <script src="https://unpkg.com/lucide@0.460.0/dist/umd/lucide.min.js"></script>
  <script src="https://unpkg.com/peerjs@1.5.4/dist/peerjs.min.js"></script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@600;700;800&family=Noto+Sans+JP:wght@400;500;700;800&family=Shippori+Mincho:wght@600;700;800&display=swap');
    :root {
      --bg-edge: #0c0706;
      --bg-mat: #100908;
      --bg-bar: rgba(14, 8, 7, 0.96);
      --surface-panel: #17100d;
      --surface-inset: #120b09;
      --surface-inset-sel: #221410;
      --surface-builder-card: #1c1310;
      --surface-card: #dfd2b8;
      --surface-card-spell: #2b1113;
      --surface-overlay: #17100d;
      --border-main: #5c3b2e;
      --border-input: #845f4d;
      --border-subtle: rgba(194, 150, 66, 0.16);
      --text-primary: #ece0cb;
      --text-body: #d6c6af;
      --text-secondary: #b5a289;
      --accent-action: #c29642;
      --accent-action-fg: #120b07;
      --accent-target: #9e1d24;
      --accent-mana: #6bb897;
      --accent-grave: #cfa0b8;
      --buff: #85d1b0;
      --debuff: #ff9ca1;
      --card-corner: #69231d;
    }
    * { box-sizing: border-box; }
    html {
      color-scheme: dark;
      scroll-padding-top: 64px;
    }
    body {
      font-family: 'Noto Sans JP', system-ui, sans-serif;
      background-color: var(--bg-edge);
      background-image: radial-gradient(ellipse at 50% 0%, rgba(105, 30, 22, 0.22) 0%, rgba(12, 7, 6, 0) 68%);
      color: var(--text-primary);
      min-height: 100vh;
    }
    body::after {
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      z-index: 90;
      opacity: 0.045;
      background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 180 180' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.88' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.85'/%3E%3C/svg%3E");
      mix-blend-mode: overlay;
    }
    :where(button, a, input, select, textarea, [tabindex="0"]):focus-visible {
      outline: 2px solid var(--accent-action);
      outline-offset: 2px;
    }
    .font-serif-jp, .disp { font-family: 'Shippori Mincho', Georgia, serif; }
    .num { font-family: 'JetBrains Mono', ui-monospace, monospace; font-variant-numeric: tabular-nums; }
    .surface-panel {
      background: var(--surface-panel);
      border: 1px solid #4c2f25;
      box-shadow: 0 6px 20px rgba(0, 0, 0, 0.52);
    }
    .surface-inset {
      background: var(--surface-inset);
      border: 1px solid var(--border-subtle);
    }
    .brass-panel {
      background: var(--surface-panel);
      border: 1px solid #6b4535;
      box-shadow: 0 12px 34px rgba(0, 0, 0, 0.72);
    }
    .playmat {
      position: relative;
      background-color: var(--bg-mat);
      background-image: radial-gradient(ellipse at 50% 48%, #261411 0%, #110908 68%, #070303 100%);
    }
    .playmat::before {
      content: "";
      position: absolute;
      inset: 10px;
      pointer-events: none;
      border: 1px solid rgba(194, 150, 66, 0.14);
      border-radius: 3px;
      z-index: 1;
    }
    .ritual-bg {
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      pointer-events: none;
      opacity: 0.12;
      color: #b53a3a;
      z-index: 0;
    }
    .tcg-card {
      position: relative;
      width: 112px;
      height: 140px;
      background: var(--surface-card);
      color: #1b120e;
      border: 1.5px solid #78563c;
      border-radius: 3px;
      box-shadow: 0 9px 20px rgba(0, 0, 0, 0.82), inset 0 0 20px rgba(48, 22, 10, 0.50);
      transition: transform 0.14s cubic-bezier(.2,.8,.2,1), border-color 0.14s ease, opacity 0.14s ease, outline-color 0.14s ease;
      user-select: none;
      touch-action: manipulation;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 10px 7px 6px;
      flex-shrink: 0;
      cursor: pointer;
    }
    .tcg-card::before {
      content: "";
      position: absolute;
      inset: 2px;
      pointer-events: none;
      z-index: 1;
      opacity: 0.72;
      background:
        linear-gradient(var(--card-corner), var(--card-corner)) top left / 7px 1px no-repeat,
        linear-gradient(var(--card-corner), var(--card-corner)) top left / 1px 7px no-repeat,
        linear-gradient(var(--card-corner), var(--card-corner)) top right / 7px 1px no-repeat,
        linear-gradient(var(--card-corner), var(--card-corner)) top right / 1px 7px no-repeat,
        linear-gradient(var(--card-corner), var(--card-corner)) bottom left / 7px 1px no-repeat,
        linear-gradient(var(--card-corner), var(--card-corner)) bottom left / 1px 7px no-repeat,
        linear-gradient(var(--card-corner), var(--card-corner)) bottom right / 7px 1px no-repeat,
        linear-gradient(var(--card-corner), var(--card-corner)) bottom right / 1px 7px no-repeat;
    }
    .builder-card {
      position: relative;
      width: 100%;
      min-height: 176px;
      background: var(--surface-builder-card);
      border: 1px solid #4c2f25;
      border-radius: 5px;
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.52);
      transition: border-color 0.15s ease, box-shadow 0.15s ease, transform 0.15s ease;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      overflow: hidden;
      cursor: pointer;
    }
    .builder-card.is-in-deck {
      border-color: #c29642;
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.56), inset 0 0 0 1px rgba(194, 150, 66, 0.35);
      background: linear-gradient(180deg, #241914 0%, #1c1310 100%);
    }
    .builder-filter-pill {
      padding: 4px 8px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 600;
      line-height: 1.2;
      background: #120b09;
      border: 1px solid #5c3b2e;
      color: #d6c6af;
      transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
    }
    .builder-filter-pill:hover {
      border-color: #845f4d;
      color: #ece0cb;
    }
    .builder-filter-pill.is-active {
      background: rgba(194, 150, 66, 0.2);
      border-color: #c29642;
      color: #f7e6bd;
    }
    .tcg-card.is-spell {
      background: var(--surface-card-spell);
      color: #f2e5d2;
      border-color: #8a2c32;
      box-shadow: 0 9px 20px rgba(0, 0, 0, 0.86), inset 0 0 18px rgba(0, 0, 0, 0.72);
      --card-corner: #b58c3d;
    }
    .tcg-card.is-dim {
      opacity: 0.56;
      filter: saturate(0.45) brightness(0.86);
    }
    .tcg-card-mc {
      border-color: #7d4455 !important;
      background: linear-gradient(160deg, #2a151e 0%, #1d0e14 100%) !important;
      color: #f2e5d2;
      box-shadow: 0 9px 20px rgba(0, 0, 0, 0.86), inset 0 0 18px rgba(0, 0, 0, 0.65);
      --card-corner: #b58c3d;
    }
    .tcg-card:not(.is-spell):not(.tcg-card-mc) .card-wm {
      color: #5c3a24 !important;
      opacity: 0.12;
    }
    .hand-card { width: 114px; height: 132px; }
    @media (hover: hover) {
      .builder-card:hover {
        border-color: #c29642;
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.72);
        transform: translateY(-2px);
      }
      .tcg-card-mc:hover {
        border-color: #a66278 !important;
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.90), inset 0 0 18px rgba(0, 0, 0, 0.62);
      }
      .tcg-card:hover { transform: translateY(-7px); z-index: 28; }
      .hand-card:hover { transform: translateY(-10px) scale(1.02); z-index: 40; }
    }
    .card-playable, .card-attackable {
      border-color: #c29642 !important;
      box-shadow: 0 10px 22px rgba(0, 0, 0, 0.85), 0 0 0 1.5px rgba(194, 150, 66, 0.70), inset 0 0 20px rgba(48, 22, 10, 0.45);
      transform: translateY(-4px);
    }
    .card-selected {
      border-color: #e0b458 !important;
      outline: 2px solid #e0b458;
      outline-offset: 2px;
      transform: translateY(-10px) scale(1.02) !important;
      z-index: 45;
    }
    .card-target {
      border-color: #b8252c !important;
      outline: 2px solid #b8252c;
      outline-offset: 2px;
      animation: pulseTarget 1.15s infinite;
    }
    @keyframes pulseTarget {
      0%, 100% { box-shadow: 0 9px 20px rgba(0, 0, 0, 0.88), 0 0 0 1px rgba(158, 29, 36, 0.75), 0 0 14px rgba(158, 29, 36, 0.42); }
      50% { box-shadow: 0 9px 22px rgba(0, 0, 0, 0.92), 0 0 0 3px rgba(184, 37, 44, 0.95), 0 0 22px rgba(158, 29, 36, 0.62); }
    }
    @keyframes cutinAnim {
      0% { opacity: 0; transform: scale(0.96) translateY(6px); }
      14% { opacity: 1; transform: scale(1) translateY(0); }
      84% { opacity: 1; transform: scale(1) translateY(0); }
      100% { opacity: 0; transform: scale(1.01) translateY(-4px); }
    }
    .cutin-banner { animation: cutinAnim 1.65s cubic-bezier(.2,.8,.2,1) forwards; }
    @keyframes turnBannerAnim {
      0% { opacity: 0; transform: scale(0.94); letter-spacing: 0.34em; }
      16% { opacity: 1; transform: scale(1); letter-spacing: 0.22em; }
      80% { opacity: 1; transform: scale(1); letter-spacing: 0.22em; }
      100% { opacity: 0; transform: scale(1.03); letter-spacing: 0.26em; }
    }
    .turn-banner-card { animation: turnBannerAnim 1.5s cubic-bezier(.22,.82,.25,1) forwards; }
    @keyframes fxSlideIn {
      0% { opacity: 0; transform: translateY(-8px) scale(0.98); }
      100% { opacity: 1; transform: translateY(0) scale(1); }
    }
    .fx-spotlight { animation: fxSlideIn 0.22s cubic-bezier(.2,.8,.2,1) forwards; }
    .cost-crest {
      width: 23px; height: 23px;
      display: inline-flex; align-items: center; justify-content: center;
      font-family: 'JetBrains Mono', monospace;
      font-size: 11px; font-weight: 800; color: var(--accent-action-fg);
      background: linear-gradient(180deg, #cfa44e 0%, #997028 100%);
      clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%);
      font-variant-numeric: tabular-nums;
    }
    .tcg-card:not(.is-spell):not(.tcg-card-mc) .cost-crest {
      background: #22130e;
      color: #f0e4cc;
    }
    .atk-plate {
      padding: 1px 7px;
      font-family: 'JetBrains Mono', monospace;
      font-size: 15px;
      font-weight: 800;
      line-height: 1.15;
      color: #f3e8d4;
      background: #241610;
      border: 1px solid #694b34;
      border-radius: 3px;
      font-variant-numeric: tabular-nums;
      display: inline-flex;
      align-items: center;
      gap: 3px;
    }
    .seal-diamond {
      width: 11px; height: 11px;
      transform: rotate(45deg);
      border-radius: 1.5px;
      transition: background-color 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    @media (max-width: 639px) {
      .seal-diamond { width: 8px; height: 8px; }
    }
    .seal-intact {
      background: linear-gradient(135deg, #b8252c 0%, #7d151b 100%);
      border: 1px solid #e0969a;
      box-shadow: 0 0 7px rgba(158, 29, 36, 0.55);
    }
    .seal-broken {
      background: transparent;
      border: 1px dashed rgba(184, 37, 44, 0.55);
    }
    .sleeve-back {
      width: 16px; height: 24px;
      border-radius: 2px;
      background: linear-gradient(150deg, #241212 0%, #0d0706 100%);
      border: 1px solid #6b4535;
      display: inline-flex; align-items: center; justify-content: center;
      box-shadow: 0 2px 5px rgba(0, 0, 0, 0.78);
    }
    .sleeve-back::after {
      content: "";
      width: 5px; height: 5px;
      transform: rotate(45deg);
      border: 1px solid rgba(194, 150, 66, 0.65);
    }
    .god-awakened {
      border-color: #b8252c !important;
      box-shadow: 0 0 0 1px rgba(184, 37, 44, 0.72), 0 0 18px rgba(158, 29, 36, 0.42);
    }
    .card-guardian {
      border-color: #4a3525;
      box-shadow: 0 9px 20px rgba(0, 0, 0, 0.85), 0 0 0 2px #8f6b3e, inset 0 0 20px rgba(48, 22, 10, 0.50);
    }
    .card-ward {
      box-shadow: 0 9px 20px rgba(0, 0, 0, 0.85), 0 0 0 2px #c29642, inset 0 0 20px rgba(48, 22, 10, 0.50);
    }
    .card-stunned {
      border-color: #b84a50;
      box-shadow: 0 9px 20px rgba(0, 0, 0, 0.85), 0 0 0 2px #9e2b33, inset 0 0 22px rgba(99, 22, 27, 0.55);
      filter: saturate(0.32) brightness(0.86);
    }
    .card-pierce {
      border-color: #8a4620;
      box-shadow: 0 9px 20px rgba(0, 0, 0, 0.85), inset 0 0 20px rgba(74, 32, 12, 0.45);
    }
    .card-deathlink {
      border-color: #8f1d24;
      box-shadow: 0 9px 20px rgba(0, 0, 0, 0.85), 0 0 0 1.5px #9e1d24, inset 0 0 20px rgba(72, 14, 16, 0.45);
    }
    .card-stealth {
      border-color: #5c4b69;
      border-style: dashed;
    }
    .card-kago {
      border-color: #2f5c4b;
      box-shadow: 0 9px 20px rgba(0, 0, 0, 0.85), inset 0 0 20px rgba(20, 48, 36, 0.40);
    }
    .card-wm {
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      pointer-events: none;
      opacity: 0.11;
      z-index: 0;
      overflow: hidden;
      border-radius: inherit;
    }
    .card-wm-builder {
      opacity: 0.08;
      justify-content: flex-end;
      align-items: flex-end;
      padding: 6px;
    }
    .card-content {
      position: relative;
      z-index: 2;
    }
    .card-crest-rail {
      position: absolute;
      top: -10px;
      right: 4px;
      display: flex;
      align-items: center;
      gap: 2px;
      z-index: 7;
      pointer-events: none;
    }
    .mini-crest {
      width: 18px;
      height: 18px;
      border-radius: 9999px;
      border: 1.5px solid currentColor;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.78);
    }
    .kw-pill {
      display: inline-flex;
      align-items: center;
      gap: 3px;
      padding: 1px 5px;
      border-radius: 2px;
      border-width: 1px;
      border-style: solid;
      font-size: 9px;
      font-weight: 700;
      line-height: 1.25;
      white-space: nowrap;
      letter-spacing: 0.01em;
    }
    .kw-pill-md {
      gap: 4px;
      padding: 2px 7px;
      font-size: 10px;
    }
    .kw-pill svg {
      flex-shrink: 0;
    }
    .tcg-card .kw-pill {
      gap: 2px;
      padding: 1px 3.5px;
      font-size: 8.5px;
      line-height: 1.2;
    }
    .scrollbar-thin::-webkit-scrollbar { height: 5px; width: 5px; }
    .scrollbar-thin::-webkit-scrollbar-track { background: transparent; }
    .scrollbar-thin::-webkit-scrollbar-thumb { background: rgba(194, 150, 66, 0.35); border-radius: 9999px; }
    .no-scrollbar::-webkit-scrollbar { display: none; }
    .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
    @media (max-width: 639px) {
      .tcg-card { width: 108px; height: 138px; padding: 10px 6px 5px; }
      .hand-card { width: 108px; height: 138px; }
      .atk-plate { font-size: 12px; padding: 1px 4px; gap: 2px; }
    }
    @media (max-width: 1023px) {
      input, select, textarea { font-size: 16px !important; }
      .tcg-card:hover, .hand-card:hover, .builder-card:hover { transform: none; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }
      .animate-pulse, .card-target { animation: none !important; }
      .cutin-banner, .turn-banner-card, .fx-spotlight {
        animation: none !important;
        opacity: 1 !important;
        transform: none !important;
      }
    }
  </style>
</head>
<body class="text-[#ece0cb] antialiased">
  <div id="cutin-layer" class="fixed inset-0 z-50 pointer-events-none flex items-center justify-center hidden"></div>
  <div id="turn-banner-layer" class="fixed inset-0 z-50 pointer-events-none flex items-center justify-center hidden"></div>
  <div id="effect-banner-layer" class="fixed top-[82px] md:top-[56px] left-1/2 -translate-x-1/2 z-40 pointer-events-none w-[440px] max-w-[92vw] hidden"></div>

  <!-- Top Navigation -->
  <header id="main-header" class="sticky top-0 z-40 border-b border-[#4c2f25] bg-[#0e0807]/95 backdrop-blur-md">
    <div class="max-w-[1440px] mx-auto px-2.5 sm:px-4 py-1.5 sm:py-2 flex flex-col md:flex-row md:items-center md:justify-between gap-1.5 md:gap-2">
      <div class="flex items-center justify-between gap-2">
        <div class="flex items-center gap-1.5 sm:gap-2 min-w-0">
          <div class="w-6 h-6 sm:w-8 sm:h-8 rounded-md bg-[#17100d] border border-[#c29642]/50 flex items-center justify-center shrink-0">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#c29642" stroke-width="1.6" aria-hidden="true">
              <polygon points="12 2 21 7 21 17 12 22 3 17 3 7" />
              <circle cx="12" cy="12" r="3.2" />
              <line x1="12" y1="2" x2="12" y2="8.8" />
              <line x1="12" y1="15.2" x2="12" y2="22" />
            </svg>
          </div>
          <div class="flex items-baseline gap-1 sm:gap-1.5 shrink-0">
            <h1 class="font-serif-jp text-[12px] sm:text-base font-bold tracking-normal sm:tracking-wider text-[#ece0cb] leading-none whitespace-nowrap">クトゥルフTCG</h1>
            <span class="text-[9px] sm:text-[10px] font-mono font-semibold text-[#c29642] bg-[#c29642]/10 border border-[#c29642]/30 px-1 sm:px-1.5 py-0.5 rounded whitespace-nowrap">__APP_VERSION__</span>
          </div>
        </div>

        <div class="flex items-center gap-1 sm:gap-1.5 md:hidden shrink-0">
          <button id="online-status-pill-m" type="button" title="オンライン対戦欄を開く" class="inline-flex items-center gap-1 px-1.5 sm:px-2 py-1 rounded bg-[#120b09] border border-[#4c2f25] hover:border-[#c29642]/50 text-[9px] sm:text-[10px] font-semibold text-[#d6c6af] whitespace-nowrap transition cursor-pointer">
            <span id="online-dot-m" class="w-1.5 h-1.5 rounded-full bg-[#7a6355] shrink-0" aria-hidden="true"></span>
            <span id="online-status-text-m">オフライン</span>
          </button>
          <button id="btn-sfx-config-m" type="button" title="効果音ラボ等のMP3を登録・差し替え" class="px-1.5 sm:px-2 py-1 rounded bg-[#120b09] border border-[#4c2f25] text-[9px] sm:text-[10px] font-semibold text-[#d6c6af] hover:text-[#c29642] hover:border-[#c29642]/50 transition whitespace-nowrap">SE<span class="hidden sm:inline">設定</span></button>
          <button id="btn-sound-m" type="button" title="効果音オン/オフ" aria-label="効果音のオン・オフを切り替え" class="p-1 sm:p-1.5 rounded bg-[#120b09] border border-[#4c2f25] text-[#d6c6af] shrink-0">
            <i data-lucide="volume-2" class="w-3.5 h-3.5 sm:w-4 sm:h-4" aria-hidden="true"></i>
          </button>
        </div>
      </div>

      <nav class="grid grid-cols-3 md:flex items-center gap-1 bg-[#120b09] p-1 rounded-lg border border-[#4c2f25]" aria-label="メインナビゲーション">
        <button id="tab-lobby" type="button" class="nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-bold transition bg-[#c29642] text-[#120b07] shadow-sm text-center whitespace-nowrap">ロビー</button>
        <button id="tab-builder" type="button" class="nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-semibold transition text-[#b5a289] hover:text-[#ece0cb] hover:bg-white/[0.04] text-center whitespace-nowrap">構築(__TOTAL_CARDS__)</button>
        <button id="tab-rules" type="button" class="nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-semibold transition text-[#b5a289] hover:text-[#ece0cb] hover:bg-white/[0.04] text-center whitespace-nowrap">ルール</button>
      </nav>

      <div class="hidden md:flex items-center gap-2">
        <button id="online-status-pill" type="button" title="オンライン対戦欄を開く" class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-[#120b09] border border-[#4c2f25] hover:border-[#c29642]/50 text-[11px] font-semibold text-[#d6c6af] transition cursor-pointer">
          <span id="online-dot" class="w-1.5 h-1.5 rounded-full bg-[#7a6355]" aria-hidden="true"></span>
          <span id="online-status-text">オフライン</span>
        </button>
        <button id="btn-sfx-config" type="button" title="効果音ラボ等のMP3を登録・差し替え" class="px-2 py-1 rounded-md bg-[#120b09] border border-[#4c2f25] text-[11px] font-semibold text-[#d6c6af] hover:text-[#c29642] hover:border-[#c29642]/50 transition">SE設定</button>
        <button id="btn-sound" type="button" title="効果音オン/オフ" aria-label="効果音のオン・オフを切り替え" class="p-1.5 rounded-md bg-[#120b09] border border-[#4c2f25] text-[#d6c6af] hover:text-[#c29642] hover:border-[#c29642]/40 transition">
          <i data-lucide="volume-2" class="w-4 h-4" aria-hidden="true"></i>
        </button>
      </div>
    </div>
  </header>

  <div id="toast-box" role="status" aria-live="polite" aria-atomic="false" class="fixed bottom-4 right-4 z-[70] flex flex-col gap-2 pointer-events-none max-w-xs"></div>

  <!-- VIEW 0: LOBBY -->
  <main id="view-lobby" class="max-w-6xl mx-auto px-3 sm:px-4 py-5 space-y-5">
    <section class="surface-panel rounded-xl p-4 sm:p-5 space-y-3.5">
      <div class="flex flex-wrap items-end justify-between gap-2 border-b border-[#4c2f25] pb-3">
        <div>
          <h2 class="font-serif-jp text-lg font-bold text-[#ece0cb]">使用するデッキを選ぶ</h2>
          <p class="text-[11px] text-[#b5a289] mt-0.5">CPU練習戦・オンライン対戦で共通して使用します（6柱カードか下のプルダウンで選択）。</p>
        </div>
        <div class="text-[11px] text-[#b5a289]">
          <span class="inline-block px-2.5 py-1 rounded bg-[#120b09] border border-[#4c2f25] leading-relaxed text-[#b5a289]">3すくみ相性: <b class="text-[#7bc4a5]">クトゥルフ</b> › <b class="text-[#cfa5ba]">ツァトゥグア</b> › <b class="text-[#e0b760]">ハスター</b> › <b class="text-[#7bc4a5]">クトゥルフ</b></span>
        </div>
      </div>
      <div id="lobby-god-cards" class="grid grid-cols-1 md:grid-cols-3 gap-3"></div>
      <div class="rounded-lg border border-[#5c3b2e] bg-[#120b09]/90 p-3 sm:p-3.5 grid grid-cols-1 md:grid-cols-[1.35fr_1fr_auto] gap-3 items-end text-xs">
        <div class="min-w-0">
          <div class="flex flex-wrap items-center justify-between gap-1.5 mb-1">
            <label for="p2p-deck" class="text-[11px] text-[#d6c6af] font-bold">使用デッキ</label>
            <div class="flex items-center gap-1.5">
              <span id="lobby-deck-tag" class="hidden text-[10px] font-bold text-[#c29642] px-1.5 py-0.5 rounded bg-[#c29642]/15 border border-[#c29642]/35">★ カスタム使用中</span>
              <span id="lobby-deck-count-pill" class="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded bg-[#192e26] text-[#85d1b0] border border-[#4d8570]">50枚 OK</span>
            </div>
          </div>
          <div class="flex items-center gap-2 min-w-0">
            <div id="lobby-active-deck-sigil" class="w-9 h-9 rounded-lg bg-[#17100d] border border-[#5c3b2e] flex items-center justify-center shrink-0"></div>
            <select id="p2p-deck" class="w-full min-w-0 bg-[#17100d] border border-[#845f4d] rounded-lg px-2.5 py-2 text-[#ece0cb] font-medium focus:border-[#c29642]"></select>
          </div>
        </div>
        <div class="min-w-0">
          <label for="p2p-name" class="block text-[11px] text-[#d6c6af] font-bold mb-1">プレイヤー名</label>
          <input id="p2p-name" type="text" value="プレイヤー1" maxlength="16" class="w-full bg-[#17100d] border border-[#845f4d] rounded-lg px-3 py-2 text-[#ece0cb] font-medium focus:border-[#c29642]" />
        </div>
        <button id="btn-lobby-to-builder" type="button" class="px-3.5 py-2 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] border border-[#6b4535] text-xs font-bold text-[#ece0cb] transition whitespace-nowrap">デッキ編集へ</button>
      </div>
    </section>

    <section id="lobby-match-section" class="surface-panel rounded-xl p-4 sm:p-5 space-y-4">
      <div id="p2p-invite-banner" class="hidden rounded-lg border border-[#4f8f75] bg-[#14241e]/95 px-3.5 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
        <div class="flex items-center gap-2 min-w-0">
          <span class="px-2 py-0.5 rounded bg-[#234d3e] border border-[#6bb897]/60 text-[10px] font-bold text-[#d6eee4] shrink-0">招待リンク検出</span>
          <span class="text-[#d6eee4] leading-snug">招待ルーム <b id="p2p-invite-room-code" class="font-mono text-[#e8c476] tracking-wider">----</b> を入力済みです。上のデッキを確認して「ルームに参加する」を押してください。</span>
        </div>
      </div>

      <div role="tablist" aria-label="対戦モード選択" class="grid grid-cols-2 gap-1.5 bg-[#120b09] p-1 rounded-lg border border-[#4c2f25]">
        <button id="btn-lobby-mode-cpu" type="button" role="tab" aria-selected="true" aria-controls="lobby-panel-cpu" class="px-3 py-2.5 rounded-md text-left transition bg-[#c29642] text-[#120b07] shadow-sm">
          <div class="text-xs sm:text-sm font-extrabold leading-tight">CPU練習戦</div>
          <div id="lobby-cpu-tab-sub" class="text-[10px] opacity-80 mt-0.5 truncate">すぐ1人で練習</div>
        </button>
        <button id="btn-lobby-mode-online" type="button" role="tab" aria-selected="false" aria-controls="lobby-panel-online" class="px-3 py-2.5 rounded-md text-left transition text-[#d6c6af] hover:bg-white/[0.04]">
          <div class="flex items-center gap-1.5 text-xs sm:text-sm font-extrabold leading-tight">
            <span id="lobby-online-tab-dot" class="w-2 h-2 rounded-full bg-[#7a6355] shrink-0" aria-hidden="true"></span>
            <span>オンライン対戦</span>
          </div>
          <div id="lobby-online-tab-sub" class="text-[10px] text-[#b5a289] mt-0.5 truncate">ID / URLで友達と対戦</div>
        </button>
      </div>

      <!-- Panel A: CPU Practice -->
      <div id="lobby-panel-cpu" role="tabpanel" aria-labelledby="btn-lobby-mode-cpu" class="rounded-lg border border-[#6b4535] bg-[#1c110e] p-3.5 sm:p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-3.5 text-xs">
        <div class="flex flex-wrap items-center gap-2.5 min-w-0">
          <div class="inline-flex items-center gap-2 px-2.5 py-1.5 rounded-md bg-[#120b09] border border-[#5c3b2e] min-w-0 max-w-full">
            <span id="cpu-my-deck-sigil" class="w-5 h-5 flex items-center justify-center shrink-0"></span>
            <span id="cpu-my-deck-name" class="text-[11px] font-bold text-[#ece0cb] truncate max-w-[180px] sm:max-w-[220px]">公式スターター</span>
          </div>
          <span class="px-2 py-0.5 rounded bg-[#9e1d24]/25 border border-[#c74a51]/50 text-[10px] font-mono font-extrabold text-[#f2b3b7] shrink-0">VS</span>
          <div class="flex flex-wrap items-center gap-2 min-w-0">
            <label for="cpu-opp-deck" class="text-[11px] font-semibold text-[#d6c6af] shrink-0">CPU相手：</label>
            <select id="cpu-opp-deck" aria-label="CPU使用デッキ" class="bg-[#120b09] border border-[#845f4d] rounded-md px-2.5 py-1.5 text-[11px] text-[#ece0cb] max-w-[230px]"></select>
            <button id="btn-import-cpu-deck" type="button" class="px-2.5 py-1.5 rounded-md bg-[#120b09] hover:bg-[#221410] border border-[#845f4d] text-[11px] font-semibold text-[#ece0cb] transition whitespace-nowrap">CPU用にインポート</button>
          </div>
        </div>
        <button id="btn-start-cpu-quick" type="button" class="px-5 py-2.5 rounded-md bg-[#9e1d24] hover:bg-[#b5252d] border border-[#c74a51]/60 text-xs sm:text-sm font-extrabold text-[#f5ece2] transition whitespace-nowrap shadow shrink-0">CPU練習戦を開始</button>
      </div>

      <!-- Panel B: Online Multiplayer -->
      <div id="lobby-panel-online" role="tabpanel" aria-labelledby="btn-lobby-mode-online" class="hidden space-y-4">
        <div class="flex flex-wrap items-end justify-between gap-2">
          <div>
            <h2 class="font-serif-jp text-base sm:text-lg font-bold text-[#ece0cb]">オンラインルーム対戦</h2>
            <p class="text-xs text-[#b5a289] mt-0.5">ルームIDまたは招待URLを共有して、別々の端末から手札非公開で対戦します。</p>
          </div>
        </div>

        <!-- 3-Step Progress Indicator -->
        <ol class="grid grid-cols-3 gap-1.5 sm:gap-2 text-[10px] sm:text-[11px]" aria-label="オンライン対戦の手順">
          <li id="p2p-step-1" class="rounded-lg border border-[#4f8f75] bg-[#14241e]/80 px-2 sm:px-3 py-2 flex items-center gap-1.5 font-bold text-[#85d1b0]">
            <span class="w-4 h-4 rounded-full bg-[#234d3e] text-[#d6eee4] text-[10px] font-mono inline-flex items-center justify-center shrink-0">1</span>
            <span class="truncate">デッキ確認</span>
          </li>
          <li id="p2p-step-2" class="rounded-lg border border-[#c29642] bg-[#c29642]/12 px-2 sm:px-3 py-2 flex items-center gap-1.5 font-bold text-[#e8c476]">
            <span class="w-4 h-4 rounded-full bg-[#c29642] text-[#120b07] text-[10px] font-mono inline-flex items-center justify-center shrink-0">2</span>
            <span class="truncate">部屋作成 / 参加</span>
          </li>
          <li id="p2p-step-3" class="rounded-lg border border-[#4c2f25] bg-[#120b09] px-2 sm:px-3 py-2 flex items-center gap-1.5 font-semibold text-[#b5a289]">
            <span class="w-4 h-4 rounded-full bg-[#241713] text-[#b5a289] text-[10px] font-mono inline-flex items-center justify-center shrink-0">3</span>
            <span class="truncate">準備完了・開始</span>
          </li>
        </ol>

        <!-- Step 2: Setup Container (hidden once connected) -->
        <div id="p2p-setup-panel" class="space-y-3.5">
          <div role="tablist" aria-label="ホストまたはゲストを選択" class="grid grid-cols-2 gap-1.5 bg-[#120b09] p-1 rounded-lg border border-[#4c2f25]">
            <button id="btn-p2p-role-host" type="button" role="tab" aria-selected="true" aria-controls="p2p-pane-host" class="py-2 px-3 rounded-md text-xs font-bold transition bg-[#9e1d24] text-[#f5ece2] shadow-sm">部屋を作る（ホスト）</button>
            <button id="btn-p2p-role-guest" type="button" role="tab" aria-selected="false" aria-controls="p2p-pane-guest" class="py-2 px-3 rounded-md text-xs font-semibold transition text-[#b5a289] hover:text-[#ece0cb] hover:bg-white/[0.04]">部屋に参加（ゲスト）</button>
          </div>

          <div id="p2p-pane-host" role="tabpanel" aria-labelledby="btn-p2p-role-host" class="surface-inset rounded-lg p-4 space-y-3">
            <p class="text-xs text-[#d6c6af] leading-relaxed">ルームを作成し、発行された <strong class="text-[#e8c476]">ルームID</strong> または <strong class="text-[#85d1b0]">招待URL</strong> を対戦相手に送ってください。</p>
            <button id="btn-create-room" type="button" class="w-full sm:w-auto sm:min-w-[240px] py-2.5 px-5 rounded-lg bg-[#9e1d24] hover:bg-[#b5252d] border border-[#c74a51]/60 text-xs font-bold text-[#f5ece2] inline-flex items-center justify-center gap-1.5 transition">
              <i data-lucide="plus" class="w-3.5 h-3.5" aria-hidden="true"></i> ルームを作成して待機
            </button>
            <div id="host-room-box" class="hidden space-y-3 pt-1">
              <div class="flex flex-wrap items-center justify-between gap-2 bg-[#120b09] border border-[#c29642]/50 rounded-lg px-3.5 py-2.5">
                <div class="flex items-center gap-2.5 min-w-0">
                  <span class="text-[10px] font-bold tracking-wider text-[#b5a289]">ROOM ID</span>
                  <span id="host-room-id" class="font-mono text-lg sm:text-xl font-extrabold text-[#e8c476] tracking-widest">----</span>
                </div>
                <span class="inline-flex items-center gap-1.5 px-2 py-0.5 rounded bg-[#c29642]/15 border border-[#c29642]/40 text-[10px] font-bold text-[#e8c476]">
                  <span class="w-1.5 h-1.5 rounded-full bg-[#c29642] animate-pulse" aria-hidden="true"></span>待機中
                </span>
              </div>
              <div class="flex flex-wrap gap-2">
                <button id="btn-copy-room-id" type="button" class="flex-1 min-w-[120px] py-2 px-3 rounded-md bg-white/[0.08] hover:bg-white/[0.14] border border-[#6b4535] text-xs font-semibold text-[#ece0cb] transition">IDをコピー</button>
                <button id="btn-copy-room-url" type="button" class="flex-1 min-w-[130px] py-2 px-3 rounded-md bg-[#234d3e] hover:bg-[#2d614e] border border-[#4f8f75]/60 text-xs font-semibold text-[#ece0cb] transition">招待URLをコピー</button>
                <button id="btn-cancel-host-room" type="button" class="py-2 px-3 rounded-md bg-[#2e1013] hover:bg-[#421317] border border-[#9e2b33] text-xs font-semibold text-[#f0959a] transition whitespace-nowrap">ルームを閉じる</button>
              </div>
              <p id="host-wait-msg" class="text-[11px] text-[#a3bed4] animate-pulse">相手の参加を待っています…</p>
            </div>
          </div>

          <div id="p2p-pane-guest" role="tabpanel" aria-labelledby="btn-p2p-role-guest" class="hidden surface-inset rounded-lg p-4 space-y-3">
            <p class="text-xs text-[#d6c6af] leading-relaxed">ホストから受け取った <strong class="text-[#e8c476]">4桁のルームID</strong>（例: <code class="font-mono text-[#e8c476]">4829</code>）を入力して参加してください。</p>
            <div class="flex flex-col sm:flex-row gap-2">
              <input id="join-room-input" type="text" inputmode="numeric" maxlength="8" autocomplete="off" aria-label="参加するルームID" placeholder="4桁のルームID (例: 4829)" class="flex-1 min-w-0 bg-[#120b09] border border-[#845f4d] rounded-lg px-3 py-2.5 text-sm font-mono font-bold text-[#ece0cb] uppercase tracking-wider focus:border-[#6bb897]" />
              <button id="btn-join-room" type="button" class="py-2.5 px-5 rounded-lg bg-[#234d3e] hover:bg-[#2d614e] border border-[#4f8f75]/60 text-xs font-bold text-[#f5ece2] inline-flex items-center justify-center gap-1.5 transition whitespace-nowrap">
                <i data-lucide="log-in" class="w-3.5 h-3.5" aria-hidden="true"></i> ルームに参加する
              </button>
              <button id="btn-cancel-join-room" type="button" class="hidden py-2.5 px-4 rounded-lg bg-[#2e1013] hover:bg-[#421317] border border-[#9e2b33] text-xs font-semibold text-[#f0959a] transition whitespace-nowrap">キャンセル</button>
            </div>
            <p id="join-status-msg" class="text-[11px] text-[#b5a289]">ホストのIDまたは招待URLで接続します。</p>
          </div>
        </div>

        <!-- Step 3: Connected VS Matchup Card -->
        <div id="p2p-connected-bar" class="hidden rounded-lg bg-[#14241e]/95 border border-[#4d8570] p-4 space-y-3.5">
          <div class="flex flex-wrap items-center justify-between gap-2 border-b border-[#4d8570]/40 pb-2.5">
            <div class="flex flex-wrap items-center gap-2 text-[11px]">
              <span class="inline-flex items-center gap-1.5 px-2 py-0.5 rounded bg-[#234d3e] text-[#d6eee4] font-bold">
                <span class="w-1.5 h-1.5 rounded-full bg-[#6bb897] animate-pulse" aria-hidden="true"></span>接続済
              </span>
              <span id="p2p-room-badge" class="font-mono font-bold text-[#e8c476] px-2 py-0.5 rounded bg-[#120b09]/80 border border-[#c29642]/40">ROOM: ----</span>
              <span id="p2p-role-badge" class="text-[10px] font-bold text-[#d6c6af] px-2 py-0.5 rounded bg-[#120b09]/80 border border-[#5c3b2e]">役割未定</span>
            </div>
            <button id="btn-p2p-disconnect" type="button" class="px-2.5 py-1 rounded-md bg-[#2e1013] hover:bg-[#421317] border border-[#9e2b33] text-[11px] font-semibold text-[#f0959a] transition whitespace-nowrap">退室・切断</button>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-[1fr_auto_1fr] gap-2.5 items-center">
            <div class="rounded-lg bg-[#120b09]/85 border border-[#5c3b2e] p-3 space-y-2 min-w-0">
              <div class="flex items-center justify-between gap-1.5 text-[10px]">
                <span id="p2p-self-role-tag" class="font-bold text-[#c29642]">あなた（ホスト）</span>
                <span id="p2p-ready-self-badge" class="px-2 py-0.5 rounded border border-[#6b4535] bg-white/[0.06] text-[#d6c6af] font-bold">準備中</span>
              </div>
              <div class="flex items-center gap-2.5 min-w-0">
                <div id="p2p-self-sigil" class="w-10 h-10 rounded-lg bg-[#17100d] border border-[#5c3b2e] flex items-center justify-center shrink-0"></div>
                <div class="min-w-0">
                  <div id="p2p-self-name" class="text-sm font-bold text-[#ece0cb] truncate">プレイヤー1</div>
                  <div id="p2p-self-deck-name" class="text-[11px] text-[#b5a289] truncate">公式スターター</div>
                </div>
              </div>
            </div>

            <div class="text-center font-mono text-xs font-extrabold text-[#f2b3b7] px-2.5 py-1 rounded bg-[#9e1d24]/25 border border-[#c74a51]/50 justify-self-center">VS</div>

            <div class="rounded-lg bg-[#120b09]/85 border border-[#5c3b2e] p-3 space-y-2 min-w-0">
              <div class="flex items-center justify-between gap-1.5 text-[10px]">
                <span id="p2p-opp-role-tag" class="font-bold text-[#a3bed4]">相手（ゲスト）</span>
                <span id="p2p-ready-opp-badge" class="px-2 py-0.5 rounded border border-[#6b4535] bg-white/[0.06] text-[#d6c6af] font-bold">準備中</span>
              </div>
              <div class="flex items-center gap-2.5 min-w-0">
                <div id="p2p-opp-sigil" class="w-10 h-10 rounded-lg bg-[#17100d] border border-[#5c3b2e] flex items-center justify-center shrink-0"></div>
                <div class="min-w-0">
                  <div id="p2p-opp-name" class="text-sm font-bold text-[#ece0cb] truncate">対戦相手</div>
                  <div id="p2p-opp-deck-name" class="text-[11px] text-[#b5a289] truncate">待機中</div>
                </div>
              </div>
            </div>
          </div>

          <div class="flex flex-wrap items-center justify-between gap-2.5 pt-2 border-t border-[#4d8570]/40">
            <div class="text-xs text-[#d6eee4] font-semibold leading-snug" id="p2p-connected-text">接続完了</div>
            <div class="flex flex-wrap items-center gap-2 shrink-0">
              <button id="btn-p2p-ready" type="button" class="px-4 py-2 rounded-md bg-[#234d3e] hover:bg-[#2d614e] text-[#ece0cb] text-xs font-bold transition">準備完了にする</button>
              <button id="btn-p2p-start" type="button" disabled class="px-4 py-2 rounded-md bg-[#c29642] hover:bg-[#d4a957] disabled:opacity-40 disabled:cursor-not-allowed text-[#120b07] text-xs font-extrabold transition">両者の準備待ち</button>
            </div>
          </div>
        </div>
      </div>
    </section>
  </main>

  <!-- VIEW 1: DUEL ARENA (100dvh PC-First Eldritch Archival Tabletop) -->
  <main id="view-duel" class="hidden h-dvh w-full overflow-hidden flex flex-col playmat">
    <div class="ritual-bg" aria-hidden="true">
      <svg class="w-[460px] h-[460px] max-w-[82vw] max-h-[68vh]" viewBox="0 0 220 220" fill="none" stroke="currentColor">
        <circle cx="110" cy="110" r="98" stroke-width="1"/>
        <circle cx="110" cy="110" r="88" stroke-width="0.6" stroke-dasharray="4 4"/>
        <polygon points="110,16 191,157 29,157" stroke-width="0.8"/>
        <polygon points="110,204 29,63 191,63" stroke-width="0.8"/>
        <circle cx="110" cy="110" r="36" stroke-width="0.9"/>
        <polygon points="110,74 146,110 110,146 74,110" stroke-width="0.7"/>
        <circle cx="110" cy="110" r="7" stroke-width="1.2"/>
      </svg>
    </div>

    <!-- OPPONENT STATUS STRIP (Responsive: 2 compact rows on mobile, 1 row 48px on desktop) -->
    <div class="relative z-20 min-h-[44px] md:h-[48px] shrink-0 px-2 sm:px-4 py-1 md:py-0 flex flex-wrap md:flex-nowrap items-center justify-between gap-x-2 gap-y-1 border-b border-[#4c2f25]" style="background: var(--bg-bar);">
      <div class="flex items-center gap-1.5 sm:gap-2.5 min-w-0 max-w-full">
        <button id="btn-duel-lobby" type="button" class="px-2 py-1 rounded text-[10px] sm:text-[11px] font-bold border border-[#845f4d] bg-[#17100d] hover:border-[#c29642] text-[#ece0cb] transition shrink-0 whitespace-nowrap" title="ロビーへ戻る">← ロビー</button>
        <button id="opp-god-card" type="button" class="group text-left pr-2 pl-1 py-0.5 sm:py-1 rounded border border-[#845f4d] bg-[#17100d] transition flex items-center gap-1.5 sm:gap-2 min-w-0">
          <div id="opp-god-sigil" class="w-6 h-6 sm:w-7 sm:h-7 rounded bg-[#120b09] border border-[#4c2f25] flex items-center justify-center shrink-0"></div>
          <div class="min-w-0 leading-tight">
            <div class="font-serif-jp text-[11px] sm:text-xs font-bold text-[#ece0cb] truncate max-w-[104px] sm:max-w-[160px]" id="opp-god-name">G・ハスター</div>
            <div class="flex items-center gap-1 min-w-0">
              <span id="opp-order-badge" class="hidden shrink-0 px-1 py-0.5 rounded text-[9px] font-bold leading-none">後攻</span>
              <span class="text-[10px] text-[#b5a289] truncate max-w-[80px] sm:max-w-[130px]" id="opp-player-label">CPU</span>
            </div>
          </div>
        </button>
        <div class="flex items-center gap-1 sm:gap-1.5 shrink-0">
          <div class="flex items-center gap-1 sm:gap-1.5" id="opp-seals-bar"></div>
          <span class="num text-[10px] sm:text-[11px] font-bold text-[#c29642] whitespace-nowrap" id="opp-seals-text">6/6</span>
        </div>
      </div>

      <div class="hidden xl:flex items-center gap-2 shrink-0 whitespace-nowrap" title="相手の手札">
        <div id="opp-hand-sleeves" class="flex items-center -space-x-1.5"></div>
        <span class="num text-[11px] text-[#b5a289] whitespace-nowrap">手札 <b id="opp-hand-cnt" class="text-[#ece0cb]">5</b></span>
      </div>

      <div class="flex items-center gap-1.5 sm:gap-2.5 text-[10px] sm:text-[11px] num shrink-0 ml-auto md:ml-0">
        <span class="text-[#b5a289] whitespace-nowrap">マナ <b id="opp-mat-cnt" class="text-[#6bb897]">0/0</b></span>
        <button id="btn-opp-grave" type="button" class="text-[#b5a289] hover:text-[#ece0cb] transition whitespace-nowrap">贄 <b id="opp-grave-cnt" class="text-[#cfa0b8]">0</b></button>
        <button id="btn-opp-exile" type="button" class="text-[#b5a289] hover:text-[#ece0cb] transition whitespace-nowrap">除外 <b id="opp-exile-cnt" class="text-[#f0959a]">0</b></button>
        <span class="text-[#b5a289] hidden sm:inline whitespace-nowrap">山札 <b id="opp-deck-cnt" class="text-[#ece0cb]">39</b></span>
        <span class="h-3.5 w-px bg-[#4c2f25] hidden lg:inline-block"></span>
        <label class="hidden lg:flex items-center gap-1 text-[11px] text-[#b5a289] cursor-pointer whitespace-nowrap" title="カードに0.26秒カーソルを合わせると詳細が浮かびます">
          <input id="chk-hover-inspect" type="checkbox" checked class="accent-[#c29642]" />
          <span>ホバー詳細</span>
        </label>
        <span id="test-rules-badge" class="hidden lg:inline text-[10px] font-bold text-[#c29642] px-1.5 py-0.5 rounded border border-[#c29642]/45 bg-[#c29642]/10 whitespace-nowrap"></span>
        <span id="mode-badge" class="hidden lg:inline text-[10px] text-[#b5a289] px-1.5 py-0.5 rounded border border-[#4c2f25] bg-[#17100d] whitespace-nowrap">CPU練習戦</span>
        <button id="btn-rules-duel" type="button" title="対戦を中断せずにルールと用語を確認" class="px-1.5 sm:px-2 py-0.5 rounded border border-[#c29642]/50 bg-[#17100d] text-[10px] font-bold text-[#e8c476] hover:bg-[#c29642] hover:text-[#120b07] transition whitespace-nowrap">ルール</button>
        <button id="btn-speed-duel" type="button" title="効果演出とCPUの進行速度を切替" class="hidden sm:inline px-2 py-0.5 rounded border border-[#845f4d] bg-[#17100d] text-[10px] font-bold text-[#ece0cb] hover:border-[#c29642] transition whitespace-nowrap">演出:通常</button>
        <button id="btn-sfx-config-duel" type="button" title="効果音ラボ等のMP3を登録・差し替え" class="px-1.5 sm:px-2 py-0.5 rounded border border-[#845f4d] bg-[#17100d] text-[10px] font-bold text-[#ece0cb] hover:border-[#c29642] transition whitespace-nowrap">SE</button>
        <button id="btn-sound-duel" type="button" title="効果音オン/オフ" aria-label="効果音のオン・オフを切り替え" class="p-1 rounded border border-[#845f4d] bg-[#17100d] text-[#ece0cb] hover:border-[#c29642] transition shrink-0">
          <i data-lucide="volume-2" class="w-3.5 h-3.5" aria-hidden="true"></i>
        </button>
      </div>
    </div>

    <!-- OPPONENT ALTAR (Open Ritual Playmat - Zero Nested Boxes) -->
    <section class="relative z-10 flex-1 min-h-0 px-3 sm:px-8 py-3 flex items-center justify-start sm:justify-center overflow-x-auto scrollbar-thin">
      <span class="absolute left-3 sm:left-4 top-1.5 text-[10px] tracking-[0.2em] text-[#b5a289] pointer-events-none font-serif-jp">相手の祭壇</span>
      <div id="board-target-banner" class="hidden absolute top-2 left-1/2 -translate-x-1/2 z-30 px-3.5 py-1.5 rounded-full bg-[#63161b]/95 border border-[#e07278] text-[11px] font-extrabold text-[#fcebe8] shadow-xl max-w-[92vw] truncate pointer-events-none"></div>
      <div id="opp-extras" class="absolute right-3 sm:right-4 top-1.5 flex items-center gap-1.5 text-[10px] z-10"></div>
      <div id="opp-altar" class="flex items-center justify-start sm:justify-center gap-2 sm:gap-3 min-w-min mx-auto"></div>
    </section>

    <!-- CENTER LEYLINE (32px Corroded Bronze Divider) -->
    <div class="relative z-20 min-h-[32px] shrink-0 px-2.5 sm:px-4 py-1 flex items-center justify-between gap-2 border-y border-[#4c2f25] bg-[#0b0605]/85 text-[11px]">
      <div class="flex items-center gap-1.5 sm:gap-2 min-w-0">
        <span class="px-1.5 py-0.5 rounded text-[10px] font-bold bg-[#c29642]/15 text-[#c29642] border border-[#c29642]/35 shrink-0">エリア</span>
        <div id="shared-area-slot" class="text-[11px] sm:text-xs text-[#b5a289] truncate">共有エリアなし</div>
      </div>
      <div class="flex items-center gap-2 min-w-0">
        <span id="turn-badge" class="num text-[10px] font-bold text-[#b5a289] shrink-0 whitespace-nowrap">TURN 1</span>
        <span id="center-prompt" class="text-[10px] sm:text-[11px] font-bold text-[#c29642] truncate">左クリック：操作 ／ 右クリック・ホバー：カード詳細</span>
        <button id="btn-cancel-action" type="button" class="hidden px-2 py-0.5 rounded bg-[#63161b] hover:bg-[#7d1b22] border border-[#c74a51]/70 text-[10px] font-bold text-[#fcebe8] shrink-0 transition">解除 [Esc]</button>
      </div>
    </div>

    <!-- PLAYER ALTAR (Open Ritual Playmat - Zero Nested Boxes) -->
    <section class="relative z-10 flex-1 min-h-0 px-3 sm:px-8 py-3 flex items-center justify-start sm:justify-center overflow-x-auto scrollbar-thin">
      <span class="absolute left-3 sm:left-4 bottom-1.5 text-[10px] tracking-[0.2em] text-[#b5a289] pointer-events-none font-serif-jp">自分の祭壇</span>
      <div id="my-extras" class="absolute right-3 sm:right-4 bottom-1.5 flex items-center gap-1.5 text-[10px] z-10"></div>
      <div id="my-altar" class="flex items-center justify-start sm:justify-center gap-2 sm:gap-3 min-w-min mx-auto"></div>
    </section>

    <!-- PLAYER STATUS STRIP (54px — Center holds the Non-Overlapping Selected Hand Action Bar!) -->
    <div class="relative z-30 min-h-[54px] shrink-0 px-2.5 sm:px-4 py-1 flex flex-wrap lg:flex-nowrap items-center justify-between gap-2 border-t border-[#4c2f25]" style="background: var(--bg-bar);">
      <div class="flex items-center gap-1.5 sm:gap-3 min-w-0 shrink-0 max-w-full">
        <button id="my-god-card" type="button" class="group text-left pr-2 pl-1 py-0.5 sm:py-1 rounded border border-[#845f4d] bg-[#17100d] transition flex items-center gap-1.5 sm:gap-2 min-w-0">
          <div id="my-god-sigil" class="w-6 h-6 sm:w-7 sm:h-7 rounded bg-[#120b09] border border-[#4c2f25] flex items-center justify-center shrink-0"></div>
          <div class="min-w-0 leading-tight">
            <div class="font-serif-jp text-[11px] sm:text-xs font-bold text-[#ece0cb] truncate max-w-[116px] sm:max-w-[170px]" id="my-god-name">G・クトゥルフ</div>
            <div class="flex items-center gap-1 min-w-0">
              <span id="my-order-badge" class="hidden shrink-0 px-1 py-0.5 rounded text-[9px] font-bold leading-none">先攻</span>
              <span class="text-[10px] text-[#6bb897] truncate max-w-[80px] sm:max-w-[130px]" id="my-player-label">あなた</span>
            </div>
          </div>
        </button>
        <div class="flex items-center gap-1 sm:gap-1.5 shrink-0">
          <div class="flex items-center gap-1 sm:gap-1.5" id="my-seals-bar"></div>
          <span class="num text-[10px] sm:text-[11px] font-bold text-[#c29642] whitespace-nowrap" id="my-seals-text">6/6</span>
        </div>
      </div>

      <!-- Inline Selected-Hand Action Bar (Cleanly seated in the center of the status bar — NEVER overlaps hand cards!) -->
      <div id="hand-popover" class="hidden px-2.5 py-1 rounded border border-[#c29642] bg-[#17100d] shadow-lg flex items-center gap-1.5 flex-wrap justify-center">
        <span id="pop-card-title" class="font-serif-jp text-xs font-bold text-[#ece0cb] pr-1 max-w-[140px] truncate"></span>
        <button id="pop-btn-mana" type="button" class="px-2.5 py-1 rounded text-[11px] font-bold border border-[#56947c] text-[#6bb897] hover:bg-[#234d3e]/35 transition">マナに置く</button>
        <button id="pop-btn-play" type="button" class="px-3 py-1 rounded text-[11px] font-extrabold bg-[#c29642] hover:bg-[#d4a957] text-[#120b07] transition">プレイ</button>
        <button id="pop-btn-sacfree" type="button" class="hidden px-3 py-1 rounded text-[11px] font-extrabold bg-[#4f2035] hover:bg-[#662a44] text-[#ece0cb] transition">落とし子破壊で無コスト召喚</button>
        <button id="pop-btn-jihi" type="button" class="hidden px-3 py-1 rounded text-[11px] font-extrabold bg-[#234d3e] hover:bg-[#2d614e] border border-[#4f8f75]/60 text-[#f5ece2] transition">慈悲発動…</button>
        <button id="pop-btn-mixed" type="button" class="px-2 py-1 rounded text-[11px] font-bold border border-[#8a546d] text-[#e3bcd1] hover:bg-[#4f2035]/40 transition">贄払い選択</button>
        <button id="pop-btn-detail" type="button" class="px-2 py-1 rounded text-[11px] border border-[#845f4d] text-[#ece0cb] hover:border-[#c29642] transition">詳細</button>
      </div>

      <div class="flex items-center flex-wrap sm:flex-nowrap gap-1.5 sm:gap-2.5 text-[10px] sm:text-[11px] num shrink-0">
        <button id="btn-my-mat" type="button" class="px-2 py-1 rounded border border-[#4f8f75]/70 bg-[#14211b] hover:bg-[#1b2e26] flex items-center gap-1 transition whitespace-nowrap" title="マナゾーンの中身を確認">
          <span class="text-[10px] text-[#b5a289]">マナ</span>
          <b id="my-mat-cnt" class="text-xs sm:text-sm font-extrabold text-[#6bb897]">0 / 0</b>
        </button>
        <button id="btn-my-grave" type="button" class="text-[#b5a289] hover:text-[#ece0cb] transition whitespace-nowrap">贄 <b id="my-grave-cnt" class="text-[#cfa0b8]">0</b></button>
        <button id="btn-my-exile" type="button" class="text-[#b5a289] hover:text-[#ece0cb] transition whitespace-nowrap">除外 <b id="my-exile-cnt" class="text-[#f0959a]">0</b></button>
        <span class="text-[#b5a289] hidden sm:inline whitespace-nowrap">山札 <b id="my-deck-cnt" class="text-[#ece0cb]">39</b></span>
        <span class="text-[#b5a289] hidden xl:inline whitespace-nowrap">手札 <b id="my-hand-cnt" class="text-[#ece0cb]">5</b></span>
        <button id="btn-p2-coin" type="button" class="hidden px-2 py-1 rounded border border-[#c29642]/75 bg-[#3d2b10] hover:bg-[#523915] text-[#f7e6bd] font-bold text-[10px] sm:text-[11px] transition whitespace-nowrap" title="後攻専用：1試合1回、このターンだけ使用可能マナ+1">神託マナ +1</button>
        <button id="btn-s070-revive" type="button" class="hidden px-2 py-1 rounded bg-[#4f2035] hover:bg-[#662a44] text-[#ece0cb] font-bold text-[10px] sm:text-[11px] transition whitespace-nowrap">贄の[不定形の存在]起動</button>
        <button id="btn-s021-area" type="button" class="hidden px-2 py-1 rounded bg-[#192e26] hover:bg-[#234d3e] border border-[#4f8f75] text-[#d6eee4] font-bold text-[10px] sm:text-[11px] transition whitespace-nowrap">深き者ども：エリア展開</button>
        <button id="btn-s2069-act" type="button" class="hidden px-2 py-1 rounded bg-[#4f2035] hover:bg-[#662a44] border border-[#a66d88] text-[#f0dce6] font-bold text-[10px] sm:text-[11px] transition whitespace-nowrap">変幻自在：山札起動</button>
        <button id="btn-s2142-sign" type="button" class="hidden px-2 py-1 rounded bg-[#3d2b10] hover:bg-[#523915] border border-[#c29642]/75 text-[#f7e6bd] font-bold text-[10px] sm:text-[11px] transition whitespace-nowrap">沈黙の印発動</button>
        <button id="btn-niekurai-act" type="button" class="hidden px-2 py-1 rounded bg-[#63161b] hover:bg-[#7d1b22] border border-[#b84a50] text-[#fcebe8] font-bold text-[10px] sm:text-[11px] transition whitespace-nowrap" title="祭壇の「いけにえ」魔法陣を破壊して贄喰らい効果を発動">贄喰らい発動</button>
        <button id="btn-s009-revive" type="button" class="hidden px-2 py-1 rounded bg-[#192e26] hover:bg-[#234d3e] border border-[#4f8f75] text-[#d6eee4] font-bold text-[10px] sm:text-[11px] transition whitespace-nowrap">イソグサ像：贄召喚</button>
        <button id="btn-nyar-act" type="button" class="hidden px-2 py-1 rounded bg-[#9e1d24] hover:bg-[#b5252d] border border-[#c74a51]/70 text-[#f5ece2] font-bold text-[10px] sm:text-[11px] transition whitespace-nowrap" title="G・ニャルラトホテプ：1ターンに1回、4択の策謀を発動">混沌の策謀</button>
        <button id="btn-madness-act" type="button" class="hidden px-2 py-1 rounded bg-[#4f2035] hover:bg-[#662a44] border border-[#a66d88] text-[#f0dce6] font-bold text-[10px] sm:text-[11px] transition whitespace-nowrap" title="自ターンの任意のタイミングで祭壇のユニットの狂気効果を発動">狂気発動</button>
        <button id="btn-ride-act" type="button" class="hidden px-2 py-1 rounded bg-[#192e26] hover:bg-[#234d3e] border border-[#4f8f75] text-[#d6eee4] font-bold text-[10px] sm:text-[11px] transition whitespace-nowrap" title="ライド持ちユニットの上に味方ユニットを重ねる">ライド実行</button>
        <button id="btn-end-turn" type="button" class="px-3 sm:px-3.5 py-1.5 rounded bg-[#c29642] hover:bg-[#d4a957] disabled:opacity-35 text-[11px] sm:text-xs font-extrabold text-[#120b07] transition shadow whitespace-nowrap">
          ターン終了 <span class="hidden sm:inline opacity-70 ml-0.5">[E]</span>
        </button>
      </div>
    </div>

    <!-- PLAYER HAND DOCK (Two non-overlapping rows: hand cards above, log ticker cleanly below) -->
    <footer class="relative z-20 shrink-0 px-2 sm:px-4 pb-1.5 pt-1 flex flex-col justify-end gap-1" style="background: linear-gradient(180deg, rgba(12,7,6,0.18) 0%, rgba(7,3,3,0.92) 100%);">
      <div id="my-hand" class="w-full flex items-end justify-start sm:justify-center overflow-x-auto sm:overflow-visible scrollbar-thin pb-0.5 pt-4 px-1"></div>
      <div class="flex items-center justify-between gap-2 shrink-0 px-0.5">
        <button id="btn-open-log" type="button" class="max-w-full sm:max-w-[420px] px-2.5 py-1 rounded border border-[#845f4d] bg-[#17100d]/95 hover:border-[#c29642] text-[10px] sm:text-[11px] truncate text-left transition">
          <span class="num font-bold text-[#c29642] mr-1">LOG</span>
          <span id="log-ticker-text" class="text-[#d6c6af]">対局準備完了</span>
        </button>
      </div>
    </footer>

    <!-- SLIDE-UP LOG & CHAT DRAWER -->
    <div id="log-drawer" role="dialog" aria-modal="false" aria-label="対戦ログ＆チャット" class="hidden fixed left-2 sm:left-3 bottom-12 z-50 w-[340px] max-w-[calc(100vw-16px)] max-h-[340px] rounded-lg border border-[#845f4d] bg-[#17100d]/95 shadow-2xl flex flex-col overscroll-contain">
      <div class="px-3 py-2 flex items-center justify-between border-b border-[#4c2f25]">
        <span class="font-serif-jp text-xs font-bold text-[#ece0cb]">対戦ログ＆チャット</span>
        <div class="flex items-center gap-1.5">
          <button id="btn-share-state" type="button" class="text-[10px] px-2 py-0.5 rounded bg-white/[0.05] hover:bg-white/[0.1] text-[#ece0cb] border border-[#845f4d] transition">盤面コード</button>
          <button id="btn-close-log" type="button" aria-label="対戦ログを閉じる" class="text-xs px-1.5 py-0.5 text-[#b5a289] hover:text-[#ece0cb]"><span aria-hidden="true">✕</span></button>
        </div>
      </div>
      <div id="battle-log" class="flex-1 overflow-y-auto overscroll-contain p-3 space-y-1 text-[11px] scrollbar-thin"></div>
      <form id="chat-form" class="flex gap-1.5 p-2 border-t border-[#4c2f25]">
        <input id="chat-input" type="text" aria-label="チャットメッセージ" placeholder="チャット…" maxlength="80" class="flex-1 bg-[#120b09] border border-[#845f4d] rounded px-2.5 py-1 text-xs text-[#ece0cb] focus:border-[#c29642]" />
        <button type="submit" class="px-2.5 py-1 rounded bg-[#c29642] hover:bg-[#d4a957] text-xs font-bold text-[#120b07] transition">送信</button>
      </form>
    </div>
  </main>

  <!-- VIEW 2: DECK BUILDER -->
  <main id="view-builder" class="hidden max-w-7xl mx-auto px-2.5 sm:px-4 py-3 sm:py-4">
    <div class="grid grid-cols-2 gap-1.5 mb-3 lg:hidden bg-[#120b09] p-1 rounded-lg border border-[#4c2f25]">
      <button id="btn-bmobile-catalog" type="button" class="py-1.5 rounded-md text-xs font-bold bg-[#c29642] text-[#120b07]">カード一覧 (__TOTAL_CARDS__)</button>
      <button id="btn-bmobile-deck" type="button" class="py-1.5 rounded-md text-xs font-semibold text-[#b5a289]">編成中デッキ (50/50)</button>
    </div>
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-4">
      <section id="builder-catalog-pane" class="lg:col-span-8 space-y-3 min-w-0">
        <div class="surface-panel rounded-xl p-3 space-y-2">
          <div class="flex flex-wrap items-center gap-2">
            <div class="relative flex-1 min-w-[160px]">
              <input id="db-search" type="text" aria-label="カード検索" placeholder="カード名・効果・キーワードで検索…" class="w-full bg-[#120b09] border border-[#845f4d] rounded-lg pl-3 pr-7 py-1.5 text-xs text-[#ece0cb] focus:border-[#c29642]" />
              <button id="btn-db-search-clear" type="button" aria-label="検索をクリア" class="hidden absolute right-1.5 top-1/2 -translate-y-1/2 w-5 h-5 rounded text-xs text-[#b5a289] hover:text-[#ece0cb] hover:bg-white/[0.08] flex items-center justify-center">×</button>
            </div>
            <select id="db-type" aria-label="カード種別フィルタ" class="bg-[#120b09] border border-[#845f4d] rounded-lg px-2 py-1.5 text-xs text-[#ece0cb]">
              <option value="ALL">全種別 (__TOTAL_CARDS__枚)</option>
              <option value="ゴッド">ゴッド</option>
              <option value="神話生物">神話生物</option>
              <option value="探索者">探索者</option>
              <option value="呪文">呪文</option>
              <option value="エリア">エリア</option>
              <option value="魔法陣">魔法陣</option>
              <option value="儀式">儀式</option>
              <option value="印">印</option>
            </select>
            <select id="db-set" aria-label="収録弾フィルタ" class="bg-[#120b09] border border-[#845f4d] rounded-lg px-2 py-1.5 text-xs text-[#ece0cb]">
              <option value="ALL">全弾</option>
              <option value="S1">第一弾</option>
              <option value="S2">第二弾</option>
              <option value="RE1">Re第一弾 (RE1)</option>
            </select>
            <select id="db-cost" aria-label="コストフィルタ" class="bg-[#120b09] border border-[#845f4d] rounded-lg px-2 py-1.5 text-xs text-[#ece0cb]">
              <option value="ALL">全コスト</option>
              <option value="0-2">0〜2</option>
              <option value="3-4">3〜4</option>
              <option value="5-6">5〜6</option>
              <option value="7+">7以上</option>
            </select>
            <select id="db-sort" aria-label="並び替え" class="bg-[#120b09] border border-[#845f4d] rounded-lg px-2 py-1.5 text-xs text-[#ece0cb]">
              <option value="cost_asc">コスト昇順</option>
              <option value="cost_desc">コスト降順</option>
              <option value="atk_desc">ATK降順</option>
              <option value="count_desc">投入枚数順</option>
              <option value="id_asc">カードID順</option>
            </select>
            <span id="db-count" class="text-xs font-mono text-[#e8c476] font-bold tabular-nums">__TOTAL_CARDS__件</span>
          </div>
          <div class="flex flex-wrap items-center gap-1.5 pt-2 border-t border-[#4c2f25]/70">
            <select id="db-kw" aria-label="キーワードフィルタ" class="bg-[#120b09] border border-[#5c3b2e] rounded-md px-2 py-1 text-[11px] text-[#ece0cb]">
              <option value="ALL">全キーワード</option>
              <option value="守護">守護</option>
              <option value="恩恵">恩恵</option>
              <option value="祝福">祝福</option>
              <option value="解放">解放</option>
              <option value="隠匿">隠匿</option>
              <option value="道連れ">道連れ</option>
              <option value="貫通">貫通</option>
              <option value="デュオ">デュオ</option>
              <option value="トリオ">トリオ</option>
              <option value="カルテット">カルテット</option>
              <option value="狂気">狂気</option>
              <option value="福音">福音</option>
              <option value="天啓">天啓</option>
              <option value="慈悲">慈悲</option>
              <option value="ライド">ライド</option>
              <option value="憑依">憑依</option>
              <option value="乖離">乖離</option>
              <option value="共鳴">共鳴</option>
              <option value="免疫">免疫</option>
              <option value="効果なし">効果なし</option>
            </select>
            <button id="btn-filter-usable" type="button" aria-pressed="true" class="builder-filter-pill is-active">使用可能のみ</button>
            <button id="btn-filter-indeck" type="button" aria-pressed="false" class="builder-filter-pill">投入中のみ</button>
            <button id="btn-db-reset-filters" type="button" class="hidden builder-filter-pill text-[#f0959a] border-[#9e2b33]/70">条件リセット</button>
            <span class="hidden xl:inline ml-auto text-[10px] text-[#b5a289]">クリックで詳細 / Shift+クリックで+1 / 右クリックで-1</span>
          </div>
        </div>
        <div id="db-grid" class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-2.5 max-h-[70vh] overflow-y-auto overscroll-contain pr-1 scrollbar-thin"></div>
      </section>

      <aside id="builder-deck-pane" class="hidden lg:flex lg:col-span-4 surface-panel rounded-xl p-3.5 flex-col gap-2.5 min-w-0">
        <div class="flex items-center justify-between gap-2">
          <div class="flex items-center gap-1.5 min-w-0">
            <h2 class="font-serif-jp text-sm font-bold text-[#ece0cb] truncate">カスタムデッキ編成</h2>
            <span id="builder-save-status" class="shrink-0 px-1.5 py-0.5 rounded text-[10px] font-bold bg-[#1c1310] text-[#b5a289] border border-[#5c3b2e]">未保存</span>
          </div>
          <span id="deck-valid-badge" class="shrink-0 px-2 py-0.5 rounded text-[11px] font-mono font-bold tabular-nums bg-[#192e26] text-[#85d1b0] border border-[#4d8570]/60">50 / 50 OK</span>
        </div>
        <div class="space-y-1.5">
          <input id="builder-deck-name" type="text" aria-label="デッキ名" maxlength="28" placeholder="デッキ名を入力…" value="カスタムデッキ" class="w-full bg-[#120b09] border border-[#845f4d] rounded-lg px-2.5 py-1.5 text-xs text-[#ece0cb] focus:border-[#c29642]" />
          <div class="flex gap-1.5 items-center">
            <button id="btn-save-deck" type="button" class="flex-1 px-2.5 py-1.5 rounded-lg bg-[#c29642] hover:bg-[#d4a957] text-[11px] font-extrabold text-[#120b07] transition whitespace-nowrap">保存</button>
            <button id="btn-save-as-deck" type="button" class="px-2.5 py-1.5 rounded-lg bg-[#1c1310] hover:bg-[#291b16] border border-[#6b4535] text-[11px] font-bold text-[#ece0cb] transition whitespace-nowrap">別名保存</button>
            <button id="btn-new-deck" type="button" title="新しい空デッキを作成" class="px-2.5 py-1.5 rounded-lg bg-[#1c1310] hover:bg-[#291b16] border border-[#5c3b2e] text-[11px] font-semibold text-[#d6c6af] transition whitespace-nowrap">新規</button>
          </div>
        </div>
        <div id="saved-decks-panel" class="surface-inset rounded-lg p-2 space-y-1.5">
          <div class="flex items-center justify-between gap-1.5">
            <div class="flex items-center gap-1" role="tablist" aria-label="デッキ切替">
              <button id="btn-sd-tab-saved" type="button" role="tab" aria-selected="true" class="px-2 py-0.5 rounded text-[10px] font-bold bg-[#c29642]/20 border border-[#c29642]/70 text-[#f7e6bd] transition">保存済み <span id="saved-decks-count" class="font-mono tabular-nums">0件</span></button>
              <button id="btn-sd-tab-starters" type="button" role="tab" aria-selected="false" class="px-2 py-0.5 rounded text-[10px] font-semibold bg-[#120b09] border border-[#4c2f25] text-[#b5a289] hover:text-[#ece0cb] transition">公式6柱</button>
            </div>
            <button id="btn-backup-all-decks" type="button" title="保存済みデッキをまとめてJSONバックアップ" class="px-1.5 py-0.5 rounded bg-white/[0.04] hover:bg-white/[0.1] border border-[#5c3b2e] text-[10px] font-semibold text-[#d6c6af] transition whitespace-nowrap">全保存書出</button>
          </div>
          <div id="saved-decks-saved-pane">
            <div id="saved-decks-list" class="space-y-1 max-h-36 overflow-y-auto overscroll-contain pr-0.5 scrollbar-thin"></div>
          </div>
          <div id="saved-decks-starters-pane" class="hidden space-y-1.5">
            <div class="flex flex-wrap gap-1">
              <button type="button" data-load-starter="0" class="btn-load-starter px-2 py-1 rounded bg-[#120b09] hover:bg-[#221410] border border-[#5c3b2e] hover:border-[#c29642] text-[11px] text-[#7bc4a5] font-semibold transition">クトゥルフ</button>
              <button type="button" data-load-starter="1" class="btn-load-starter px-2 py-1 rounded bg-[#120b09] hover:bg-[#221410] border border-[#5c3b2e] hover:border-[#c29642] text-[11px] text-[#e0b760] font-semibold transition">ハスター</button>
              <button type="button" data-load-starter="2" class="btn-load-starter px-2 py-1 rounded bg-[#120b09] hover:bg-[#221410] border border-[#5c3b2e] hover:border-[#c29642] text-[11px] text-[#cfa5ba] font-semibold transition">ツァトゥグア</button>
              <button type="button" data-load-starter="3" class="btn-load-starter px-2 py-1 rounded bg-[#120b09] hover:bg-[#221410] border border-[#5c3b2e] hover:border-[#c29642] text-[11px] text-[#a3bed4] font-semibold transition">ダオロス</button>
              <button type="button" data-load-starter="4" class="btn-load-starter px-2 py-1 rounded bg-[#120b09] hover:bg-[#221410] border border-[#5c3b2e] hover:border-[#c29642] text-[11px] text-[#92c99e] font-semibold transition">ウボ=サスラ</button>
              <button type="button" data-load-starter="5" class="btn-load-starter px-2 py-1 rounded bg-[#120b09] hover:bg-[#221410] border border-[#5c3b2e] hover:border-[#c29642] text-[11px] text-[#f0959a] font-semibold transition">ニャルラトホテプ</button>
            </div>
            <p class="text-[10px] text-[#b5a289]">※テンプレ読込は新規下書きとして開きます（保存済みを上書きしません）</p>
          </div>
        </div>
        <div class="surface-inset rounded-lg p-2 flex items-center justify-between gap-2">
          <button id="btn-builder-inspect-god" type="button" class="flex items-center gap-2 min-w-0 flex-1 text-left hover:opacity-90 transition" title="ゴッドの詳細を表示">
            <div id="builder-god-sigil" class="w-8 h-8 rounded bg-[#120b09] border border-[#5c3b2e] flex items-center justify-center shrink-0"></div>
            <div class="truncate">
              <div class="text-[10px] text-[#d4a957] font-bold">使用ゴッド（詳細）</div>
              <div id="builder-god-name" class="text-xs font-bold text-[#ece0cb] truncate">G・[悪夢の呼び声]クトゥルフ</div>
            </div>
          </button>
          <select id="builder-god-select" aria-label="デッキのゴッドを選択" class="bg-[#120b09] border border-[#845f4d] rounded px-2 py-1 text-xs text-[#e8c476] font-semibold shrink-0">
            <option value="S1-001">クトゥルフ</option>
            <option value="S1-002">ハスター</option>
            <option value="S1-003">ツァトゥグア</option>
            <option value="S2-001">ダオロス</option>
            <option value="S2-002">ウボ=サスラ</option>
            <option value="S2-003">ニャルラトホテプ</option>
          </select>
        </div>
        <div id="builder-stats" class="surface-inset rounded-lg p-2 space-y-1.5"></div>
        <div class="flex items-center justify-between gap-2 pt-0.5">
          <span class="text-[10px] font-bold text-[#b5a289]">編成リスト</span>
          <div class="flex items-center gap-1">
            <button id="btn-builder-list-sort" type="button" class="px-2 py-0.5 rounded bg-[#120b09] hover:bg-[#221410] border border-[#5c3b2e] text-[10px] font-semibold text-[#d6c6af] transition">コスト順</button>
            <button id="btn-clear-deck" type="button" class="px-2 py-0.5 rounded bg-[#1c1310] hover:bg-[#291b16] border border-[#5c3b2e] text-[10px] font-semibold text-[#f0959a] transition">クリア</button>
          </div>
        </div>
        <div id="builder-list" class="flex-1 max-h-[36vh] overflow-y-auto overscroll-contain space-y-1 pr-1 scrollbar-thin text-xs"></div>
        <div class="space-y-2 pt-2 border-t border-[#4c2f25]">
          <div id="builder-deck-hint" class="text-[11px] text-[#85d1b0] font-semibold text-center">50枚OK！下のボタンからすぐ対戦できます</div>
          <div class="flex items-center gap-1.5">
            <label for="builder-cpu-opp-deck" class="text-[10px] text-[#b5a289] shrink-0">CPU相手:</label>
            <select id="builder-cpu-opp-deck" class="flex-1 min-w-0 bg-[#120b09] border border-[#845f4d] rounded-md px-2 py-1 text-[11px] text-[#ece0cb]"></select>
          </div>
          <button id="btn-builder-play-cpu" type="button" class="w-full py-2.5 rounded-md bg-[#9e1d24] hover:bg-[#b5252d] disabled:opacity-40 border border-[#c74a51]/60 text-xs font-black text-[#f5ece2] transition shadow">このデッキで今すぐCPU練習戦</button>
          <button id="btn-builder-play-online" type="button" class="w-full py-2 rounded-md bg-[#241612] hover:bg-[#331f19] disabled:opacity-40 border border-[#845f4d] text-xs font-bold text-[#ece0cb] transition">このデッキをセットしてオンライン対戦へ</button>
          <div class="grid grid-cols-3 gap-1.5 pt-0.5">
            <button id="btn-export-deck" type="button" class="py-1.5 rounded-lg bg-white/[0.05] hover:bg-white/[0.1] text-[11px] font-semibold text-[#ece0cb] border border-[#5c3b2e] transition">コードコピー</button>
            <button id="btn-download-deck" type="button" class="py-1.5 rounded-lg bg-white/[0.05] hover:bg-white/[0.1] text-[11px] font-semibold text-[#ece0cb] border border-[#5c3b2e] transition">JSON保存</button>
            <button id="btn-import-deck" type="button" class="py-1.5 rounded-lg bg-white/[0.08] hover:bg-white/[0.14] text-[11px] font-bold text-[#e8c476] border border-[#c29642]/35 transition" title="デッキコード・JSON・バックアップ・テキストをインポート">コード読込</button>
          </div>
        </div>
      </aside>
    </div>
  </main>

  <!-- VIEW 3: RULES -->
  <main id="view-rules" class="hidden max-w-5xl mx-auto px-3 sm:px-4 py-5 space-y-4">
    <!-- HERO & SUB-TAB BAR -->
    <section class="surface-panel rounded-xl p-4 sm:p-5 space-y-4">
      <div class="flex items-start justify-between flex-wrap gap-3">
        <div>
          <h2 class="font-serif-jp text-lg sm:text-xl font-bold text-[#ece0cb]">ひと目でわかる クトゥルフTCG 遊び方ガイド</h2>
          <p class="text-xs text-[#b5a289] mt-1">ゴッド1柱と50枚のデッキで戦う1対1のカードゲームです。下のタブから知りたい項目だけすぐ確認できます。</p>
        </div>
        <div class="flex items-center gap-2">
          <button id="btn-rules-start-cpu" type="button" class="px-3.5 py-2 rounded-md bg-[#9e1d24] hover:bg-[#b5252d] border border-[#c74a51]/60 text-[#f5ece2] text-xs font-bold transition">CPU練習戦をすぐ始める</button>
          <button id="btn-rules-to-lobby" type="button" class="px-3 py-2 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] border border-[#5c3b2e] text-[#ece0cb] text-xs font-semibold transition">ロビーへ</button>
        </div>
      </div>

      <div class="flex items-center gap-1.5 flex-wrap pt-2 border-t border-[#4c2f25]" role="tablist" aria-label="ルールガイドセクション">
        <button type="button" role="tab" aria-selected="true" data-rules-tab="basic" class="rules-tab-btn px-3 py-1.5 rounded-lg text-xs font-bold bg-[#c29642] text-[#120b07] transition">基本ルール（図解）</button>
        <button type="button" role="tab" aria-selected="false" data-rules-tab="faq" class="rules-tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold bg-white/[0.05] text-[#d6c6af] hover:bg-white/[0.10] border border-[#5c3b2e] transition">操作＆よくある疑問</button>
        <button type="button" role="tab" aria-selected="false" data-rules-tab="keywords" class="rules-tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold bg-white/[0.05] text-[#d6c6af] hover:bg-white/[0.10] border border-[#5c3b2e] transition">キーワード＆カード種別</button>
        <button type="button" role="tab" aria-selected="false" data-rules-tab="gods" class="rules-tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold bg-white/[0.05] text-[#d6c6af] hover:bg-white/[0.10] border border-[#5c3b2e] transition">全6柱ゴッドガイド</button>
        <button type="button" role="tab" aria-selected="false" data-rules-tab="story" class="rules-tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold bg-white/[0.05] text-[#d6c6af] hover:bg-white/[0.10] border border-[#5c3b2e] transition">世界観・ストーリー</button>
      </div>
    </section>

    <!-- TAB 1: BASIC VISUAL GUIDE -->
    <div id="rules-panel-basic" class="rules-panel space-y-4">
      <!-- WIN FLOW DIAGRAM -->
      <section class="surface-panel rounded-xl p-5 space-y-3.5">
        <div class="flex items-center justify-between flex-wrap gap-2">
          <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">1. ゴールはこれだけ！勝利までの流れ</h3>
          <span class="text-[11px] text-[#b5a289]">※相手が山札切れでドロー不能になっても勝利</span>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-4 gap-2.5 text-xs">
          <div class="surface-inset rounded-lg p-3 border border-[#5c3b2e] space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="text-[10px] font-mono font-bold text-[#b5a289]">START</span>
              <span class="flex gap-1"><span class="w-2 h-2 rounded-full bg-[#c29642]"></span><span class="w-2 h-2 rounded-full bg-[#c29642]"></span><span class="w-2 h-2 rounded-full bg-[#c29642]"></span><span class="w-2 h-2 rounded-full bg-[#c29642]"></span><span class="w-2 h-2 rounded-full bg-[#c29642]"></span><span class="w-2 h-2 rounded-full bg-[#c29642]"></span></span>
            </div>
            <div class="font-bold text-[#ece0cb]">封印6枚＆初期手札5枚</div>
            <p class="text-[11px] text-[#d6c6af] leading-relaxed">50枚デッキから自動で封印6枚がセットされ、最初に1回だけ<strong class="text-[#ece0cb]">マリガン</strong>（引き直し）ができます。</p>
          </div>
          <div class="surface-inset rounded-lg p-3 border border-[#5c3b2e] space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="text-[10px] font-mono font-bold text-[#c29642]">BREAK</span>
              <span class="flex gap-1"><span class="w-2 h-2 rounded-full bg-[#c29642]"></span><span class="w-2 h-2 rounded-full bg-[#c29642]"></span><span class="w-2 h-2 rounded-full bg-[#c29642]"></span><span class="w-2 h-2 rounded-full bg-white/15"></span><span class="w-2 h-2 rounded-full bg-white/15"></span><span class="w-2 h-2 rounded-full bg-white/15"></span></span>
            </div>
            <div class="font-bold text-[#ece0cb]">残り3枚以下でゴッド覚醒</div>
            <p class="text-[11px] text-[#d6c6af] leading-relaxed">ゴッドへ攻撃するたび封印が1枚外れて相手の手札へ。残り3枚以下になると<strong class="text-[#e8c476]">覚醒能力</strong>が解禁！</p>
          </div>
          <div class="surface-inset rounded-lg p-3 border border-[#5c3b2e] space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="text-[10px] font-mono font-bold text-[#9e1d24]">ZERO SEALS</span>
              <span class="flex gap-1"><span class="w-2 h-2 rounded-full bg-white/15"></span><span class="w-2 h-2 rounded-full bg-white/15"></span><span class="w-2 h-2 rounded-full bg-white/15"></span><span class="w-2 h-2 rounded-full bg-white/15"></span><span class="w-2 h-2 rounded-full bg-white/15"></span><span class="w-2 h-2 rounded-full bg-white/15"></span></span>
            </div>
            <div class="font-bold text-[#ece0cb]">封印を6枚すべて破壊</div>
            <p class="text-[11px] text-[#d6c6af] leading-relaxed">6枚目が外れた時点ではまだ決着しません。相手ゴッドが無防備になり、次の一撃が勝負の分かれ目！</p>
          </div>
          <div class="surface-inset rounded-lg p-3 border border-[#c29642]/60 bg-[#221410] space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="text-[10px] font-mono font-bold text-[#c29642]">FINISH</span>
              <span class="px-1.5 py-0.5 rounded bg-[#c29642] text-[#120b07] text-[9px] font-black">WIN!</span>
            </div>
            <div class="font-bold text-[#e8c476]">ゴッドへ最後の一撃！</div>
            <p class="text-[11px] text-[#ece0cb] leading-relaxed">封印0枚の相手ゴッドにもう1回直接攻撃を通せば<strong class="text-[#ece0cb]">勝利確定</strong>です！</p>
          </div>
        </div>
      </section>

      <!-- VISUAL BOARD MAP -->
      <section class="surface-panel rounded-xl p-5 space-y-3">
        <div class="flex items-center justify-between flex-wrap gap-2">
          <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">2. 盤面の見かた（図解マップ）</h3>
          <span class="text-[11px] text-[#b5a289]">祭壇は最大6枠・エリアは両者で1枠を共有</span>
        </div>
        <div class="surface-inset rounded-lg p-3 border border-[#4c2f25] overflow-x-auto">
          <svg viewBox="0 0 720 245" class="w-full min-w-[540px] h-auto" role="img" aria-label="クトゥルフTCGの盤面配置図">
            <rect x="6" y="6" width="708" height="233" rx="6" fill="#0c0706" stroke="#4c2f25" stroke-width="1.2"/>
            <!-- Opponent Row -->
            <rect x="18" y="16" width="142" height="62" rx="4" fill="#17100d" stroke="#9e1d24" stroke-opacity="0.85" stroke-width="1.2"/>
            <text x="89" y="38" text-anchor="middle" fill="#f0959a" font-size="11" font-weight="700">相手ゴッド＆封印(6)</text>
            <text x="89" y="55" text-anchor="middle" fill="#b5a289" font-size="9.5">封印0で直接攻撃→勝利</text>

            <rect x="170" y="16" width="380" height="62" rx="4" fill="#120b09" stroke="#5c3b2e" stroke-width="1.2"/>
            <text x="360" y="38" text-anchor="middle" fill="#ece0cb" font-size="11" font-weight="700">相手 祭壇（最大6枠）</text>
            <text x="360" y="55" text-anchor="middle" fill="#b5a289" font-size="9.5">神話生物・探索者・魔法陣・儀式・裏向きの印</text>

            <rect x="560" y="16" width="142" height="62" rx="4" fill="#120b09" stroke="#4c2f25" stroke-width="1.2"/>
            <text x="631" y="38" text-anchor="middle" fill="#d6c6af" font-size="10.5" font-weight="700">相手マナ / 贄 / 山札</text>
            <text x="631" y="55" text-anchor="middle" fill="#b5a289" font-size="9.5">相手の残りリソース</text>

            <!-- Center Shared Area -->
            <rect x="210" y="88" width="300" height="30" rx="4" fill="#192e26" stroke="#6bb897" stroke-opacity="0.7" stroke-width="1.2"/>
            <text x="360" y="107" text-anchor="middle" fill="#85d1b0" font-size="10.5" font-weight="700">共有エリア（1枠のみ・新しく出すと上書き）</text>

            <!-- Player Row -->
            <rect x="18" y="128" width="142" height="62" rx="4" fill="#17100d" stroke="#c29642" stroke-opacity="0.85" stroke-width="1.2"/>
            <text x="89" y="150" text-anchor="middle" fill="#e8c476" font-size="11" font-weight="700">自分ゴッド＆封印(6)</text>
            <text x="89" y="167" text-anchor="middle" fill="#b5a289" font-size="9.5">残り3枚以下で覚醒！</text>

            <rect x="170" y="128" width="380" height="62" rx="4" fill="#120b09" stroke="#c29642" stroke-opacity="0.45" stroke-width="1.2"/>
            <text x="360" y="150" text-anchor="middle" fill="#ece0cb" font-size="11" font-weight="700">自分 祭壇（最大6枠）</text>
            <text x="360" y="167" text-anchor="middle" fill="#b5a289" font-size="9.5">出したターンは眩暈（恩恵・祝福なら即攻撃可）</text>

            <rect x="560" y="128" width="142" height="62" rx="4" fill="#241319" stroke="#8a546d" stroke-opacity="0.75" stroke-width="1.2"/>
            <text x="631" y="149" text-anchor="middle" fill="#e3bcd1" font-size="10.5" font-weight="700">贄（墓地）・除外</text>
            <text x="631" y="166" text-anchor="middle" fill="#b5a289" font-size="9.5">破壊されたカード置場</text>

            <!-- Bottom Hand & Mana -->
            <rect x="18" y="198" width="242" height="32" rx="4" fill="#17100d" stroke="#c29642" stroke-opacity="0.65" stroke-width="1.2"/>
            <text x="139" y="218" text-anchor="middle" fill="#e8c476" font-size="10.5" font-weight="700">マナゾーン（毎ターン最初に1枚置く）</text>

            <rect x="270" y="198" width="432" height="32" rx="4" fill="#17100d" stroke="#845f4d" stroke-width="1.2"/>
            <text x="486" y="218" text-anchor="middle" fill="#ece0cb" font-size="10.5" font-weight="700">自分の手札（クリックでマナ置き・プレイ・慈悲発動 ／ 終了時上限5枚）</text>
          </svg>
        </div>
      </section>

      <!-- TURN FLOW: 4 STEPS -->
      <section class="surface-panel rounded-xl p-5 space-y-3">
        <div class="flex items-center justify-between flex-wrap gap-2">
          <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">3. 1ターンの流れ（4ステップ）</h3>
          <span class="text-[11px] font-semibold text-[#e8c476]">一番大事なコツ：毎ターンまず最初に「マナを1枚置く」！</span>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs leading-relaxed">
          <div class="surface-inset rounded-lg p-3.5 space-y-1.5 border border-[#4c2f25]">
            <div class="flex items-center gap-2"><span class="px-1.5 py-0.5 rounded bg-white/[0.08] text-[#c29642] text-[10px] font-mono font-bold">STEP 1</span><span class="font-bold text-[#ece0cb]">回復＆2ドロー</span></div>
            <p class="text-[#d6c6af]">タップ済みマナが全回復し、<strong class="text-[#ece0cb]">2枚ドロー</strong>（先攻1ターン目のみドローなし）。前のターンに出したユニットの眩暈が解けます。</p>
          </div>
          <div class="surface-inset rounded-lg p-3.5 space-y-1.5 border border-[#c29642]/45">
            <div class="flex items-center gap-2"><span class="px-1.5 py-0.5 rounded bg-[#c29642]/20 text-[#e8c476] text-[10px] font-mono font-bold">STEP 2</span><span class="font-bold text-[#e8c476]">マナを1枚置く</span></div>
            <p class="text-[#d6c6af]">手札を1枚選んで<strong class="text-[#ece0cb]">「マナに置く」</strong>（1ターン1回・任意）。<strong class="text-[#e8c476]">プレイや攻撃を先にすると置けなくなる</strong>ので要注意！</p>
          </div>
          <div class="surface-inset rounded-lg p-3.5 space-y-1.5 border border-[#4c2f25]">
            <div class="flex items-center gap-2"><span class="px-1.5 py-0.5 rounded bg-white/[0.08] text-[#c29642] text-[10px] font-mono font-bold">STEP 3</span><span class="font-bold text-[#ece0cb]">プレイ＆攻撃</span></div>
            <p class="text-[#d6c6af]">マナを払って召喚・呪文・印セットを行い、攻撃可能なユニットで攻撃！プレイと攻撃は<strong class="text-[#ece0cb]">順不同・何度でも</strong>できます。</p>
          </div>
          <div class="surface-inset rounded-lg p-3.5 space-y-1.5 border border-[#4c2f25]">
            <div class="flex items-center gap-2"><span class="px-1.5 py-0.5 rounded bg-white/[0.08] text-[#c29642] text-[10px] font-mono font-bold">STEP 4</span><span class="font-bold text-[#ece0cb]">終了＆手札調整</span></div>
            <p class="text-[#d6c6af]"><strong class="text-[#ece0cb]">「ターン終了」</strong>を押します。手札が<strong class="text-[#ece0cb]">5枚</strong>（カルコサ展開時は7枚）を超えていたら、超過分を選んで<strong class="text-[#ece0cb]">贄（墓地）</strong>へ送ります。</p>
          </div>
        </div>
      </section>

      <!-- 3 CORE MECHANICS -->
      <section class="surface-panel rounded-xl p-5 space-y-3">
        <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">4. バトル・マナ・封印の3大ポイント</h3>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs text-[#d6c6af] leading-relaxed">
          <div class="surface-inset rounded-lg p-3.5 space-y-2 border border-[#4c2f25]">
            <h4 class="font-bold text-[#ece0cb] pb-1 border-b border-[#4c2f25]">バトルの勝敗と「守護」</h4>
            <div class="rounded bg-[#120b09] border border-[#4c2f25] p-2 font-mono text-[11px] flex items-center justify-between">
              <span class="text-[#85d1b0] font-bold">ATK 500</span>
              <span class="text-[#b5a289]">vs</span>
              <span class="text-[#f0959a]">ATK 300</span>
              <span class="text-[#c29642] font-bold">→ 500の勝ち</span>
            </div>
            <ul class="space-y-1 list-disc pl-4 text-[11px]">
              <li><strong class="text-[#ece0cb]">高い方が勝ち</strong>、低い方を破壊。同値なら相打ちで両方破壊。</li>
              <li><strong class="text-[#ece0cb]">守護（盾）</strong>が相手盤面にいる間は、相手ゴッドへ直接攻撃不可。</li>
              <li>出したターンは<strong class="text-[#ece0cb]">眩暈</strong>（<strong class="text-[#ece0cb]">恩恵</strong>・<strong class="text-[#ece0cb]">祝福</strong>持ちは即攻撃可）。</li>
            </ul>
          </div>
          <div class="surface-inset rounded-lg p-3.5 space-y-2 border border-[#4c2f25]">
            <h4 class="font-bold text-[#ece0cb] pb-1 border-b border-[#4c2f25]">マナの払い方（2通り）</h4>
            <div class="grid grid-cols-2 gap-1.5 text-[10.5px]">
              <div class="rounded bg-[#120b09] border border-[#4c2f25] p-2">
                <div class="font-bold text-[#e8c476]">タップ払い</div>
                <div class="text-[#b5a289] mt-0.5">基本の払い方。次ターン全回復！</div>
              </div>
              <div class="rounded bg-[#120b09] border border-[#4c2f25] p-2">
                <div class="font-bold text-[#e3bcd1]">マナ贄払い</div>
                <div class="text-[#b5a289] mt-0.5">マナは減るが墓地コンボが加速！</div>
              </div>
            </div>
            <p class="text-[11px]">手札メニューの<strong class="text-[#ece0cb]">「贄払い選択」</strong>で好きな枚数だけマナを贄（墓地）へ送って支払えます。後攻は1試合1回<strong class="text-[#ece0cb]">「神託マナ(+1)」</strong>も使用可能。</p>
          </div>
          <div class="surface-inset rounded-lg p-3.5 space-y-2 border border-[#4c2f25]">
            <h4 class="font-bold text-[#ece0cb] pb-1 border-b border-[#4c2f25]">封印ブレイク＆「解放」</h4>
            <ul class="space-y-1.5 list-disc pl-4 text-[11px]">
              <li>ゴッドに攻撃が通ると封印が1枚めくれ、<strong class="text-[#ece0cb]">攻撃された側の手札</strong>に加わります（ピンチほど手札が増える逆転設計）。</li>
              <li>めくれたカードに<strong class="text-[#e8c476]">解放</strong>があれば、コスト0で即発動できます。</li>
              <li>自分の封印が<strong class="text-[#ece0cb]">残り3枚以下</strong>になるとゴッドが<strong class="text-[#e8c476]">覚醒</strong>します。</li>
            </ul>
          </div>
        </div>
        <div class="surface-inset rounded-lg p-3.5 border border-[#4d8570]/50 space-y-1.5 text-xs text-[#d6c6af] leading-relaxed">
          <div class="flex items-center gap-2 flex-wrap">
            <span class="px-1.5 py-0.5 rounded bg-[#1d3b2e] border border-[#4f8f75] text-[#85d1b0] text-[10px] font-bold">効果保持ルール</span>
            <h4 class="font-bold text-[#ece0cb]">「効果なし」で出す効果と「効果なしとして扱う」カード</h4>
          </div>
          <p class="text-[11px] leading-relaxed"><strong class="text-[#85d1b0]">G・ウボ=サスラ</strong>（残り封印 5〜4:コスト7以下 / 3〜2:9以下 / 1〜0:無制限、1ターン1回）や<strong class="text-[#ece0cb]">『創世の刻』</strong>などで「すべての効果を失った状態（効果なし）」として出す際、<strong class="text-[#ece0cb]">もともと「効果なしとして扱う」カードは自身の効果を失わずに場へ出ます</strong>（共鳴条件を満たす『[原初の探究]ゾン・メザマレック』等や、自分の『[万物の源眠る]南極大陸』適用中を含む）。通常の効果持ちカードは従来どおり効果を失います。</p>
        </div>
      </section>
    </div>

    <!-- TAB 2: CONTROLS & FAQ -->
    <div id="rules-panel-faq" class="rules-panel hidden space-y-4">
      <section class="surface-panel rounded-xl p-5 space-y-3">
        <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">画面の基本操作</h3>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs text-[#d6c6af] leading-relaxed">
          <div class="surface-inset rounded-lg p-3 flex items-start gap-2.5"><span class="shrink-0 px-2 py-0.5 rounded bg-white/[0.07] border border-[#5c3b2e] text-[#ece0cb] text-[10px] font-bold">手札をクリック</span><span>画面下に操作メニューが出ます。<strong class="text-[#ece0cb]">「マナに置く」「プレイ」「贄送り混在…」「慈悲発動」「無コスト召喚」</strong>を選んで実行します。</span></div>
          <div class="surface-inset rounded-lg p-3 flex items-start gap-2.5"><span class="shrink-0 px-2 py-0.5 rounded bg-white/[0.07] border border-[#5c3b2e] text-[#ece0cb] text-[10px] font-bold">ユニットをクリック</span><span>攻撃可能なユニットを選ぶと攻撃先が赤枠で光ります。狙いたい相手ユニットか相手ゴッドをクリックして攻撃します。</span></div>
          <div class="surface-inset rounded-lg p-3 flex items-start gap-2.5"><span class="shrink-0 px-2 py-0.5 rounded bg-white/[0.07] border border-[#5c3b2e] text-[#ece0cb] text-[10px] font-bold">ホバー / 右クリック</span><span>盤面・手札・マリガン・構築画面のどこでも、カーソルを乗せるか右クリック（ダブルクリック）でカード全文と用語解説を確認できます。</span></div>
          <div class="surface-inset rounded-lg p-3 flex items-start gap-2.5"><span class="shrink-0 px-2 py-0.5 rounded bg-white/[0.07] border border-[#5c3b2e] text-[#ece0cb] text-[10px] font-bold">構築(__TOTAL_CARDS__) / SE設定</span><span>上部の<strong class="text-[#ece0cb]">「構築(__TOTAL_CARDS__)」</strong>タブで第一弾＋第二弾＋Re第一弾の全__TOTAL_CARDS__枚からデッキを組んで保存でき、<strong class="text-[#ece0cb]">「SE設定」</strong>で効果音の差し替えも可能です。</span></div>
        </div>
      </section>

      <section class="surface-panel rounded-xl p-5 space-y-3">
        <div class="flex items-center justify-between flex-wrap gap-2">
          <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">よくある疑問（初心者Q&amp;A）</h3>
          <span class="text-[11px] text-[#b5a289]">クリックすると回答が開きます</span>
        </div>
        <div class="space-y-2 text-xs text-[#d6c6af]">
          <details class="surface-inset rounded-lg p-3 border border-[#4c2f25]" open>
            <summary class="cursor-pointer font-bold text-[#ece0cb] select-none">Q. 手札を「マナに置く」ボタンが押せないのはなぜ？</summary>
            <p class="mt-2 pl-3 border-l-2 border-[#c29642]/60 leading-relaxed">マナ置きは<strong class="text-[#ece0cb]">1ターンに1回、かつカードプレイや攻撃を行う前</strong>にしかできません。毎ターン始まったらまず最初にマナを1枚置く習慣をつけるとスムーズです。</p>
          </details>
          <details class="surface-inset rounded-lg p-3 border border-[#4c2f25]">
            <summary class="cursor-pointer font-bold text-[#ece0cb] select-none">Q. 召喚したユニットですぐ攻撃できないのはなぜ？</summary>
            <p class="mt-2 pl-3 border-l-2 border-[#c29642]/60 leading-relaxed">場に出たターンは<strong class="text-[#ece0cb]">眩暈（めまい）</strong>のため攻撃できません。ただし<strong class="text-[#ece0cb]">「恩恵」</strong>持ちは出したターンからゴッドにも即攻撃でき、<strong class="text-[#ece0cb]">「祝福」</strong>持ちは出したターンから相手ユニットへ攻撃できます。</p>
          </details>
          <details class="surface-inset rounded-lg p-3 border border-[#4c2f25]">
            <summary class="cursor-pointer font-bold text-[#ece0cb] select-none">Q. 相手のゴッドを攻撃できないのはなぜ？</summary>
            <p class="mt-2 pl-3 border-l-2 border-[#c29642]/60 leading-relaxed">相手の祭壇に<strong class="text-[#ece0cb]">「守護」（盾アイコン）</strong>を持つユニットがいる間は、ゴッドへの直接攻撃がブロックされます。先に守護ユニットを倒すか除去呪文でどかしましょう。</p>
          </details>
          <details class="surface-inset rounded-lg p-3 border border-[#4c2f25]">
            <summary class="cursor-pointer font-bold text-[#ece0cb] select-none">Q. 第二弾の「慈悲」はどうやって使うの？</summary>
            <p class="mt-2 pl-3 border-l-2 border-[#c29642]/60 leading-relaxed">手札の慈悲持ちカードをクリックすると<strong class="text-[#ece0cb]">「慈悲発動」</strong>ボタンが表示されます。本来のコストを払わずに、手元のマナで払える段階（例：`[無限の姿]ニャルラトホテプ'`なら0〜10の11段階）を選んで呪文として発動できます。</p>
          </details>
          <details class="surface-inset rounded-lg p-3 border border-[#4c2f25]">
            <summary class="cursor-pointer font-bold text-[#ece0cb] select-none">Q. 「効果なし」と「免疫：ゴッド効果」の違いは？</summary>
            <p class="mt-2 pl-3 border-l-2 border-[#c29642]/60 leading-relaxed"><strong class="text-[#ece0cb]">「効果なし」</strong>は能力を持たないバニラ状態（またはウボ=サスラの能力で効果を失って出た状態）で、原初系シナジーの対象になります。なお、もともと「効果なしとして扱う」カード（共鳴・エリア条件を満たす場合を含む）は、ウボ=サスラや『創世の刻』など「効果をなくして出す」効果で出ても自身の効果を失いません。<strong class="text-[#ece0cb]">「免疫：ゴッド効果」</strong>はゴッドの破壊・弱体化効果から守られている保護状態です。</p>
          </details>
          <details class="surface-inset rounded-lg p-3 border border-[#4c2f25]">
            <summary class="cursor-pointer font-bold text-[#ece0cb] select-none">Q. 「効果なしとして扱う」カードをウボ=サスラや『創世の刻』で出したら効果は消える？</summary>
            <p class="mt-2 pl-3 border-l-2 border-[#4f8f75]/75 leading-relaxed"><strong class="text-[#85d1b0]">消えません（効果保持）</strong>。常時「効果なしとして扱う」を持つ『[蠢く四肢]ウボ=サスラからの生き物』『ゾン・メザマレック』『[働く奴隷]いけにえ』等に加え、共鳴条件を満たして場に出る『[原初の探究]ゾン・メザマレック』や、自分のエリア『[万物の源眠る]南極大陸』適用中のカードも効果を保ったまま出せます（召喚選択画面に<strong class="text-[#85d1b0]">「効果保持」</strong>バッジが表示されます）。※『[働く奴隷]いけにえ』の慈悲(2)のようにカード自身が効果なし指定で出す処理は従来どおり効果なしになります。</p>
          </details>
          <details class="surface-inset rounded-lg p-3 border border-[#4c2f25]">
            <summary class="cursor-pointer font-bold text-[#ece0cb] select-none">Q. 先攻と後攻で何が違うの？</summary>
            <p class="mt-2 pl-3 border-l-2 border-[#c29642]/60 leading-relaxed"><strong class="text-[#ece0cb]">先攻</strong>は1ターン目の2ドローがありません。<strong class="text-[#ece0cb]">後攻</strong>は1ターン目から2枚ドローでき、さらに1試合に1回だけマナを+1できる<strong class="text-[#ece0cb]">「神託マナ」</strong>ボタンを使えます。</p>
          </details>
        </div>
      </section>
    </div>

    <!-- TAB 3: KEYWORDS & CARD TYPES -->
    <div id="rules-panel-keywords" class="rules-panel hidden space-y-4">
      <section class="surface-panel rounded-xl p-5 space-y-3">
        <div class="flex items-center justify-between flex-wrap gap-2">
          <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">8種のカードタイプ</h3>
          <span class="text-[11px] text-[#b5a289]">祭壇には神話生物・探索者・魔法陣・儀式・印を合計6枚まで配置可能</span>
        </div>
        <div id="rules-card-types" class="surface-inset rounded-lg p-3.5 grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs text-[#d6c6af] leading-relaxed"></div>
      </section>

      <section class="surface-panel rounded-xl p-5 space-y-3">
        <div class="flex items-center justify-between flex-wrap gap-2">
          <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">キーワード能力・用語辞典（第一弾＋第二弾）</h3>
          <input id="rules-kw-search" type="search" aria-label="キーワードを検索" placeholder="キーワードを検索（例：慈悲・守護・隠匿）" class="w-full sm:w-64 px-3 py-1.5 rounded-lg bg-[#120b09] border border-[#845f4d] text-xs text-[#ece0cb] placeholder-[#b5a289] focus:border-[#c29642]"/>
        </div>
        <div class="flex items-center gap-1.5 flex-wrap">
          <button type="button" data-rules-kw-cat="all" class="rules-kw-cat-btn px-2.5 py-1 rounded text-[11px] font-bold bg-[#c29642] text-[#120b07]">すべて</button>
          <button type="button" data-rules-kw-cat="offense" class="rules-kw-cat-btn px-2.5 py-1 rounded text-[11px] font-semibold bg-white/[0.06] text-[#d6c6af] hover:bg-white/[0.12]">攻撃・速攻</button>
          <button type="button" data-rules-kw-cat="defense" class="rules-kw-cat-btn px-2.5 py-1 rounded text-[11px] font-semibold bg-white/[0.06] text-[#d6c6af] hover:bg-white/[0.12]">防御・状態・耐性</button>
          <button type="button" data-rules-kw-cat="set2" class="rules-kw-cat-btn px-2.5 py-1 rounded text-[11px] font-semibold bg-white/[0.06] text-[#d6c6af] hover:bg-white/[0.12]">第二弾・特殊</button>
        </div>
        <div id="rules-keyword-legend" class="surface-inset rounded-lg p-3.5 grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs text-[#d6c6af] leading-relaxed"></div>
      </section>
    </div>

    <!-- TAB 4: ALL 6 GODS GUIDE -->
    <div id="rules-panel-gods" class="rules-panel hidden space-y-4">
      <section class="surface-panel rounded-xl p-5 space-y-3">
        <div class="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">全6柱ゴッドガイド（第一弾＋第二弾）</h3>
            <p class="text-[11px] text-[#b5a289] mt-0.5">初めて遊ぶなら「クトゥルフ」が扱いやすくおすすめです。各カードからそのままCPU練習戦を起動できます。</p>
          </div>
          <span class="text-[11px] px-2.5 py-1 rounded bg-white/[0.05] border border-[#5c3b2e] text-[#d6c6af]">第一弾3すくみ：クトゥルフ ＞ ツァトゥグア ＞ ハスター ＞ クトゥルフ</span>
        </div>
        <div id="rules-starter-gods" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 text-xs leading-relaxed"></div>
      </section>
    </div>

    <!-- TAB 5: STORY & V1.3 ERRATA -->
    <div id="rules-panel-story" class="rules-panel hidden space-y-4">
      <section class="surface-panel rounded-xl p-5 space-y-3.5">
        <div class="flex items-center justify-between flex-wrap gap-2">
          <div>
            <div class="text-[11px] font-bold text-[#d4a957]">第一弾・世界観</div>
            <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">第一弾ストーリー『ダカーポ — 星辰の再演』</h3>
          </div>
          <span class="text-[11px] text-[#b5a289]">カード詳細パネルで主要カードのフレーバーテキストも読めます</span>
        </div>
        <div class="surface-inset rounded-lg p-4 space-y-2.5 text-xs text-[#d6c6af] leading-relaxed font-serif-jp">
          <p>星辰は再び、太古の破滅と同じ配列へと巡りつつあった。楽譜の冒頭へ還れと告げる記号——<strong class="text-[#ece0cb]">「ダカーポ（Da Capo）」</strong>。かつて旧支配者たちが海と空を裂いて争った神話の夜が、いま一度、最初から奏でられようとしている。</p>
          <p>海底の沈める都市ルルイエが微かに身じろぎした瞬間、異界都市カルコサから黄衣の風が吹き抜けた。深海と暴風、宿命の二柱が相まみえた余波は地底の暗闇ンカイにまで届き、永き眠りにあった古神の安眠をも引き裂く。召喚者たるプレイヤーは敵対ゴッドの<strong class="text-[#ece0cb]">6枚の封印</strong>を砕き、覚醒の災厄を潜り抜けて、現世との楔を失った本体へ最後の一撃を叩き込む。</p>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs text-[#d6c6af] leading-relaxed">
          <div class="surface-inset rounded-lg p-3 space-y-1">
            <div class="font-bold text-[#ece0cb]">深海の呼び声（クトゥルフ陣営）</div>
            <p>インスマスとダゴン秘密教団の混血を足場に、四柱の子ら（ガタノソア／イソグサ／ゾス＝オムモグ／クティーラ）が集う「大団円」へ。『星辰の変化』が刻まれるたびルルイエ浮上が迫る。</p>
          </div>
          <div class="surface-inset rounded-lg p-3 space-y-1">
            <div class="font-bold text-[#ece0cb]">黄衣の旋風（ハスター陣営）</div>
            <p>戯曲『黄衣の王』と黒きハリ湖からイタクァ、双子ロイガー＆ツァール、ビヤーキーが飛来。古い信仰を風化させた『無名都市』を越え、謎の『黄色フードの少年』が正体解放へと至る。</p>
          </div>
          <div class="surface-inset rounded-lg p-3 space-y-1">
            <div class="font-bold text-[#ece0cb]">地底の増殖（ツァトゥグア陣営）</div>
            <p>クン＝ヤンと暗闇のンカイで惰眠を貪っていた温和なる古神が、二柱の衝突に安眠を破られ『逆鱗』に触れる。溶け合い肥大する『無形の落とし子』の群れで戦場を地底から飲み込む。</p>
          </div>
          <div class="surface-inset rounded-lg p-3 space-y-1">
            <div class="font-bold text-[#ece0cb]">名もなき人類（中立・探索者）</div>
            <p>組織的反撃の前夜。いけにえや狂信者が翻弄される中、名もなき探索者たちは『エルダーサイン』と『儀式中断』、そして折れぬ『精神論』だけを頼りに終焉へ抗う。</p>
          </div>
        </div>
      </section>

      <section class="surface-panel rounded-xl p-5 space-y-3.5">
        <div class="flex items-center justify-between flex-wrap gap-2">
          <div>
            <div class="text-[11px] font-bold text-[#a3bed4]">第二弾・世界観</div>
            <h3 class="font-serif-jp text-base font-bold text-[#ece0cb]">第二弾ストーリー — ヴェール・原初・混沌の交錯</h3>
          </div>
          <span class="text-[11px] text-[#b5a289]">新ゴッド3柱と『幻夢境』『ノーデンス』『グール』が参戦</span>
        </div>
        <div class="surface-inset rounded-lg p-4 space-y-2.5 text-xs text-[#d6c6af] leading-relaxed font-serif-jp">
          <p>星辰の再演が引き起こした綻びは、やがて物質界と夢の境界をも塗り替えてゆく。見る者の理性を砕くヴェールが垂れ下がり、すべての命が還る原初の澱が脈打ち、そして開幕から封印を解かれた<strong class="text-[#ece0cb]">這いよる混沌</strong>が戦場の法則そのものを書き換え始めた。</p>
          <p>一方で地下には『グールの地下トンネル』が広がり、夢の領域『幻夢境(ドリームランド)』は現実と記憶（マナと贄）を幾度も入れ替える。秩序を守る旧神『ノーデンス』、再び交差する『伝説なる二柱』、そして『人類の反逆』——第二弾では、神話の理と狂気がより深く絡み合う。</p>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs text-[#d6c6af] leading-relaxed">
          <div class="surface-inset rounded-lg p-3 space-y-1 border border-[#5a758a]/60">
            <div class="font-bold text-[#a3bed4]">ダオロス陣営（ヴェールを被るもの）</div>
            <p>ヴェールを剥がした者を狂気で討つ無機質の外なる神。『ダオロスの模型』や『狂気』『福音』の連鎖を軸に、全解放の災厄で敵の召喚そのものを封じ込める。</p>
          </div>
          <div class="surface-inset rounded-lg p-3 space-y-1 border border-[#4d8570]/45">
            <div class="font-bold text-[#85d1b0]">ウボ=サスラ陣営（万物の造物主）</div>
            <p>『創世の刻』とともに『ウボ=サスラの雛』『ウボ=サスラからの生き物』が湧き出す原初の源。能力を持たない「効果なし」の姿こそが最大の武器となり、圧倒的な物量で盤面を埋め尽くす。</p>
          </div>
          <div class="surface-inset rounded-lg p-3 space-y-1 border border-[#9e1d24]/70">
            <div class="font-bold text-[#f0959a]">ニャルラトホテプ陣営（這いよる混沌）</div>
            <p>『輝くトラペゾヘドロン』と『型なき千の姿』を操る千の貌のトリックスター。開幕から封印0で常時ルールを書き換え、11段階の『慈悲』や『神の御戯れ』『憎しみの像'』で戦況を自在に揺さぶる。</p>
          </div>
          <div class="surface-inset rounded-lg p-3 space-y-1 border border-[#c29642]/25">
            <div class="font-bold text-[#e8c476]">幻夢境・秩序・地下の蠢き</div>
            <p>『神の秩序の番人 ノーデンス』がナイトゴーントと「印」を束ねて秩序を保ち、地下からは『グール』と『バイアティス』が台頭。『移り行く歴史』や『幻夢境(ドリームランド)』が時間と領域を歪める中、『人類の反逆』はなお続く。</p>
          </div>
        </div>
      </section>
    </div>
  </main>

  <!-- MODAL: SFX SETTINGS -->
  <div id="modal-sfx-settings" role="dialog" aria-modal="true" aria-labelledby="modal-sfx-title" class="hidden fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="w-full max-w-xl rounded-xl border border-[#845f4d] bg-[#17100d] shadow-2xl overflow-hidden flex flex-col max-h-[86vh] overscroll-contain">
      <div class="px-4 py-3 border-b border-[#4c2f25] flex items-center justify-between gap-2 bg-[#120b09]">
        <div>
          <h3 id="modal-sfx-title" class="font-serif-jp text-sm font-bold text-[#ece0cb]">効果音（SE）カスタム差し替え</h3>
          <p class="text-[11px] text-[#b5a289] mt-0.5">
            <a href="https://soundeffect-lab.info/" target="_blank" rel="noopener noreferrer" class="text-[#c29642] underline hover:text-[#e8c476]">効果音ラボ</a> 等からダウンロードしたMP3/WAVをドラッグ＆ドロップまたは選択するとブラウザに保存されます。
          </p>
        </div>
        <button id="btn-close-sfx-modal" type="button" aria-label="効果音設定を閉じる" class="px-2 py-1 rounded text-xs text-[#b5a289] hover:text-[#ece0cb]"><span aria-hidden="true">✕</span></button>
      </div>
      <div id="sfx-slot-list" class="p-3.5 space-y-2 overflow-y-auto overscroll-contain scrollbar-thin text-xs"></div>
      <div class="px-4 py-2.5 border-t border-[#4c2f25] bg-[#120b09] flex items-center justify-between gap-2 text-[11px]">
        <span class="text-[#b5a289]">おすすめ例：カードをめくる／カードを台の上に出す／将棋の駒を打つ</span>
        <button id="btn-reset-all-sfx" type="button" class="px-2.5 py-1 rounded border border-[#c74a51]/65 bg-[#63161b] hover:bg-[#7d1b22] text-[#f0959a] font-semibold shrink-0 transition">すべて初期音に戻す</button>
      </div>
    </div>
  </div>

  <!-- MODAL: GENERIC -->
  <div id="modal-generic" role="dialog" aria-modal="true" aria-labelledby="modal-generic-title" class="fixed inset-0 z-50 hidden bg-black/80 backdrop-blur-sm flex items-center justify-center p-3">
    <div class="w-full max-w-2xl brass-panel rounded-xl p-4 space-y-3 max-h-[85vh] flex flex-col overscroll-contain">
      <div class="flex items-center justify-between gap-2 pb-2 border-b border-[#4c2f25]">
        <h3 id="modal-generic-title" class="font-serif-jp text-sm font-bold text-[#ece0cb] truncate">選択</h3>
        <div class="flex items-center gap-1.5 shrink-0">
          <button id="btn-peek-board" type="button" class="hidden px-2.5 py-1 rounded border border-[#4f8f75]/70 bg-[#192e26] hover:bg-[#234d3e] text-[11px] font-bold text-[#85d1b0] transition" title="選択を中断せずに盤面を確認します">盤面を確認</button>
          <button id="btn-close-generic" type="button" aria-label="閉じる" class="text-[#b5a289] hover:text-[#ece0cb] transition" title="閉じる"><i data-lucide="x" class="w-5 h-5" aria-hidden="true"></i></button>
        </div>
      </div>
      <div id="modal-generic-body" class="overflow-y-auto overscroll-contain flex-1 pr-1 scrollbar-thin text-xs space-y-2"></div>
      <div id="modal-generic-footer" class="flex justify-end gap-2 pt-2 border-t border-[#4c2f25]"></div>
    </div>
  </div>

  <!-- FLOATING RESUME BAR (when peeking at the board mid-effect) -->
  <div id="modal-resume-bar" class="fixed bottom-4 left-1/2 -translate-x-1/2 z-[55] hidden flex items-center gap-3 px-4 py-2 rounded-full border border-[#c29642] bg-[#17100d]/95 shadow-[0_8px_28px_rgba(0,0,0,0.75)] backdrop-blur">
    <span id="modal-resume-title" class="text-xs font-bold text-[#ece0cb] max-w-[220px] sm:max-w-xs truncate">効果選択を一時非表示中</span>
    <button id="btn-resume-generic" type="button" class="px-3 py-1 rounded-full bg-[#c29642] hover:bg-[#d4a957] text-[11px] font-extrabold text-[#120b07] transition shrink-0">選択画面に戻る</button>
  </div>

  <!-- MODAL: IN-DUEL QUICK RULES -->
  <div id="modal-duel-rules" role="dialog" aria-modal="true" aria-labelledby="modal-duel-rules-title" class="fixed inset-0 z-[60] hidden bg-black/80 backdrop-blur-sm flex items-center justify-center p-3">
    <div class="w-full max-w-2xl brass-panel rounded-xl p-4 space-y-3 max-h-[86vh] flex flex-col overscroll-contain">
      <div class="flex items-center justify-between gap-2 pb-2 border-b border-[#4c2f25]">
        <div>
          <h3 id="modal-duel-rules-title" class="font-serif-jp text-sm font-bold text-[#ece0cb]">対戦中ルール・用語クイック確認</h3>
          <p class="text-[10px] text-[#b5a289]">盤面を保持したままルールやキーワードを確認できます</p>
        </div>
        <button id="btn-close-duel-rules" type="button" class="px-2.5 py-1 rounded bg-white/[0.06] hover:bg-white/[0.14] text-xs font-bold text-[#ece0cb] transition">✕ 閉じる</button>
      </div>
      <div class="flex items-center gap-1.5 flex-wrap" role="tablist" aria-label="対戦中ルール項目">
        <button type="button" role="tab" aria-selected="true" data-dr-tab="summary" class="dr-tab-btn px-2.5 py-1 rounded-md text-xs font-bold bg-[#c29642] text-[#120b07]">早見表</button>
        <button type="button" role="tab" aria-selected="false" data-dr-tab="keywords" class="dr-tab-btn px-2.5 py-1 rounded-md text-xs font-semibold bg-white/[0.06] text-[#d6c6af] hover:bg-white/[0.12]">用語・キーワード検索</button>
        <button type="button" role="tab" aria-selected="false" data-dr-tab="types" class="dr-tab-btn px-2.5 py-1 rounded-md text-xs font-semibold bg-white/[0.06] text-[#d6c6af] hover:bg-white/[0.12]">カード種別</button>
      </div>
      <div class="overflow-y-auto overscroll-contain flex-1 pr-1 scrollbar-thin text-xs space-y-3">
        <div id="dr-panel-summary" class="dr-panel space-y-2.5">
          <div class="surface-inset rounded-lg p-3 border border-[#c29642]/35 space-y-1">
            <div class="font-bold text-[#e8c476]">勝利条件</div>
            <p class="text-[#ece0cb] leading-relaxed">相手の<strong class="text-[#ece0cb]">封印6枚</strong>をすべて外した後、相手ゴッドへ<strong class="text-[#ece0cb]">もう1回直接攻撃</strong>を通せば勝利（相手の山札切れドロー不能でも勝利）。</p>
          </div>
          <div class="surface-inset rounded-lg p-3 border border-[#4c2f25] space-y-1.5">
            <div class="font-bold text-[#ece0cb]">1ターンの流れ（4ステップ）</div>
            <ol class="list-decimal pl-4 space-y-1 text-[#d6c6af] leading-relaxed">
              <li><strong class="text-[#ece0cb]">回復＆2ドロー</strong>：マナ全回復・眩暈解除・2枚ドロー（先攻1T目のみドローなし）。</li>
              <li><strong class="text-[#e8c476]">マナを1枚置く</strong>：プレイや攻撃の<strong class="text-[#e8c476]">前に</strong>手札から1枚（1T1回・任意）。</li>
              <li><strong class="text-[#ece0cb]">プレイ＆攻撃</strong>：順不同・何度でも可。タップ払いとマナ贄払いを混在可能。</li>
              <li><strong class="text-[#ece0cb]">ターン終了</strong>：手札が<strong class="text-[#ece0cb]">5枚</strong>（カルコサ時は7枚）を超えていたら超過分を贄へ。</li>
            </ol>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
            <div class="surface-inset rounded-lg p-3 border border-[#4c2f25] space-y-1">
              <div class="font-bold text-[#ece0cb]">バトル・守護・眩暈</div>
              <p class="text-[#d6c6af] leading-relaxed">ATKが高い方が勝ち（同値は相打ち）。相手盤面に<strong class="text-[#ece0cb]">守護</strong>がいる間はゴッドへ直接攻撃不可。出したターンは<strong class="text-[#ece0cb]">眩暈</strong>で攻撃不可（<strong class="text-[#ece0cb]">恩恵</strong>・<strong class="text-[#ece0cb]">祝福</strong>なら即攻撃可）。</p>
            </div>
            <div class="surface-inset rounded-lg p-3 border border-[#4c2f25] space-y-1">
              <div class="font-bold text-[#ece0cb]">封印・解放・覚醒・慈悲</div>
              <p class="text-[#d6c6af] leading-relaxed">割られた封印は手札へ（<strong class="text-[#ece0cb]">解放</strong>持ちはコスト0で即発動）。残り3枚以下でゴッド覚醒。手札の<strong class="text-[#ece0cb]">慈悲</strong>持ちは「慈悲発動」から段階を選んで呪文発動可能。</p>
            </div>
          </div>
        </div>
        <div id="dr-panel-keywords" class="dr-panel hidden space-y-2.5">
          <input id="duel-rules-kw-search" type="search" aria-label="用語を検索" placeholder="用語を検索（例：眩暈・慈悲・守護・隠匿・福音）" class="w-full px-3 py-1.5 rounded-lg bg-[#120b09] border border-[#845f4d] text-xs text-[#ece0cb] placeholder-[#b5a289] focus:border-[#c29642]"/>
          <div id="duel-rules-kw-list" class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[#d6c6af] leading-relaxed"></div>
        </div>
        <div id="dr-panel-types" class="dr-panel hidden">
          <div id="duel-rules-type-list" class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[#d6c6af] leading-relaxed"></div>
        </div>
      </div>
      <div class="flex items-center justify-between gap-2 pt-2 border-t border-[#4c2f25]">
        <span class="text-[10px] text-[#b5a289]">※閉じても現在の対戦盤面はそのまま続行されます</span>
        <button id="btn-close-duel-rules-foot" type="button" class="px-3.5 py-1.5 rounded bg-[#c29642] hover:bg-[#d4a957] text-xs font-extrabold text-[#120b07] transition">盤面に戻る</button>
      </div>
    </div>
  </div>

  <!-- FLOATING CARD INSPECTOR (Global — works across Lobby, Duel, and Builder!) -->
  <div id="floating-inspector" role="dialog" aria-modal="false" aria-label="カード詳細" class="hidden fixed top-[58px] right-4 z-[65] w-[312px] max-w-[calc(100vw-16px)] max-h-[calc(100dvh-76px)] rounded-lg border border-[#c29642]/70 bg-[#17100d]/95 shadow-2xl p-3 flex flex-col pointer-events-none overscroll-contain">
    <div class="flex items-center justify-between gap-2 mb-1.5 pb-1 border-b border-[#4c2f25] shrink-0">
      <span id="fi-pin-label" class="text-[10px] font-bold text-[#c29642] truncate">カード詳細</span>
      <div class="flex items-center gap-1.5 shrink-0">
        <span id="insp-id" class="text-[10px] num text-[#b5a289]">S1-001</span>
        <button id="btn-close-inspector" type="button" aria-label="カード詳細を閉じる" class="hidden text-xs px-1.5 py-0.5 text-[#b5a289] hover:text-[#ece0cb] leading-none" title="閉じる"><span aria-hidden="true">✕</span></button>
      </div>
    </div>
    <div id="inspector-body" class="space-y-2 text-xs overflow-y-auto overscroll-contain flex-1 min-h-0 pr-1 scrollbar-thin"></div>
  </div>

  <!-- MODAL: VICTORY -->
  <div id="modal-victory" role="dialog" aria-modal="true" aria-labelledby="victory-title" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-md flex items-center justify-center p-3">
    <div class="w-full max-w-md brass-panel rounded-xl p-6 text-center space-y-4">
      <div id="victory-god-sigil" class="w-16 h-16 mx-auto rounded-xl bg-[#120b09] border border-[#c29642]/50 flex items-center justify-center"></div>
      <h2 id="victory-title" class="font-serif-jp text-2xl font-bold text-[#e8c476]">勝利</h2>
      <p id="victory-desc" class="text-xs text-[#d6c6af]"></p>
      <div class="flex justify-center gap-2 pt-2">
        <button id="btn-rematch" type="button" class="px-5 py-2 rounded-lg bg-[#c29642] hover:bg-[#d4a957] text-xs font-black text-[#120b07] transition">もう一戦する</button>
        <button id="btn-victory-lobby" type="button" class="px-4 py-2 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] border border-[#5c3b2e] text-xs font-semibold text-[#ece0cb] transition">ロビーに戻る</button>
      </div>
    </div>
  </div>

  <!-- MODAL: LEAVE DUEL CONFIRM -->
  <div id="modal-leave-duel" role="dialog" aria-modal="true" aria-labelledby="leave-duel-title" class="hidden fixed inset-0 z-[75] bg-black/75 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="w-full max-w-md brass-panel rounded-xl p-5 space-y-4">
      <div class="space-y-1.5">
        <h2 id="leave-duel-title" class="font-serif-jp text-lg font-bold text-[#ece0cb]">対戦を終了してロビーへ戻りますか？</h2>
        <p id="leave-duel-msg" class="text-xs text-[#d6c6af] leading-relaxed">進行中の対戦は破棄されます。よろしいですか？</p>
      </div>
      <div class="flex flex-wrap justify-end gap-2 pt-1">
        <button id="btn-leave-duel-cancel" type="button" class="px-4 py-2 rounded-lg bg-white/[0.08] hover:bg-white/[0.14] border border-[#5c3b2e] text-xs font-bold text-[#ece0cb] transition">対戦を続ける</button>
        <button id="btn-leave-duel-confirm" type="button" class="px-4 py-2 rounded-lg bg-[#9e1d24] hover:bg-[#b5252d] border border-[#c74a51]/60 text-xs font-extrabold text-[#f5ece2] transition">対戦を終了する</button>
      </div>
    </div>
  </div>

<script>
const ALL_CARDS = __CARDS_JSON__;
const STARTER_DECKS = __STARTERS_JSON__;
const CARD_MAP = Object.fromEntries(ALL_CARDS.map(c => [c.id, c]));

// ---------------- Pure Vector Geometric Sigils ----------------
function hiddenDeckSigilSvg(size = 28) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="#845f4d" stroke-width="1.5" aria-hidden="true">
    <polygon points="20 3 34 11 34 29 20 37 6 29 6 11" fill="rgba(132,95,77,0.12)" stroke-dasharray="3 2"/>
    <circle cx="20" cy="20" r="10" stroke-opacity="0.5"/>
    <text x="20" y="25" text-anchor="middle" fill="#b5a289" font-size="16" font-weight="700" font-family="serif" stroke="none">?</text>
  </svg>`;
}
function godSigilSvg(godId, size = 32) {
  if (godId === 'S1-001') {
    return `<svg width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="#7bc4a5" stroke-width="1.5">
      <polygon points="20 3 34 11 34 29 20 37 6 29 6 11" stroke-opacity="0.72"/>
      <circle cx="20" cy="20" r="8" stroke-opacity="0.9"/>
      <path d="M12 20 Q20 12 28 20 Q20 28 12 20 Z" fill="rgba(123,196,165,0.14)"/>
      <circle cx="20" cy="20" r="2.2" fill="#7bc4a5"/>
    </svg>`;
  }
  if (godId === 'S1-002') {
    return `<svg width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="#e0b760" stroke-width="1.5">
      <rect x="9" y="9" width="22" height="22" transform="rotate(45 20 20)" stroke-opacity="0.72"/>
      <path d="M20 7 V33 M11 16 C16 20 24 20 29 16 M11 24 C16 20 24 20 29 24" stroke-opacity="0.95"/>
      <circle cx="20" cy="20" r="2.5" fill="#e0b760"/>
    </svg>`;
  }
  if (godId === 'S2-001') {
    return `<svg width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="#a3bed4" stroke-width="1.5">
      <polygon points="20 3 36 20 20 37 4 20" stroke-opacity="0.75"/>
      <polygon points="20 9 31 20 20 31 9 20" fill="rgba(163,190,212,0.14)"/>
      <path d="M12 12 L28 28 M28 12 L12 28" stroke-opacity="0.82"/>
      <circle cx="20" cy="20" r="2.6" fill="#a3bed4"/>
    </svg>`;
  }
  if (godId === 'S2-002') {
    return `<svg width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="#92c99e" stroke-width="1.5">
      <circle cx="20" cy="20" r="15" stroke-opacity="0.65"/>
      <circle cx="20" cy="20" r="9" fill="rgba(146,201,158,0.14)"/>
      <circle cx="14" cy="17" r="2.2" fill="#92c99e"/><circle cx="26" cy="17" r="2.2" fill="#92c99e"/><circle cx="20" cy="26" r="2.5" fill="#92c99e"/>
    </svg>`;
  }
  if (godId === 'S2-003') {
    return `<svg width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="#e36d73" stroke-width="1.5">
      <polygon points="20 3 34 14 29 34 11 34 6 14" stroke-opacity="0.78"/>
      <polygon points="20 10 29 27 11 27" fill="rgba(227,109,115,0.16)"/>
      <circle cx="20" cy="21" r="2.6" fill="#e36d73"/>
    </svg>`;
  }
  return `<svg width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="#cfa5ba" stroke-width="1.5">
    <polygon points="20 4 35 20 20 36 5 20" stroke-opacity="0.68"/>
    <circle cx="20" cy="20" r="10" stroke-dasharray="3 3" stroke-opacity="0.75"/>
    <polygon points="20 11 28 25 12 25" fill="rgba(207,165,186,0.14)"/>
    <circle cx="20" cy="20" r="2.2" fill="#cfa5ba"/>
  </svg>`;
}

const KEYWORD_GLOSSARY = {
  '守護': '場にいる間、相手はゴッドへ直接攻撃できない。',
  '貫通': '攻撃で相手ユニットをバトル破壊すると相手封印を1枚外す。',
  '道連れ': 'バトルで破壊されたとき、交戦相手も破壊する。',
  '恩恵': '召喚したターンからすぐ攻撃できる。',
  '解放': '封印からめくられた際、無コストで発動できる。',
  'リベンジ': 'バトルで破壊された時、相手の封印を1枚外す。',
  '隠匿': '一度攻撃するまで相手の攻撃・効果対象に選ばれない潜伏状態。',
  '加護': '他の味方ユニットへの攻撃を身代わりとなって受ける。',
  'ライド': '別ユニットを上に重ねられ、破壊時に下のカードが身代わりになる。',
  '共鳴': '指定名称のカードが場にあると追加効果が発動する。',
  '免疫：○○': '指定された○○（ゴッド効果・ATKダウン・硬直など）による効果を受けない耐性。',
  '免疫：ゴッド効果': '相手のゴッドカードによる破壊・贄送り・ATKダウン等を受けない。',
  '免疫：ATKダウン': '相手の効果によるATK低下を受けない。',
  '免疫：硬直': '硬直状態にならず、行動不能効果を受けない。',
  'デュオ': 'ゴッドへの攻撃で封印を2枚外す。',
  'トリオ': 'ゴッドへの攻撃で封印を3枚外す。',
  'カルテット': 'ゴッドへの攻撃で封印を4枚外す。',
  'クインテット': 'ゴッドへの攻撃で封印を5枚外す。',
  'セクステット': 'ゴッドへの攻撃で封印を6枚外す。',
  '祝福': '召喚したターンから相手の神話生物・探索者へ攻撃できる（ゴッドへの直接攻撃は不可）。',
  '狂気': '自ターンの任意のタイミングで自身を破壊することで発動。複数の狂気効果は重複し、自壊時にすべて同時に発動する。',
  '福音': '祭壇に出たターン中に破壊された時に発動する効果。',
  '天啓': '自身のゴッドの封印がすべて外れている（0枚の）時に有効になる効果。',
  '効果なし': '能力を持たない、または効果を失った原初状態。ウボ=サスラ系シナジーの対象になり、「効果なしとして扱う」カード（共鳴・エリア条件含む）は効果なしで出しても自身の効果を失わない。',
  '慈悲': '通常コストが払えない時、指定の慈悲コストを支払って呪文扱いで発動できる効果。',
  '贄喰らい': '自分の祭壇の「いけにえ」魔法陣を指定枚数破壊して発動する効果。',
  '憑依': '自身の祭壇のユニットの下に強制で重ね、上カードのATKを-100して憑依効果を発動。重複憑依は不可。',
  '乖離': '憑依先（またはライド身代わり）が破壊されると場に出て祝福と乖離効果を得る。そのターンはライド・封印外し不可。',
  '眩暈': '祭壇に出たターンは攻撃できない状態。次の自分ターン開始時に解除される（恩恵・祝福なら即攻撃可）。',
  '硬直': '石化・拘束による永続的な行動不能状態。攻撃・能力の使用ができず、持続効果も中断される（ターン経過では解除されず、石化解除の魔法等で解除）。'
};

const STANDALONE_KW_RE = /^(守護|貫通|道連れ|恩恵|祝福|解放|リベンジ|隠匿|加護|ライド|デュオ|トリオ|カルテット|クインテット|セクステット|免疫：[^\s　]+|かたき討ち：[^\s　]+)$/;

function parseCardAbilities(rawText, kwList = []) {
  const lines = String(rawText || '').split(/\r?\n/).map(s => s.trim()).filter(Boolean);
  const standaloneKws = [];
  const entries = [];
  const addKw = (k) => { if (k && !standaloneKws.includes(k)) standaloneKws.push(k); };
  (kwList || []).forEach(addKw);

  for (const line of lines) {
    if (STANDALONE_KW_RE.test(line)) {
      addKw(line);
      continue;
    }
    const resMatch = line.match(/^(共鳴：[^\s　]+)[\s　]+(.+)$/);
    if (resMatch) {
      entries.push({ title: resMatch[1], body: resMatch[2], tone: 'resonance' });
      continue;
    }
    const trigMatch = line.match(/^(このカードが祭壇に出(?:た|された)時|このカードが(?:破壊|祭壇から贄に置か)れた時|封印が全て外された時|封印がすべて外れている間|自身のゴッドの封印が全て外れているとき|自身の封印が外されるたびに|このカードが祭壇にある間|このカードは別のエリアカードが出された時|自身のターンの終わりに)[、，\s]*(.+)$/);
    if (trigMatch) {
      entries.push({ title: trigMatch[1], body: trigMatch[2], tone: 'trigger' });
      continue;
    }
    entries.push({ title: '', body: line, tone: 'plain' });
  }
  return { standaloneKws, entries };
}

const ABILITY_SVG = {
  shield: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
  pierce: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 19L19 5"/><path d="M11 5h8v8"/><path d="M4 12l8 8"/></svg>',
  deathlink: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="10" r="6"/><path d="M9 16v3h6v-3"/><circle cx="9.5" cy="9.5" r="1" fill="currentColor"/><circle cx="14.5" cy="9.5" r="1" fill="currentColor"/></svg>',
  enkei: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
  release: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15 9 22 12 15 15 12 22 9 15 2 12 9 9 12 2"/></svg>',
  ward: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>',
  seal: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 20 12 12 22 4 12 12 2"/><circle cx="12" cy="12" r="2.2" fill="currentColor"/></svg>',
  revenge: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2c2.5 4 6 6.5 6 11a6 6 0 1 1-12 0c0-2.5 1.2-4.7 3-6.5 0 2 1 3 2 3 0-3 1-5.5 1-7.5z"/></svg>',
  stealth: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6z"/><circle cx="12" cy="12" r="2.5"/><path d="M4 4l16 16"/></svg>',
  resonance: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9" stroke-opacity="0.55"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/></svg>',
  link: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>',
  stun: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>',
  sick: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2h12"/><path d="M6 22h12"/><path d="M7 2v5l5 5-5 5v5"/><path d="M17 2v5l-5 5 5 5v5"/></svg>',
  done: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
  enter: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="6 4 20 12 6 20 6 4" fill="currentColor" fill-opacity="0.18"/></svg>',
  death: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 6L6 18"/><path d="M6 6l12 12"/></svg>',
  aura: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18.178 8c5.096 0 5.096 8 0 8-5.095 0-7.133-8-12.739-8-4.585 0-4.585 8 0 8 5.606 0 7.644-8 12.74-8z"/></svg>',
  clock: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/></svg>',
  awaken: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6z"/><circle cx="12" cy="12" r="3" fill="currentColor"/></svg>'
};

function getAbilityStyle(rawKey) {
  const k = String(rawKey || '').trim();
  if (k === '守護') return { icon: 'shield', cls: 'bg-[#2a1d14] border-[#8f6b3e] text-[#ebd8b3]', tip: KEYWORD_GLOSSARY['守護'] };
  if (k === '貫通') return { icon: 'pierce', cls: 'bg-[#402314] border-[#a86239] text-[#f7dec8]', tip: KEYWORD_GLOSSARY['貫通'] };
  if (k === '道連れ') return { icon: 'deathlink', cls: 'bg-[#63161b] border-[#b84a50] text-[#fcebe8]', tip: KEYWORD_GLOSSARY['道連れ'] };
  if (k === '恩恵' || k === '祝福') return { icon: 'enkei', cls: 'bg-[#192e26] border-[#4d8570] text-[#d6eee4]', tip: KEYWORD_GLOSSARY[k] || KEYWORD_GLOSSARY['恩恵'] };
  if (k === '解放') return { icon: 'release', cls: 'bg-[#3d2b10] border-[#a68036] text-[#f7e6bd]', tip: KEYWORD_GLOSSARY['解放'] };
  if (k.startsWith('免疫') || k === '神免疫') return { icon: 'ward', cls: 'bg-[#3d2b10] border-[#a68036] text-[#f7e6bd]', tip: KEYWORD_GLOSSARY[k] || KEYWORD_GLOSSARY['免疫：ゴッド効果'] };
  if (['デュオ','トリオ','カルテット','クインテット','セクステット'].includes(k) || /^封印\d/.test(k)) return { icon: 'seal', cls: 'bg-[#331c29] border-[#8a546d] text-[#f0dce6]', tip: KEYWORD_GLOSSARY[k] || 'ゴッド攻撃時に封印を複数枚外す。' };
  if (k === 'リベンジ' || k.startsWith('かたき討ち')) return { icon: 'revenge', cls: 'bg-[#63161b] border-[#b84a50] text-[#fcebe8]', tip: KEYWORD_GLOSSARY[k] || '破壊時に相手へ反撃効果を発動する。' };
  if (k === '隠匿') return { icon: 'stealth', cls: 'bg-[#221f33] border-[#6b618c] text-[#dcd9ed]', tip: KEYWORD_GLOSSARY['隠匿'] };
  if (k === '共鳴' || k.startsWith('共鳴：')) return { icon: 'resonance', cls: 'bg-[#331c29] border-[#8a546d] text-[#f0dce6]', tip: KEYWORD_GLOSSARY['共鳴'] };
  if (['ライド','スワップ','加護','憑依','乖離'].includes(k)) return { icon: 'link', cls: 'bg-[#192e26] border-[#4d8570] text-[#d6eee4]', tip: KEYWORD_GLOSSARY[k] || '' };
  if (k === '贄喰らい') return { icon: 'death', cls: 'bg-[#63161b] border-[#b84a50] text-[#fcebe8]', tip: KEYWORD_GLOSSARY['贄喰らい'] };
  if (k === '硬直') return { icon: 'stun', cls: 'bg-[#63161b] border-[#c74a51] text-[#fcebe8]', tip: KEYWORD_GLOSSARY['硬直'] };
  if (k === '眩暈') return { icon: 'sick', cls: 'bg-[#291e1a] border-[#6b5042] text-[#ddd0be]', tip: '祭壇に出たターンは攻撃できない状態（恩恵・祝福なら即攻撃可）。' };
  if (k === '行動済') return { icon: 'done', cls: 'bg-[#291e1a] border-[#6b5042] text-[#ddd0be]', tip: 'このターンすでに攻撃済み。' };
  if (k === '効果なし') return { icon: 'done', cls: 'bg-[#291e1a] border-[#6b5042] text-[#ddd0be]', tip: KEYWORD_GLOSSARY['効果なし'] };
  if (k === '無コスト召喚') return { icon: 'release', cls: 'bg-[#331c29] border-[#8a546d] text-[#f0dce6]', tip: '効果によってコスト0で召喚されたユニット。' };
  if (k === '登場時') return { icon: 'enter', cls: 'bg-[#3d2b10] border-[#a68036] text-[#f7e6bd]', tip: '祭壇に出た時に発動する効果を持つ。' };
  if (k === '破壊時') return { icon: 'death', cls: 'bg-[#63161b] border-[#b84a50] text-[#fcebe8]', tip: '破壊・贄送り時に発動する効果を持つ。' };
  if (k === '常時') return { icon: 'aura', cls: 'bg-[#192e26] border-[#4d8570] text-[#d6eee4]', tip: '場にある間ずっと有効な常時効果を持つ。' };
  if (k === '覚醒') return { icon: 'awaken', cls: 'bg-[#63161b] border-[#b84a50] text-[#fcebe8]', tip: '封印が全て外れた時に発動する効果を持つ。' };
  if (k === '終了時') return { icon: 'clock', cls: 'bg-[#3d2b10] border-[#a68036] text-[#f7e6bd]', tip: 'ターン終了時に発動する効果を持つ。' };
  return { icon: 'release', cls: 'bg-[#331c29] border-[#8a546d] text-[#f0dce6]', tip: KEYWORD_GLOSSARY[k] || '' };
}

const TYPE_ICON_SVG = {
  'ゴッド': '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
  '神話生物': '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2C7 2 4 6 4 10c0 3 1.5 5 3 6v4l2-1 1 2 2-1.5L14 21l1-2 2 1v-4c1.5-1 3-3 3-6 0-4-3-8-8-8z"/><circle cx="9.5" cy="10" r="1" fill="currentColor"/><circle cx="14.5" cy="10" r="1" fill="currentColor"/></svg>',
  '探索者': '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M5 20c0-4 3.5-6 7-6s7 2 7 6"/></svg>',
  '呪文': '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2l2.4 7.2L22 12l-7.6 2.8L12 22l-2.4-7.2L2 12l7.6-2.8z"/></svg>',
  'エリア': '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 19l6-11 4 6 3-4 5 9z"/></svg>',
  '魔法陣': '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polygon points="12 4 19 16 5 16"/><circle cx="12" cy="12" r="2.2"/></svg>',
  '儀式': '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2c2.5 3.5 5 6 5 10a5 5 0 0 1-10 0c0-4 2.5-6.5 5-10z"/><line x1="6" y1="21" x2="18" y2="21"/></svg>',
  '印': '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3L4 7v6c0 5 3.5 7.5 8 9 4.5-1.5 8-4 8-9V7l-8-4z"/><circle cx="12" cy="12" r="2.2"/></svg>'
};

function typeIconSvg(type, size = 10) {
  const tpl = TYPE_ICON_SVG[type] || TYPE_ICON_SVG['神話生物'];
  return tpl.replace(/__SZ__/g, String(size));
}

function swordIconSvg(size = 11) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 17.5L3 6V3h3l11.5 11.5"/><path d="M13 19l6-6"/><path d="M16 16l4 4"/><path d="M19 21l2-2"/></svg>`;
}

function primaryCardWatermark(c, u = null) {
  const kw = c?.kw || [];
  if (u && u.stunned) return { svg: abilityIconSvg('stun', 74), color: '#c9595f' };
  if (u && u.immuneGodEffect) return { svg: abilityIconSvg('ward', 76), color: '#c29642' };
  if ((u && isGuardian(u)) || kw.includes('守護')) return { svg: abilityIconSvg('shield', 78), color: '#c29642' };
  if ((u && isDeathlink(u)) || kw.includes('道連れ')) return { svg: abilityIconSvg('deathlink', 74), color: '#c9595f' };
  if ((u && (kw.includes('貫通') || u.extraPierce)) || kw.includes('貫通')) return { svg: abilityIconSvg('pierce', 72), color: '#c28352' };
  if ((u && hasEnkei(u)) || kw.includes('恩恵')) return { svg: abilityIconSvg('enkei', 74), color: '#7bc4a5' };
  if ((u && isStealthed(u)) || kw.includes('隠匿')) return { svg: abilityIconSvg('stealth', 74), color: '#b5a289' };
  if ((u && hasKago(u)) || kw.includes('加護')) return { svg: abilityIconSvg('link', 72), color: '#7bc4a5' };
  if (kw.includes('リベンジ')) return { svg: abilityIconSvg('revenge', 74), color: '#c9595f' };
  if (kw.includes('解放')) return { svg: abilityIconSvg('release', 72), color: '#c29642' };
  if (kw.includes('ライド')) return { svg: abilityIconSvg('link', 72), color: '#7bc4a5' };
  if (kw.includes('共鳴')) return { svg: abilityIconSvg('resonance', 74), color: '#c99cb0' };
  if (c?.type === '呪文') return { svg: typeIconSvg('呪文', 72), color: '#c9595f' };
  if (c?.type === 'エリア') return { svg: typeIconSvg('エリア', 76), color: '#c29642' };
  if (c?.type === '魔法陣') return { svg: typeIconSvg('魔法陣', 78), color: '#c99cb0' };
  if (c?.type === '儀式') return { svg: typeIconSvg('儀式', 74), color: '#c9595f' };
  if (c?.type === '印') return { svg: typeIconSvg('印', 74), color: '#c29642' };
  if (c?.type === '探索者') return { svg: typeIconSvg('探索者', 72), color: '#b5a289' };
  return { svg: typeIconSvg(c?.type || '神話生物', 74), color: '#c29642' };
}

function renderCardCrestRail(keys) {
  const palette = {
    '守護': { icon: 'shield', bg: '#2a1d14', fg: '#ebd8b3', tip: '守護：ゴッドへの直接攻撃を防ぐ' },
    '神免疫': { icon: 'ward', bg: '#3d2b10', fg: '#f7e6bd', tip: '免疫：ゴッド効果' },
    '貫通': { icon: 'pierce', bg: '#402314', fg: '#f7dec8', tip: '貫通：バトル破壊で相手封印-1' },
    '道連れ': { icon: 'deathlink', bg: '#63161b', fg: '#fcebe8', tip: '道連れ：交戦相手も破壊' },
    '恩恵': { icon: 'enkei', bg: '#192e26', fg: '#9cd4bc', tip: '恩恵：召喚ターンから即攻撃可' },
    '隠匿': { icon: 'stealth', bg: '#221f33', fg: '#dcd9ed', tip: '隠匿：攻撃するまで対象外' },
    '加護': { icon: 'link', bg: '#192e26', fg: '#9cd4bc', tip: '加護：味方への攻撃を身代わり' },
    'リベンジ': { icon: 'revenge', bg: '#63161b', fg: '#fcebe8', tip: 'リベンジ：バトル破壊時に封印-1' },
    '解放': { icon: 'release', bg: '#3d2b10', fg: '#f7e6bd', tip: '解放：封印からめくられた際無コスト発動' },
    '硬直': { icon: 'stun', bg: '#63161b', fg: '#fcebe8', tip: '硬直：攻撃不可' },
    'ライド': { icon: 'link', bg: '#192e26', fg: '#9cd4bc', tip: 'ライド：上に重ねて破壊を肩代わり' }
  };
  const items = [...new Set(keys)].filter(k => palette[k]).slice(0, 3);
  if (!items.length) return '';
  return `<div class="card-crest-rail">${items.map(k => {
    const p = palette[k];
    return `<span class="mini-crest" style="background:${p.bg};color:${p.fg};" title="${p.tip}">${abilityIconSvg(p.icon, 11)}</span>`;
  }).join('')}</div>`;
}

function abilityIconSvg(iconKey, size = 10) {
  const tpl = ABILITY_SVG[iconKey] || ABILITY_SVG.release;
  return tpl.replace(/__SZ__/g, String(size));
}

function abilityBadgeHtml(label, opts = {}) {
  const { size = 'sm', text = null } = opts;
  const st = getAbilityStyle(label);
  const sz = size === 'md' ? 11 : 10;
  const szCls = size === 'md' ? 'kw-pill-md' : '';
  const shown = text || label;
  const tip = st.tip ? `${label}：${st.tip}` : label;
  return `<span class="kw-pill ${szCls} ${st.cls}" title="${tip.replace(/"/g, '&quot;')}">${abilityIconSvg(st.icon, sz)}<span>${shown}</span></span>`;
}

function extractCardTriggerTags(c) {
  const t = String(c?.text || '');
  const out = [];
  if (/共鳴：/.test(t)) out.push('共鳴');
  if (/このカードが祭壇に出(?:た|された)時/.test(t)) out.push('登場時');
  if (/このカードが(?:破壊|祭壇から贄に置か)れた時/.test(t)) out.push('破壊時');
  if (/このカードが祭壇にある間/.test(t)) out.push('常時');
  if (/自身のターンの終わりに/.test(t)) out.push('終了時');
  if (/封印が全[てべ]外れ/.test(t)) out.push('覚醒');
  return out;
}

function triggerIconForTitle(title, tone) {
  if (tone === 'resonance' || String(title).startsWith('共鳴')) return abilityIconSvg('resonance', 11);
  if (/出(?:た|された)時/.test(title)) return abilityIconSvg('enter', 11);
  if (/破壊|贄に置か/.test(title)) return abilityIconSvg('death', 11);
  if (/祭壇にある間|封印されている間/.test(title)) return abilityIconSvg('aura', 11);
  if (/ターンの終わりに/.test(title)) return abilityIconSvg('clock', 11);
  if (/封印が/.test(title)) return abilityIconSvg('awaken', 11);
  return abilityIconSvg('release', 11);
}

function renderAbilityEntriesHtml(entries, compact = false) {
  if (!entries.length) return '';
  return entries.map(e => {
    if (e.title) {
      const headCls = e.tone === 'resonance'
        ? 'text-[#f0dce6] border-[#8a546d] bg-[#331c29]'
        : 'text-[#f7e6bd] border-[#8f6d2e] bg-[#2e200e]';
      const icon = triggerIconForTitle(e.title, e.tone);
      return `<div class="space-y-1">
        <div class="inline-flex items-center gap-1 px-2 py-0.5 rounded-[2px] border text-[10px] font-bold tracking-wide ${headCls}">${icon}<span>${e.title}</span></div>
        <div class="pl-2.5 border-l-2 border-[#c29642]/35 text-[11px] text-[#ece0cb] leading-relaxed ${compact ? 'line-clamp-2' : ''}">${e.body}</div>
      </div>`;
    }
    return `<p class="text-[11px] text-[#ece0cb] leading-relaxed ${compact ? 'line-clamp-2' : ''}">${e.body}</p>`;
  }).join('');
}

// ---------------- Physical Foley & Percussion Web Audio SFX Engine (v2) ----------------
let audioCtx = null;
let audioMaster = null;
let whiteNoiseBuf = null;
let pinkNoiseBuf = null;
let soundEnabled = true;
let fastPace = false;
let sfxPreset = 'tabletop'; // 'tabletop' | 'crisp' | 'quiet'
try {
  const savedPreset = localStorage.getItem('cthulhu_tcg_sfx_preset_v2');
  if (savedPreset && ['tabletop', 'crisp', 'quiet'].includes(savedPreset)) sfxPreset = savedPreset;
} catch (e) {}

function paceMs(ms) { return Math.round(ms * (fastPace ? 0.55 : 1)); }

function ensureAudio() {
  if (!soundEnabled) return null;
  try {
    if (!audioCtx) {
      audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const comp = audioCtx.createDynamicsCompressor();
      comp.threshold.value = -14;
      comp.knee.value = 18;
      comp.ratio.value = 5;
      comp.attack.value = 0.003;
      comp.release.value = 0.12;
      const lp = audioCtx.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = 9800;
      const gain = audioCtx.createGain();
      gain.gain.value = 0.85;
      lp.connect(comp);
      comp.connect(gain);
      gain.connect(audioCtx.destination);
      audioMaster = lp;

      const sr = audioCtx.sampleRate;
      const len = Math.floor(sr * 1.0);
      whiteNoiseBuf = audioCtx.createBuffer(1, len, sr);
      pinkNoiseBuf = audioCtx.createBuffer(1, len, sr);
      const wData = whiteNoiseBuf.getChannelData(0);
      const pData = pinkNoiseBuf.getChannelData(0);
      let b0 = 0, b1 = 0, b2 = 0;
      for (let i = 0; i < len; i++) {
        const w = Math.random() * 2 - 1;
        wData[i] = w;
        b0 = 0.997 * b0 + w * 0.029;
        b1 = 0.985 * b1 + w * 0.032;
        b2 = 0.950 * b2 + w * 0.048;
        pData[i] = Math.max(-1, Math.min(1, (b0 + b1 + b2 + w * 0.16) * 1.55));
      }
    }
    if (audioCtx.state === 'suspended') audioCtx.resume();
    return audioCtx;
  } catch (e) { return null; }
}

function presetGain() {
  return sfxPreset === 'quiet' ? 0.58 : sfxPreset === 'crisp' ? 1.05 : 0.95;
}
function presetPitch() {
  return sfxPreset === 'crisp' ? 1.18 : sfxPreset === 'quiet' ? 0.90 : 1.0;
}

function playNoiseBurst({ buf = 'white', dur = 0.06, type = 'bandpass', fStart = 2400, fEnd = 1200, q = 1.4, vol = 0.18, attack = 0.003, delay = 0 } = {}) {
  const ctx = ensureAudio(); if (!ctx) return;
  const buffer = buf === 'pink' ? pinkNoiseBuf : whiteNoiseBuf;
  if (!buffer) return;
  try {
    const t0 = ctx.currentTime + delay;
    const p = presetPitch();
    const src = ctx.createBufferSource();
    src.buffer = buffer;
    const flt = ctx.createBiquadFilter();
    flt.type = type;
    flt.Q.setValueAtTime(q, t0);
    flt.frequency.setValueAtTime(Math.max(40, fStart * p), t0);
    flt.frequency.exponentialRampToValueAtTime(Math.max(40, fEnd * p), t0 + dur);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(vol * presetGain(), t0 + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    src.connect(flt); flt.connect(g); g.connect(audioMaster);
    src.start(t0, Math.random() * 0.35, dur + 0.02);
  } catch (e) {}
}

function playWoodClack({ freq1 = 720, freq2 = 1520, dur = 0.042, vol = 0.22, delay = 0 } = {}) {
  const ctx = ensureAudio(); if (!ctx) return;
  try {
    const t0 = ctx.currentTime + delay;
    const p = presetPitch();
    [[freq1 * p, vol], [freq2 * p, vol * 0.52]].forEach(([f, v]) => {
      const osc = ctx.createOscillator();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(f * 1.12, t0);
      osc.frequency.exponentialRampToValueAtTime(f, t0 + dur);
      const bp = ctx.createBiquadFilter();
      bp.type = 'bandpass';
      bp.frequency.setValueAtTime(f, t0);
      bp.Q.setValueAtTime(3.2, t0);
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(v * presetGain(), t0 + 0.002);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(bp); bp.connect(g); g.connect(audioMaster);
      osc.start(t0); osc.stop(t0 + dur + 0.015);
    });
  } catch (e) {}
}

function playImpactPunch({ fStart = 155, fEnd = 42, dur = 0.14, vol = 0.28, delay = 0 } = {}) {
  const ctx = ensureAudio(); if (!ctx) return;
  try {
    const t0 = ctx.currentTime + delay;
    const osc = ctx.createOscillator();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(fStart, t0);
    osc.frequency.exponentialRampToValueAtTime(Math.max(26, fEnd), t0 + dur);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(vol * presetGain(), t0 + 0.003);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(g); g.connect(audioMaster);
    osc.start(t0); osc.stop(t0 + dur + 0.02);
  } catch (e) {}
}

function playBellChime({ freq = 330, dur = 0.58, vol = 0.11, partials = [1, 2.0, 2.76, 4.07], delay = 0 } = {}) {
  const ctx = ensureAudio(); if (!ctx) return;
  try {
    const t0 = ctx.currentTime + delay;
    const p = presetPitch();
    partials.forEach((ratio, idx) => {
      const osc = ctx.createOscillator();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq * ratio * p, t0);
      const g = ctx.createGain();
      const v = (vol * presetGain()) / (idx === 0 ? 1 : idx === 1 ? 2.1 : idx === 2 ? 3.5 : 5.2);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(v, t0 + 0.004);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur * Math.pow(0.68, idx));
      osc.connect(g); g.connect(audioMaster);
      osc.start(t0); osc.stop(t0 + dur + 0.03);
    });
  } catch (e) {}
}

function playBrassSwell({ freq = 98, dur = 0.72, vol = 0.14, delay = 0 } = {}) {
  const ctx = ensureAudio(); if (!ctx) return;
  try {
    const t0 = ctx.currentTime + delay;
    [-4, 0, 5].forEach((detuneCents, idx) => {
      const osc = ctx.createOscillator();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(freq, t0);
      osc.detune.setValueAtTime(detuneCents, t0);
      const flt = ctx.createBiquadFilter();
      flt.type = 'lowpass';
      flt.Q.setValueAtTime(2.0, t0);
      flt.frequency.setValueAtTime(160, t0);
      flt.frequency.exponentialRampToValueAtTime(780, t0 + dur * 0.34);
      flt.frequency.exponentialRampToValueAtTime(210, t0 + dur);
      const g = ctx.createGain();
      const v = (vol * presetGain()) / (idx === 1 ? 2.2 : 3.4);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(v, t0 + dur * 0.22);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(flt); flt.connect(g); g.connect(audioMaster);
      osc.start(t0); osc.stop(t0 + dur + 0.03);
    });
  } catch (e) {}
}

const SFX_SLOTS = [
  { key: 'draw',    label: 'ドロー',       labName: 'カードをめくる',     labCat: '生活[3]', labUrl: 'https://soundeffect-lab.info/sound/various/various3.html', match: ['カードをめくる', 'card', 'draw', 'mekuru'] },
  { key: 'mana',    label: 'マナ配置',     labName: '将棋の駒を打つ',     labCat: '生活[3]', labUrl: 'https://soundeffect-lab.info/sound/various/various3.html', match: ['将棋', '碁石', 'shogi', 'go', 'mana', 'koma'] },
  { key: 'summon',  label: '召喚',         labName: 'カードを台の上に出す', labCat: '生活[3]', labUrl: 'https://soundeffect-lab.info/sound/various/various3.html', match: ['台の上に出す', 'カードを配る', 'summon', 'put', 'place'] },
  { key: 'spell',   label: '呪文・エリア', labName: '魔法陣を展開',       labCat: '戦闘[1]', labUrl: 'https://soundeffect-lab.info/sound/battle/',               match: ['魔法陣', '魔法', 'magic', 'spell'] },
  { key: 'attack',  label: '攻撃・戦闘',   labName: '剣で斬る2',         labCat: '戦闘[1]', labUrl: 'https://soundeffect-lab.info/sound/battle/',               match: ['剣で斬る', '刀で斬る', '打撃', 'パンチ', 'sword', 'slash', 'attack', 'hit'] },
  { key: 'destroy', label: 'ユニット破壊', labName: '石が砕ける',         labCat: '戦闘[1]', labUrl: 'https://soundeffect-lab.info/sound/battle/',               match: ['石が砕ける', 'ガラス', '崩れる', 'break', 'destroy', 'stone'] },
  { key: 'seal',    label: '封印破壊',     labName: '岩が真っ二つに割れる', labCat: '戦闘[1]', labUrl: 'https://soundeffect-lab.info/sound/battle/',               match: ['真っ二つ', '岩にヒビ', 'seal', 'rock', 'crack'] },
  { key: 'god',     label: 'ゴッド覚醒',   labName: '暗黒魔法',           labCat: '戦闘[1]', labUrl: 'https://soundeffect-lab.info/sound/battle/',               match: ['暗黒魔法', '地響き', 'ドラゴン', 'dark', 'god', 'awaken'] },
  { key: 'turn',    label: 'ターン開始',   labName: '鈴が鳴る',           labCat: '生活[3]', labUrl: 'https://soundeffect-lab.info/sound/various/various3.html', match: ['鈴が鳴る', '鈴', 'turn', 'bell', 'suzu'] },
  { key: 'win',     label: '勝利',         labName: '聖魔法',             labCat: '戦闘[1]', labUrl: 'https://soundeffect-lab.info/sound/battle/',               match: ['聖魔法', '柱時計', '勝利', 'win', 'holy', 'fanfare'] }
];
const customSfxMap = {}; // key -> { url, name }

function openSfxDb() {
  return new Promise((resolve, reject) => {
    try {
      const req = indexedDB.open('cthulhu_tcg_sfx_v1', 1);
      req.onupgradeneeded = () => {
        if (!req.result.objectStoreNames.contains('sounds')) req.result.createObjectStore('sounds', { keyPath: 'key' });
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    } catch (e) { reject(e); }
  });
}

async function loadCustomSfxFromDb() {
  try {
    const db = await openSfxDb();
    const tx = db.transaction('sounds', 'readonly');
    const req = tx.objectStore('sounds').getAll();
    req.onsuccess = () => {
      (req.result || []).forEach(rec => {
        if (rec && rec.key && rec.blob) {
          if (customSfxMap[rec.key]?.url) URL.revokeObjectURL(customSfxMap[rec.key].url);
          customSfxMap[rec.key] = { url: URL.createObjectURL(rec.blob), name: rec.name || 'custom.mp3' };
        }
      });
    };
  } catch (e) {}
}

async function saveCustomSfxFile(key, file) {
  if (!file) return;
  if (customSfxMap[key]?.url) URL.revokeObjectURL(customSfxMap[key].url);
  customSfxMap[key] = { url: URL.createObjectURL(file), name: file.name };
  try {
    const db = await openSfxDb();
    const tx = db.transaction('sounds', 'readwrite');
    tx.objectStore('sounds').put({ key, name: file.name, blob: file });
  } catch (e) {}
  renderSfxModal();
  playCustomOrSynth(key);
  showToast(`「${file.name}」を登録しました`);
}

async function clearCustomSfx(key) {
  if (customSfxMap[key]?.url) URL.revokeObjectURL(customSfxMap[key].url);
  delete customSfxMap[key];
  try {
    const db = await openSfxDb();
    const tx = db.transaction('sounds', 'readwrite');
    tx.objectStore('sounds').delete(key);
  } catch (e) {}
  renderSfxModal();
}

async function clearAllCustomSfx() {
  Object.keys(customSfxMap).forEach(k => { if (customSfxMap[k]?.url) URL.revokeObjectURL(customSfxMap[k].url); delete customSfxMap[k]; });
  try {
    const db = await openSfxDb();
    const tx = db.transaction('sounds', 'readwrite');
    tx.objectStore('sounds').clear();
  } catch (e) {}
  renderSfxModal();
  showToast('すべての効果音を内蔵SEに戻しました');
}

function playCustomSfx(key) {
  if (!soundEnabled || !customSfxMap[key]) return false;
  try {
    const a = new Audio(customSfxMap[key].url);
    a.volume = 0.78;
    a.play().catch(() => {});
    return true;
  } catch (e) { return false; }
}

function renderSfxModal() {
  const list = document.getElementById('sfx-slot-list');
  if (!list) return;
  const presets = [
    ['tabletop', '木駒・紙札（新標準）'],
    ['crisp',    'シャープTCG'],
    ['quiet',    '静穏クラシック']
  ];
  const presetBar = `<div class="rounded-lg border border-[#4c2f25] bg-[#120b09] px-3 py-2.5 mb-2 flex flex-wrap items-center justify-between gap-2">
    <span class="text-[11px] font-bold text-[#ece0cb]">内蔵SEパック</span>
    <div class="flex flex-wrap items-center gap-1.5">
      ${presets.map(([id, lbl]) => `<button data-sfx-preset="${id}" class="px-2.5 py-1 rounded text-[11px] font-semibold transition ${sfxPreset === id ? 'bg-[#c29642] text-[#120b07]' : 'bg-white/[0.05] hover:bg-white/[0.11] text-[#d6c6af] border border-[#5c3b2e]'}">${lbl}</button>`).join('')}
    </div>
  </div>`;

  const batchBox = `<div id="sfx-batch-drop" class="rounded-lg border border-dashed border-[#845f4d] bg-[#120b09] px-3 py-2.5 mb-2 flex flex-wrap items-center justify-between gap-2">
    <div class="text-[11px] text-[#d6c6af]">
      <span class="font-bold text-[#ece0cb]">効果音ラボMP3を一括登録（自動振り分け）</span>
      <div class="text-[10px] text-[#b5a289] mt-0.5">下の各「ラボで開く」からDLしたMP3をまとめてドロップまたは複数選択すると、ファイル名から自動で各スロットへ登録されます。</div>
    </div>
    <label class="px-2.5 py-1.5 rounded bg-[#c29642] hover:bg-[#d4a957] text-[11px] font-bold text-[#120b07] cursor-pointer shrink-0 transition">
      まとめて選択<input type="file" accept="audio/*" multiple id="sfx-batch-input" class="hidden" />
    </label>
  </div>`;

  list.innerHTML = batchBox + presetBar + SFX_SLOTS.map(s => {
    const cur = customSfxMap[s.key];
    return `<div data-sfx-drop="${s.key}" class="rounded-lg border border-[#4c2f25]/55 bg-[#1c1310] px-3 py-2 flex flex-wrap sm:flex-nowrap items-center justify-between gap-2 transition hover:border-[#c29642]/65">
      <div class="min-w-0 flex-1">
        <div class="flex items-center flex-wrap gap-1.5">
          <span class="font-bold text-[#ece0cb]">${s.label}</span>
          <span class="px-1.5 py-0.5 rounded bg-white/[0.06] text-[10px] text-[#e8c476] font-semibold">推奨: ${s.labName}</span>
          <a href="${s.labUrl}" target="_blank" rel="noopener noreferrer" class="text-[10px] text-[#a3bed4] hover:underline">効果音ラボ(${s.labCat})↗</a>
        </div>
        <div class="text-[11px] mt-0.5 truncate ${cur ? 'text-[#85d1b0] font-semibold' : 'text-[#b5a289]'}">
          ${cur ? '登録済：' + cur.name : '未差し替え（現在は内蔵SE再生中・MP3ドロップ可）'}
        </div>
      </div>
      <div class="flex items-center gap-1.5 shrink-0">
        <button data-sfx-test="${s.key}" class="px-2 py-1 rounded bg-white/[0.06] hover:bg-white/[0.12] border border-[#4c2f25] text-[11px] text-[#ece0cb] transition">試聴</button>
        <label class="px-2.5 py-1 rounded bg-[#c29642] hover:bg-[#d4a957] text-[11px] font-bold text-[#120b07] cursor-pointer transition">
          選択<input type="file" accept="audio/*" data-sfx-file="${s.key}" class="hidden" />
        </label>
        ${cur ? `<button data-sfx-reset="${s.key}" class="px-2 py-1 rounded bg-[#63161b] hover:bg-[#7d1b22] border border-[#c74a51]/60 text-[11px] text-[#f0959a] transition">戻す</button>` : ''}
      </div>
    </div>`;
  }).join('');

  async function handleBatchSfxFiles(files) {
    let matched = 0;
    for (const f of Array.from(files || [])) {
      const lower = (f.name || '').toLowerCase();
      const slot = SFX_SLOTS.find(s => s.match.some(m => lower.includes(m.toLowerCase())));
      if (slot) {
        await saveCustomSfxFile(slot.key, f);
        matched++;
      }
    }
    if (matched > 0) showToast(`効果音ラボMP3を ${matched} 件まとめて登録しました`);
    else showToast('ファイル名から一致するスロットが見つかりませんでした（各行に個別ドロップしてください）');
  }
  const batchInp = document.getElementById('sfx-batch-input');
  if (batchInp) batchInp.addEventListener('change', (e) => handleBatchSfxFiles(e.target.files));
  const batchDrop = document.getElementById('sfx-batch-drop');
  if (batchDrop) {
    batchDrop.addEventListener('dragover', (e) => { e.preventDefault(); batchDrop.classList.add('border-[#c29642]', 'bg-[#1c1310]'); });
    batchDrop.addEventListener('dragleave', () => { batchDrop.classList.remove('border-[#c29642]', 'bg-[#1c1310]'); });
    batchDrop.addEventListener('drop', (e) => { e.preventDefault(); batchDrop.classList.remove('border-[#c29642]', 'bg-[#1c1310]'); handleBatchSfxFiles(e.dataTransfer?.files); });
  }

  list.querySelectorAll('[data-sfx-preset]').forEach(b => b.addEventListener('click', () => {
    sfxPreset = b.dataset.sfxPreset;
    try { localStorage.setItem('cthulhu_tcg_sfx_preset_v2', sfxPreset); } catch (e) {}
    renderSfxModal();
    playCustomOrSynth('mana');
  }));
  list.querySelectorAll('[data-sfx-test]').forEach(b => b.addEventListener('click', () => playCustomOrSynth(b.dataset.sfxTest)));
  list.querySelectorAll('[data-sfx-file]').forEach(inp => inp.addEventListener('change', (e) => {
    const f = e.target.files?.[0];
    if (f) saveCustomSfxFile(inp.dataset.sfxFile, f);
  }));
  list.querySelectorAll('[data-sfx-reset]').forEach(b => b.addEventListener('click', () => clearCustomSfx(b.dataset.sfxReset)));
  list.querySelectorAll('[data-sfx-drop]').forEach(row => {
    row.addEventListener('dragover', (e) => { e.preventDefault(); row.classList.add('border-[#c29642]', 'bg-[#2b1c16]'); });
    row.addEventListener('dragleave', () => { row.classList.remove('border-[#c29642]', 'bg-[#2b1c16]'); });
    row.addEventListener('drop', (e) => {
      e.preventDefault();
      row.classList.remove('border-[#c29642]', 'bg-[#2b1c16]');
      const f = e.dataTransfer?.files?.[0];
      if (f) saveCustomSfxFile(row.dataset.sfxDrop, f);
    });
  });
}

function openSfxModal() {
  renderSfxModal();
  document.getElementById('modal-sfx-settings').classList.remove('hidden');
}

const SYNTH_SFX = {
  // Crisp sleeved card slide + paper flick
  draw: () => {
    playNoiseBurst({ buf: 'white', dur: 0.065, type: 'bandpass', fStart: 3200, fEnd: 5400, q: 1.5, vol: 0.16, attack: 0.004 });
    playNoiseBurst({ buf: 'white', dur: 0.022, type: 'highpass', fStart: 4200, fEnd: 2600, q: 0.9, vol: 0.10, attack: 0.002, delay: 0.036 });
  },
  // Tactile wooden shogi/go piece clack on board
  mana: () => {
    playWoodClack({ freq1: 760, freq2: 1640, dur: 0.038, vol: 0.24 });
    playNoiseBurst({ buf: 'white', dur: 0.018, type: 'bandpass', fStart: 2800, fEnd: 1400, q: 1.8, vol: 0.11, attack: 0.001 });
  },
  // Snappy card slap onto baize mat + solid weight
  summon: () => {
    playNoiseBurst({ buf: 'white', dur: 0.045, type: 'bandpass', fStart: 2400, fEnd: 850, q: 1.1, vol: 0.22, attack: 0.002 });
    playImpactPunch({ fStart: 165, fEnd: 58, dur: 0.11, vol: 0.25 });
    playWoodClack({ freq1: 520, freq2: 1180, dur: 0.045, vol: 0.14, delay: 0.008 });
  },
  // Parchment unfurl + clean arcane harmonic chime
  spell: () => {
    playNoiseBurst({ buf: 'pink', dur: 0.14, type: 'bandpass', fStart: 1200, fEnd: 3400, q: 1.6, vol: 0.11, attack: 0.018 });
    playBellChime({ freq: 440, dur: 0.42, vol: 0.08, partials: [1, 1.5, 2.0, 3.0], delay: 0.02 });
    playBellChime({ freq: 554.4, dur: 0.48, vol: 0.065, partials: [1, 1.5, 2.0], delay: 0.075 });
  },
  // Sharp slash whoosh -> punchy tabletop impact
  attack: () => {
    playNoiseBurst({ buf: 'white', dur: 0.075, type: 'bandpass', fStart: 4600, fEnd: 780, q: 1.3, vol: 0.20, attack: 0.004 });
    playImpactPunch({ fStart: 145, fEnd: 36, dur: 0.15, vol: 0.32, delay: 0.035 });
    playNoiseBurst({ buf: 'pink', dur: 0.085, type: 'lowpass', fStart: 1800, fEnd: 360, q: 0.9, vol: 0.22, attack: 0.002, delay: 0.035 });
  },
  // Crisp stone/shard shatter + hollow crumble
  destroy: () => {
    [0, 0.024, 0.052, 0.088].forEach((d, i) => {
      playWoodClack({ freq1: 1280 - i * 210, freq2: 2600 - i * 380, dur: 0.032, vol: 0.16 - i * 0.025, delay: d });
    });
    playNoiseBurst({ buf: 'white', dur: 0.12, type: 'bandpass', fStart: 2800, fEnd: 620, q: 1.1, vol: 0.16, attack: 0.003 });
    playImpactPunch({ fStart: 110, fEnd: 38, dur: 0.16, vol: 0.18, delay: 0.02 });
  },
  // Wax/stone seal fracture + resonant temple bell
  seal: () => {
    playWoodClack({ freq1: 980, freq2: 2350, dur: 0.035, vol: 0.24 });
    playImpactPunch({ fStart: 120, fEnd: 40, dur: 0.22, vol: 0.26, delay: 0.01 });
    playBellChime({ freq: 261.6, dur: 0.72, vol: 0.12, partials: [1, 2.0, 2.76, 4.07], delay: 0.02 });
  },
  // Deep eldritch brass horn + cathedral bell
  god: () => {
    playImpactPunch({ fStart: 88, fEnd: 30, dur: 0.45, vol: 0.30 });
    playBrassSwell({ freq: 82.4, dur: 0.82, vol: 0.16, delay: 0.02 });
    playBellChime({ freq: 164.8, dur: 0.85, vol: 0.10, partials: [1, 1.5, 2.0, 2.76], delay: 0.08 });
  },
  // Clean two-tone wooden/brass turn cue
  turn: () => {
    playWoodClack({ freq1: 660, freq2: 1320, dur: 0.035, vol: 0.14 });
    playBellChime({ freq: 392, dur: 0.26, vol: 0.06, partials: [1, 2.0], delay: 0.045 });
  },
  // Warm acoustic brass & chime victory cadence
  win: () => {
    [261.6, 329.6, 392.0, 523.3].forEach((f, i) => {
      playBellChime({ freq: f, dur: 0.58, vol: 0.085, partials: [1, 1.5, 2.0], delay: i * 0.10 });
    });
    playBrassSwell({ freq: 130.8, dur: 0.78, vol: 0.10, delay: 0.28 });
  }
};

function playCustomOrSynth(key) {
  if (playCustomSfx(key)) return;
  if (SYNTH_SFX[key]) SYNTH_SFX[key]();
}
const SFX = new Proxy({}, { get: (_, key) => () => playCustomOrSynth(String(key)) });

let cutinTimer = null;
function showCutin(title, sub = '', godId = '') {
  const layer = document.getElementById('cutin-layer');
  if (cutinTimer) clearTimeout(cutinTimer);
  layer.innerHTML = `<div class="cutin-banner px-7 py-3.5 rounded-lg border border-[#c29642]/65 bg-[#17100d]/95 shadow-2xl flex items-center gap-4 backdrop-blur-md">
    ${godId ? `<div class="w-11 h-11 rounded bg-[#120b09] border border-[#4c2f25]/60 flex items-center justify-center shrink-0">${godSigilSvg(godId, 32)}</div>` : ''}
    <div>
      <div class="font-serif-jp text-lg sm:text-xl font-bold text-[#ece0cb] tracking-widest">${title}</div>
      ${sub ? `<div class="text-xs text-[#c29642] mt-0.5">${sub}</div>` : ''}
    </div>
  </div>`;
  layer.classList.remove('hidden');
  cutinTimer = setTimeout(() => { layer.classList.add('hidden'); }, 1700);
}

let turnBannerTimer = null;
function showTurnBanner(turnNum, playerLabel, isMine, godId = '', extraNote = '') {
  const layer = document.getElementById('turn-banner-layer');
  if (!layer) return;
  if (turnBannerTimer) clearTimeout(turnBannerTimer);
  SFX.turn();
  const accentCol = isMine ? '#c29642' : '#9e1d24';
  const subText = isMine ? `あなたのターン${extraNote ? '　' + extraNote : ''}` : `${playerLabel} のターン${extraNote ? '　' + extraNote : ''}`;
  layer.innerHTML = `<div class="turn-banner-card px-10 py-5 rounded border bg-[#120b09]/95 shadow-2xl text-center backdrop-blur-md" style="border-color: ${accentCol}99; box-shadow: 0 24px 60px rgba(0,0,0,0.85), inset 0 0 40px ${accentCol}18;">
    <div class="flex items-center justify-center gap-3 mb-1.5">
      <span class="h-px w-10" style="background: linear-gradient(90deg, transparent, ${accentCol});"></span>
      ${godId ? `<span class="inline-flex items-center justify-center opacity-90">${godSigilSvg(godId, 20)}</span>` : '<span class="w-2 h-2 rotate-45 inline-block" style="background:' + accentCol + '"></span>'}
      <span class="h-px w-10" style="background: linear-gradient(90deg, ${accentCol}, transparent);"></span>
    </div>
    <div class="num text-3xl sm:text-4xl font-extrabold tracking-[0.22em]" style="color: #ece0cb;">TURN ${turnNum}</div>
    <div class="font-serif-jp text-sm sm:text-base font-bold mt-1.5 tracking-[0.12em]" style="color: ${accentCol};">${subText}</div>
  </div>`;
  layer.classList.remove('hidden');
  turnBannerTimer = setTimeout(() => { layer.classList.add('hidden'); }, 1520);
}
function clearTurnBanner() {
  if (turnBannerTimer) { clearTimeout(turnBannerTimer); turnBannerTimer = null; }
  const layer = document.getElementById('turn-banner-layer');
  if (layer) layer.classList.add('hidden');
}

function showFirstOrderBanner(firstPid, perspective = 0) {
  const layer = document.getElementById('turn-banner-layer');
  if (!layer || !G) return;
  if (turnBannerTimer) clearTimeout(turnBannerTimer);
  SFX.turn();
  const isFirst = firstPid === perspective;
  const firstPl = G.players[firstPid];
  const secondPl = G.players[1 - firstPid];
  const accentCol = isFirst ? '#e8c476' : '#85d1b0';
  const borderCol = isFirst ? '#c29642' : '#4f8f75';
  const ruleHint = isFirst
    ? (G.rules && G.rules.firstTurnDraw ? '先攻1Tドローあり ／ 先に展開できます' : '1ターン目ドローなし ／ 先に展開できます')
    : '1ターン目から2枚ドロー ／ 後攻特典「神託マナ +1」あり';
  layer.innerHTML = `<div class="turn-banner-card px-8 sm:px-12 py-5 rounded-lg border bg-[#120b09]/95 shadow-2xl text-center backdrop-blur-md max-w-[92vw]" style="border-color: ${borderCol}; box-shadow: 0 24px 60px rgba(0,0,0,0.88), inset 0 0 44px ${borderCol}24;">
    <div class="text-[10px] sm:text-[11px] font-bold tracking-[0.2em] text-[#b5a289] mb-1">先攻・後攻 ランダム抽選</div>
    <div class="font-serif-jp text-2xl sm:text-4xl font-extrabold tracking-[0.14em]" style="color: ${accentCol};">${isFirst ? 'あなたが 先攻' : 'あなたが 後攻'}</div>
    <div class="text-[11px] sm:text-xs font-semibold text-[#ece0cb] mt-2">${ruleHint}</div>
    <div class="mt-2.5 pt-2 border-t border-[#4c2f25] text-[10px] sm:text-[11px] text-[#d6c6af]">先攻：<b class="text-[#e8c476]">${firstPl.label}</b>　｜　後攻：<b class="text-[#85d1b0]">${secondPl.label}</b></div>
  </div>`;
  layer.classList.remove('hidden');
  turnBannerTimer = setTimeout(() => { layer.classList.add('hidden'); }, 1950);
}

// Sequential Effect Spotlight Queue (readable, never overwrites back-to-back effects)
const effectBannerQueue = [];
let effectBannerRunning = false;
let effectBannerTimer = null;

function clearEffectBanners() {
  effectBannerQueue.length = 0;
  effectBannerRunning = false;
  if (effectBannerTimer) { clearTimeout(effectBannerTimer); effectBannerTimer = null; }
  const layer = document.getElementById('effect-banner-layer');
  if (layer) layer.classList.add('hidden');
}

function queueEffectBanner({ tag = '効果発動', title = '', desc = '', tone = 'gold', actor = '', duration = 1850 } = {}) {
  if (!title && !desc) return;
  if (effectBannerQueue.length >= 6) effectBannerQueue.shift();
  effectBannerQueue.push({ tag, title, desc, tone, actor, duration: paceMs(duration) });
  if (!effectBannerRunning) flushEffectBannerQueue();
}

function flushEffectBannerQueue() {
  const layer = document.getElementById('effect-banner-layer');
  if (!layer || !effectBannerQueue.length) {
    effectBannerRunning = false;
    if (layer) layer.classList.add('hidden');
    return;
  }
  effectBannerRunning = true;
  const item = effectBannerQueue.shift();
  const palette = {
    gold:    { bar: '#c29642', tagBg: '#3d2b10', tagTx: '#f7e6bd', border: '#c29642' },
    crimson: { bar: '#9e1d24', tagBg: '#63161b', tagTx: '#fcebe8', border: '#c74a51' },
    violet:  { bar: '#8a546d', tagBg: '#331c29', tagTx: '#f0dce6', border: '#8a546d' },
    mana:    { bar: '#4f8f75', tagBg: '#192e26', tagTx: '#d6eee4', border: '#4f8f75' }
  }[item.tone] || { bar: '#c29642', tagBg: '#3d2b10', tagTx: '#f7e6bd', border: '#c29642' };

  layer.innerHTML = `<div class="fx-spotlight rounded border bg-[#17100d]/95 shadow-2xl overflow-hidden backdrop-blur-md flex" style="border-color: ${palette.border};">
    <div class="w-1.5 shrink-0" style="background: ${palette.bar};"></div>
    <div class="px-3.5 py-2.5 flex-1 min-w-0">
      <div class="flex items-center justify-between gap-2 mb-0.5">
        <span class="px-1.5 py-0.5 rounded text-[10px] font-bold tracking-wider" style="background: ${palette.tagBg}; color: ${palette.tagTx};">${item.tag}</span>
        ${item.actor ? `<span class="text-[10px] text-[#b5a289] font-semibold truncate">${item.actor}</span>` : ''}
      </div>
      ${item.title ? `<div class="font-serif-jp text-sm font-bold text-[#ece0cb] leading-snug truncate">${item.title}</div>` : ''}
      ${item.desc ? `<div class="text-[11px] text-[#d6c6af] leading-relaxed mt-0.5">${item.desc}</div>` : ''}
    </div>
  </div>`;
  layer.classList.remove('hidden');
  const hold = Math.max(900, item.duration || 1650);
  effectBannerTimer = setTimeout(() => {
    flushEffectBannerQueue();
  }, hold);
}

function showToast(msg, tone = 'info') {
  const box = document.getElementById('toast-box');
  const el = document.createElement('div');
  const cls = tone === 'warn' ? 'bg-[#291d0e]/95 border-[#c29642] text-[#f7e6bd]'
    : tone === 'danger' ? 'bg-[#2e0e11]/95 border-[#c74a51] text-[#fcebe8]'
    : 'bg-[#14241e]/95 border-[#4f8f75] text-[#e2f2eb]';
  el.className = `px-3 py-2 rounded-md border text-xs font-semibold shadow-xl ${cls}`;
  el.textContent = msg;
  box.appendChild(el);
  setTimeout(() => { el.remove(); }, 2800);
}

function godTheme(godId) {
  if (godId === 'S1-001') return { cls: 'border-[#4d8570] bg-[#120b09]', accent: 'text-[#7bc4a5]', tag: '第一弾・対ツァトゥグア有利' };
  if (godId === 'S1-002') return { cls: 'border-[#a68036] bg-[#120b09]', accent: 'text-[#e0b760]', tag: '第一弾・対クトゥルフ有利' };
  if (godId === 'S1-003') return { cls: 'border-[#8a546d] bg-[#120b09]', accent: 'text-[#cfa5ba]', tag: '第一弾・対ハスター有利' };
  if (godId === 'S2-001') return { cls: 'border-[#5a758a] bg-[#120b09]', accent: 'text-[#a3bed4]', tag: '第二弾・カウンター＆福音' };
  if (godId === 'S2-002') return { cls: 'border-[#5a8564] bg-[#120b09]', accent: 'text-[#92c99e]', tag: '第二弾・原初バニラ展開' };
  return { cls: 'border-[#9e1d24] bg-[#120b09]', accent: 'text-[#f0959a]', tag: '第二弾・開幕封印0変則' };
}

function typeVisual(t) {
  switch (t) {
    case '神話生物': return { badge: 'bg-[#192e26] text-[#9cd4bc] border-[#4d8570]' };
    case '探索者':   return { badge: 'bg-[#2a1d14] text-[#ebd8b3] border-[#8f6b3e]' };
    case '呪文':     return { badge: 'bg-[#421317] text-[#f5c7ca] border-[#9e2b33]' };
    case 'エリア':   return { badge: 'bg-[#1e262e] text-[#b4cde0] border-[#4f697d]' };
    case '魔法陣':   return { badge: 'bg-[#331c29] text-[#f0dce6] border-[#8a546d]' };
    case '儀式':     return { badge: 'bg-[#54151a] text-[#fcebe8] border-[#b5454d]' };
    case '印':       return { badge: 'bg-[#3d2b10] text-[#f7e6bd] border-[#a68036]' };
    default:         return { badge: 'bg-[#3d2b10] text-[#f7e6bd] border-[#c29642]' };
  }
}

// ---------------- Custom Deck Storage ----------------
function escHtml(s) {
  return String(s ?? '').replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
}
let builderHasUnsavedEdits = false;
let builderFilterUsableOnly = true;
let builderFilterInDeckOnly = false;
let builderListSort = 'cost';
let builderSavedPanelTab = 'saved';
let customDeck = {
  id: 'CUSTOM-1',
  name: 'カスタムデッキ',
  god_id: STARTER_DECKS[0].god_id,
  cards: STARTER_DECKS[0].cards.map(x => [...x])
};
try {
  const saved = localStorage.getItem('cthulhu_tcg_custom_deck_v12');
  if (saved) customDeck = JSON.parse(saved);
} catch (e) {}
function saveCustomDeck() {
  try { localStorage.setItem('cthulhu_tcg_custom_deck_v12', JSON.stringify(customDeck)); } catch (e) {}
}
const PRESET_CUSTOM_DECKS = [{"id": "PRESET-C-SANKYO", "name": "石眼と三兄弟・大団円", "god_id": "S1-001", "desc": "ガタノソア＆イソグサの石化ロックとゾス＝オムモグのユグ蘇生から、三兄弟・大団円・輪廻クティーラへ繋ぐ重厚コントロール。", "cards": [["S1-097", 4], ["S1-021", 3], ["S1-011", 4], ["S1-012", 3], ["S1-022", 3], ["S1-006", 3], ["S1-007", 4], ["S1-008", 4], ["S1-009", 3], ["S1-010", 3], ["S1-014", 2], ["S1-013", 2], ["S1-015", 1], ["S1-085", 2], ["S1-096", 3], ["S1-082", 2], ["S1-084", 2], ["S1-032", 2]]}, {"id": "PRESET-H-MEAD", "name": "黄金の蜂蜜酒ビヤーキー", "god_id": "S1-002", "desc": "蜂蜜酒の製法から黄金の蜂蜜酒で破壊耐性＆ビヤーキー蘇生を決め、光速ビヤーキーの恩恵デュオで一気に封印を割る高速コンボ。", "cards": [["S1-059", 4], ["S1-040", 3], ["S1-041", 3], ["S1-042", 2], ["S1-043", 4], ["S1-096", 3], ["S1-047", 3], ["S1-053", 4], ["S1-064", 3], ["S1-046", 2], ["S1-056", 3], ["S1-061", 4], ["S1-058", 4], ["S1-062", 4], ["S1-045", 2], ["S1-063", 2]]}, {"id": "PRESET-H-MASK", "name": "狂信いけにえ・黄衣の仮面", "god_id": "S1-002", "desc": "いけにえ＋狂信者の貫通速攻で序盤を押し込み、黄色フードの少年4段階と無名都市（贄マナ化）でフィニッシュする変則アグロ。", "cards": [["S1-087", 4], ["S1-049", 3], ["S1-085", 3], ["S1-086", 2], ["S1-043", 3], ["S1-088", 4], ["S1-089", 4], ["S1-050", 3], ["S1-047", 3], ["S1-093", 3], ["S1-039", 3], ["S1-042", 2], ["S1-034", 3], ["S1-051", 4], ["S1-055", 3], ["S1-052", 3]]}, {"id": "PRESET-T-GEKIRIN", "name": "逆鱗エイボン・地底の報復", "god_id": "S1-003", "desc": "ツァトゥグア像・魔導士エイボン・エイボンの書・暗闇のンカイで盤面を固め、逆鱗による全贄送り＋大量展開を狙うカウンター型。", "cards": [["S1-068", 4], ["S1-096", 4], ["S1-085", 2], ["S1-069", 3], ["S1-088", 3], ["S1-065", 3], ["S1-070", 3], ["S1-072", 3], ["S1-076", 4], ["S1-078", 3], ["S1-095", 2], ["S1-066", 2], ["S1-075", 3], ["S1-080", 2], ["S1-077", 3], ["S1-094", 2], ["S1-067", 2], ["S1-079", 2]]}];
let savedDecks = [];
try {
  const rawSavedList = localStorage.getItem('cthulhu_tcg_saved_decks_v13');
  if (rawSavedList) {
    const parsedList = JSON.parse(rawSavedList);
    if (Array.isArray(parsedList)) savedDecks = parsedList.filter(d => d && d.id && d.god_id && Array.isArray(d.cards));
  }
  const seeded = localStorage.getItem('cthulhu_tcg_presets_seeded_v13');
  if (!seeded) {
    PRESET_CUSTOM_DECKS.forEach(p => {
      if (!savedDecks.some(d => d.id === p.id)) savedDecks.push({ id: p.id, name: p.name, god_id: p.god_id, cards: p.cards.map(x => [...x]), updatedAt: Date.now() });
    });
    localStorage.setItem('cthulhu_tcg_saved_decks_v13', JSON.stringify(savedDecks));
    localStorage.setItem('cthulhu_tcg_presets_seeded_v13', '1');
  }
} catch (e) {
  savedDecks = PRESET_CUSTOM_DECKS.map(p => ({ id: p.id, name: p.name, god_id: p.god_id, cards: p.cards.map(x => [...x]), updatedAt: Date.now() }));
}
function persistSavedDecks() {
  try { localStorage.setItem('cthulhu_tcg_saved_decks_v13', JSON.stringify(savedDecks)); } catch (e) {}
}
function normalizeDeckCards(cards) {
  if (!Array.isArray(cards)) return [];
  return cards.filter(e => Array.isArray(e) && e[0] && Number(e[1]) > 0)
    .map(([cid, cnt]) => [String(cid), Number(cnt)])
    .sort((a, b) => a[0].localeCompare(b[0]));
}
function deckFingerprint(d) {
  return JSON.stringify({
    name: String(d?.name || '').trim(),
    god_id: String(d?.god_id || ''),
    cards: normalizeDeckCards(d?.cards || [])
  });
}
function getLinkedSavedDeck() {
  return savedDecks.find(d => d.id === customDeck.id) || null;
}
function isBuilderDirty() {
  const linked = getLinkedSavedDeck();
  if (linked) return deckFingerprint(customDeck) !== deckFingerprint(linked);
  return !!builderHasUnsavedEdits;
}
function makeDeckSlotId() {
  return 'DK-' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5);
}
function makeUniqueDeckName(baseName) {
  const raw = String(baseName || '新規デッキ').trim() || '新規デッキ';
  const stripped = raw.replace(/\s+\(\d+\)$/, '').trim() || raw;
  const used = new Set(savedDecks.map(d => d.name));
  if (!used.has(raw)) return raw.slice(0, 28);
  let n = 2;
  while (used.has(`${stripped} (${n})`.slice(0, 28))) n += 1;
  return `${stripped} (${n})`.slice(0, 28);
}
function encodeDeckCode(deckObj) {
  return btoa(unescape(encodeURIComponent(JSON.stringify(deckObj))));
}
function confirmUnsavedBuilderSwitch(onProceed) {
  if (!isBuilderDirty()) { onProceed(); return; }
  const curName = escHtml(customDeck.name || 'カスタムデッキ');
  openGenericModal(
    '未保存の変更があります',
    `<p class="text-xs text-[#d6c6af] leading-relaxed">編集中の <strong class="text-[#ece0cb]">${curName}</strong> に未保存の変更があります。切り替える前に保存しますか？</p>`,
    `<button id="btn-unsaved-cancel" type="button" class="px-3 py-1.5 rounded bg-white/[0.06] hover:bg-white/[0.12] border border-[#5c3b2e] text-xs font-semibold text-[#ece0cb]">キャンセル</button><button id="btn-unsaved-discard" type="button" class="px-3 py-1.5 rounded bg-[#421317] hover:bg-[#63161b] border border-[#9e2b33] text-xs font-bold text-[#f0959a]">保存せず切替</button><button id="btn-unsaved-save" type="button" class="px-3.5 py-1.5 rounded bg-[#c29642] hover:bg-[#d4a957] text-xs font-extrabold text-[#120b07]">保存して切替</button>`,
    { mandatory: false }
  );
  document.getElementById('btn-unsaved-cancel')?.addEventListener('click', closeGenericModal);
  document.getElementById('btn-unsaved-discard')?.addEventListener('click', () => {
    closeGenericModal();
    builderHasUnsavedEdits = false;
    onProceed();
  });
  document.getElementById('btn-unsaved-save')?.addEventListener('click', () => {
    saveCurrentDeckToSlot();
    closeGenericModal();
    onProceed();
  });
}
function saveCurrentDeckToSlot() {
  const nameInput = document.getElementById('builder-deck-name');
  const deckName = ((nameInput ? nameInput.value.trim() : '') || (customDeck.name || '').trim() || '無題のデッキ').slice(0, 28);
  customDeck.name = deckName;
  const total = customDeck.cards.reduce((s, [, n]) => s + n, 0);
  const idIdx = savedDecks.findIndex(d => d.id === customDeck.id);
  const nameIdx = savedDecks.findIndex(d => d.name === deckName);
  const targetIdx = idIdx !== -1 ? idIdx : nameIdx;
  const snapshot = {
    id: targetIdx !== -1 ? savedDecks[targetIdx].id : makeDeckSlotId(),
    name: deckName,
    god_id: customDeck.god_id,
    cards: customDeck.cards.map(x => [...x]),
    updatedAt: Date.now()
  };
  if (targetIdx !== -1) {
    savedDecks[targetIdx] = snapshot;
    showToast(`「${deckName}」を上書き保存しました（${total}枚）`);
  } else {
    savedDecks.unshift(snapshot);
    showToast(`「${deckName}」を新規保存しました（${total}枚）`);
  }
  customDeck.id = snapshot.id;
  builderHasUnsavedEdits = false;
  persistSavedDecks();
  saveCustomDeck();
  populateDeckSelects();
  renderBuilderDeckPane();
}
function saveCurrentDeckAsNew(explicitName = null) {
  if (typeof explicitName === 'string') {
    const base = explicitName.trim() || customDeck.name || 'カスタムデッキ';
    const deckName = makeUniqueDeckName(base);
    const total = customDeck.cards.reduce((s, [, n]) => s + n, 0);
    const snapshot = {
      id: makeDeckSlotId(),
      name: deckName,
      god_id: customDeck.god_id,
      cards: customDeck.cards.map(x => [...x]),
      updatedAt: Date.now()
    };
    savedDecks.unshift(snapshot);
    customDeck.id = snapshot.id;
    customDeck.name = deckName;
    builderHasUnsavedEdits = false;
    persistSavedDecks();
    saveCustomDeck();
    populateDeckSelects();
    renderBuilderDeckPane();
    showToast(`「${deckName}」を別名で保存しました（${total}枚）`);
    return snapshot;
  }
  const suggested = makeUniqueDeckName((document.getElementById('builder-deck-name')?.value || customDeck.name || 'カスタムデッキ').trim());
  openGenericModal(
    '別名で新規保存',
    `<div class="space-y-2 text-xs">
      <p class="text-[#d6c6af]">現在の編成を新しい保存スロットとして保存します。</p>
      <input id="save-as-deck-input" type="text" maxlength="28" value="${escHtml(suggested)}" aria-label="新しいデッキ名" class="w-full bg-[#120b09] border border-[#845f4d] rounded-lg px-3 py-2 text-xs text-[#ece0cb] focus:border-[#c29642]" />
    </div>`,
    `<button id="btn-save-as-cancel" type="button" class="px-3 py-1.5 rounded bg-white/[0.06] hover:bg-white/[0.12] border border-[#5c3b2e] text-xs font-semibold text-[#ece0cb]">キャンセル</button><button id="btn-save-as-confirm" type="button" class="px-3.5 py-1.5 rounded bg-[#c29642] hover:bg-[#d4a957] text-xs font-extrabold text-[#120b07]">別名で保存</button>`,
    { mandatory: false }
  );
  const inp = document.getElementById('save-as-deck-input');
  if (inp) { inp.focus(); inp.select(); }
  const commit = () => {
    const val = (document.getElementById('save-as-deck-input')?.value || '').trim();
    if (!val) { showToast('デッキ名を入力してください', 'warn'); return; }
    closeGenericModal();
    saveCurrentDeckAsNew(val);
  };
  document.getElementById('btn-save-as-cancel')?.addEventListener('click', closeGenericModal);
  document.getElementById('btn-save-as-confirm')?.addEventListener('click', commit);
  inp?.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); commit(); } });
}
function duplicateSavedDeckById(deckId) {
  const idx = savedDecks.findIndex(d => d.id === deckId);
  if (idx === -1) return null;
  const found = savedDecks[idx];
  const copy = {
    id: makeDeckSlotId(),
    name: makeUniqueDeckName(`${found.name} コピー`),
    god_id: found.god_id,
    cards: found.cards.map(x => [...x]),
    updatedAt: Date.now()
  };
  savedDecks.splice(idx + 1, 0, copy);
  persistSavedDecks();
  populateDeckSelects();
  renderSavedDecks();
  showToast(`「${copy.name}」を複製しました`);
  return copy;
}
function startNewEmptyDeck() {
  confirmUnsavedBuilderSwitch(() => {
    customDeck = {
      id: null,
      name: makeUniqueDeckName('新規デッキ'),
      god_id: customDeck.god_id || 'S1-001',
      cards: []
    };
    builderHasUnsavedEdits = false;
    saveCustomDeck();
    populateDeckSelects();
    renderBuilder();
    const dnEl = document.getElementById('builder-deck-name');
    if (dnEl) { dnEl.value = customDeck.name; dnEl.focus(); dnEl.select(); }
    showToast('新しい空デッキを作成しました', 'info');
  });
}
function loadSavedDeckById(deckId, { skipConfirm = false } = {}) {
  const found = savedDecks.find(d => d.id === deckId);
  if (!found) return;
  const doLoad = () => {
    customDeck = { id: found.id, name: found.name, god_id: found.god_id, cards: found.cards.map(x => [...x]) };
    builderHasUnsavedEdits = false;
    saveCustomDeck();
    const nameInput = document.getElementById('builder-deck-name');
    if (nameInput) nameInput.value = found.name;
    renderBuilder();
    showToast(`「${found.name}」を読み込みました`);
  };
  if (skipConfirm || found.id === customDeck.id && !isBuilderDirty()) doLoad();
  else confirmUnsavedBuilderSwitch(doLoad);
}
function deleteSavedDeckById(deckId) {
  const found = savedDecks.find(d => d.id === deckId);
  if (!found) return;
  const safeName = escHtml(found.name);
  openGenericModal(
    `保存済みデッキ「${found.name}」を削除しますか？`,
    `<p class="text-xs text-[#d6c6af] leading-relaxed">この操作は取り消せません。保存済みスロットから <strong class="text-[#ece0cb]">${safeName}</strong>（${found.cards.reduce((s, [, n]) => s + n, 0)}枚）を完全に削除します。</p>`,
    `<button id="btn-confirm-del-cancel" type="button" class="px-3 py-1.5 rounded bg-white/[0.06] hover:bg-white/[0.12] border border-[#5c3b2e] text-xs font-semibold text-[#ece0cb]">キャンセル</button><button id="btn-confirm-del-ok" type="button" class="px-3.5 py-1.5 rounded bg-[#9e1d24] hover:bg-[#b5252d] text-xs font-bold text-[#ece0cb]">デッキを削除</button>`,
    { mandatory: false }
  );
  document.getElementById('btn-confirm-del-cancel')?.addEventListener('click', closeGenericModal);
  document.getElementById('btn-confirm-del-ok')?.addEventListener('click', () => {
    savedDecks = savedDecks.filter(d => d.id !== deckId);
    if (customDeck.id === deckId) {
      customDeck.id = null;
      builderHasUnsavedEdits = true;
      saveCustomDeck();
    }
    persistSavedDecks();
    populateDeckSelects();
    renderBuilderDeckPane();
    closeGenericModal();
    showToast(`「${found.name}」を削除しました`, 'info');
  });
}
function setBuilderSavedTab(tab) {
  builderSavedPanelTab = tab === 'starters' ? 'starters' : 'saved';
  const savedPane = document.getElementById('saved-decks-saved-pane');
  const startPane = document.getElementById('saved-decks-starters-pane');
  const savedBtn = document.getElementById('btn-sd-tab-saved');
  const startBtn = document.getElementById('btn-sd-tab-starters');
  const isStarters = builderSavedPanelTab === 'starters';
  savedPane?.classList.toggle('hidden', isStarters);
  startPane?.classList.toggle('hidden', !isStarters);
  if (savedBtn) {
    savedBtn.setAttribute('aria-selected', isStarters ? 'false' : 'true');
    savedBtn.className = isStarters
      ? 'px-2 py-0.5 rounded text-[10px] font-semibold bg-[#120b09] border border-[#4c2f25] text-[#b5a289] hover:text-[#ece0cb] transition'
      : 'px-2 py-0.5 rounded text-[10px] font-bold bg-[#c29642]/20 border border-[#c29642]/70 text-[#f7e6bd] transition';
  }
  if (startBtn) {
    startBtn.setAttribute('aria-selected', isStarters ? 'true' : 'false');
    startBtn.className = isStarters
      ? 'px-2 py-0.5 rounded text-[10px] font-bold bg-[#c29642]/20 border border-[#c29642]/70 text-[#f7e6bd] transition'
      : 'px-2 py-0.5 rounded text-[10px] font-semibold bg-[#120b09] border border-[#4c2f25] text-[#b5a289] hover:text-[#ece0cb] transition';
  }
}
function exportAllSavedDecksJson() {
  if (!savedDecks.length) { showToast('書き出せる保存済みデッキがありません', 'warn'); return; }
  const payload = {
    type: 'cthulhu_tcg_saved_decks_backup',
    version: 1,
    exportedAt: new Date().toISOString(),
    decks: savedDecks
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url; a.download = 'cthulhu_tcg_decks_backup.json';
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  showToast(`保存済みデッキ${savedDecks.length}件をバックアップしました`);
}
function parseDeckBackupPayload(raw) {
  const text = (raw || '').trim();
  if (!text.startsWith('{')) return null;
  let obj = null;
  try { obj = JSON.parse(text); } catch (e) { return null; }
  if (!obj || obj.type !== 'cthulhu_tcg_saved_decks_backup' || !Array.isArray(obj.decks)) return null;
  const parsedDecks = [];
  for (const entry of obj.decks) {
    if (!entry || typeof entry !== 'object') continue;
    try {
      const p = parseDeckImportPayload(JSON.stringify(entry));
      parsedDecks.push({
        id: (typeof entry.id === 'string' && entry.id.trim()) ? entry.id.trim() : makeDeckSlotId(),
        name: p.name,
        god_id: p.god_id,
        cards: p.cards,
        updatedAt: Number(entry.updatedAt) || Date.now()
      });
    } catch (e) {}
  }
  return parsedDecks;
}
function renderSavedDecks() {
  const listEl = document.getElementById('saved-decks-list');
  const cntEl = document.getElementById('saved-decks-count');
  if (cntEl) cntEl.textContent = `${savedDecks.length}件`;
  if (!listEl) return;
  if (!savedDecks.length) {
    listEl.innerHTML = '<div class="text-[10px] text-[#b5a289] text-center py-2">デッキ名を入力して「保存」するとここに追加されます</div>';
    return;
  }
  listEl.innerHTML = savedDecks.map(d => {
    const tot = d.cards.reduce((s, [, n]) => s + n, 0);
    const isActive = d.id === customDeck.id;
    const okCls = tot === 50 ? 'text-[#85d1b0]' : 'text-[#e8c476]';
    const rowCls = isActive
      ? 'bg-[#241914] border-[#c29642]'
      : 'bg-[#120b09] border-[#4c2f25] hover:border-[#845f4d]';
    const safeId = escHtml(d.id);
    const safeName = escHtml(d.name);
    return `<div class="flex items-center gap-1 px-2 py-1 rounded border text-[11px] transition ${rowCls}">
      <button type="button" data-sd-load="${safeId}" class="min-w-0 flex-1 flex items-center gap-1.5 text-left" title="クリックして読み込み">
        <span class="shrink-0 flex items-center">${godSigilSvg(d.god_id, 14)}</span>
        <span class="min-w-0 flex-1 truncate text-[#ece0cb] font-semibold">${safeName}</span>
        ${isActive ? '<span class="shrink-0 px-1 py-0.5 rounded bg-[#c29642]/20 text-[#f7e6bd] text-[9px] font-bold">編集中</span>' : ''}
        <span class="shrink-0 font-mono text-[10px] tabular-nums ${okCls}">${tot === 50 ? '50枚' : `${tot}/50 途中`}</span>
      </button>
      <button type="button" data-sd-dup="${safeId}" aria-label="${safeName}を複製" class="shrink-0 px-1.5 py-0.5 rounded bg-[#1c1310] hover:bg-[#2a1d18] border border-[#5c3b2e] text-[10px] font-semibold text-[#d6c6af] transition">複製</button>
      <button type="button" data-sd-copy="${safeId}" aria-label="${safeName}のコードをコピー" class="shrink-0 px-1.5 py-0.5 rounded bg-[#1c1310] hover:bg-[#2a1d18] border border-[#5c3b2e] text-[10px] font-semibold text-[#e8c476] transition">コード</button>
      <button type="button" data-sd-del="${safeId}" aria-label="${safeName}を削除" class="shrink-0 px-1.5 py-0.5 rounded bg-[#421317] hover:bg-[#63161b] border border-[#9e2b33] text-[10px] font-bold text-[#f0959a] transition">削除</button>
    </div>`;
  }).join('');
  listEl.querySelectorAll('[data-sd-load]').forEach(b => b.addEventListener('click', () => loadSavedDeckById(b.dataset.sdLoad)));
  listEl.querySelectorAll('[data-sd-dup]').forEach(b => b.addEventListener('click', (e) => { e.stopPropagation(); duplicateSavedDeckById(b.dataset.sdDup); }));
  listEl.querySelectorAll('[data-sd-copy]').forEach(b => b.addEventListener('click', (e) => {
    e.stopPropagation();
    const found = savedDecks.find(d => d.id === b.dataset.sdCopy);
    if (found) copyText(encodeDeckCode({ name: found.name, god_id: found.god_id, cards: found.cards }), b);
  }));
  listEl.querySelectorAll('[data-sd-del]').forEach(b => b.addEventListener('click', (e) => { e.stopPropagation(); deleteSavedDeckById(b.dataset.sdDel); }));
}

// ---------------- P2P Online Networking (PeerJS) ----------------
let peer = null, conn = null, netRole = null, remoteMeta = null, currentRoomId = '', localReady = false, remoteReady = false;
let lobbyMode = 'cpu', p2pRoleTab = 'host';

function setLobbyMode(mode) {
  lobbyMode = mode === 'online' ? 'online' : 'cpu';
  const cpuBtn = document.getElementById('btn-lobby-mode-cpu');
  const onlBtn = document.getElementById('btn-lobby-mode-online');
  const cpuPanel = document.getElementById('lobby-panel-cpu');
  const onlPanel = document.getElementById('lobby-panel-online');
  const isOnl = lobbyMode === 'online';
  if (cpuBtn) {
    cpuBtn.setAttribute('aria-selected', isOnl ? 'false' : 'true');
    cpuBtn.className = isOnl
      ? 'px-3 py-2.5 rounded-md text-left transition text-[#d6c6af] hover:bg-white/[0.04]'
      : 'px-3 py-2.5 rounded-md text-left transition bg-[#c29642] text-[#120b07] shadow-sm';
  }
  const cpuSub = document.getElementById('lobby-cpu-tab-sub');
  if (cpuSub) cpuSub.className = isOnl ? 'text-[10px] text-[#b5a289] mt-0.5 truncate' : 'text-[10px] opacity-80 mt-0.5 truncate';
  if (onlBtn) {
    onlBtn.setAttribute('aria-selected', isOnl ? 'true' : 'false');
    onlBtn.className = isOnl
      ? 'px-3 py-2.5 rounded-md text-left transition bg-[#234d3e] text-[#f5ece2] border border-[#4f8f75]/60 shadow-sm'
      : 'px-3 py-2.5 rounded-md text-left transition text-[#d6c6af] hover:bg-white/[0.04]';
  }
  const onlSub = document.getElementById('lobby-online-tab-sub');
  if (onlSub) onlSub.className = isOnl ? 'text-[10px] text-[#d6eee4]/85 mt-0.5 truncate' : 'text-[10px] text-[#b5a289] mt-0.5 truncate';
  cpuPanel?.classList.toggle('hidden', isOnl);
  onlPanel?.classList.toggle('hidden', !isOnl);
  if (isOnl) updateP2pOnlineUI();
}

function setP2pRoleTab(role) {
  p2pRoleTab = role === 'guest' ? 'guest' : 'host';
  const hostBtn = document.getElementById('btn-p2p-role-host');
  const guestBtn = document.getElementById('btn-p2p-role-guest');
  const hostPane = document.getElementById('p2p-pane-host');
  const guestPane = document.getElementById('p2p-pane-guest');
  const isGuest = p2pRoleTab === 'guest';
  if (hostBtn) {
    hostBtn.setAttribute('aria-selected', isGuest ? 'false' : 'true');
    hostBtn.className = isGuest
      ? 'py-2 px-3 rounded-md text-xs font-semibold transition text-[#b5a289] hover:text-[#ece0cb] hover:bg-white/[0.04]'
      : 'py-2 px-3 rounded-md text-xs font-bold transition bg-[#9e1d24] text-[#f5ece2] shadow-sm';
  }
  if (guestBtn) {
    guestBtn.setAttribute('aria-selected', isGuest ? 'true' : 'false');
    guestBtn.className = isGuest
      ? 'py-2 px-3 rounded-md text-xs font-bold transition bg-[#234d3e] text-[#f5ece2] shadow-sm'
      : 'py-2 px-3 rounded-md text-xs font-semibold transition text-[#b5a289] hover:text-[#ece0cb] hover:bg-white/[0.04]';
  }
  hostPane?.classList.toggle('hidden', isGuest);
  guestPane?.classList.toggle('hidden', !isGuest);
}

function updateP2pStepPill(elId, num, label, state) {
  const el = document.getElementById(elId);
  if (!el) return;
  if (state === 'done') {
    el.className = 'rounded-lg border border-[#4f8f75] bg-[#14241e]/85 px-2 sm:px-3 py-2 flex items-center gap-1.5 font-bold text-[#85d1b0]';
    el.innerHTML = `<span class="w-4 h-4 rounded-full bg-[#234d3e] text-[#d6eee4] text-[10px] font-mono inline-flex items-center justify-center shrink-0">✓</span><span class="truncate">${label}</span>`;
  } else if (state === 'active') {
    el.className = 'rounded-lg border border-[#c29642] bg-[#c29642]/15 px-2 sm:px-3 py-2 flex items-center gap-1.5 font-bold text-[#e8c476]';
    el.innerHTML = `<span class="w-4 h-4 rounded-full bg-[#c29642] text-[#120b07] text-[10px] font-mono inline-flex items-center justify-center shrink-0">${num}</span><span class="truncate">${label}</span>`;
  } else {
    el.className = 'rounded-lg border border-[#4c2f25] bg-[#120b09] px-2 sm:px-3 py-2 flex items-center gap-1.5 font-semibold text-[#b5a289]';
    el.innerHTML = `<span class="w-4 h-4 rounded-full bg-[#241713] text-[#b5a289] text-[10px] font-mono inline-flex items-center justify-center shrink-0">${num}</span><span class="truncate">${label}</span>`;
  }
}

function updateP2pOnlineUI() {
  const isConnected = !!(conn && conn.open && remoteMeta);
  const isConnecting = !isConnected && !!(peer && currentRoomId);
  const deckSel = document.getElementById('p2p-deck');
  const myDeck = resolveDeckSpec(deckSel ? deckSel.value : 'starter:0');
  const myCnt = myDeck && Array.isArray(myDeck.cards) ? myDeck.cards.reduce((s, [, n]) => s + n, 0) : 0;
  const deckOk = myCnt === 50;

  updateP2pStepPill('p2p-step-1', '1', 'デッキ確認', deckOk ? 'done' : 'active');
  updateP2pStepPill('p2p-step-2', '2', '部屋作成 / 参加', isConnected ? 'done' : (deckOk ? 'active' : 'upcoming'));
  updateP2pStepPill('p2p-step-3', '3', '準備完了・開始', isConnected ? 'active' : 'upcoming');

  const tabDot = document.getElementById('lobby-online-tab-dot');
  const tabSub = document.getElementById('lobby-online-tab-sub');
  if (tabDot) {
    tabDot.className = isConnected ? 'w-2 h-2 rounded-full bg-[#6bb897] animate-pulse shrink-0'
      : isConnecting ? 'w-2 h-2 rounded-full bg-[#c29642] animate-pulse shrink-0'
      : 'w-2 h-2 rounded-full bg-[#7a6355] shrink-0';
  }
  if (tabSub) {
    tabSub.textContent = isConnected ? `接続済 · ${remoteMeta?.name || '相手'} (${currentRoomId})`
      : isConnecting ? (netRole === 'host' ? `待機中 · ${currentRoomId}` : `接続中 · ${currentRoomId}`)
      : 'ID / URLで友達と対戦';
  }

  document.getElementById('p2p-setup-panel')?.classList.toggle('hidden', isConnected);
  document.getElementById('p2p-connected-bar')?.classList.toggle('hidden', !isConnected);

  const hostWaiting = !isConnected && netRole === 'host' && !!currentRoomId;
  document.getElementById('btn-create-room')?.classList.toggle('hidden', hostWaiting);
  document.getElementById('host-room-box')?.classList.toggle('hidden', !hostWaiting);

  const guestConnecting = !isConnected && netRole === 'guest' && !!peer;
  document.getElementById('btn-cancel-join-room')?.classList.toggle('hidden', !guestConnecting);
  const joinBtn = document.getElementById('btn-join-room');
  if (joinBtn) joinBtn.disabled = guestConnecting;

  if (isConnected) {
    const myName = (document.getElementById('p2p-name')?.value || '').trim() || (netRole === 'host' ? 'ホスト' : 'ゲスト');
    const isHost = netRole === 'host';
    const roomBadge = document.getElementById('p2p-room-badge');
    const roleBadge = document.getElementById('p2p-role-badge');
    if (roomBadge) roomBadge.textContent = `ROOM: ${currentRoomId || '----'}`;
    if (roleBadge) roleBadge.textContent = isHost ? 'あなたはホスト' : 'あなたはゲスト';

    const selfRoleTag = document.getElementById('p2p-self-role-tag');
    const oppRoleTag = document.getElementById('p2p-opp-role-tag');
    if (selfRoleTag) selfRoleTag.textContent = isHost ? 'あなた（ホスト）' : 'あなた（ゲスト）';
    if (oppRoleTag) oppRoleTag.textContent = isHost ? '相手（ゲスト）' : '相手（ホスト）';

    const selfSig = document.getElementById('p2p-self-sigil');
    const oppSig = document.getElementById('p2p-opp-sigil');
    if (selfSig) selfSig.innerHTML = godSigilSvg(myDeck.god_id, 28);
    if (oppSig) oppSig.innerHTML = hiddenDeckSigilSvg(28);

    const selfNameEl = document.getElementById('p2p-self-name');
    const selfDeckEl = document.getElementById('p2p-self-deck-name');
    const oppNameEl = document.getElementById('p2p-opp-name');
    const oppDeckEl = document.getElementById('p2p-opp-deck-name');
    if (selfNameEl) selfNameEl.textContent = myName;
    if (selfDeckEl) selfDeckEl.textContent = myDeck.name || 'カスタムデッキ';
    if (oppNameEl) oppNameEl.textContent = remoteMeta.name || '対戦相手';
    if (oppDeckEl) oppDeckEl.textContent = 'デッキ非公開（対戦開始時に公開）';
  }

  updateP2pReadyUI();
}

function updateP2pReadyUI() {
  const selfB = document.getElementById('p2p-ready-self-badge');
  const oppB = document.getElementById('p2p-ready-opp-badge');
  const btnReady = document.getElementById('btn-p2p-ready');
  const btnStart = document.getElementById('btn-p2p-start');
  const txt = document.getElementById('p2p-connected-text');
  if (selfB) {
    selfB.textContent = localReady ? '準備完了 ✓' : '準備中';
    selfB.className = localReady
      ? 'px-2 py-0.5 rounded border border-[#4f8f75] bg-[#192e26] text-[#85d1b0] font-bold'
      : 'px-2 py-0.5 rounded border border-[#6b4535] bg-white/[0.06] text-[#d6c6af] font-bold';
  }
  if (oppB) {
    oppB.textContent = remoteReady ? '準備完了 ✓' : '準備中';
    oppB.className = remoteReady
      ? 'px-2 py-0.5 rounded border border-[#4f8f75] bg-[#192e26] text-[#85d1b0] font-bold'
      : 'px-2 py-0.5 rounded border border-[#6b4535] bg-white/[0.06] text-[#d6c6af] font-bold';
  }
  if (btnReady) {
    btnReady.textContent = localReady ? '準備を解除' : '準備完了にする';
    btnReady.className = localReady
      ? 'px-4 py-2 rounded-md bg-white/10 hover:bg-white/15 border border-[#4f8f75] text-[#d6eee4] text-xs font-bold transition'
      : 'px-4 py-2 rounded-md bg-[#234d3e] hover:bg-[#2d614e] text-[#ece0cb] text-xs font-bold transition';
  }
  const bothReady = !!(remoteMeta && localReady && remoteReady);
  const isHost = netRole === 'host';
  if (btnStart) {
    btnStart.disabled = !bothReady;
    btnStart.classList.remove('hidden');
    btnStart.textContent = bothReady ? (isHost ? '対戦を開始する' : '開始リクエストを送る') : '両者の準備待ち';
  }
  if (txt && remoteMeta) {
    if (bothReady) {
      txt.textContent = isHost
        ? '両者の準備が整いました！「対戦を開始する」を押してください'
        : '両者の準備が整いました！ホストの開始待ち（リクエスト送信可）';
    } else if (localReady && !remoteReady) {
      txt.textContent = `${remoteMeta.name} の準備完了を待っています…`;
    } else if (!localReady && remoteReady) {
      txt.textContent = `${remoteMeta.name} は準備完了です！「準備完了にする」を押してください`;
    } else {
      txt.textContent = '両者が「準備完了にする」を押すと対戦を開始できます';
    }
  }
}

function toggleP2pReady() {
  if (!conn || !conn.open || !remoteMeta) { showToast('対戦相手と接続されていません', 'warn'); return; }
  const myDeck = resolveDeckSpec(document.getElementById('p2p-deck').value);
  const myCnt = myDeck.cards.reduce((s, [, n]) => s + n, 0);
  if (!localReady && myCnt !== 50) { showToast(`使用デッキはちょうど50枚にしてください（現在${myCnt}枚）`, 'warn'); return; }
  localReady = !localReady;
  const myName = document.getElementById('p2p-name').value.trim() || (netRole === 'host' ? 'ホスト' : 'ゲスト');
  sendNet({ type: 'READY_STATE', ready: localReady, name: myName, deck: netRole === 'guest' ? myDeck : null });
  updateP2pOnlineUI();
  if (localReady && remoteReady) showToast(netRole === 'host' ? '両者が準備完了！「対戦を開始する」で開始できます' : '両者が準備完了！ホストの開始を待っています');
}

function setOnlineBadge(state, text) {
  ['online-status-text', 'online-status-text-m'].forEach(id => { const el = document.getElementById(id); if (el) el.textContent = text; });
  const cls = state === 'connected' ? 'w-1.5 h-1.5 rounded-full bg-[#6bb897] animate-pulse'
    : state === 'waiting' ? 'w-1.5 h-1.5 rounded-full bg-[#c29642] animate-pulse'
    : 'w-1.5 h-1.5 rounded-full bg-[#7a6355]';
  ['online-dot', 'online-dot-m'].forEach(id => { const el = document.getElementById(id); if (el) el.className = cls; });
}
function destroyPeer() {
  try { if (conn) conn.close(); } catch (e) {}
  try { if (peer) peer.destroy(); } catch (e) {}
  peer = null; conn = null; netRole = null; remoteMeta = null; currentRoomId = ''; localReady = false; remoteReady = false;
  const hostBox = document.getElementById('host-room-box');
  if (hostBox) hostBox.classList.add('hidden');
  const hostWait = document.getElementById('host-wait-msg');
  if (hostWait) hostWait.textContent = '相手の参加を待っています…';
  const joinMsg = document.getElementById('join-status-msg');
  if (joinMsg) joinMsg.textContent = 'ホストのIDまたは招待URLで接続します。';
  setOnlineBadge('off', 'オフライン');
  updateP2pOnlineUI();
}
function sendNet(payload) { if (conn && conn.open) { try { conn.send(payload); } catch (e) {} } }
function syncGameStateToPeer() {
  if (G && G.mode === 'online' && conn && conn.open) sendNet({ type: 'STATE_SYNC', state: G, uidSeq });
}

function bindPeerConn(c) {
  conn = c;
  conn.on('open', () => {
    localReady = false; remoteReady = false;
    setOnlineBadge('connected', `接続済 (${currentRoomId})`);
    const myName = document.getElementById('p2p-name').value.trim() || (netRole === 'host' ? 'ホスト' : 'ゲスト');
    sendNet({ type: 'HELLO', name: myName, deck: netRole === 'guest' ? resolveDeckSpec(document.getElementById('p2p-deck').value) : null, ready: false });
    updateP2pOnlineUI();
    showToast('対戦相手と接続しました！');
  });
  conn.on('data', (msg) => {
    if (!msg || typeof msg !== 'object') return;
    if (msg.type === 'HELLO') {
      remoteMeta = { name: msg.name, deck: msg.deck || null };
      remoteReady = !!msg.ready;
      updateP2pOnlineUI();
    } else if (msg.type === 'READY_STATE') {
      if (remoteMeta) {
        if (msg.name) remoteMeta.name = msg.name;
        if (msg.deck) remoteMeta.deck = msg.deck;
      } else {
        remoteMeta = { name: msg.name || '相手', deck: msg.deck || null };
      }
      remoteReady = !!msg.ready;
      updateP2pOnlineUI();
      if (remoteReady) showToast(`${remoteMeta?.name || '相手'} が準備完了しました！`);
      else showToast(`${remoteMeta?.name || '相手'} が準備を解除しました`, 'warn');
    } else if (msg.type === 'START_REQ') {
      if (netRole === 'host' && localReady && remoteReady) startOnlineMatch();
    } else if (msg.type === 'MATCH_LEAVE') {
      localReady = false; remoteReady = false;
      abortActiveMatchAndReturnToLobby({ lobbyMode: 'online' });
      updateP2pOnlineUI();
      showToast(`${msg.sender || remoteMeta?.name || '相手'} が対戦を終了してロビーへ戻りました`, 'warn');
    } else if (msg.type === 'MULLIGAN_DONE') {
      if (!G || !G.players || !G.players[msg.pid]) return;
      G.players[msg.pid].hand = Array.isArray(msg.hand) ? msg.hand : G.players[msg.pid].hand;
      G.players[msg.pid].deck = Array.isArray(msg.deck) ? msg.deck : G.players[msg.pid].deck;
      if (!Array.isArray(G.mulliganDone)) G.mulliganDone = [true, true];
      G.mulliganDone[msg.pid] = true;
      addLog(`${G.players[msg.pid].label}が初期マリガンを完了${msg.swapped > 0 ? `（${msg.swapped}枚引き直し）` : '（キープ）'}`, 'info');
      renderAll();
      if (G.mulliganDone[0] && G.mulliganDone[1]) showToast('両者のマリガンが完了しました！対戦開始！', 'info');
      else showToast(`${G.players[msg.pid].label}のマリガンが完了しました`, 'info');
    } else if (msg.type === 'STATE_SYNC') {
      const prevTurn = G ? G.turn : 0;
      const isNewMatch = !G || (msg.state.matchNonce && G.matchNonce !== msg.state.matchNonce) || (!msg.state.matchNonce && prevTurn === 0 && msg.state.turn === 1);
      matchSessionId++;
      hasActiveMatch = true;
      if (isNewMatch) {
        document.getElementById('modal-victory')?.classList.add('hidden');
        closeGenericModal();
        pendingModalQueue = [];
        activeBoardTarget = null;
      }
      G = msg.state; uidSeq = msg.uidSeq || uidSeq;
      G.perspective = (netRole === 'host') ? 0 : 1;
      if (!Array.isArray(G.remotePendingModals)) G.remotePendingModals = [];
      if (G.remotePendingModals.length > 0) {
        const mine = [], rest = [];
        for (const t of G.remotePendingModals) { if (t.pid === G.perspective) mine.push(t); else rest.push(t); }
        if (mine.length > 0) { G.remotePendingModals = rest; pendingModalQueue.push(...mine); }
      }
      selectedAttackerUid = null; selectedHandIdx = null;
      switchTab('duel'); renderAll();
      if (isNewMatch && G.winner === null) {
        showFirstOrderBanner(G.firstPid, G.perspective);
        if (G.rules && G.rules.mulligan && Array.isArray(G.mulliganDone) && !G.mulliganDone[G.perspective]) {
          pendingModalQueue.unshift({ type: 'mulligan_prompt', pid: G.perspective });
          scheduleMatchTimer(() => processModalQueue(), 1950);
        } else if (pendingModalQueue.length > 0) {
          scheduleMatchTimer(() => processModalQueue(), 1950);
        }
      } else {
        if (G.turn !== prevTurn && G.winner === null) {
          const ap = G.players[G.active];
          showTurnBanner(G.turn, ap.label, G.active === G.perspective, ap.godId, G.turn === 1 ? '（先攻・ドローなし）' : '');
        }
        if (G.winner !== null) showVictoryModal();
        processModalQueue();
      }
    } else if (msg.type === 'CHAT') {
      addLog(`💬 ${msg.sender}: ${msg.text}`, 'accent'); renderAll();
    } else if (msg.type === 'REMATCH_REQ') {
      showToast('相手が再戦をリクエストしました！');
      if (netRole === 'host') startOnlineMatch(true);
    }
  });
  conn.on('close', () => {
    localReady = false; remoteReady = false; remoteMeta = null; conn = null;
    updateP2pOnlineUI();
    setOnlineBadge('off', '切断');
    showToast('相手との接続が切れました', 'danger');
  });
  conn.on('error', () => showToast('通信エラーが発生しました', 'danger'));
}

const PEER_ROOM_PREFIX = 'CTH-';
function normalizeRoomCode(raw) {
  const half = String(raw || '').replace(/[０-９Ａ-Ｚａ-ｚ－]/g, ch => String.fromCharCode(ch.charCodeAt(0) - 0xFEE0));
  const cleaned = half.trim().toUpperCase().replace(/^CTH[-\s]?/, '').replace(/[\s#-]/g, '');
  return /^\d{4}$/.test(cleaned) ? cleaned : '';
}
function toPeerRoomId(code) {
  return `${PEER_ROOM_PREFIX}${code}`;
}

function createOnlineRoom(retryCount = 0) {
  if (typeof Peer === 'undefined') { showToast('P2P接続が利用できない環境です。CPU練習戦をお試しください', 'warn'); return; }
  destroyPeer();
  setLobbyMode('online');
  setP2pRoleTab('host');
  netRole = 'host';
  currentRoomId = String(Math.floor(1000 + Math.random() * 9000));
  setOnlineBadge('waiting', `待機中 (${currentRoomId})`);
  document.getElementById('host-room-id').textContent = currentRoomId;
  document.getElementById('host-wait-msg').textContent = 'シグナリングサーバーへ接続中...';
  updateP2pOnlineUI();
  try {
    peer = new Peer(toPeerRoomId(currentRoomId), { debug: 0 });
    peer.on('open', () => {
      document.getElementById('host-wait-msg').textContent = 'ルーム開設完了！IDまたはURLを共有して相手の参加を待ってください。';
      showToast(`ルーム ${currentRoomId} を作成しました！`);
      updateP2pOnlineUI();
    });
    peer.on('connection', bindPeerConn);
    peer.on('error', (err) => {
      if (err && err.type === 'unavailable-id' && retryCount < 3) {
        createOnlineRoom(retryCount + 1);
        return;
      }
      document.getElementById('host-wait-msg').textContent = 'この環境ではP2P接続が制限されています。HTMLをPCやスマホのブラウザで直接開いて接続してください。';
      setOnlineBadge('off', 'P2P制限環境');
      updateP2pOnlineUI();
    });
  } catch (e) { showToast('P2P接続が利用できない環境です。CPU練習戦をお試しください', 'warn'); }
}

function joinOnlineRoom(roomIdRaw) {
  const rid = normalizeRoomCode(roomIdRaw);
  if (!rid) { showToast('4桁の数字でルームIDを入力してください（例: 4829）', 'warn'); return; }
  if (typeof Peer === 'undefined') { showToast('P2P接続が利用できない環境です。CPU練習戦をお試しください', 'warn'); return; }
  const inp = document.getElementById('join-room-input');
  if (inp) inp.value = rid;
  destroyPeer();
  setLobbyMode('online');
  setP2pRoleTab('guest');
  netRole = 'guest'; currentRoomId = rid;
  setOnlineBadge('waiting', `接続中 (${rid})`);
  document.getElementById('join-status-msg').textContent = `${rid} へ接続しています...`;
  updateP2pOnlineUI();
  try {
    peer = new Peer(undefined, { debug: 0 });
    peer.on('open', () => bindPeerConn(peer.connect(toPeerRoomId(rid), { reliable: true })));
    peer.on('error', () => {
      document.getElementById('join-status-msg').textContent = '接続できませんでした。ルームIDと通信環境を確認してください。';
      setOnlineBadge('off', '接続失敗');
      updateP2pOnlineUI();
    });
  } catch (e) { showToast('接続に失敗しました', 'warn'); }
}

function startOnlineMatch(forceRematch = false) {
  if (!remoteMeta) return;
  if (!forceRematch && !(localReady && remoteReady)) {
    showToast('両者が「準備完了にする」を押してから開始してください', 'warn');
    return;
  }
  if (netRole !== 'host') {
    sendNet({ type: 'START_REQ' });
    showToast('対戦開始をリクエストしました...');
    return;
  }
  localReady = false; remoteReady = false;
  updateP2pOnlineUI();
  initGame('online', resolveDeckSpec(document.getElementById('p2p-deck').value), remoteMeta.deck, document.getElementById('p2p-name').value.trim() || 'ホスト', remoteMeta.name, false);
  G.perspective = 0; switchTab('duel'); syncGameStateToPeer(); renderAll();
}

// ---------------- Game Engine ----------------
let uidSeq = 1, G = null, hasActiveMatch = false, matchSessionId = 0, lastMatchConfig = null, selectedAttackerUid = null, selectedHandIdx = null, pendingModalQueue = [], cpuBusy = false, cpuTurnCtx = null, activeBoardTarget = null, hoverInspTimer = null, pinnedInspect = false;

function scheduleMatchTimer(fn, delay) {
  const sid = matchSessionId;
  return setTimeout(() => {
    if (sid !== matchSessionId || !G) return;
    fn();
  }, delay);
}

function abortActiveMatchAndReturnToLobby({ notifyPeer = false, senderName = '', lobbyMode: targetLobbyMode = null } = {}) {
  matchSessionId++;
  if (notifyPeer && conn && conn.open) {
    sendNet({ type: 'MATCH_LEAVE', sender: senderName || (document.getElementById('p2p-name')?.value || '').trim() || '相手' });
    localReady = false; remoteReady = false;
  }
  hasActiveMatch = false;
  G = null;
  cpuBusy = false;
  cpuTurnCtx = null;
  pendingModalQueue = [];
  activeBoardTarget = null;
  selectedAttackerUid = null;
  selectedHandIdx = null;
  document.getElementById('modal-leave-duel')?.classList.add('hidden');
  document.getElementById('modal-victory')?.classList.add('hidden');
  document.getElementById('modal-duel-rules')?.classList.add('hidden');
  document.getElementById('log-drawer')?.classList.add('hidden');
  closeGenericModal();
  hideFloatingInspector(true);
  clearEffectBanners();
  clearTurnBanner();
  if (cutinTimer) { clearTimeout(cutinTimer); cutinTimer = null; }
  document.getElementById('cutin-layer')?.classList.add('hidden');
  if (targetLobbyMode) setLobbyMode(targetLobbyMode);
  updateP2pOnlineUI();
  switchTab('lobby');
}

function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
function getSelectedRules() {
  return {
    drawPerTurn: 2,
    initHand: 5,
    firstTurnDraw: false,
    autoMana: false,
    handCap: 5,
    p2Coin: true,
    mulligan: true,
    freeSummonEnkei: false
  };
}
function formatRulesSummary(r) {
  if (!r) return '__APP_VERSION__';
  const tags = [];
  tags.push(`__APP_VERSION__(${r.drawPerTurn}ドロー/上限${r.handCap || 5})`);
  if (r.initHand > 5) tags.push(`初期${r.initHand}枚`);
  if (r.firstTurnDraw) tags.push('先攻1Tドロー');
  if (r.autoMana) tags.push('自動マナ');
  return tags.join(' · ');
}
function turnDrawAmount(p) {
  const base = (G && G.rules && G.rules.drawPerTurn) ? G.rules.drawPerTurn : 1;
  const areaBonus = (G.area && G.area.owner === p.pid && G.area.cid === 'S1-045') ? 1 : 0;
  return base + areaBonus;
}
function applyAutoMana(p) {
  if (!G || !G.rules || !G.rules.autoMana) return;
  if (p.deck.length > 0) {
    p.matReady.push(p.deck.pop());
    G.matPlaced = true;
    addLog(`【自動マナ】${p.label}の山札上からマナ+1（マナ ${p.matReady.length}）`, 'info');
  }
}

function makePlayer(pid, label, deckSpec, initHand = 5) {
  let deck = [];
  deckSpec.cards.forEach(([cid, cnt]) => { for (let i = 0; i < cnt; i++) deck.push(cid); });
  deck = shuffle(deck);
  const seals = deck.splice(0, 6), hand = deck.splice(0, initHand);
  return { pid, label, deckName: deckSpec.name, godId: deckSpec.god_id, deck, seals, hand, matReady: [], matTapped: [], altar: [], magicCircles: [], rituals: [], signs: [], freeSigns: [], grave: [], exile: [], hasturTriggered: false, tsathUpgraded: false, daolothTriggered: false, usedDaoCounterTurn: 0, usedDaoMadnessTurn: 0, usedUbboTurn: 0, usedNyarActTurn: 0, cantSummonTurn: 0, noFreeSummonTurn: 0, onlyFreeAttackTurn: 0, rlyehBookActive: false, s2040Turn: 0, extraTurns: 0, coinAvail: pid === 1, honeyMeadFetched: false, noLoseUntilTurn: 0, pendingLoseReason: '', s009UsedTurn: 0, s079Toggle: false, nextMythosCreateMod: null, endTurnDiscardCount: 0, lanternLockedCosts: [], sealsLostSinceLastTurnEnd: 0, s2011PlayedTurn: 0, s2062PlayedTurn: 0, s2069UsedTurn: 0, s2173PromptedTurn: 0, nextTurnExtraDraw: 0, nextUnitCostDiscount: 0, tunnelStoredHand: null };
}
function makeUnit(cid, owner, freeSummon = false) {
  const c = CARD_MAP[cid];
  const freeEnkei = freeSummon && (!G || !G.rules || G.rules.freeSummonEnkei !== false);
  return { uid: uidSeq++, cid, owner, originalOwner: owner, freeSummon, silenced: false, summonedThisTurn: true, attacked: false, extraAttacks: 0, stunned: false, atkMod: 0, tempAtkMod: 0, tempAtkUntilTurn: 0, immuneAtkDown: c.text.includes('免疫：ATKダウン'), immuneStun: c.text.includes('免疫：硬直'), immuneGodEffect: cid === 'S1-094', immuneOwnGodDebuff: c.text.includes('免疫：自身のゴッドによるデバフ'), immuneOwnBuff: cid === 'S1-094', hasEverAttacked: false, lanternLockedUntilTurn: 0, s2033ShieldUsed: false, extraGuardian: false, extraDuo: false, extraEnkei: freeEnkei, extraShukufuku: false, extraDeathlink: false, extraPierce: false, indestructibleUntilTurn: 0, ridingUnder: null, possessingUnder: null, isDetached: false, detachedTurn: 0, s2153Unlocked: false, s2151Used: false, revealed: false };
}

function initGame(mode, p1Spec, p2Spec, p1Name = 'プレイヤー1', p2Name = 'プレイヤー2', privacyCurtain = true, silent = false, rulesOverride = null) {
  matchSessionId++;
  hasActiveMatch = !silent;
  uidSeq = 1; selectedAttackerUid = null; selectedHandIdx = null; pendingModalQueue = []; cpuBusy = false; cpuTurnCtx = null; activeBoardTarget = null;
  const rules = rulesOverride || getSelectedRules();
  lastMatchConfig = { mode, p1Spec, p2Spec, p1Name, p2Name, privacyCurtain, rules };
  const firstPid = (!silent && (mode === 'cpu' || mode === 'online')) ? (Math.random() < 0.5 ? 0 : 1) : 0;
  const pls = [makePlayer(0, p1Name, p1Spec, rules.initHand), makePlayer(1, p2Name, p2Spec, rules.initHand)];
  pls[0].coinAvail = (firstPid !== 0);
  pls[1].coinAvail = (firstPid !== 1);
  const matchNonce = Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 7);
  G = {
    mode, privacyCurtain, rules, matchNonce,
    mulliganDone: (mode === 'online' && rules.mulligan) ? [false, false] : [true, true],
    turn: 1, active: firstPid, firstPid, perspective: 0, matPlaced: false, actedMain: false, forceEndTurn: false, area: null, winner: null, winReason: '', logs: [], remotePendingModals: [], noSealBreakTurns: [],
    players: pls
  };
  const firstPl = G.players[firstPid];
  document.getElementById('modal-victory').classList.add('hidden');
  if (mode === 'online') {
    addLog(`対戦開始！ ${p1Name} vs ${p2Name}`, 'system');
  } else {
    addLog(`対戦開始！ ${p1Name}（${p1Spec.name}） vs ${p2Name}`, 'system');
  }
  addLog(`先攻・後攻抽選：${firstPl.label}が先攻！`, 'accent');
  const rSum = formatRulesSummary(rules);
  if (rSum) addLog(`適用ルール：${rSum}`, 'accent');
  if (rules.firstTurnDraw) {
    drawCards(firstPl, 1);
    addLog(`ターン1：${firstPl.label}の先攻（先攻1Tドローあり）`, 'system');
  } else {
    addLog(`ターン1：${firstPl.label}の先攻（1ターン目はドローなし）`, 'system');
  }
  applyAutoMana(firstPl);
  for (const pl of G.players) {
    if (pl.godId === 'S2-003' && pl.seals.length > 0) {
      const opened = pl.seals.splice(0);
      const kaihouCands = opened.filter(cid => (CARD_MAP[cid].kw || []).includes('解放') || cid === 'S2-183');
      pl.grave.push(...opened);
      addLog(`【G・ニャルラトホテプ開幕】${pl.label}の封印6枚がすべて外れ贄に置かれた（解放最大1枚発動可）！`, 'danger');
      if (kaihouCands.length > 0) {
        const oppPl = G.players[1 - pl.pid];
        const isAuto = isAutoActor(pl);
        if (isAuto) {
          const validCands = kaihouCands.filter(cid => canTriggerKaihou(pl, oppPl, cid));
          if (validCands.length > 0) {
            const scored = [...validCands].sort((a, b) => {
              const ua = ['神話生物', '探索者'].includes(CARD_MAP[a].type) ? 1 : 0;
              const ub = ['神話生物', '探索者'].includes(CARD_MAP[b].type) ? 1 : 0;
              if (ua !== ub) return ub - ua;
              const sa = (CARD_MAP[a].atk || 0) + (a === 'S2-157' ? 120 : a === 'S2-159' ? 80 : 0);
              const sb = (CARD_MAP[b].atk || 0) + (b === 'S2-157' ? 120 : b === 'S2-159' ? 80 : 0);
              return sb - sa;
            });
            const pick = scored[0];
            const gi = pl.grave.lastIndexOf(pick);
            if (gi !== -1) pl.grave.splice(gi, 1);
            executeKaihouCard(pl, oppPl, pick);
          }
        } else if (!silent) {
          pendingModalQueue.push({ type: 'nyar_opening_kaihou', pid: pl.pid, cands: kaihouCands });
        }
      }
    }
  }
  inspectCard(G.players[0].godId);
  clearEffectBanners();
  renderAll();
  if (!silent) {
    showFirstOrderBanner(firstPid, G.perspective);
    if (rules.mulligan && (mode === 'cpu' || mode === 'online')) {
      pendingModalQueue.push({ type: 'mulligan_prompt', pid: G.perspective });
      scheduleMatchTimer(() => processModalQueue(), 1950);
    } else if (pendingModalQueue.length > 0) {
      scheduleMatchTimer(() => processModalQueue(), 1950);
    } else if (mode === 'cpu' && firstPid === 1) {
      scheduleMatchTimer(runCpuTurn, paceMs(2050));
    }
  }
}

function addLog(msg, kind = 'info') { if (!G) return; G.logs.unshift({ turn: G.turn, msg, kind }); if (G.logs.length > 120) G.logs.pop(); }
function isUndergroundTunnelActive() {
  return !!(G && G.area && G.area.cid === 'S2-152');
}
function graveCount(p) {
  return isUndergroundTunnelActive() ? 0 : (p ? p.grave.length : 0);
}
function activateUndergroundTunnel() {
  for (const pl of G.players) {
    if (!Array.isArray(pl.tunnelStoredHand)) {
      pl.tunnelStoredHand = pl.hand;
      pl.hand = pl.grave;
      pl.grave = [];
    }
  }
}
function deactivateUndergroundTunnel() {
  for (const pl of G.players) {
    if (Array.isArray(pl.tunnelStoredHand)) {
      pl.grave.push(...pl.hand);
      pl.hand = pl.tunnelStoredHand;
      pl.tunnelStoredHand = null;
    }
  }
}
function destroyCurrentArea(sendToGrave = true) {
  if (!G || !G.area) return;
  const prev = G.area;
  G.area = null;
  if (prev.cid === 'S2-152') deactivateUndergroundTunnel();
  if (sendToGrave) G.players[prev.owner].grave.push(prev.cid);
}
function countSacrificeCircles(p) {
  return p ? p.magicCircles.filter(m => CARD_MAP[m]?.name.includes('いけにえ')).length : 0;
}
function destroySacrificeCircles(p, n) {
  let removed = 0;
  for (let i = p.magicCircles.length - 1; i >= 0 && removed < n; i--) {
    if (CARD_MAP[p.magicCircles[i]]?.name.includes('いけにえ')) {
      p.grave.push(p.magicCircles.splice(i, 1)[0]);
      removed++;
    }
  }
  return removed;
}
function getNiekuraiOptions(p) {
  if (!p) return [];
  const sc = countSacrificeCircles(p);
  const opts = [];
  for (const u of p.altar) {
    if (u.silenced || u.stunned || isLanternLocked(u)) continue;
    if (u.cid === 'S2-153' && !u.s2153Unlocked && sc >= 1) opts.push({ unit: u, cost: 1, label: '贄喰らい1：攻撃・封印外し不可を解除' });
    if (u.cid === 'S2-151' && !u.s2151Used && sc >= 2) opts.push({ unit: u, cost: 2, label: '贄喰らい2：相手のゴッドの封印を1枚外す' });
  }
  return opts;
}
function executeNiekurai(p, u) {
  if (!p || !u || !p.altar.includes(u) || u.silenced || u.stunned || isLanternLocked(u)) return false;
  if (u.cid === 'S2-153' && !u.s2153Unlocked && countSacrificeCircles(p) >= 1) {
    destroySacrificeCircles(p, 1);
    u.s2153Unlocked = true;
    addLog(`【贄喰らい1】グール：いけにえ魔法陣を1枚破壊し、攻撃・封印外しが可能になった！`, 'accent');
    return true;
  }
  if (u.cid === 'S2-151' && !u.s2151Used && countSacrificeCircles(p) >= 2) {
    destroySacrificeCircles(p, 2);
    u.s2151Used = true;
    addLog(`【贄喰らい2】モルディギアン：いけにえ魔法陣を2枚破壊し、相手の封印を1枚外す！`, 'accent');
    breakSeals(G.players[1 - p.pid], 1, u);
    return true;
  }
  return false;
}
function getPossessHostFilter(cid) {
  return cid === 'S2-087'
    ? (x => !x.possessingUnder && CARD_MAP[x.cid]?.type === '探索者')
    : (x => !x.possessingUnder);
}
function attachPossess(p, hostU, possessCid) {
  if (!p || !hostU || !possessCid) return false;
  hostU.possessingUnder = possessCid;
  SFX.spell();
  addLog(`【憑依】${CARD_MAP[possessCid].name} が ${CARD_MAP[hostU.cid].name} の下に憑依！（上ATK-100）`, 'accent');
  return true;
}
function spawnDetachedUnit(p, possessCid) {
  if (!p || !possessCid) return null;
  if (altarSlots(p) >= 6) {
    p.grave.push(possessCid);
    addLog(`【乖離】祭壇が満杯（6枠）のため ${CARD_MAP[possessCid].name} は贄に置かれた`, 'info');
    return null;
  }
  const du = summonUnit(p, possessCid, true, { source: 'detach', fromDetach: true });
  if (du) {
    du.isDetached = true;
    du.detachedTurn = G.turn;
    du.extraShukufuku = true;
    addLog(`【乖離】${CARD_MAP[possessCid].name} が乖離状態で場に出て祝福を獲得！（このターンはライド・封印外し不可）`, 'accent');
    if (possessCid === 'S2-087') {
      drawCards(p, 2);
      addLog(`浮き上がる恐怖'（乖離）：山札から2枚ドロー！`, 'accent');
    } else if (possessCid === 'S2-103') {
      addLog(`バロン＝サムディ'（乖離）：贄${graveCount(p)}枚×100のATK上昇（上限1300）！`, 'accent');
    }
  }
  return du;
}
function virtualGrave(p) {
  if (isUndergroundTunnelActive()) return 0;
  let bonus = 0;
  for (const pl of G.players) if (pl.godId === 'S1-002') bonus += (pl.seals.length === 0 ? 15 : (6 - pl.seals.length) * 2);
  return p.grave.length + bonus;
}
function altarSlots(p) {
  if (!p) return 0;
  return p.altar.length + p.magicCircles.length + (p.rituals ? p.rituals.length : 0) + (p.signs ? p.signs.length : 0);
}
function canFreeSummonCard(cid, source = 'any') {
  const c = CARD_MAP[cid];
  if (!c) return false;
  const t = c.text || '';
  if (t.includes('無コストで出せない') || t.includes('無コストで祭壇に出せない')) return false;
  if (source === 'grave' && t.includes('贄から出せない')) return false;
  return true;
}
function ignoresGuardian(u) {
  if (!u || u.silenced || u.stunned) return false;
  const opp = G.players[1 - u.owner];
  if (opp && opp.godId === 'S2-003') return false;
  const c = CARD_MAP[u.cid];
  if (!c) return false;
  return (c.kw || []).includes('免疫：守護') || (c.text || '').includes('免疫：守護');
}
function ignoresStealth(u) {
  if (!u || u.silenced || u.stunned) return false;
  const c = CARD_MAP[u.cid];
  return !!(c && (c.text || '').includes('免疫：隠匿'));
}
function isUntargetable(u) {
  if (!u || u.silenced || u.stunned) return false;
  const c = CARD_MAP[u.cid];
  return !!(u.cid === 'S2-055' || (c && (c.text || '').includes('カードの効果や能力で選択されない')));
}
function cannotBeAttackedByUnits(u) {
  return !!(u && !u.silenced && (u.cid === 'S1-012' || u.cid === 'S2-098'));
}
function canUnitAttackTarget(attU, defU, defP) {
  if (!attU || !defU || !canAttackAny(attU)) return false;
  if (!attU.silenced && attU.cid === 'S2-140' && CARD_MAP[defU.cid].type === '探索者') return false;
  if (isStealthed(defU) && !ignoresStealth(attU)) return false;
  if (cannotBeAttackedByUnits(defU)) return false;
  const attackableGuards = defP.altar.filter(x => isGuardian(x) && !cannotBeAttackedByUnits(x));
  if (attackableGuards.length > 0 && !isGuardian(defU) && !ignoresGuardian(attU)) return false;
  return true;
}
function canAttackGodWithGuards(attU, defP) {
  return !!(attU && canAttackGodNow(attU) && (ignoresGuardian(attU) || !defP.altar.some(x => isGuardian(x))));
}
function hasPierce(u) {
  if (!u || u.stunned) return false;
  if (u.extraPierce) return true;
  const c = CARD_MAP[u.cid], p = G.players[u.owner];
  if (!u.silenced && (c.kw || []).includes('貫通')) return true;
  if (!u.silenced && u.cid === 'S2-103' && effAtk(u) >= 300) return true;
  if (c.name.includes('いけにえ') && p.magicCircles.includes('S2-115')) return true;
  return false;
}
function hasRevenge(u) {
  if (!u || u.stunned) return false;
  if (u.extraRevenge) return true;
  const c = CARD_MAP[u.cid], p = G.players[u.owner], opp = G.players[1 - u.owner];
  if (!u.silenced && (c.kw || []).includes('リベンジ')) return true;
  if (c.name.includes('いけにえ') && p.magicCircles.includes('S2-115') && effAtk(u) > 400) return true;
  if (!u.silenced && u.cid === 'S2-179' && opp.altar.filter(hasAtkMod).length >= 4) return true;
  return false;
}
function destroyOrExileOppMana(actorP, victimP, dest = 'grave', count = 1) {
  let moved = 0;
  for (let k = 0; k < count; k++) {
    if (victimP.matTapped.length) { victimP[dest].push(victimP.matTapped.pop()); moved++; }
    else {
      let ri = -1;
      for (let j = victimP.matReady.length - 1; j >= 0; j--) { if (victimP.matReady[j] !== '__COIN__') { ri = j; break; } }
      if (ri !== -1) { victimP[dest].push(victimP.matReady.splice(ri, 1)[0]); moved++; }
    }
  }
  if (moved > 0 && victimP.signs.includes('S2-143')) {
    triggerSignEffect(victimP, actorP, 'S2-143');
  }
  return moved;
}
function cardBaseName(fullName) {
  return (fullName || '').replace(/^G・/, '').replace(/^\[[^\]]+\]/, '').trim();
}
function isForbiddenByGod(cid, godId) {
  const c = CARD_MAP[cid], g = CARD_MAP[godId];
  if (!c || !g || c.is_god) return false;
  if (c.deck_rules && c.deck_rules.allow_same_as_god) return false;
  return cardBaseName(c.name) === cardBaseName(g.name);
}
function isTreatedAsVanillaByCard(p, cid, selfUid = null) {
  const c = CARD_MAP[cid];
  if (!c || !p) return false;
  if (!c.text || c.text.trim() === '') return true;
  if (cid === 'S2-020' || cid === 'S2-033') {
    return p.altar.some(x => x.uid !== selfUid && CARD_MAP[x.cid].name.includes('ウボ=サスラからの生き物'));
  }
  if (cid === 'S2-034') {
    return p.altar.some(x => x.uid !== selfUid && CARD_MAP[x.cid].name.includes('ゾン・メザマレック'));
  }
  if (c.text.includes('効果なしとして扱う')) return true;
  if (G.area && G.area.cid === 'S2-004' && G.area.owner === p.pid) return true;
  return false;
}
function isVanillaUnit(u) {
  if (!u) return false;
  if (u.silenced) return true;
  return isTreatedAsVanillaByCard(G.players[u.owner], u.cid, u.uid);
}
function usableManaCount(p) {
  if (!p) return 0;
  return p.matReady.filter(m => m !== 'S2-097').length;
}
function consumeFreeSign(p, cid) {
  if (!p || !Array.isArray(p.freeSigns)) return false;
  const i = p.freeSigns.indexOf(cid);
  if (i === -1) return false;
  p.freeSigns.splice(i, 1);
  return true;
}
function canAffordSign(p, cid) {
  const cost = CARD_MAP[cid]?.cost || 0;
  return cost === 0 || (Array.isArray(p.freeSigns) && p.freeSigns.includes(cid)) || usableManaCount(p) >= cost;
}
function ignoresKago(attU) {
  if (attU && !attU.silenced && !attU.stunned && (CARD_MAP[attU.cid]?.text || '').includes('免疫：加護')) return true;
  return [...G.players[0].altar, ...G.players[1].altar].some(x => x.cid === 'S2-030' && !x.silenced && !x.stunned);
}
function ignoresAttackNegate(attU) {
  return !!(attU && !attU.silenced && !attU.stunned && (CARD_MAP[attU.cid]?.text || '').includes('免疫：攻撃無効'));
}
function hasAttackShield(u) {
  if (!u || u.s2033ShieldUsed || !isVanillaUnit(u) || effAtk(u) > 300) return false;
  return G.players[u.owner].altar.some(x => x.cid === 'S2-033' && !x.silenced && !x.stunned);
}
function isSealBreakBlocked() {
  return !!(G && Array.isArray(G.noSealBreakTurns) && G.noSealBreakTurns.includes(G.turn));
}
function checkHandEmptyTriggers(p) {
  if (!p || p.hand.length !== 0 || !G || G.winner !== null) return;
  if (!p.grave.includes('S2-173')) return;
  if (altarSlots(p) >= 6 || p.noFreeSummonTurn >= G.turn || p.cantSummonTurn === G.turn) return;
  if (p.altar.filter(x => x.cid === 'S2-173').length >= 2 || p.s2173PromptedTurn === G.turn) return;
  p.s2173PromptedTurn = G.turn;
  queueOptionalConfirm(p, {
    title: '[悠久の堕落]ツァトゥグア（任意効果）',
    desc: '手札が0枚になりました。贄から無コストで祭壇に出しますか？',
    yesLabel: '無コスト召喚',
    noLabel: '出さない',
    autoYes: true,
    onYes: () => {
      const gi = p.grave.indexOf('S2-173');
      if (gi !== -1 && altarSlots(p) < 6 && p.noFreeSummonTurn < G.turn && p.cantSummonTurn !== G.turn && p.altar.filter(x => x.cid === 'S2-173').length < 2) {
        p.grave.splice(gi, 1);
        summonUnit(p, 'S2-173', true, { source: 'grave' });
      }
    }
  });
}
function discardHandCardToGrave(p, cid) {
  if (!p || !cid) return;
  p.grave.push(cid);
  if (cid === 'S2-148') {
    p.nextTurnExtraDraw = (p.nextTurnExtraDraw || 0) + 1;
    addLog(`墓への手招き：手札から贄に置かれたため、次の自分のターン開始時に+1ドロー！`, 'accent');
  } else if (cid === 'S2-154' || cid === 'S2-157') {
    const retCnt = cid === 'S2-154' ? 2 : 1;
    const selfIdx = p.grave.lastIndexOf(cid);
    if (selfIdx !== -1) p.grave.splice(selfIdx, 1);
    const cname = CARD_MAP[cid]?.name || cid;
    if (p.grave.length <= retCnt || isAutoActor(p)) {
      const taken = [];
      for (let k = 0; k < retCnt && p.grave.length > 0; k++) taken.push(p.grave.pop());
      p.deck.push(...taken, cid);
      p.deck = shuffle(p.deck);
      addLog(`${cname}：手札から贄に置かれたため、自身と贄${taken.length}枚を山札に戻してシャッフル！`, 'accent');
    } else {
      queueGravePick(p, {
        title: `${cname}：山札に戻す贄カードを${retCnt}枚選択`,
        count: retCnt,
        onConfirm: cids => {
          p.deck.push(...cids, cid);
          p.deck = shuffle(p.deck);
          addLog(`${cname}：自身と贄${cids.length}枚を山札に戻してシャッフル！`, 'accent');
        }
      });
    }
  }
  checkHandEmptyTriggers(p);
}
function tryAttackDeclareHook(attP, attU, defP, defU, proceedFn) {
  if (!attU || !attP.altar.includes(attU)) return;
  if (!attU.silenced && !attU.stunned) {
    if (attU.cid === 'S2-019' && attP.seals.length < 6) {
      const doSeal = () => {
        const ai = attP.altar.indexOf(attU);
        if (ai !== -1 && attP.seals.length < 6) {
          attP.altar.splice(ai, 1);
          attP.seals.push(attU.cid);
          addLog(`${CARD_MAP[attU.cid].name}：攻撃する代わりに自身のゴッドの封印にした（残${attP.seals.length}枚）`, 'accent');
        }
      };
      if (isAutoActor(attP)) { if (attP.seals.length <= 2) { doSeal(); return; } }
      else {
        queueOptionalConfirm(attP, {
          title: `${CARD_MAP[attU.cid].name}（攻撃時任意）`,
          desc: '攻撃する代わりに、このカードを自身のゴッドの封印にしますか？',
          yesLabel: '封印にする',
          noLabel: '普通に攻撃する',
          onYes: doSeal,
          onNo: proceedFn
        });
        return;
      }
    }
    if (attU.cid === 'S2-027' && attP.noFreeSummonTurn < G.turn) {
      const vCands = attP.grave.filter(g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && isTreatedAsVanillaByCard(attP, g) && canFreeSummonCard(g, 'grave'));
      if (vCands.length > 0) {
        const bestAtk = Math.max(...vCands.map(g => CARD_MAP[g].atk || 0));
        const doSwap = () => {
          destroyUnit(attP, attU);
          queueGravePick(attP, {
            title: `${CARD_MAP['S2-027'].name}：贄から無コスト召喚する効果なしユニットを選択`,
            count: 1,
            filterFn: g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && isTreatedAsVanillaByCard(attP, g) && canFreeSummonCard(g, 'grave'),
            autoSortFn: (a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0),
            onConfirm: cids => {
              if (!cids[0]) return;
              const su = summonUnit(attP, cids[0], true, { source: 'grave' });
              if (su) { su.extraPierce = true; addLog(`${CARD_MAP['S2-027'].name}：${CARD_MAP[cids[0]].name} を無コスト召喚し貫通を付与！`, 'accent'); }
            }
          });
        };
        if (isAutoActor(attP)) { if (bestAtk > effAtk(attU)) { doSwap(); return; } }
        else {
          queueOptionalConfirm(attP, {
            title: `${CARD_MAP[attU.cid].name}（攻撃時任意）`,
            desc: 'このカードを破壊して、贄の効果なしユニット1体を貫通付きで無コスト召喚しますか？',
            yesLabel: '破壊して蘇生',
            noLabel: '普通に攻撃する',
            onYes: doSwap,
            onNo: proceedFn
          });
          return;
        }
      }
    }
    if (attU.cid === 'S2-096' && defU && CARD_MAP[defU.cid].type === '神話生物') {
      const doMutEx = () => {
        const ai = attP.altar.indexOf(attU), di = defP.altar.indexOf(defU);
        if (ai !== -1 && di !== -1) {
          attP.altar.splice(ai, 1); defP.altar.splice(di, 1);
          pushExile(attP, attU.cid); pushExile(defP, defU.cid);
          addLog(`${CARD_MAP[attU.cid].name}：攻撃する代わりに自身と ${CARD_MAP[defU.cid].name} を除外した！`, 'accent');
        }
      };
      if (isAutoActor(attP)) { if (effAtk(defU) >= effAtk(attU)) { doMutEx(); return; } }
      else {
        queueOptionalConfirm(attP, {
          title: `${CARD_MAP[attU.cid].name}（攻撃時任意）`,
          desc: `攻撃する代わりに、このカードと「${CARD_MAP[defU.cid].name}」をともにゲームから除外しますか？`,
          yesLabel: '相打ち除外',
          noLabel: '普通に攻撃する',
          onYes: doMutEx,
          onNo: proceedFn
        });
        return;
      }
    }
    if (attU.cid === 'S2-102') {
      const manaPool = attP.matReady.filter(x => x !== '__COIN__').length + attP.matTapped.filter(x => x !== '__COIN__').length;
      const hasOppMyth = defP.altar.some(x => CARD_MAP[x.cid].type === '神話生物' && !isStealthed(x) && !isUntargetable(x));
      if (manaPool >= 2 && hasOppMyth) {
        const topMythAtk = Math.max(...defP.altar.filter(x => CARD_MAP[x.cid].type === '神話生物' && !isStealthed(x) && !isUntargetable(x)).map(effAtk));
        const doQueen = () => {
          queueManaPick(attP, {
            title: `${CARD_MAP['S2-102'].name}：贄に置くマナを2枚選択`,
            count: 2,
            onConfirm: cids => {
              cids.forEach(c => attP.grave.push(c));
              addLog(`${CARD_MAP['S2-102'].name}：マナ2枚を贄に置き、相手の神話生物を1体破壊！`, 'accent');
              proceedFn();
              queueOppUnitPick(attP, defP, { title: `${CARD_MAP['S2-102'].name}：破壊する相手神話生物を選択`, effect: 'destroy', filterFn: x => CARD_MAP[x.cid].type === '神話生物', sourceName: CARD_MAP['S2-102'].name });
            }
          });
        };
        if (isAutoActor(attP)) { if (manaPool >= 6 && topMythAtk >= 300) { doQueen(); return; } }
        else {
          queueOptionalConfirm(attP, {
            title: `${CARD_MAP[attU.cid].name}（攻撃時任意）`,
            desc: 'マナを2枚贄に置いて、相手の神話生物1体を破壊しますか？',
            yesLabel: 'マナ2枚贄で破壊',
            noLabel: '普通に攻撃する',
            onYes: doQueen,
            onNo: proceedFn
          });
          return;
        }
      }
    }
  }
  proceedFn();
}
function pushExile(p, cid) {
  if (!p || !cid) return;
  p.exile.push(cid);
  if (cid === 'S1-078') {
    let cnt = 0;
    for (let k = 0; k < 3 && p.grave.length > 0; k++) {
      const ex = p.grave.pop();
      pushExile(p, ex);
      cnt++;
    }
    if (cnt > 0) addLog(`[眠れる地底]ツァトゥグアの落とし子が除外されたため、自身の贄${cnt}枚を除外！`, 'accent');
  }
}
function isLanternLocked(u) {
  if (!u || !G) return false;
  if (u.lanternLockedUntilTurn && G.turn < u.lanternLockedUntilTurn) return true;
  const p = G.players[u.owner], c = CARD_MAP[u.cid];
  if (p && p.lanternLockedCosts && c && typeof c.cost === 'number') {
    return p.lanternLockedCosts.some(lc => lc.cost === c.cost && G.turn < lc.untilTurn);
  }
  return false;
}
function getS2052RawCost(p) {
  if (!p || isUndergroundTunnelActive()) return 0;
  return p.grave.reduce((sum, g) => {
    const gc = CARD_MAP[g];
    if (!gc || !gc.name.includes("'")) return sum;
    return sum + (typeof gc.cost === 'number' ? gc.cost : 0);
  }, 0);
}
function getS021AreaOptions(p) {
  if (!p || p.grave.filter(g => g === 'S1-021').length < 2) return [];
  const opts = [];
  for (const tid of ['S1-029', 'S1-030']) {
    if (p.hand.includes(tid)) opts.push({ cid: tid, from: 'hand' });
    else if (p.deck.includes(tid)) opts.push({ cid: tid, from: 'deck' });
    else if (p.grave.includes(tid)) opts.push({ cid: tid, from: 'grave' });
  }
  return opts;
}
function activateS021Area(p, targetCid, fromZone) {
  if (!p || p.grave.filter(g => g === 'S1-021').length < 2) return false;
  let zone = fromZone;
  if (!zone || !p[zone] || !p[zone].includes(targetCid)) {
    if (p.hand.includes(targetCid)) zone = 'hand';
    else if (p.deck.includes(targetCid)) zone = 'deck';
    else if (p.grave.includes(targetCid)) zone = 'grave';
    else return false;
  }
  for (let k = 0; k < 2; k++) {
    const gi = p.grave.lastIndexOf('S1-021');
    if (gi !== -1) pushExile(p, p.grave.splice(gi, 1)[0]);
  }
  const zi = p[zone].indexOf(targetCid);
  if (zi === -1) return false;
  p[zone].splice(zi, 1);
  if (zone === 'deck') p.deck = shuffle(p.deck);
  addLog(`[クトゥルフ信仰]深き者ども：贄の同名2枚を除外し、${CARD_MAP[targetCid].name} を無コスト展開！`, 'accent');
  playArea(p, targetCid);
  return true;
}
function hasShukufuku(u) {
  if (!u || u.stunned) return false;
  const c = CARD_MAP[u.cid], p = G.players[u.owner], opp = G.players[1 - u.owner];
  if (u.extraShukufuku) return true;
  if (!u.silenced && (c.kw || []).includes('祝福')) return true;
  if (!u.silenced && u.cid === 'S2-103' && effAtk(u) >= 1000) return true;
  if (isVanillaUnit(u) && p.magicCircles.includes('S2-032')) return true;
  if (opp.godId === 'S2-003' && !u.immuneGodEffect && hasRawEnkei(u)) return true;
  return false;
}
function hasRawEnkei(u) {
  const c = CARD_MAP[u.cid], p = G.players[u.owner];
  if (u.extraEnkei) return true;
  if (!u.silenced && (c.kw || []).includes('恩恵')) return true;
  if (c.name.includes('深き者ども') && p.altar.some(x => x.cid === 'S1-018' && !x.stunned && !x.silenced)) return true;
  if (isVanillaUnit(u) && p.altar.some(x => x.cid === 'S2-030' && !x.stunned && !x.silenced) && p.magicCircles.some(m => CARD_MAP[m].name.includes('ゾン・メザマレックの水晶'))) return true;
  if (!u.silenced && u.cid === 'S2-099' && p.seals.length === 0) return true;
  if (!u.silenced && u.cid === 'S2-095' && virtualGrave(p) >= 15) return true;
  return false;
}
function canAttackAny(u) {
  if (!u || u.stunned || u.attacked || isLanternLocked(u) || effAtk(u) <= 0) return false;
  if (G.players[u.owner].onlyFreeAttackTurn === G.turn && !u.freeSummon) return false;
  if (['S1-049', 'S1-050', 'S2-034', 'S2-047', 'S2-090', 'S2-156'].includes(u.cid) && !u.silenced) return false;
  if (u.cid === 'S2-153' && !u.s2153Unlocked && !u.silenced) return false;
  if (u.cid === 'RE1-005' && !u.silenced && virtualGrave(G.players[u.owner]) < 7) return false;
  if (u.summonedThisTurn && !hasEnkei(u) && !hasShukufuku(u)) return false;
  return true;
}
function canAttackGodNow(u) {
  if (!canAttackAny(u)) return false;
  if (u.detachedTurn === G.turn) return false;
  if (isSealBreakBlocked() && G.players[1 - u.owner].seals.length > 0) return false;
  if (['S1-094', 'S2-078', 'S2-094', 'S2-098'].includes(u.cid) && !u.silenced) return false;
  if (u.summonedThisTurn && !hasEnkei(u)) return false;
  return true;
}
function effAtk(u) {
  const p = G.players[u.owner], opp = G.players[1 - u.owner], c = CARD_MAP[u.cid];
  const ownBuffOk = !u.immuneOwnBuff;
  const baseAtk = (p.magicCircles.includes('S2-023') && c.name.includes('いけにえ')) ? Math.max(0, 1000 - (c.atk || 0)) : (c.atk || 0);
  let atk = baseAtk + (ownBuffOk ? u.atkMod : Math.min(0, u.atkMod)) + (ownBuffOk ? (u.tempAtkMod || 0) : Math.min(0, u.tempAtkMod || 0));
  if (u.possessingUnder) atk -= 100;
  if (ownBuffOk && u.cid === 'S2-103' && !u.silenced && u.isDetached) atk += graveCount(p) * 100;
  const areaCid = G.area ? G.area.cid : null;
  if (ownBuffOk && areaCid === 'S1-005' && c.name.includes('深き者ども')) atk += 100;
  if (ownBuffOk && areaCid === 'S1-029' && c.name === '[クトゥルフ信仰]深き者ども') atk += 300;
  if (ownBuffOk && areaCid === 'S1-065' && u.freeSummon) atk += 100;
  const s1031Cnt = ownBuffOk ? p.magicCircles.filter(m => m === 'S1-031').length : 0; if (s1031Cnt > 0) atk += 100 * s1031Cnt;
  if (ownBuffOk && u.cid === 'S1-047' && p.seals.length === 0) atk += 100;
  if (ownBuffOk && areaCid === 'S1-057' && (c.name.includes('ツァール') || c.name.includes('ロイガー'))) atk += 100;
  if (ownBuffOk && u.cid === 'S1-011') atk += 100 * p.altar.filter(x => x.cid === 'S1-097').length;
  if (ownBuffOk && u.cid === 'S1-010') atk += 100 * opp.altar.filter(x => x.stunned).length;
  if (ownBuffOk && u.cid === 'S1-008' && p.magicCircles.includes('S1-009') && opp.altar.length === 0) atk += 100;
  if (opp.magicCircles.includes('S1-009') && opp.altar.some(x => x.cid === 'S1-008') && !u.immuneAtkDown) {
    const topTarget = [...p.altar].sort((a, b) => (CARD_MAP[b.cid].atk || 0) - (CARD_MAP[a.cid].atk || 0))[0];
    if (topTarget && topTarget.uid === u.uid) atk -= 200;
  }
  if (G.area && G.area.owner === opp.pid && areaCid === 'S1-030' && !u.immuneAtkDown) atk -= 100 * opp.altar.filter(x => CARD_MAP[x.cid].name.includes('深き者ども')).length;
  if (ownBuffOk && isVanillaUnit(u)) { const s2020Cnt = p.altar.filter(x => x.cid === 'S2-020' && !x.stunned && !x.silenced).length; if (s2020Cnt > 0) atk += 300 * s2020Cnt; }
  if (ownBuffOk && areaCid === 'S2-028' && G.area.owner === p.pid) atk += p.altar.some(x => CARD_MAP[x.cid].name.includes('古のもの')) ? 200 : 100;
  if (ownBuffOk && !u.silenced && u.cid === 'S2-095' && p.seals.length === 0) atk += 800;
  if (!u.immuneAtkDown) { const s2014Cnt = opp.altar.filter(x => x.cid === 'S2-014' && !x.stunned && !x.silenced).length; if (s2014Cnt > 0) atk -= 50 * s2014Cnt; }
  if (!u.immuneAtkDown) { const s2172Cnt = opp.altar.filter(x => x.cid === 'S2-172' && !x.stunned && !x.silenced).length; if (s2172Cnt > 0) atk -= 100 * s2172Cnt; }
  if (!u.immuneAtkDown) { const s2087PosCnt = [...p.altar, ...opp.altar].filter(x => x.possessingUnder === 'S2-087').length; if (s2087PosCnt > 0) atk -= 50 * s2087PosCnt; }
  if (ownBuffOk && c.name.includes('いけにえ')) { const s2117Cnt = p.altar.filter(x => x.cid === 'S2-117' && !x.stunned && !x.silenced).length; if (s2117Cnt > 0) atk += 100 * s2117Cnt; }
  if (opp.godId === 'S1-001' && !u.immuneAtkDown && !u.immuneGodEffect) {
    if (opp.seals.length === 0) atk = Math.max(0, atk - 200);
    else if (opp.altar.some(x => x.cid === 'S1-018') && areaCid === 'S1-005') atk -= 400;
    else if (atk > 50) atk = Math.max(50, atk - 200);
  }
  if (u.cid === 'S2-103' && !u.silenced) atk = Math.min(1300, atk);
  return atk;
}
function hasAtkMod(u) {
  if (!u || !G) return false;
  const p = G.players[u.owner], opp = G.players[1 - u.owner], c = CARD_MAP[u.cid];
  if (!p || !opp || !c) return false;
  const ownBuffOk = !u.immuneOwnBuff;
  if (effAtk(u) !== (c.atk || 0)) return true;
  if (u.possessingUnder) return true;
  if (ownBuffOk && u.cid === 'S2-103' && !u.silenced && u.isDetached && graveCount(p) > 0) return true;
  if (!u.immuneAtkDown && [...p.altar, ...opp.altar].some(x => x.possessingUnder === 'S2-087')) return true;
  if ((ownBuffOk ? (u.atkMod || 0) : Math.min(0, u.atkMod || 0)) !== 0 || (ownBuffOk ? (u.tempAtkMod || 0) : Math.min(0, u.tempAtkMod || 0)) !== 0) return true;
  const areaCid = G.area ? G.area.cid : null;
  if (p.magicCircles.includes('S2-023') && c.name.includes('いけにえ')) return true;
  if (ownBuffOk && areaCid === 'S1-005' && c.name.includes('深き者ども')) return true;
  if (ownBuffOk && areaCid === 'S1-029' && c.name === '[クトゥルフ信仰]深き者ども') return true;
  if (ownBuffOk && areaCid === 'S1-065' && u.freeSummon) return true;
  if (ownBuffOk && p.magicCircles.includes('S1-031')) return true;
  if (ownBuffOk && u.cid === 'S1-047' && p.seals.length === 0) return true;
  if (ownBuffOk && areaCid === 'S1-057' && (c.name.includes('ツァール') || c.name.includes('ロイガー'))) return true;
  if (ownBuffOk && u.cid === 'S1-011' && p.altar.some(x => x.cid === 'S1-097')) return true;
  if (ownBuffOk && u.cid === 'S1-010' && opp.altar.some(x => x.stunned)) return true;
  if (ownBuffOk && u.cid === 'S1-008' && p.magicCircles.includes('S1-009') && opp.altar.length === 0) return true;
  if (opp.magicCircles.includes('S1-009') && opp.altar.some(x => x.cid === 'S1-008') && !u.immuneAtkDown) {
    const topTarget = [...p.altar].sort((a, b) => (CARD_MAP[b.cid].atk || 0) - (CARD_MAP[a.cid].atk || 0))[0];
    if (topTarget && topTarget.uid === u.uid) return true;
  }
  if (G.area && G.area.owner === opp.pid && areaCid === 'S1-030' && !u.immuneAtkDown && opp.altar.some(x => CARD_MAP[x.cid].name.includes('深き者ども'))) return true;
  if (ownBuffOk && isVanillaUnit(u) && p.altar.some(x => x.cid === 'S2-020' && !x.stunned && !x.silenced)) return true;
  if (ownBuffOk && areaCid === 'S2-028' && G.area.owner === p.pid) return true;
  if (ownBuffOk && !u.silenced && u.cid === 'S2-095' && p.seals.length === 0) return true;
  if (!u.immuneAtkDown && opp.altar.some(x => (x.cid === 'S2-014' || x.cid === 'S2-172') && !x.stunned && !x.silenced)) return true;
  if (ownBuffOk && c.name.includes('いけにえ') && p.altar.some(x => x.cid === 'S2-117' && !x.stunned && !x.silenced)) return true;
  if (opp.godId === 'S1-001' && !u.immuneAtkDown && !u.immuneGodEffect) return true;
  return false;
}
function isGuardian(u) {
  if (!u || isLanternLocked(u)) return false;
  const c = CARD_MAP[u.cid], p = G.players[u.owner], opp = G.players[1 - u.owner];
  if (p.godId === 'S2-003' && !isStealthed(u) && !u.immuneGodEffect) return true;
  if (u.extraGuardian || (!u.silenced && c.kw.includes('守護'))) return true;
  if (!u.silenced && (u.cid === 'S1-047' || u.cid === 'S1-073') && p.seals.length === 0) return true;
  if (!u.silenced && u.cid === 'S2-179' && opp.altar.filter(hasAtkMod).length >= 1) return true;
  if (isVanillaUnit(u) && p.magicCircles.includes('S2-035')) return true;
  if (G.area && G.area.cid === 'S2-184' && (c.name.includes("'") || c.name.includes('ニャルラトホテプ'))) return true;
  if (c.name.includes('深き者ども') && p.altar.some(x => x.cid === 'S1-017' && !x.stunned)) return true;
  if (u.cid === 'S1-021' && G.area && G.area.cid === 'S1-029') return true;
  if (G.area && G.area.cid === 'S1-057' && (c.name.includes('ツァール') || c.name.includes('ロイガー'))) return true;
  return false;
}
function isDeathlink(u) {
  if (u.stunned) return false;
  const c = CARD_MAP[u.cid], p = G.players[u.owner];
  if (u.extraDeathlink) return true;
  if (!u.silenced && c.kw.includes('道連れ')) return true;
  if (p.magicCircles.includes('S2-016') && c.name.includes('いけにえ')) return true;
  if (G.area && G.area.cid === 'S2-184' && (c.name.includes("'") || c.name.includes('ニャルラトホテプ'))) return true;
  if (c.name.includes('深き者ども') && effAtk(u) > (c.atk || 0) && G.area && CARD_MAP[G.area.cid]?.name.includes('ルルイエ') && p.altar.some(x => x.cid === 'S1-017' && !x.stunned && !x.silenced)) return true;
  if (p.rlyehBookActive && (c.name.includes('深き者ども') || c.name.includes('混血種')) && effAtk(u) > 600) return true;
  return !!(u.freeSummon && G.area && G.area.cid === 'S1-066' && c.type === '神話生物');
}
function hasEnkei(u) {
  if (!u || u.stunned) return false;
  const opp = G.players[1 - u.owner];
  if (opp.godId === 'S2-003' && !u.immuneGodEffect) return false;
  return hasRawEnkei(u);
}
function isStealthed(u) {
  return !!(u && !u.revealed && !u.stunned && !u.silenced && (CARD_MAP[u.cid].kw || []).includes('隠匿'));
}
function hasKago(u) {
  if (!u || u.stunned || u.silenced) return false;
  const opp = G.players[1 - u.owner];
  if (opp.godId === 'S2-003' && !u.immuneGodEffect) return false;
  return !!((CARD_MAP[u.cid].kw || []).includes('加護'));
}
function isRideHost(u) {
  return !!(u && !u.stunned && !u.silenced && !u.ridingUnder && u.detachedTurn !== G.turn && (CARD_MAP[u.cid].kw || []).includes('ライド'));
}
function sealPower(u) {
  const p = G.players[u.owner], opp = G.players[1 - u.owner], c = CARD_MAP[u.cid];
  if (isLanternLocked(u) || u.detachedTurn === G.turn) return 0;
  if (p.onlyFreeAttackTurn === G.turn && !u.freeSummon) return 0;
  if (['S1-049', 'S1-050', 'S1-094', 'S2-047', 'S2-078', 'S2-090', 'S2-094', 'S2-098'].includes(u.cid) && !u.silenced) return 0;
  if (u.cid === 'S2-153' && !u.s2153Unlocked && !u.silenced) return 0;
  if (u.cid === 'RE1-005' && !u.silenced && virtualGrave(p) < 7) return 0;
  let base = 1;
  if (u.silenced) {
    base = u.extraDuo ? 2 : 1;
  } else if (u.cid === 'S2-029' && p.magicCircles.some(m => CARD_MAP[m].name.includes('ゾン・メザマレックの水晶'))) {
    base = 2;
  } else {
    const kw = c.kw || [];
    if (kw.includes('セクステット')) base = 6;
    else if (kw.includes('クインテット')) base = 5;
    else if (kw.includes('カルテット')) base = 4;
    else if (kw.includes('トリオ')) base = 3;
    else if (kw.includes('デュオ') || u.extraDuo) base = 2;
    else base = 1;
    if (u.cid === 'S2-103' && effAtk(u) >= 500) base = Math.max(base, 2);
    if (u.cid === 'S2-159' && p.altar.filter(x => CARD_MAP[x.cid].name.includes('深き者ども')).length >= 3) base = Math.max(base, 2);
    if (u.cid === 'S2-179' && opp.altar.filter(hasAtkMod).length >= 3) base = Math.max(base, 2);
  }
  if (base > 0) {
    if (u.ridingUnder) base += 1;
    if (p.rlyehBookActive && (c.name.includes('深き者ども') || c.name.includes('混血種')) && effAtk(u) > 600) base += 1;
  }
  return base;
}
function effectiveCost(p, cid) {
  const c = CARD_MAP[cid];
  if (cid === 'S2-052') {
    const raw = getS2052RawCost(p);
    return raw >= 30 ? 0 : raw;
  }
  if (/コスト[をは]?(軽減|減少)(を)?(できない|されない|しない)/.test(c.text || '')) return c.cost || 0;
  let cost = c.cost || 0;
  if (c.name.includes('深き者ども')) { const dagonCnt = p.altar.filter(x => (x.cid === 'S1-016' || x.cid === 'RE1-002') && !x.stunned && !x.silenced).length; if (dagonCnt > 0) cost = Math.max(0, cost - dagonCnt); }
  if (c.name.includes('浮き上がる恐怖')) { const cultCnt = p.magicCircles.filter(m => m === 'S2-082').length; if (cultCnt > 0) cost = Math.max(0, cost - cultCnt); }
  if ((cid === 'S1-016' || cid === 'RE1-002') && G.area && G.area.cid === 'S1-030') cost = Math.max(0, cost - 1);
  if (cid === 'S1-053') { const tot = p.matReady.length + p.matTapped.length; if (tot >= 5) cost = Math.max(0, tot - 2); }
  if (!isUndergroundTunnelActive()) {
    if (cid === 'S1-018' || cid === 'S1-015') cost = Math.max(0, cost - p.grave.filter(g => CARD_MAP[g].name.includes('深き者ども')).length);
    if (cid === 'S1-052') cost = Math.max(0, cost - p.grave.filter(g => (CARD_MAP[g].kw || []).includes('守護')).length);
    if (cid === 'S2-007') cost = Math.max(0, cost - p.grave.filter(g => CARD_MAP[g].name.includes('南極大陸')).length);
    if (cid === 'S2-129') cost = Math.max(0, cost - p.grave.filter(g => { const gn = CARD_MAP[g].name; return gn.includes('深き者ども') || gn.includes('ビヤーキー') || gn.includes('黄色フードの少年'); }).length);
  }
  if (c.type === '神話生物' && (p.nextMythosCostDiscount || 0) > 0) cost = Math.max(0, cost - p.nextMythosCostDiscount);
  if (['神話生物', '探索者'].includes(c.type) && (p.nextUnitCostDiscount || 0) > 0) cost = Math.max(0, cost - p.nextUnitCostDiscount);
  return cost;
}
function isFormlessSpawn(item) {
  const cid = typeof item === 'string' ? item : item?.cid;
  return !!(cid && CARD_MAP[cid] && CARD_MAP[cid].name.includes('無形の落とし子'));
}
function getFormlessSacReq(cid) {
  if (cid === 'S1-072') return 2;
  if (cid === 'S1-073') return 4;
  if (cid === 'S1-074') return 5;
  return 0;
}
function getJihiOptions(cid) {
  const c = CARD_MAP[cid];
  if (!c || !c.text) return [];
  const opts = [];
  const lines = c.text.split('\n');
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^慈悲[：:]?\s*[（(](\d+)[）)][：:]?(.*)$/);
    if (m) {
      let desc = m[2].trim();
      if (!desc && lines[i + 1]) desc = lines[i + 1].trim();
      opts.push({ cost: Number(m[1]), desc });
    }
  }
  return opts.sort((a, b) => b.cost - a.cost);
}

function executeJihiEffect(p, cid, tierCost) {
  const opp = G.players[1 - p.pid], c = CARD_MAP[cid];
  SFX.spell();
  addLog(`【慈悲(${tierCost})】${p.label}が ${c.name} の慈悲効果を発動！`, 'accent');
  queueEffectBanner({ tag: `慈悲(${tierCost})`, title: c.name, desc: `コスト${tierCost}で慈悲効果を発動`, tone: 'violet', actor: p.label, duration: 1700 });
  if (cid === 'S2-067') {
    if (tierCost === 10) { breakSeals(opp, 2, null); }
    else if (tierCost === 9) { [...opp.altar].forEach(u => destroyUnit(opp, u)); }
    else if (tierCost === 8) { for (let k = 0; k < 2; k++) if (opp.hand.length) discardHandCardToGrave(opp, opp.hand.pop()); }
    else if (tierCost === 7) { queueAllyUnitPick(p, { title: "慈悲(7)：恩恵を付与する味方ユニットを選択", autoSortFn: (a, b) => effAtk(b) - effAtk(a), onConfirm: u => { u.extraEnkei = true; addLog(`慈悲(7)：${CARD_MAP[u.cid].name} に恩恵を付与！`, 'accent'); } }); }
    else if (tierCost === 6) { breakSeals(opp, 1, null); }
    else if (tierCost === 5) { drawCards(p, 2); }
    else if (tierCost === 4) { queueOppUnitPick(p, opp, { title: '慈悲(4)：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: "[無限の姿]ニャルラトホテプ'" }); }
    else if (tierCost === 3) { drawCards(p, 1); }
    else if (tierCost === 2) { if (p.seals.length === 0) drawCards(p, 1); }
    else if (tierCost === 1) { queueAllyUnitPick(p, { title: "慈悲(1)：ATK+100する味方ユニットを選択", autoSortFn: (a, b) => effAtk(b) - effAtk(a), onConfirm: u => { u.atkMod += 100; addLog(`慈悲(1)：${CARD_MAP[u.cid].name} のATK+100！`, 'accent'); } }); }
    else if (tierCost === 0) { queueHandPick(p, { title: "慈悲(0)：贄に置く手札を1枚選択", count: 1, onConfirm: cids => { cids.forEach(c => { discardHandCardToGrave(p, c); addLog(`慈悲(0)：${CARD_MAP[c].name} を贄に置いた`, 'info'); }); } }); }
  } else if (cid === 'S2-064') {
    if (tierCost === 9) { [...opp.altar].forEach(u => destroyUnit(opp, u)); }
    else if (tierCost === 5) { breakSeals(opp, 1, null); }
  } else if (cid === 'S2-095') {
    for (let k = 0; k < 2; k++) if (p.deck.length) p.grave.push(p.deck.pop());
  } else if (cid === 'S2-114') {
    drawCards(p, 1);
    queueOppUnitPick(p, opp, { title: '信仰の変化：ATK-100する相手神話生物を選択', effect: 'atk_down_100', filterFn: x => CARD_MAP[x.cid].type === '神話生物' && !x.immuneAtkDown, sourceName: '信仰の変化' });
  } else if (cid === 'S2-119') {
    if (tierCost === 6) queueOppUnitPick(p, opp, { title: '慈悲(6)：破壊する相手神話生物を選択', effect: 'destroy', filterFn: x => CARD_MAP[x.cid].type === '神話生物', sourceName: '[夢への一歩]いけにえ' });
    else if (tierCost === 4) { queueAllyUnitPick(p, { title: '慈悲(4)：ATK+100する味方ユニットを選択', autoSortFn: (a, b) => effAtk(b) - effAtk(a), onConfirm: u => { u.atkMod += 100; addLog(`慈悲(4)：${CARD_MAP[u.cid].name} のATK+100！`, 'accent'); } }); }
    else if (tierCost === 3) drawCards(p, 1);
  } else if (cid === 'S2-138') {
    drawCards(p, 1);
  } else if (cid === 'S2-182') {
    const su = summonUnit(p, cid, true, { source: 'hand', silenced: true, forceSilence: true });
    if (su) su.atkMod = 100 - (CARD_MAP[cid].atk || 0);
    return;
  } else if (cid === 'S2-183') {
    if (isAutoActor(p)) {
      executeS2183Effect(p, opp, opp.altar.length >= 2 ? 'all' : 'single');
    } else {
      pendingModalQueue.push({ type: 's2183_choice', pid: p.pid, oppPid: opp.pid });
    }
  }
  p.grave.push(cid);
  checkStateDeaths();
}
function executeS2183Effect(p, opp, mode) {
  if (mode === 'all') {
    opp.altar.forEach(x => {
      if (!x.immuneAtkDown) {
        x.tempAtkMod = (x.tempAtkMod || 0) - 200;
        x.tempAtkUntilTurn = G.turn;
      }
    });
    addLog(`[解放されし力]クトゥルフ（慈悲6）：このターン相手全体のATK-200！`, 'accent');
  } else {
    queueOppUnitPick(p, opp, { title: '[解放されし力]クトゥルフ（慈悲6）：ATK-600する相手ユニットを選択', effect: 'atk_down_custom', amount: 600, filterFn: x => !x.immuneAtkDown, sourceName: '[解放されし力]クトゥルフ' });
  }
  checkStateDeaths();
}
function executeS2069Reveal(p, topCid) {
  const tc = CARD_MAP[topCid];
  if (!tc) { pushExile(p, topCid); return; }
  addLog(`[変幻自在の畏怖]ニャルラトホテプ：山札から ${tc.name} を公開し出た時効果を発動後、除外！`, 'accent');
  if (['神話生物', '探索者'].includes(tc.type)) {
    const ghost = summonUnit(p, topCid, true, { source: 'deck', s2069Ghost: true });
    if (ghost) {
      const gi = p.altar.indexOf(ghost);
      if (gi !== -1) p.altar.splice(gi, 1);
    }
    pushExile(p, topCid);
  } else if (tc.type === '呪文') {
    const exBefore = p.exile.length;
    resolveSpell(p, topCid);
    const gi = p.grave.lastIndexOf(topCid); if (gi !== -1) p.grave.splice(gi, 1);
    const mi = p.matReady.lastIndexOf(topCid); if (mi !== -1) p.matReady.splice(mi, 1);
    const ti = p.matTapped.lastIndexOf(topCid); if (ti !== -1) p.matTapped.splice(ti, 1);
    if (p.exile.length === exBefore) pushExile(p, topCid);
  } else if (tc.type === 'エリア') {
    playArea(p, topCid);
    if (G.area && G.area.cid === topCid) destroyCurrentArea(false);
    pushExile(p, topCid);
  } else if (tc.type === '魔法陣') {
    playMagicCircle(p, topCid);
    const mi = p.magicCircles.lastIndexOf(topCid);
    if (mi !== -1) p.magicCircles.splice(mi, 1);
    pushExile(p, topCid);
  } else {
    pushExile(p, topCid);
  }
  checkStateDeaths();
}
function activateS2069(p) {
  if (!p || p.s2069UsedTurn === G.turn || p.hand.length === 0 || p.deck.length === 0) return false;
  if (!p.altar.some(u => u.cid === 'S2-069' && !u.silenced && !u.stunned && !isLanternLocked(u))) return false;
  p.s2069UsedTurn = G.turn;
  queueHandPick(p, {
    title: '[変幻自在の畏怖]ニャルラトホテプ：贄に置く手札を1枚選択',
    count: 1,
    autoPickFn: (valid, need) => [...valid].sort((a, b) => (CARD_MAP[b.cid]?.cost || 0) - (CARD_MAP[a.cid]?.cost || 0)).slice(0, need).map(x => x.idx),
    onConfirm: cids => {
      if (cids[0]) discardHandCardToGrave(p, cids[0]);
      if (p.deck.length > 0) executeS2069Reveal(p, p.deck.pop());
    }
  });
  return true;
}

function triggerSignEffect(ownerP, oppP, cid, freeNoCost = false) {
  const c = CARD_MAP[cid];
  const wasFree = freeNoCost || consumeFreeSign(ownerP, cid);
  const cost = wasFree ? 0 : (c.cost || 0);
  if (cost > 0) {
    if (usableManaCount(ownerP) < cost) return false;
    payCost(ownerP, cost, 'tap');
  }
  const si = ownerP.signs.indexOf(cid);
  if (si !== -1) ownerP.signs.splice(si, 1);
  ownerP.grave.push(cid);
  SFX.spell();
  addLog(`【印発動】${ownerP.label}の ${c.name}${wasFree ? '（無コスト）' : ''}！`, 'danger');
  showCutin('印発動', `${c.name}`, cid);
  if (cid === 'S2-025') { breakSeals(oppP, 2, null); }
  else if (cid === 'S2-046') {
    const ti = ownerP.hand.findIndex(x => CARD_MAP[x].name.includes('ティンダロスの猟犬') && canFreeSummonCard(x, 'hand'));
    if (ti !== -1 && altarSlots(ownerP) < 6 && ownerP.noFreeSummonTurn < G.turn) { const [got] = ownerP.hand.splice(ti, 1); summonUnit(ownerP, got, true, { source: 'hand' }); }
  } else if (cid === 'S2-075') {
    addLog(`【黒い風'】現在行動中のターンを強制終了する！`, 'danger');
    G.forceEndTurn = true;
  } else if (cid === 'S2-123') {
    queueOppUnitPick(ownerP, oppP, { title: '意味ある犠牲：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '意味ある犠牲' });
  } else if (cid === 'S2-135') {
    drawCards(ownerP, 1);
  } else if (cid === 'S2-137') {
    breakSeals(oppP, 1, null);
  } else if (cid === 'S2-142') {
    const isAuto = (G.mode === 'cpu' && ownerP.pid === 1) || (G.mode === 'online' && ownerP.pid !== G.perspective);
    if (isAuto) {
      const lowOpp = oppP.altar.filter(u => (CARD_MAP[u.cid]?.cost || 0) <= 6);
      if (lowOpp.length >= 2) { [...lowOpp].forEach(u => destroyUnit(oppP, u)); addLog(`【沈黙の印】コスト6以下の相手ユニットをすべて破壊！`, 'danger'); }
      else if (oppP.seals.length > 0) { breakSeals(oppP, 1, null); addLog(`【沈黙の印】相手封印を1枚外した！`, 'danger'); }
      else { drawCards(ownerP, 2); addLog(`【沈黙の印】2枚ドロー！`, 'accent'); }
    } else {
      pendingModalQueue.push({ type: 'silence_sign_pick', pid: ownerP.pid });
    }
  } else if (cid === 'S2-143') {
    if (ownerP.deck.length) ownerP.matReady.push(ownerP.deck.pop());
  }
  checkStateDeaths();
  return true;
}

function canPlayCard(p, cid) {
  const opp = G.players[1 - p.pid], c = CARD_MAP[cid], cost = effectiveCost(p, cid);
  const isUnit = ['神話生物', '探索者'].includes(c.type);
  const freeBlocked = isUnit && p.noFreeSummonTurn >= G.turn;
  const sacReq = getFormlessSacReq(cid);
  const sacCount = sacReq ? p.altar.filter(isFormlessSpawn).length : 0;
  const canSacFree = !freeBlocked && sacReq > 0 && sacCount >= sacReq;
  const canS2Free = !freeBlocked && ((cid === 'S2-029' && p.altar.filter(isVanillaUnit).length >= 5) || (cid === 'S2-154' && p.hand.length === 1));
  const canPossessForced = (cid === 'S2-087' || cid === 'S2-103') && p.altar.some(getPossessHostFilter(cid));
  const needsSlot = ['神話生物', '探索者', '魔法陣', '儀式', '印'].includes(c.type);
  const altarFull = needsSlot && altarSlots(p) >= 6;
  if (altarFull && !canSacFree && !canPossessForced) return { ok: false, cost, canNormal: false, canSacFree: false, sacReq, reason: '祭壇の上限（6枠）に達しています' };
  const availMana = usableManaCount(p) + ((G.area && G.area.cid === 'S1-055' && !isUndergroundTunnelActive()) ? p.grave.length : 0);
  const canNormal = (!altarFull || canPossessForced) && ((cost <= availMana) || canS2Free);
  if (!canNormal && !canSacFree) {
    return {
      ok: false,
      cost,
      canNormal: false,
      canSacFree: false,
      sacReq,
      reason: sacReq ? `マナ不足(必要:${cost}) / 落とし子${sacCount}/${sacReq}体` : `マナ不足 (必要:${cost})`
    };
  }
  if (cid === 'S1-035' && virtualGrave(p) < 10) return { ok: false, reason: '自分の贄が10枚必要' };
  if (cid === 'S1-038' && virtualGrave(opp) < 15) return { ok: false, reason: '相手の贄が15枚必要' };
  if (cid === 'RE1-008' && virtualGrave(opp) < 10) return { ok: false, reason: '相手の贄が10枚必要' };
  if (cid === 'RE1-003') {
    const modCnt = p.altar.filter(hasAtkMod).length + opp.altar.filter(hasAtkMod).length;
    if (modCnt < 4) return { ok: false, reason: 'ATK補正ユニットが4体以上必要' };
  }
  if (cid === 'RE1-007' && virtualGrave(p) < 5) return { ok: false, reason: '自身の贄が5枚以上必要' };
  if (cid === 'S1-049' && p.altar.length > 0) return { ok: false, reason: '祭壇に他の味方がいると自壊' };
  if (cid === 'S1-041' && graveCount(p) < 4) return { ok: false, reason: '贄が4枚必要' };
  if (cid === 'S1-040' && graveCount(p) < 3) return { ok: false, reason: '贄が3枚必要' };
  if (cid === 'S1-042' && graveCount(p) < 5) return { ok: false, reason: '贄が5枚必要' };
  if (cid === 'S1-039' && graveCount(p) < 5) return { ok: false, reason: '贄が5枚必要' };
  if (p.cantSummonTurn === G.turn && isUnit) return { ok: false, reason: 'G・ダオロス全解放効果によりこのターン祭壇に出せない' };
  if (G.area && G.area.cid === 'S2-007' && G.area.owner !== p.pid && isUnit && (c.cost || 0) >= 7) return { ok: false, reason: '狂気山脈の効果で7コスト以上は出せない' };
  if (cid === 'S2-026' && p.altar.filter(isVanillaUnit).length < 2) return { ok: false, reason: '効果なしの生命系が祭壇に2体必要' };
  if (['神話生物', '探索者', '魔法陣', '儀式', '印', 'エリア'].includes(c.type) && typeof c.cost === 'number' && p.lanternLockedCosts && p.lanternLockedCosts.some(lc => lc.cost === c.cost && G.turn < lc.untilTurn)) {
    return { ok: false, reason: `南瓜のランタンによりコスト${c.cost}のカードは祭壇に出せない` };
  }
  if (cid === 'S2-052' && (isUndergroundTunnelActive() || !p.grave.some(g => CARD_MAP[g]?.name.includes("'")))) return { ok: false, reason: "贄に「'」のカードが1枚以上必要" };
  if (cid === 'S2-011' && p.s2011PlayedTurn === G.turn) return { ok: false, reason: 'このカードは1ターンに1度しか出せない' };
  if (cid === 'S2-062' && p.s2062PlayedTurn === G.turn) return { ok: false, reason: 'このカードは1ターンに1度しか出せない' };
  if (cid === 'S2-173' && p.altar.filter(x => x.cid === 'S2-173').length >= 2) return { ok: false, reason: '祭壇に2体までしか出せない' };
  if (cid === 'S2-165' && virtualGrave(p) < 50) return { ok: false, reason: '自身の贄が50枚以上必要' };
  return { ok: true, cost: canS2Free ? 0 : cost, canNormal, canSacFree, sacReq };
}
function drawCards(p, n = 1, opts = {}) {
  let drawn = 0;
  for (let i = 0; i < n; i++) {
    if (p.deck.length === 0) { declareWinner(1 - p.pid, `${p.label}の山札が尽きたため勝利！`); return false; }
    p.hand.push(p.deck.pop());
    drawn++;
  }
  if (drawn > 0) {
    p.s2173PromptedTurn = 0;
    if (!opts.skipForest && G.area && G.area.cid === 'S2-174' && !isAutoActor(p) && !pendingModalQueue.some(t => t.type === 's2174_forest_exile' && t.pid === p.pid)) {
      if (p.hand.length > 0 || p.matReady.some(x => x !== '__COIN__') || p.matTapped.some(x => x !== '__COIN__') || p.grave.length > 0) {
        pendingModalQueue.push({ type: 's2174_forest_exile', pid: p.pid });
      }
    }
  }
  SFX.draw(); return true;
}
function payCost(p, cost, mode = 'tap') {
  for (let i = 0; i < cost; i++) {
    let ri = -1;
    for (let j = p.matReady.length - 1; j >= 0; j--) {
      if (p.matReady[j] !== 'S2-097') { ri = j; break; }
    }
    if (ri !== -1) {
      const [m] = p.matReady.splice(ri, 1);
      if (m === '__COIN__') continue;
      if (mode === 'grave') p.grave.push(m); else p.matTapped.push(m);
    } else if (G.area && G.area.cid === 'S1-055' && p.grave.length) {
      pushExile(p, p.grave.pop());
    } else break;
  }
}
function payCostMixed(p, tapCount, graveIndices) {
  const sortedIdx = [...graveIndices].sort((a, b) => b - a);
  const sentNames = [];
  for (const gi of sortedIdx) {
    if (gi >= 0 && gi < p.matReady.length && p.matReady[gi] !== 'S2-097') {
      const [m] = p.matReady.splice(gi, 1);
      if (m === '__COIN__') continue;
      p.grave.push(m);
      sentNames.push(CARD_MAP[m].name);
    }
  }
  for (let i = 0; i < tapCount; i++) {
    let ri = -1;
    for (let j = p.matReady.length - 1; j >= 0; j--) {
      if (p.matReady[j] !== 'S2-097') { ri = j; break; }
    }
    if (ri !== -1) {
      const [m] = p.matReady.splice(ri, 1);
      if (m !== '__COIN__') p.matTapped.push(m);
    } else if (G.area && G.area.cid === 'S1-055' && p.grave.length) {
      pushExile(p, p.grave.pop());
    } else break;
  }
  if (sentNames.length) {
    addLog(`コスト支払：タップ${tapCount} ＋ 贄送り${sentNames.length}（${sentNames.join('、')}）`, 'info');
  }
}
function checkStateDeaths() {
  let changed = true;
  while (changed) {
    changed = false;
    const liveUids = new Set([...G.players[0].altar, ...G.players[1].altar].map(x => x.uid));
    for (const p of G.players) {
      for (const t of p.altar) {
        if (t.stunLockedByUids && t.stunLockedByUids.length) {
          const before = t.stunLockedByUids.length;
          t.stunLockedByUids = t.stunLockedByUids.filter(id => liveUids.has(id));
          if (t.stunLockedByUids.length < before && t.stunLockedByUids.length === 0 && !t.stunFreePermanent && t.stunned) {
            t.stunned = false;
            addLog(`【硬直解除】ガタノソアが場を離れたため、${CARD_MAP[t.cid].name} の硬直が解除された！`, 'accent');
            changed = true;
          }
        }
      }
      for (const u of p.altar.filter(x => effAtk(x) <= 0)) {
        if (p.altar.includes(u)) { addLog(`${CARD_MAP[u.cid].name} はATK0以下で破壊された`, 'danger'); destroyUnit(p, u, 'atk0'); changed = true; }
      }
      const oppP = G.players[1 - p.pid];
      for (const u of [...p.altar]) {
        if (!p.altar.includes(u)) continue;
        if (u.cid === 'S2-094' && !u.silenced && oppP.altar.length === 0) {
          addLog(`暗黒の魔物'：相手祭壇にユニットがいないため自壊した`, 'danger');
          destroyUnit(p, u, 's2094_empty');
          changed = true;
        } else if (u.cid === 'S2-068' && !u.ridingUnder && !u._awaitingRide) {
          addLog(`[冒涜的な招来]無貌の神'：下にカードがないため効果不発で自壊した`, 'danger');
          u.silenced = true;
          destroyUnit(p, u, 's2068_no_under');
          changed = true;
        }
      }
    }
  }
}
function destroyUnit(p, u, reason = '', killerUnit = null, killerMeta = null) {
  const idx = p.altar.indexOf(u); if (idx === -1) return;
  if (u.indestructibleUntilTurn && u.indestructibleUntilTurn >= G.turn && reason !== 'atk0') {
    addLog(`【黄金の蜂蜜酒】${CARD_MAP[u.cid].name} は破壊を耐えた！`, 'accent');
    return;
  }
  if (u.cid === 'S1-094' && !u.hasEverAttacked && reason !== 'atk0' && reason !== 'battle') {
    addLog(`【神に見捨てられし者】攻撃するまで破壊されないため耐えた！`, 'accent');
    return;
  }
  if (reason !== 'atk0' && CARD_MAP[u.cid].name.includes('ゾン・メザマレック') && p.altar.some(x => x !== u && x.cid === 'S2-034' && !x.silenced && !x.stunned)) {
    addLog(`【ポール・トリガーディス】${CARD_MAP[u.cid].name} は破壊されない！`, 'accent');
    return;
  }
  if (u.ridingUnder && reason !== 'atk0') {
    const underCid = u.ridingUnder;
    const underTurn = u.ridingUnderTurn;
    u.ridingUnder = null;
    u.ridingUnderTurn = null;
    p.grave.push(underCid);
    addLog(`【ライド身代わり】下の ${CARD_MAP[underCid].name} が代わりに破壊され、${CARD_MAP[u.cid].name} は祭壇に残った！`, 'accent');
    queueEffectBanner({ tag: 'ライド身代わり', title: CARD_MAP[u.cid].name, desc: `${CARD_MAP[underCid].name}が破壊を肩代わりした！`, tone: 'gold', actor: p.label, duration: 1650 });
    if (underCid === 'S2-044' && underTurn === G.turn && p.deck.length) {
      p.matReady.push(p.deck.pop());
      addLog(`【福音】[共闘]ミ=ゴ：山札上1枚をマナゾーンへ！`, 'accent');
    }
    if (u.possessingUnder) {
      const pCid = u.possessingUnder;
      u.possessingUnder = null;
      spawnDetachedUnit(p, pCid);
    }
    return;
  }
  if (reason !== 'atk0' && reason !== 's2094_empty' && reason !== 's2068_no_under' && reason !== 's2121_sub' && u.cid !== 'S2-121') {
    const sub = p.altar.find(x => x !== u && x.cid === 'S2-121' && !x.silenced && !x.stunned && !isLanternLocked(x));
    if (sub) {
      p.altar.splice(p.altar.indexOf(sub), 1);
      p.grave.push(sub.cid);
      addLog(`[食用人間]いけにえ：${CARD_MAP[u.cid].name} の破壊を無効化し、代わりに贄に置かれた！`, 'accent');
      return;
    }
  }
  const opp = G.players[1 - p.pid];
  if (u.cid === 'S1-034' && p.grave.length > 0) {
    p.altar.splice(idx, 1); pushExile(p, u.cid); pushExile(p, p.grave.pop());
    addLog(`[寒波巻き起こす風]イタクァの効果で相手の封印を1つ外した！`, 'accent');
    breakSeals(opp, 1, null); return;
  }
  if (u.cid === 'S1-074') {
    const fsIdx = [];
    p.grave.forEach((g, i) => { if (isFormlessSpawn(g)) fsIdx.push(i); });
    if (fsIdx.length >= 5) {
      fsIdx.slice(-5).reverse().forEach(gi => pushExile(p, p.grave.splice(gi, 1)[0]));
      addLog(`[底知れぬ増幅]無形の落とし子：贄の無形の落とし子5体を除外して祭壇に残った！`, 'accent');
      queueEffectBanner({ tag: '破壊耐性', title: CARD_MAP[u.cid].name, desc: '贄の無形の落とし子5体を除外して祭壇に残った！', tone: 'violet', actor: p.label, duration: 1700 });
      return;
    }
  }
  p.altar.splice(idx, 1); p.grave.push(u.cid);
  if (u.possessingUnder) {
    const pCid = u.possessingUnder;
    u.possessingUnder = null;
    spawnDetachedUnit(p, pCid);
  }
  if (u.cid === 'S1-094' && (killerUnit || killerMeta)) {
    const killerEnkei = killerMeta ? !!killerMeta.enkei : hasRawEnkei(killerUnit);
    const killerGuard = killerMeta ? !!killerMeta.guard : isGuardian(killerUnit);
    if (killerEnkei) {
      addLog(`【神に見捨てられし者】恩恵持ちによって破壊されたため、すべての恩恵持ちユニットを破壊！`, 'danger');
      [...G.players[0].altar].filter(hasRawEnkei).forEach(x => destroyUnit(G.players[0], x, 's094_wipe'));
      [...G.players[1].altar].filter(hasRawEnkei).forEach(x => destroyUnit(G.players[1], x, 's094_wipe'));
    }
    if (killerGuard) {
      addLog(`【神に見捨てられし者】守護持ちによって破壊されたため、すべての守護持ちユニットを破壊！`, 'danger');
      [...G.players[0].altar].filter(isGuardian).forEach(x => destroyUnit(G.players[0], x, 's094_wipe'));
      [...G.players[1].altar].filter(isGuardian).forEach(x => destroyUnit(G.players[1], x, 's094_wipe'));
    }
  }
  if ((u.cid === 'S1-064' || u.cid === 'S1-068') && p.deck.length > 0) p.grave.push(p.deck.pop());
  if (u.cid === 'RE1-006') { for (let k = 0; k < 2; k++) if (p.deck.length > 0) p.grave.push(p.deck.pop()); }
  if (u.cid === 'S1-087') { drawCards(p, 1); addLog(`いけにえの破壊時効果で1ドロー！`, 'info'); }
  if (p.s2040Turn === G.turn) { drawCards(p, 1); addLog(`【サーマーの儀式】自軍破壊により1ドロー！`, 'accent'); }
  if (p.signs.includes('S2-123') && opp.altar.length) { triggerSignEffect(p, opp, 'S2-123'); }
  if (u.cid === 'S2-071' && !u.silenced && altarSlots(p) < 6 && p.noFreeSummonTurn < G.turn) {
    queueGravePick(p, {
      title: "[型なき千の姿]無貌の神'：贄から無コスト召喚する[']カードを選択（任意）",
      count: 1,
      optional: true,
      filterFn: g => g !== 'S2-071' && CARD_MAP[g].name.includes("'") && ['神話生物', '探索者'].includes(CARD_MAP[g].type) && canFreeSummonCard(g, 'grave'),
      autoSortFn: (a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0),
      onConfirm: cids => {
        const pk = cids[0]; if (!pk) return;
        addLog(`[型なき千の姿]無貌の神'：贄から ${CARD_MAP[pk].name} を無コスト召喚！`, 'accent');
        summonUnit(p, pk, true, { source: 'grave' });
      }
    });
  }
  if (u.cid === 'S2-158' && !u.silenced && CARD_MAP[p.godId].name.includes('クトゥルフ')) {
    const gi = p.grave.lastIndexOf('S2-158');
    if (gi !== -1) { p.grave.splice(gi, 1); p.matReady.push('S2-158'); addLog(`【寵愛を受けし者】破壊時にマナゾーンへ置かれた！`, 'accent'); }
  }
  if (u.cid === 'S2-173' && !u.silenced) {
    const gi = p.grave.lastIndexOf('S2-173');
    if (gi !== -1) { p.deck.push(p.grave.splice(gi, 1)[0]); p.deck = shuffle(p.deck); addLog(`[悠久の堕落]ツァトゥグアは破壊時に山札へ戻った！`, 'accent'); }
  }
  if (u.cid === 'S2-022' && !u.silenced) { const gi = p.grave.lastIndexOf(u.cid); if (gi !== -1) { p.grave.splice(gi, 1); p.matReady.push(u.cid); addLog(`[運命に逆らう]ウボ=サスラの雛がマナゾーンへ置かれた！`, 'accent'); } }
  if (u.summonedThisTurn && !u.silenced) {
    if (u.cid === 'S2-039') { drawCards(p, 2); addLog(`【福音】ミ=ゴ：山札から2枚ドロー！`, 'accent'); }
    else if (u.cid === 'S2-041') { drawCards(p, 1); addLog(`【福音】[不快なる羽音]ミ=ゴ：1枚ドロー！`, 'accent'); }
    else if (u.cid === 'S2-042' && opp.altar.length) { queueOppUnitPick(p, opp, { title: '【福音】[雪男]ミ=ゴ：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '[雪男]ミ=ゴの福音' }); }
    else if (u.cid === 'S2-044' && p.deck.length) { p.matReady.push(p.deck.pop()); addLog(`【福音】[共闘]ミ=ゴ：山札上1枚をマナへ！`, 'accent'); }
    else if (u.cid === 'S2-051') { if (p.deck.length) p.grave.push(p.deck.pop()); if (p.deck.length) p.matReady.push(p.deck.pop()); addLog(`【福音】暗黒を剝ぎ取るもの：山札上から1枚ずつ贄とマナへ！`, 'accent'); }
    else if (u.cid === 'S2-053' || u.cid === 'S2-057') { addLog(`【福音】${CARD_MAP[u.cid].name}：相手のゴッドの封印を1枚外す！`, 'accent'); breakSeals(opp, 1, null); }
    else if (u.cid === 'S2-059') { drawCards(p, 2); addLog(`【福音】[逃れられぬ恐怖]ティンダロスの猟犬：2枚ドロー！`, 'accent'); }
    else if (u.cid === 'S2-155') { drawCards(p, 1); addLog(`【福音】[墓場からの腐臭]グール：1枚ドロー！`, 'accent'); }
    else if (u.cid === 'S2-156') { drawCards(p, 1); addLog(`【福音】[囚われはりつけ]グール：1ドロー＆相手封印1枚外し！`, 'accent'); breakSeals(opp, 1, null); }
    else if (u.cid === 'S2-146' && opp.hand.length) { discardHandCardToGrave(opp, opp.hand.pop()); addLog(`【福音】[姿見し哀れなるもの]いけにえ：相手の手札を1枚贄に置いた！`, 'accent'); }
    else if (u.cid === 'S2-130' && p.hand.length > 0) {
      queueOptionalConfirm(p, {
        title: '[死の先触れ崇拝する]チョーチョー人（福音）',
        desc: '手札から1枚をマナゾーンに置きますか？',
        yesLabel: 'マナに置く',
        noLabel: '置かない',
        autoYes: p.hand.length >= 2,
        onYes: () => {
          queueHandPick(p, {
            title: 'チョーチョー人（福音）：マナゾーンに置く手札を1枚選択',
            count: 1,
            autoPickFn: (valid, need) => [...valid].sort((a, b) => (CARD_MAP[b.cid]?.cost || 0) - (CARD_MAP[a.cid]?.cost || 0)).slice(0, need).map(x => x.idx),
            onConfirm: cids => { cids.forEach(mc => { p.matReady.push(mc); addLog(`【福音】チョーチョー人：${CARD_MAP[mc].name} をマナゾーンへ！`, 'accent'); }); }
          });
        }
      });
    }
  }
  if (u.cid === 'S1-088') {
    if (p.deck.some(x => x === 'S1-087' || x === 'S1-088' || x === 'S1-089')) {
      queueOptionalConfirm(p, {
        title: '[犠牲の経験]いけにえ（任意効果）',
        desc: '山札から「いけにえ」または「狂信者」を1枚手札に加えますか？',
        yesLabel: '手札に加える',
        onYes: () => {
          const si = p.deck.findIndex(x => x === 'S1-087' || x === 'S1-088' || x === 'S1-089');
          if (si !== -1) { const [got] = p.deck.splice(si, 1); p.hand.push(got); addLog(`[犠牲の経験]いけにえの効果で ${CARD_MAP[got].name} を手札に加えた！`, 'accent'); }
        }
      });
    }
  }
  if (u.cid === 'S1-069' && p.altar.some(isFormlessSpawn)) {
    const isAuto = (G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective);
    if (isAuto) {
      const altarFs = p.altar.filter(isFormlessSpawn);
      const totCost = altarFs.reduce((s, x) => s + (CARD_MAP[x.cid].cost || 0), 0);
      const pool = [...p.hand, ...p.grave].filter(g => isFormlessSpawn(g) && (CARD_MAP[g].cost || 0) <= totCost && g !== 'S1-069');
      if (pool.length) {
        const best = pool.sort((a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0))[0];
        altarFs.forEach(fu => destroyUnit(p, fu));
        const hi = p.hand.indexOf(best);
        if (hi !== -1) p.hand.splice(hi, 1); else p.grave.splice(p.grave.indexOf(best), 1);
        addLog(`[1つに溶けゆく]無形の落とし子の効果で ${CARD_MAP[best].name} を無コスト召喚！`, 'accent');
        summonUnit(p, best, true, { source: hi !== -1 ? 'hand' : 'grave' });
      }
    } else {
      pendingModalQueue.push({ type: 's069_fuse', pid: p.pid });
    }
  }
}
function executeOppUnitEffect(actorP, oppP, u, effect, sourceName, sourceUid = null, amount = 0) {
  if (!oppP.altar.includes(u)) return;
  const cname = CARD_MAP[u.cid].name;
  const killerUnit = sourceUid != null ? actorP.altar.find(x => x.uid === sourceUid) || null : null;
  if (effect === 'destroy') {
    SFX.destroy();
    addLog(`${sourceName}で ${cname} を破壊！`, 'accent');
    queueEffectBanner({ tag: '効果破壊', title: sourceName, desc: `${oppP.label}の「${cname}」を破壊した`, tone: 'crimson', actor: actorP.label, duration: 1800 });
    destroyUnit(oppP, u, '', killerUnit);
  } else if (effect === 'stun') {
    SFX.spell();
    u.stunned = true;
    if (sourceUid != null) {
      if (!u.stunLockedByUids) u.stunLockedByUids = [];
      if (!u.stunLockedByUids.includes(sourceUid)) u.stunLockedByUids.push(sourceUid);
    } else {
      u.stunFreePermanent = true;
    }
    addLog(`${sourceName}で ${cname} が硬直！`, 'accent');
    queueEffectBanner({ tag: '硬直付与', title: sourceName, desc: `${oppP.label}の「${cname}」を硬直させた`, tone: 'violet', actor: actorP.label, duration: 1700 });
  } else if (effect === 'exile') {
    SFX.destroy();
    oppP.altar.splice(oppP.altar.indexOf(u), 1);
    pushExile(oppP, u.cid);
    addLog(`${sourceName}で ${cname} を除外！`, 'accent');
    queueEffectBanner({ tag: '効果除外', title: sourceName, desc: `${oppP.label}の「${cname}」をゲームから除外した`, tone: 'violet', actor: actorP.label, duration: 1800 });
  } else if (effect === 'atk_down_100') {
    SFX.spell();
    if (!u.immuneAtkDown) u.atkMod -= 100;
    addLog(`${sourceName}で ${cname} のATK-100！`, 'accent');
    queueEffectBanner({ tag: 'ATK減少', title: sourceName, desc: `${oppP.label}の「${cname}」のATKを-100した`, tone: 'violet', actor: actorP.label, duration: 1600 });
  } else if (effect === 'atk_down_500') {
    SFX.spell();
    if (!u.immuneAtkDown) u.atkMod -= 500;
    addLog(`${sourceName}で ${cname} のATK-500！`, 'accent');
    queueEffectBanner({ tag: 'ATK減少', title: sourceName, desc: `${oppP.label}の「${cname}」のATKを-500した`, tone: 'violet', actor: actorP.label, duration: 1600 });
  } else if (effect === 'atk_down_custom') {
    SFX.spell();
    if (!u.immuneAtkDown && amount > 0) u.atkMod -= amount;
    addLog(`${sourceName}で ${cname} のATK-${amount}！`, 'accent');
    queueEffectBanner({ tag: 'ATK減少', title: sourceName, desc: `${oppP.label}の「${cname}」のATKを-${amount}した`, tone: 'violet', actor: actorP.label, duration: 1600 });
  } else if (effect === 'lantern_lock') {
    SFX.spell();
    u.lanternLockedUntilTurn = G.turn + 2;
    addLog(`${sourceName}で ${cname} は次の自ターンまで守護・攻撃・能力不可！`, 'accent');
    queueEffectBanner({ tag: '行動封印', title: sourceName, desc: `${oppP.label}の「${cname}」を次の自ターンまで封じた`, tone: 'violet', actor: actorP.label, duration: 1700 });
  } else if (effect === 'to_mana') {
    SFX.mana();
    oppP.altar.splice(oppP.altar.indexOf(u), 1);
    oppP.matTapped.push(u.cid);
    addLog(`${sourceName}で ${cname} をマナゾーンへ送った！`, 'accent');
    queueEffectBanner({ tag: 'マナ送り', title: sourceName, desc: `${oppP.label}の「${cname}」をマナゾーンへ送った`, tone: 'mana', actor: actorP.label, duration: 1700 });
  } else if (effect === 'swap_control') {
    const allyU = actorP.altar.find(x => x.uid === sourceUid);
    if (allyU && oppP.altar.includes(u)) {
      actorP.altar.splice(actorP.altar.indexOf(allyU), 1);
      oppP.altar.splice(oppP.altar.indexOf(u), 1);
      u.owner = actorP.pid; u.summonedThisTurn = true;
      allyU.owner = oppP.pid; allyU.summonedThisTurn = true;
      actorP.altar.push(u);
      oppP.altar.push(allyU);
      SFX.spell();
      addLog(`【スワップ】${sourceName}：${CARD_MAP[allyU.cid].name} と相手の ${cname} の所有権を入れ替えた！`, 'danger');
    }
  }
  checkStateDeaths();
}

function isAutoActor(actorP) {
  return (G.mode === 'cpu' && actorP.pid === 1) || (G.mode === 'online' && actorP.pid !== G.perspective);
}

function queueHandPick(actorP, { title, desc = '', count = 1, filterFn = () => true, autoPickFn = null, onConfirm }) {
  const validIdxs = actorP.hand.map((cid, idx) => ({ cid, idx })).filter(x => filterFn(x.cid, x.idx));
  if (!validIdxs.length) return;
  const need = Math.min(count, validIdxs.length);
  if (isAutoActor(actorP)) {
    const pickedIdxs = autoPickFn ? autoPickFn(validIdxs, need) : validIdxs.slice(-need).map(x => x.idx);
    const sortedDesc = [...new Set(pickedIdxs)].sort((a, b) => b - a);
    const pickedCids = sortedDesc.map(i => actorP.hand.splice(i, 1)[0]).reverse();
    onConfirm(pickedCids);
    return;
  }
  pendingModalQueue.push({ type: 'custom_hand_pick', pid: actorP.pid, title, desc, count: need, filterFn, onConfirm });
}

function queueAllyUnitPick(actorP, { title, desc = '', filterFn = () => true, autoSortFn = null, onConfirm }) {
  const cands = actorP.altar.filter(u => filterFn(u));
  if (!cands.length) return;
  if (isAutoActor(actorP)) {
    const ordered = autoSortFn ? [...cands].sort(autoSortFn) : [...cands];
    onConfirm(ordered[0]);
    return;
  }
  pendingModalQueue.push({ type: 'custom_ally_pick', pid: actorP.pid, title, desc, filterFn, onConfirm });
}

function queueGravePick(actorP, { title, desc = '', count = 1, filterFn = () => true, autoSortFn = null, optional = false, onConfirm }) {
  const valid = actorP.grave.map((cid, idx) => ({ cid, idx })).filter(x => filterFn(x.cid, x.idx));
  if (!valid.length) return;
  const need = Math.min(count, valid.length);
  if (isAutoActor(actorP)) {
    const ordered = autoSortFn ? [...valid].sort((a, b) => autoSortFn(a.cid, b.cid)) : [...valid].reverse();
    const chosenIdxs = ordered.slice(0, need).map(x => x.idx).sort((a, b) => b - a);
    const pickedCids = chosenIdxs.map(i => actorP.grave.splice(i, 1)[0]).reverse();
    onConfirm(pickedCids);
    return;
  }
  pendingModalQueue.push({ type: 'custom_grave_pick', pid: actorP.pid, title, desc, count: need, filterFn, optional, onConfirm });
}

function queueOptionalConfirm(actorP, { title, desc, yesLabel = '発動する', noLabel = '発動しない', autoYes = true, onYes, onNo = null }) {
  if (isAutoActor(actorP)) {
    if (autoYes) onYes();
    else if (onNo) onNo();
    return;
  }
  pendingModalQueue.push({ type: 'custom_confirm', pid: actorP.pid, title, desc, yesLabel, noLabel, onYes, onNo });
}

function queueManaPick(actorP, { title, desc = '', count = 1, onConfirm }) {
  const pool = [];
  actorP.matReady.forEach((cid, idx) => { if (cid !== '__COIN__') pool.push({ zone: 'matReady', idx, cid }); });
  actorP.matTapped.forEach((cid, idx) => { if (cid !== '__COIN__') pool.push({ zone: 'matTapped', idx, cid }); });
  if (!pool.length) return;
  const need = Math.min(count, pool.length);
  if (isAutoActor(actorP)) {
    const chosen = [...pool].sort((a, b) => (CARD_MAP[a.cid]?.cost || 0) - (CARD_MAP[b.cid]?.cost || 0)).slice(0, need);
    const byZone = { matReady: [], matTapped: [] };
    chosen.forEach(x => byZone[x.zone].push(x.idx));
    const pickedCids = [];
    for (const z of ['matReady', 'matTapped']) {
      byZone[z].sort((a, b) => b - a).forEach(i => pickedCids.push(actorP[z].splice(i, 1)[0]));
    }
    onConfirm(pickedCids);
    return;
  }
  pendingModalQueue.push({ type: 'custom_mana_pick', pid: actorP.pid, title, desc, count: need, onConfirm });
}

function getUnitMadnessOptions(p, u) {
  if (!G || !u || u.stunned || isLanternLocked(u) || (G.area && G.area.cid === 'S2-037')) return [];
  const opts = [];
  const c = CARD_MAP[u.cid];
  if (!u.silenced && c) {
    if (u.cid === 'S2-011') opts.push({ key: 'unit_s2011', label: '狂気：次に出す神話生物のコストを-1する' });
    if (u.cid === 'S2-013') opts.push({ key: 'unit_s2013', label: '狂気：相手の神話生物1体のATKを-500する' });
    if (u.cid === 'S2-015' && p.altar.some(x => CARD_MAP[x.cid].name.includes('[テケリ・リ]古のもの'))) opts.push({ key: 'unit_s2015', label: '共鳴・狂気：相手の封印を2枚外す' });
    if (u.cid === 'S2-070' && p.seals.length === 0) opts.push({ key: 'unit_s2070', label: '天啓・狂気：相手のユニットを1体破壊する' });
    if (u.cid === 'S2-128') opts.push({ key: 'unit_s2128', label: '狂気：山札からカードを2枚引く' });
    if (u.cid === 'S2-171') opts.push({ key: 'unit_s2171', label: '狂気：相手盤面全てのATKを一瞬だけ-500する' });
    if (u.cid === 'S2-179' && G.players[1 - p.pid].altar.filter(hasAtkMod).length >= 6) opts.push({ key: 'unit_s2179', label: '狂気：相手のATK補正あり生命系をすべて破壊' });
  }
  if (p.godId === 'S2-001' && p.seals.length === 0 && p.usedDaoMadnessTurn !== G.turn) {
    opts.push({ key: 'god_dao', label: 'G・ダオロス狂気（1T1回）：相手の封印を1枚外す' });
  }
  const modelCnt = p.magicCircles.filter(c => c === 'S2-049').length;
  for (let i = 0; i < modelCnt; i++) {
    opts.push({ key: 'mc_draw', label: `ダオロスの模型・狂気${modelCnt > 1 ? `(${i + 1})` : ''}：カードを1枚引く` });
  }
  if (p.magicCircles.includes('S2-043')) {
    opts.push({ key: 'mc_mana', label: '狂気の造形・狂気：このカードをマナゾーンに置く' });
  }
  return opts;
}

function executeAllMadnessEffects(p, u) {
  const opts = getUnitMadnessOptions(p, u);
  if (!opts.length) return;
  const opp = G.players[1 - p.pid];
  const cname = CARD_MAP[u.cid].name;
  const uCid = u.cid;
  if (!G.matPlaced && !G.actedMain) G.actedMain = true;
  SFX.destroy();
  addLog(`【狂気発動】${cname} が自壊し、${opts.length}件の狂気効果を同時発動！`, 'accent');
  destroyUnit(p, u);
  let movedToMana = false;
  for (const o of opts) {
    if (o.key === 'god_dao') {
      p.usedDaoMadnessTurn = G.turn;
      addLog(`　↳ G・ダオロス狂気：相手の封印を1枚外す！`, 'accent');
      breakSeals(opp, 1, null);
    } else if (o.key === 'mc_draw') {
      addLog(`　↳ ダオロスの模型・狂気：1ドロー！`, 'accent');
      drawCards(p, 1);
    } else if (o.key === 'mc_mana' && !movedToMana) {
      const gi = p.grave.lastIndexOf(uCid);
      if (gi !== -1) {
        p.matReady.push(p.grave.splice(gi, 1)[0]);
        movedToMana = true;
        addLog(`　↳ 狂気の造形・狂気：${cname} をマナゾーンへ置いた！`, 'accent');
      }
    } else if (o.key === 'unit_s2011') {
      p.nextMythosCostDiscount = (p.nextMythosCostDiscount || 0) + 1;
      addLog(`　↳ 狂気：次に出す神話生物のコスト-1！`, 'accent');
    } else if (o.key === 'unit_s2013') {
      addLog(`　↳ 狂気：相手神話生物1体のATK-500！`, 'accent');
      queueOppUnitPick(p, opp, { title: `${cname}（狂気）：ATK-500する相手神話生物を選択`, effect: 'atk_down_500', filterFn: x => CARD_MAP[x.cid].type === '神話生物' && !x.immuneAtkDown, sourceName: cname });
    } else if (o.key === 'unit_s2015') {
      addLog(`　↳ 共鳴・狂気：相手の封印を2枚外す！`, 'accent');
      breakSeals(opp, 2, null);
    } else if (o.key === 'unit_s2070') {
      addLog(`　↳ 天啓・狂気：相手ユニット1体破壊！`, 'accent');
      queueOppUnitPick(p, opp, { title: `${cname}（天啓・狂気）：破壊する相手ユニットを選択`, effect: 'destroy', filterFn: () => true, sourceName: cname });
    } else if (o.key === 'unit_s2128') {
      addLog(`　↳ 狂気：2枚ドロー！`, 'accent');
      drawCards(p, 2);
    } else if (o.key === 'unit_s2171') {
      addLog(`　↳ 狂気：相手盤面全てのATKを一瞬-500！`, 'accent');
      const affected = opp.altar.filter(x => !x.immuneAtkDown);
      affected.forEach(x => { x.atkMod -= 500; });
      checkStateDeaths();
      affected.forEach(x => { if (opp.altar.includes(x)) x.atkMod += 500; });
    } else if (o.key === 'unit_s2179') {
      addLog(`　↳ [醜き顔]深き者ども・狂気：相手のATK補正ありユニットをすべて破壊！`, 'danger');
      [...opp.altar].filter(hasAtkMod).forEach(x => destroyUnit(opp, x));
    }
  }
  checkStateDeaths();
}

function queueOppUnitPick(actorP, oppP, { title, effect, filterFn, count = 1, sourceName, front = false, sourceUid = null, amount = 0, emptyReason = '' }) {
  const cands = oppP.altar.filter(x => !isStealthed(x) && !isUntargetable(x) && filterFn(x));
  const isAuto = (G.mode === 'cpu' && actorP.pid === 1) || (G.mode === 'online' && actorP.pid !== G.perspective);
  if (!cands.length) {
    let reason = emptyReason || '条件を満たす相手ユニットがいないため不発';
    if (oppP.altar.length === 0) reason = '相手の祭壇にユニットがいないため不発';
    else if (oppP.altar.some(x => filterFn(x) && (isStealthed(x) || isUntargetable(x)))) reason = '対象候補が「隠匿」または「効果で選択されない」のため選べませんでした';
    addLog(`【${sourceName || '効果'}】${reason}`, 'info');
    if (!isAuto) showToast(`${sourceName || '効果'}：${reason}`, 'warn');
    return;
  }
  if (isAuto) {
    const picks = [...cands].sort((a, b) => effAtk(b) - effAtk(a)).slice(0, count);
    picks.forEach(pk => executeOppUnitEffect(actorP, oppP, pk, effect, sourceName, sourceUid, amount));
    return;
  }
  const task = {
    type: 'pick_opp_unit',
    pid: actorP.pid,
    oppPid: oppP.pid,
    title,
    effect,
    uids: cands.map(u => u.uid),
    remaining: Math.min(count, cands.length),
    sourceName,
    sourceUid,
    amount
  };
  if (front) pendingModalQueue.unshift(task);
  else pendingModalQueue.push(task);
}

function summonUnit(p, cid, freeSummon = false, opts = {}) {
  const opp = G.players[1 - p.pid], c = CARD_MAP[cid];
  const origin = opts.source || 'hand';
  const isGhost = !!opts.s2069Ghost;
  const fromDetach = !!opts.fromDetach;
  const skipOnEntry = !!opts.skipOnEntry;
  const returnCardToOrigin = () => {
    if (isGhost || fromDetach) return;
    if (origin === 'grave') p.grave.push(cid);
    else if (origin === 'deck') p.deck.push(cid);
    else p.hand.push(cid);
  };
  if (!isGhost) {
    if (cid === 'S2-011' && p.s2011PlayedTurn === G.turn) {
      addLog(`${c.name} は1ターンに1度しか出せない`, 'info');
      returnCardToOrigin(); return null;
    }
    if (cid === 'S2-062' && p.s2062PlayedTurn === G.turn) {
      addLog(`${c.name} は1ターンに1度しか出せない`, 'info');
      returnCardToOrigin(); return null;
    }
    if (cid === 'S2-173' && p.altar.filter(x => x.cid === 'S2-173').length >= 2) {
      addLog(`${c.name} は祭壇に2体までしか出せない`, 'info');
      returnCardToOrigin(); return null;
    }
    if (freeSummon && !fromDetach && !canFreeSummonCard(cid, origin)) {
      addLog(`${c.name} は条件により無コスト／贄から召喚できない`, 'info');
      returnCardToOrigin(); return null;
    }
    if (!fromDetach && p.cantSummonTurn === G.turn && ['神話生物', '探索者'].includes(c.type)) {
      addLog(`G・ダオロス全解放の召喚制限により ${c.name} を祭壇に出せなかった`, 'danger');
      returnCardToOrigin(); return null;
    }
    if (freeSummon && !fromDetach && p.noFreeSummonTurn >= G.turn) {
      addLog(`無コスト召喚制限により ${c.name} を出せなかった`, 'info');
      returnCardToOrigin(); return null;
    }
    if (!freeSummon && CARD_MAP[cid]?.type === '神話生物' && (p.nextMythosCostDiscount || 0) > 0) p.nextMythosCostDiscount = 0;
    if (!freeSummon && ['神話生物', '探索者'].includes(CARD_MAP[cid]?.type) && (p.nextUnitCostDiscount || 0) > 0) p.nextUnitCostDiscount = 0;
    if (freeSummon && !fromDetach && opp.signs.includes('S2-122')) {
      if (triggerSignEffect(opp, p, 'S2-122')) { p.grave.push(cid); addLog(`【禁忌の無贄】無コストの ${c.name} を無効化し破壊！`, 'danger'); return null; }
    }
    if (!fromDetach && opp.signs.includes('S1-083') && ['神話生物', '探索者'].includes(c.type) && canAffordSign(opp, 'S1-083')) {
      opp.signs.splice(opp.signs.indexOf('S1-083'), 1); if (!consumeFreeSign(opp, 'S1-083')) payCost(opp, CARD_MAP['S1-083'].cost || 5, 'tap'); opp.grave.push('S1-083');
      pushExile(p, cid); SFX.destroy();
      addLog(`【印発動】[見開く目]エルダーサイン！ ${c.name} の召喚を無効化しゲームから除外！`, 'danger');
      showCutin('印発動', `[見開く目]エルダーサイン：${c.name} を除外！`, 'S1-083');
      return null;
    }
    if (!fromDetach && opp.signs.includes('S1-081') && canAffordSign(opp, 'S1-081')) {
      opp.signs.splice(opp.signs.indexOf('S1-081'), 1); if (!consumeFreeSign(opp, 'S1-081')) payCost(opp, CARD_MAP['S1-081'].cost || 4, 'tap'); opp.grave.push('S1-081');
      returnCardToOrigin();
      SFX.spell();
      addLog(`【印発動】暗黒の呪文！ ${c.name} を元の場所（${origin === 'grave' ? '贄' : origin === 'deck' ? '山札' : '手札'}）へ戻した！`, 'danger');
      showCutin('印発動', `暗黒の呪文：${c.name} を差し戻し！`, 'S1-081');
      return null;
    }
    if (!fromDetach && !skipOnEntry && (cid === 'S2-087' || cid === 'S2-103')) {
      const possessHosts = p.altar.filter(getPossessHostFilter(cid));
      if (possessHosts.length > 0) {
        if (isAutoActor(p) || possessHosts.length === 1) {
          const host = [...possessHosts].sort((a, b) => effAtk(b) - effAtk(a))[0];
          attachPossess(p, host, cid);
          checkStateDeaths();
          return host;
        } else {
          pendingModalQueue.push({ type: 'possess_host_pick', pid: p.pid, possessCid: cid, hostUids: possessHosts.map(x => x.uid) });
          return null;
        }
      }
    }
    for (const x of [...p.altar]) if (x.cid === 'S1-049') destroyUnit(p, x);
    if (altarSlots(p) >= 6) {
      addLog(`祭壇が満杯（6枠上限）のため ${c.name} を出せなかった`, 'info');
      returnCardToOrigin(); return null;
    }
    if (cid === 'S2-011') p.s2011PlayedTurn = G.turn;
    if (cid === 'S2-062') p.s2062PlayedTurn = G.turn;
  }
  let s2024Bonus = 0;
  if (c.type === '神話生物' && p.nextMythosCreateMod) {
    const cMod = p.nextMythosCreateMod;
    p.nextMythosCreateMod = null;
    s2024Bonus = cMod.bonusAtk || 0;
    opts = { ...opts, silenced: true, _createAtkBonus: s2024Bonus };
  }
  const u = makeUnit(cid, p.pid, freeSummon);
  if (opts._createAtkBonus) u.atkMod += opts._createAtkBonus;
  const preservedByVanillaRule = !!(opts.silenced && !opts.forceSilence && isTreatedAsVanillaByCard(p, cid, u.uid));
  if (opts.silenced && !u.immuneOwnGodDebuff && !preservedByVanillaRule && cid !== 'S1-094') u.silenced = true;
  if (opts._createAtkBonus !== undefined) {
    addLog(`【生物の創造】${c.name} は${preservedByVanillaRule ? '効果保持で' : '効果を失い'}、ATK+${opts._createAtkBonus}で祭壇へ！`, 'accent');
  }
  p.altar.push(u); SFX.summon();
  addLog(`${p.label}が ${c.name} を召喚${freeSummon ? '（無コスト）' : ''}`, 'info');
  queueEffectBanner({
    tag: freeSummon ? '無コスト召喚' : `${c.type}召喚`,
    title: c.name,
    desc: `ATK ${effAtk(u)}${c.kw.length ? ' ／ ' + c.kw.join('・') : ''}`,
    tone: 'gold',
    actor: p.label,
    duration: 1450
  });
  if (effAtk(u) <= 0) { destroyUnit(p, u); return null; }

  if (!skipOnEntry) {
  if (cid === 'RE1-013' && !u.silenced) { if (p.deck.length) { p.matReady.push(p.deck.pop()); addLog(`${c.name}：山札から1枚をマナゾーンに置いた`, 'accent'); } }
  else if ((cid === 'S1-006' || cid === 'RE1-001') && !u.silenced) {
    queueOppUnitPick(p, opp, { title: 'クトゥルフの落とし子：破壊する相手ユニットを選択', effect: 'destroy', filterFn: hasAtkMod, sourceName: 'クトゥルフの落とし子', emptyReason: 'ATKに補正のかかっている相手ユニットがいません（免疫：ATKダウン持ち等は対象外）' });
  } else if (cid === 'S1-007' && !u.silenced) {
    queueOppUnitPick(p, opp, { title: 'ガタノソア：硬直させる相手ユニットを選択', effect: 'stun', filterFn: x => !x.stunned && !x.immuneStun && effAtk(x) < effAtk(u), sourceName: 'ガタノソアの効果', sourceUid: u.uid, emptyReason: 'ATKがガタノソア未満で未硬直（硬直免疫なし）の相手ユニットがいません' });
  } else if (cid === 'S1-010') {
    let cnt = 0;
    opp.altar.forEach(ou => {
      if (!ou.immuneStun && effAtk(ou) >= 500) {
        ou.stunned = true;
        if (!ou.stunLockedByUids) ou.stunLockedByUids = [];
        if (!ou.stunLockedByUids.includes(u.uid)) ou.stunLockedByUids.push(u.uid);
        cnt++;
      }
    });
    if (cnt > 0) addLog(`[忌々しき石眼]ガタノソア&イソグサ：ATK500以上の相手${cnt}体を硬直させた！`, 'accent');
  } else if (cid === 'S1-008') {
    if (p.hand.includes('S1-009')) {
      queueOptionalConfirm(p, {
        title: '[深淵の忌まわしきもの]イソグサ（任意効果）',
        desc: '手札から「[テレパシー媒体]イソグサ像」を無コストで祭壇に出しますか？',
        yesLabel: '無コストで出す',
        onYes: () => { const imgI = p.hand.indexOf('S1-009'); if (imgI !== -1) { p.hand.splice(imgI, 1); playMagicCircle(p, 'S1-009'); } }
      });
    }
    if (p.altar.some(x => CARD_MAP[x.cid].name.includes('ガタノソア'))) {
      const di = p.deck.indexOf('S1-010');
      if (di !== -1) {
        p.hand.push(p.deck.splice(di, 1)[0]); p.deck = shuffle(p.deck);
        addLog(`イソグサ共鳴『ガタノソア』！ 山札から[忌々しき石眼]ガタノソア&イソグサを手札に加えた！`, 'accent');
      }
    }
  } else if (cid === 'S1-015') {
    opp.altar.forEach(ou => { if (!ou.immuneStun) { ou.stunned = true; ou.stunFreePermanent = true; } });
    addLog(`[大団円]ガタノソア&イソグサ&ゾス&クティーラ：相手盤面すべてを硬直させた！`, 'accent');
    const dhNames = ['ダゴン', 'ハイドラ'].filter(kw => p.hand.some(hc => CARD_MAP[hc].name.includes(kw) && CARD_MAP[hc].type === '神話生物'));
    if (dhNames.length) {
      queueOptionalConfirm(p, {
        title: '[大団円]ガタノソア&イソグサ&ゾス&クティーラ（任意効果）',
        desc: `手札から「${dhNames.join('」「')}」を無コストで祭壇に出しますか？`,
        yesLabel: '無コストで出す',
        onYes: () => {
          ['ダゴン', 'ハイドラ'].forEach(kw => {
            const hi = p.hand.findIndex(hc => CARD_MAP[hc].name.includes(kw) && CARD_MAP[hc].type === '神話生物');
            if (hi !== -1) { const [got] = p.hand.splice(hi, 1); summonUnit(p, got, true, { source: 'hand' }); }
          });
        }
      });
    }
  } else if (cid === 'S1-061' && p.grave.length > 0) {
    const isAuto = (G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective);
    if (isAuto) {
      const best = [...p.grave].sort((a, b) => (CARD_MAP[b].cost || 0) - (CARD_MAP[a].cost || 0))[0];
      p.grave.splice(p.grave.indexOf(best), 1); p.hand.push(best);
      addLog(`[星間宇宙飛行]ビヤーキー：贄から ${CARD_MAP[best].name} を手札に回収！`, 'accent');
    } else {
      pendingModalQueue.push({ type: 's061_grave_to_hand', pid: p.pid });
    }
  } else if (cid === 'RE1-010') {
    for (let i = 0; i < 2; i++) if (p.deck.length) p.grave.push(p.deck.pop());
    addLog(`RE：[退廃の加速する蜂蜜酒]ビヤーキー：山札の上から2枚を贄に置いた`, 'info');
    if (opts.fromHoneyMead) {
      if (p.grave.length >= 10 || opp.altar.length >= 2) {
        const exCount = p.grave.length;
        while (p.grave.length) pushExile(p, p.grave.pop());
        [...p.altar].filter(x => x.uid !== u.uid).forEach(x => destroyUnit(p, x));
        [...opp.altar].forEach(x => destroyUnit(opp, x));
        let sb = 0; if (exCount >= 10) sb += 2; if (exCount >= 20) sb += 2;
        addLog(`RE：加速ビヤーキー：贄${exCount}枚を全除外＆全体破壊！${sb > 0 ? `相手封印を${sb}枚外した！` : ''}`, 'danger');
        if (sb > 0) breakSeals(opp, sb, u);
      } else {
        for (let i = 0; i < 3; i++) if (p.deck.length) pushExile(p, p.deck.pop());
        if (p.grave.length) p.matReady.push(p.grave.pop());
        if (p.grave.length) p.hand.push(p.grave.pop());
        addLog(`RE：加速ビヤーキー：山札3枚除外＆贄から1枚マナ・1枚手札回収`, 'accent');
      }
    }
  } else if (cid === 'S1-062') {
    for (let i = 0; i < 2; i++) if (p.deck.length) p.grave.push(p.deck.pop());
    addLog(`[加速する蜂蜜酒]ビヤーキー：山札の上から2枚を贄に置いた`, 'info');
    if (opts.fromHoneyMead) {
      const isAuto = (G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective);
      if (isAuto) {
        if (opp.altar.length >= 2) executeS062Option(p, u, 2);
        else executeS062Option(p, u, 1);
      } else {
        pendingModalQueue.push({ type: 's062_choice', pid: p.pid, uid: u.uid });
      }
    }
    } else if (cid === 'S1-011') {
    const yugCnt = p.grave.filter(g => g === 'S1-097').length;
    if (yugCnt > 0) {
      queueOptionalConfirm(p, {
        title: '[深みに棲まうもの]ゾス=オムモグ（任意効果）',
        desc: `贄から「[ゾス=オムモグの従者]ユグ」を${Math.min(2, yugCnt)}体、無コストで祭壇に出しますか？`,
        yesLabel: '無コストで出す',
        onYes: () => { for (let i = 0; i < 2; i++) { const yi = p.grave.indexOf('S1-097'); if (yi !== -1) { p.grave.splice(yi, 1); summonUnit(p, 'S1-097', true, { source: 'grave' }); } } }
      });
    }
  } else if (cid === 'S1-012') drawCards(p, 1);
  else if (cid === 'S1-016') {
    drawCards(p, 1); addLog(`[深き者どもの父]ダゴン：山札から1枚引いた`, 'accent');
    if (p.altar.some(x => CARD_MAP[x.cid].name.includes('ハイドラ'))) {
      for (let i = 0; i < 2; i++) if (p.deck.length) p.grave.push(p.deck.pop());
      queueOppUnitPick(p, opp, { title: 'ダゴン共鳴『ハイドラ』：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: 'ダゴン共鳴『ハイドラ』' });
    }
  } else if (cid === 'RE1-002' && p.altar.some(x => CARD_MAP[x.cid].name.includes('ハイドラ'))) {
    for (let i = 0; i < 2; i++) if (p.deck.length) p.grave.push(p.deck.pop());
    queueOppUnitPick(p, opp, { title: 'ダゴン共鳴『ハイドラ』：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: 'ダゴン共鳴『ハイドラ』' });
  } else if (cid === 'S1-033') {
    for (let i = 0; i < 3; i++) if (opp.deck.length) opp.grave.push(opp.deck.pop());
    if (p.deck.length) p.matReady.push(p.deck.pop()); if (p.deck.length) p.grave.push(p.deck.pop());
  } else if (cid === 'S1-034') { for (let i = 0; i < 3; i++) if (p.deck.length) p.grave.push(p.deck.pop()); }
  else if (cid === 'S1-036' && p.altar.some(x => CARD_MAP[x.cid].name.includes('ツァール')) && p.grave.length >= 5) {
    for (let i = 0; i < 5; i++) pushExile(p, p.grave.pop()); addLog(`ロイガー共鳴『ツァール』で相手封印を2つ外す！`, 'accent'); breakSeals(opp, 2, u);
  } else if (cid === 'S1-037' && p.altar.some(x => CARD_MAP[x.cid].name.includes('ロイガー')) && p.grave.length >= 3) {
    for (let i = 0; i < 3; i++) pushExile(p, p.grave.pop()); u.extraDuo = true; addLog(`ツァール共鳴『ロイガー』でデュオ獲得！`, 'accent');
  } else if (cid === 'S1-051') { for (let i = 0; i < 4; i++) if (p.deck.length) pushExile(p, p.deck.pop()); }
  else if (cid === 'S1-072' && p.hand.length > 0) {
    const isAuto = (G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective);
    if (isAuto) {
      if (p.hand.length >= 2) {
        let pickI = 0;
        p.hand.forEach((hc, i) => { if ((CARD_MAP[hc].cost || 0) > (CARD_MAP[p.hand[pickI]].cost || 0)) pickI = i; });
        const [mc] = p.hand.splice(pickI, 1);
        p.matReady.push(mc); SFX.mana();
        addLog(`[不定形なる塊]無形の落とし子の効果で${p.label}が手札から1枚をマナゾーンに置いた`, 'accent');
      }
    } else {
      pendingModalQueue.push({ type: 's072_hand_to_mana', pid: p.pid });
    }
  } else if (cid === 'S1-073') {
    if (p.seals.length > 0) {
      p.pendingReseal = (p.pendingReseal || 0) + 1;
      addLog(`[肥大する形なき者]無形の落とし子：自身の封印を1つ外し、次ターン開始時に1つ付け直す`, 'accent');
      breakSeals(p, 1, null);
    } else {
      addLog(`[肥大する形なき者]無形の落とし子：封印0のため守護を獲得！`, 'accent');
    }
  } else if (cid === 'S1-074') {
    addLog(`[底知れぬ増幅]無形の落とし子：相手の封印を2つ外す！`, 'accent');
    breakSeals(opp, 2, u);
  }   else if (cid === 'S1-075' && freeSummon && opp.altar.length) {
    queueOppUnitPick(p, opp, { title: 'ツァトゥグァの末裔：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: 'ツァトゥグァの末裔' });
  } else if (cid === 'S1-076' && freeSummon) { drawCards(p, 1); addLog(`ヴーアミ族で1枚ドロー！`, 'info'); }
  else if (cid === 'S1-021' && !u.silenced) {
    const s021Opts = getS021AreaOptions(p);
    if (s021Opts.length > 0) {
      if (isAutoActor(p)) {
        const pref = s021Opts.find(o => o.cid === 'S1-030') || s021Opts[0];
        activateS021Area(p, pref.cid, pref.from);
      } else {
        pendingModalQueue.push({ type: 's021_area_pick', pid: p.pid });
      }
    }
  }
  else if (cid === 'S1-077') {
    for (let i = 0; i < 3; i++) if (p.deck.length) pushExile(p, p.deck.pop());
    const cands = p.grave.filter(g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && canFreeSummonCard(g, 'grave'));
    if (cands.length && altarSlots(p) < 6 && p.noFreeSummonTurn < G.turn) { const pk = cands.sort((a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0))[0]; p.grave.splice(p.grave.indexOf(pk), 1); summonUnit(p, pk, true, { source: 'grave' }); }
    if (freeSummon) {
      breakSeals(p, 1, null);
      breakSeals(opp, 1, u);
      opp.onlyFreeAttackTurn = G.turn + 1;
      addLog(`[狂気呼ぶ蠢き]ツァトゥグアの落とし子：次の1ターン、${opp.label}は攻撃・封印外しに無コスト召喚ユニットしか使えない！`, 'danger');
    }
  } else if (cid === 'S1-078' && p.deck.length) p.matReady.push(p.deck.pop());
  else if (cid === 'S1-047' && p.deck.length) { p.grave.push(p.deck.pop()); addLog(`黄色の印の兄弟団の効果で山札上1枚を贄に置いた`, 'info'); }
  else if (cid === 'S1-089') {
    const sac = p.altar.find(x => x !== u && CARD_MAP[x.cid].name.includes('いけにえ'));
    if (sac) { destroyUnit(p, sac); u.atkMod += 200; u.extraPierce = true; addLog(`狂信者共鳴『いけにえ』！ ATK+200＆貫通獲得！`, 'accent'); }
  }
  }
  if (!skipOnEntry && !u.silenced) {
    if (cid === 'S2-008') {
      if (p.seals.length > 0) {
        queueOptionalConfirm(p, {
          title: '[反旗翻す]ショゴス（任意効果）',
          desc: '自身のゴッドの封印を1つ外しますか？（外した場合、ATK+300＆守護を獲得）',
          yesLabel: '封印を1つ外す',
          onYes: () => { if (p.seals.length > 0 && p.altar.includes(u)) { u.atkMod += 300; u.extraGuardian = true; addLog(`[反旗翻す]ショゴス：自身の封印を1つ外しATK+300＆守護を獲得！`, 'accent'); breakSeals(p, 1, null); } }
        });
      }
    } else if (cid === 'S2-012') {
      drawCards(p, 1);
      if (p.hand.length >= 4) opp.noFreeSummonTurn = G.turn + 1;
    } else if (cid === 'S2-022') {
      u.atkMod += p.grave.length * 100;
    } else if (cid === 'S2-027') {
      queueAllyUnitPick(p, { title: 'ウボ=サスラの雛：道連れを付与する効果なし味方を選択', filterFn: x => x !== u && isVanillaUnit(x), autoSortFn: (a, b) => effAtk(b) - effAtk(a), onConfirm: van => { van.extraDeathlink = true; addLog(`ウボ=サスラの雛：${CARD_MAP[van.cid].name} に道連れを付与！`, 'accent'); } });
    } else if (cid === 'S2-182') {
      const vCnt = p.altar.filter(isVanillaUnit).length;
      if (vCnt > 0) {
        drawCards(p, vCnt);
        addLog(`[働く奴隷]いけにえ：効果なし${vCnt}体→${vCnt}枚ドロー！`, 'accent');
      }
    } else if (cid === 'S2-051') {
      if (p.seals.length > 0) {
        queueOptionalConfirm(p, {
          title: '暗黒を剝ぎ取るもの（任意効果）',
          desc: '自身のゴッドの封印を1つ外しますか？',
          yesLabel: '封印を1つ外す',
          onYes: () => { if (p.seals.length > 0) { addLog(`暗黒を剝ぎ取るもの：自身の封印を1つ外した！`, 'accent'); breakSeals(p, 1, null); } }
        });
      }
    } else if (cid === 'S2-062') {
      if (p.seals.length === 0 && p.deck.length) { p.matReady.push(p.deck.pop()); addLog(`【天啓】闇をさまようもの'：山札上1枚をマナゾーンへ！`, 'accent'); }
    } else if (cid === 'S2-063') {
      queueGravePick(p, { title: "ナイ神父'：贄から手札に回収するカードを1枚選択", count: 1, onConfirm: cids => { cids.forEach(got => { p.hand.push(got); addLog(`ナイ神父'：贄から ${CARD_MAP[got].name} を回収！`, 'accent'); }); } });
      if (opp.hand.length) { discardHandCardToGrave(opp, opp.hand.pop()); addLog(`ナイ神父'：相手の手札を1枚贄に置いた！`, 'accent'); }
      if (p.seals.length === 0) { addLog(`【天啓】ナイ神父'：相手のゴッドの封印を1枚外す！`, 'accent'); breakSeals(opp, 1, u); }
    } else if (cid === 'S2-033') {
      p.altar.forEach(x => { if (isVanillaUnit(x) && effAtk(x) <= 300) x.s2033ShieldUsed = false; });
      addLog(`[祖を求めて]ゾン・メザマレック：効果なし＆ATK300以下の味方に攻撃無効シールドを付与！`, 'accent');
    } else if (cid === 'S2-058') {
      const sacCands = p.altar.filter(x => x !== u);
      if (sacCands.length > 0) {
        if (isAutoActor(p)) {
          const _s58Gospel = ['S2-039','S2-041','S2-042','S2-044','S2-051','S2-053','S2-057','S2-059','S2-130','S2-146','S2-155','S2-156'];
          const pickSac = sacCands.filter(x => x.cid === 'S1-087' || x.cid === 'S1-088' || (x.summonedThisTurn && _s58Gospel.includes(x.cid)));
          let gain = 0;
          pickSac.forEach(x => { gain += Math.max(0, effAtk(x)); destroyUnit(p, x); });
          if (gain > 0 && p.altar.includes(u)) { u.atkMod += gain; addLog(`[透明な吸血鬼]星の精：味方${pickSac.length}体を破壊しATK+${gain}！`, 'accent'); }
        } else {
          pendingModalQueue.push({ type: 's2058_sac_pick', pid: p.pid, uid: u.uid });
        }
      }
    } else if (cid === 'S2-064') {
      [...opp.altar].forEach(ou => destroyUnit(opp, ou));
      while (opp.magicCircles.length) opp.grave.push(opp.magicCircles.pop());
      while (opp.rituals && opp.rituals.length) opp.grave.push(opp.rituals.pop().cid);
      while (opp.grave.length) pushExile(opp, opp.grave.pop());
      if (opp.seals.length > 0) breakSeals(opp, opp.seals.length, u);
      showCutin("アンブローズ・デクスター' 降臨", '相手盤面・儀式・魔法陣破壊＆贄全除外＆封印全解除！', 'S2-064');
    } else if (cid === 'S2-074') {
      if (!freeSummon && !isGhost && usableManaCount(p) > 0) {
        if (isAutoActor(p)) {
          const x = Math.min(usableManaCount(p), 3);
          if (x > 0) { payCost(p, x, 'tap'); u.atkMod += x * 100; addLog(`黒い雄牛'：追加コスト${x}→ATK+${x * 100}！`, 'accent'); }
        } else {
          pendingModalQueue.push({ type: 's2074_x_pick', pid: p.pid, uid: u.uid });
        }
      }
    } else if (cid === 'S2-079') {
      if (!Array.isArray(G.noSealBreakTurns)) G.noSealBreakTurns = [];
      for (const tn of [G.turn + 1, G.turn + 2]) if (!G.noSealBreakTurns.includes(tn)) G.noSealBreakTurns.push(tn);
      addLog(`チクタクマン'：次の双方ターン（T${G.turn + 1}・T${G.turn + 2}）はお互いに封印を外せない！`, 'danger');
    } else if (cid === 'S2-096') {
      if (p.deck.length) { pushExile(p, p.deck.pop()); addLog(`ジャック・オ・ランタン'：山札の上から1枚を除外した！`, 'info'); }
    } else if (cid === 'S2-128') {
      if (p.altar.some(x => CARD_MAP[x.cid].name.includes("暗黒のファラオ'"))) {
        queueOppUnitPick(p, opp, { title: "忌まわしき狩人（共鳴）：破壊する相手ユニットを選択", effect: 'destroy', filterFn: () => true, sourceName: '忌まわしき狩人' });
      }
      if (p.seals.length === 0) {
        addLog(`【天啓】忌まわしき狩人：相手の封印を1枚外す！`, 'accent');
        breakSeals(opp, 1, u);
      }
    } else if (cid === 'S2-141') {
      if (G.area && G.area.cid === 'S2-184') {
        destroyCurrentArea(true);
        addLog(`[ンカイ燃やす]クトゥグア（共鳴）：ンカイの森を破壊！`, 'accent');
        queueOppUnitPick(p, opp, { title: '[ンカイ燃やす]クトゥグア（共鳴）：破壊する相手神話生物を選択', effect: 'destroy', filterFn: x => CARD_MAP[x.cid].type === '神話生物', sourceName: '[ンカイ燃やす]クトゥグア' });
      }
    } else if (cid === 'S2-080') {
      drawCards(p, 1);
      const hasOtherAlly = p.altar.some(x => x !== u);
      const hasGraveUnit = !isUndergroundTunnelActive() && p.grave.some(g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && canFreeSummonCard(g, 'grave'));
      if (hasOtherAlly && hasGraveUnit && p.noFreeSummonTurn < G.turn) {
        const _s80Gospel = ['S1-087','S1-088','S2-039','S2-041','S2-042','S2-044','S2-051','S2-053','S2-057','S2-059','S2-071','S2-130','S2-146','S2-155','S2-156'];
        queueAllyUnitPick(p, {
          title: "シュゴラン'：贄とスワップする味方ユニットを選択",
          filterFn: x => x !== u,
          autoSortFn: (a, b) => effAtk(a) - effAtk(b),
          onConfirm: allyU => {
            queueGravePick(p, {
              title: "シュゴラン'：祭壇に出して破壊する贄ユニットを選択",
              count: 1,
              filterFn: g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && canFreeSummonCard(g, 'grave'),
              autoSortFn: (a, b) => (_s80Gospel.includes(b) ? 1 : 0) - (_s80Gospel.includes(a) ? 1 : 0) || (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0),
              onConfirm: cids => {
                if (!cids[0]) return;
                const ai = p.altar.indexOf(allyU);
                if (ai !== -1) { p.altar.splice(ai, 1); p.grave.push(allyU.cid); }
                const su = summonUnit(p, cids[0], true, { source: 'grave', skipOnEntry: true });
                if (su && p.altar.includes(su)) {
                  addLog(`シュゴラン'：${CARD_MAP[allyU.cid].name} と贄の ${CARD_MAP[cids[0]].name} をスワップし破壊！`, 'accent');
                  destroyUnit(p, su);
                }
              }
            });
          }
        });
      }
    } else if (cid === 'S2-083') {
      if (p.altar.some(x => x !== u) && opp.altar.some(x => !isStealthed(x) && !isUntargetable(x))) {
        queueAllyUnitPick(p, {
          title: "[激変を告げるもの]オールドワンの使者'：相手と入れ替える味方を選択",
          filterFn: x => x !== u,
          autoSortFn: (a, b) => effAtk(a) - effAtk(b),
          onConfirm: allyU => {
            queueOppUnitPick(p, opp, {
              title: "[激変を告げるもの]オールドワンの使者'：奪う相手ユニットを選択",
              effect: 'swap_control',
              sourceUid: allyU.uid,
              filterFn: () => true,
              sourceName: CARD_MAP['S2-083'].name
            });
          }
        });
      }
    } else if (cid === 'S2-151' && countSacrificeCircles(p) >= 2) {
      queueOptionalConfirm(p, {
        title: 'モルディギアン：贄喰らい2（任意）',
        desc: '祭壇の「いけにえ」魔法陣2枚を破壊し、相手のゴッドの封印を1枚外しますか？',
        yesLabel: '魔法陣2枚破壊→封印1外し',
        noLabel: '発動しない',
        autoYes: true,
        onYes: () => executeNiekurai(p, u)
      });
    } else if (cid === 'S2-153' && countSacrificeCircles(p) >= 1) {
      queueOptionalConfirm(p, {
        title: 'グール：贄喰らい1（任意）',
        desc: '祭壇の「いけにえ」魔法陣1枚を破壊し、攻撃・封印外し制限を解除しますか？',
        yesLabel: '魔法陣1枚破壊→解除',
        noLabel: '発動しない',
        autoYes: true,
        onYes: () => executeNiekurai(p, u)
      });
    } else if (cid === 'S2-161') {
      const capCnt = [...p.altar, ...opp.altar].filter(x => CARD_MAP[x.cid].name.includes('∩')).length;
      if (capCnt >= 5) {
        queueOppUnitPick(p, opp, { title: '[髯ある蛇]バイアティス：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '[髯ある蛇]バイアティス' });
      }
    } else if (cid === 'S2-162') {
      if (p.altar.filter(x => x.cid === 'S2-162').length >= 2) {
        const autoWorth = p.hand.some(hc => ['神話生物', '探索者'].includes(CARD_MAP[hc]?.type) && !canPlayCard(p, hc).ok && effectiveCost(p, hc) - 1 <= usableManaCount(p));
        queueOptionalConfirm(p, {
          title: '[蠢く黒]無形の落とし子∩（任意効果）',
          desc: '祭壇の同名2体を贄に置きますか？（次に出す神話生物・探索者のコスト-1）',
          yesLabel: '2体を贄に置く',
          noLabel: '場に残す',
          autoYes: autoWorth,
          onYes: () => {
            const copies = p.altar.filter(x => x.cid === 'S2-162').slice(0, 2);
            if (copies.length === 2) {
              copies.forEach(cp => { const ai = p.altar.indexOf(cp); if (ai !== -1) { p.altar.splice(ai, 1); p.grave.push(cp.cid); } });
              p.nextUnitCostDiscount = (p.nextUnitCostDiscount || 0) + 1;
              addLog(`[蠢く黒]無形の落とし子∩：同名2体を贄に置き、次の生命系コスト-1！`, 'accent');
            }
          }
        });
      }
    } else if (cid === 'S2-167') {
      while (p.hand.length) discardHandCardToGrave(p, p.hand.pop());
      drawCards(p, 1);
      const hasSeishin = p.magicCircles.some(m => CARD_MAP[m]?.name.includes('星辰の変化'))
        || (p.rituals || []).some(r => CARD_MAP[r.cid]?.name.includes('星辰の変化'))
        || p.signs.some(s => CARD_MAP[s]?.name.includes('星辰の変化'))
        || p.altar.some(x => CARD_MAP[x.cid]?.name.includes('星辰の変化'));
      if (hasSeishin) {
        while (p.grave.length) pushExile(p, p.grave.pop());
        while (opp.grave.length) pushExile(opp, opp.grave.pop());
        addLog(`[星辰エンディング]クトゥルフ（共鳴：星辰の変化）：お互いの贄をすべて除外！`, 'danger');
      }
      if (p.magicCircles.includes('S1-025')) {
        [...opp.altar].forEach(ou => { const oi = opp.altar.indexOf(ou); if (oi !== -1) { opp.altar.splice(oi, 1); pushExile(opp, ou.cid); } });
        addLog(`[星辰エンディング]クトゥルフ（共鳴：[揃いし破滅の時]星辰の変化）：相手ユニットをすべて除外！`, 'danger');
      }
    } else if (cid === 'S2-065') {
      const n = Math.min(4, p.grave.length - (p.grave.length % 2));
      if (n >= 2) { for (let k = 0; k < n; k++) pushExile(p, p.grave.pop()); drawCards(p, n / 2); addLog(`アフトゥ'：贄${n}枚を除外して${n / 2}枚ドロー！`, 'accent'); }
    } else if (cid === 'S2-070') {
      if (p.seals.length > 0) breakSeals(p, 1, null); else breakSeals(opp, 1, u);
    } else if (cid === 'S2-073') {
      const dc = p.seals.length === 0 ? 2 : 1;
      drawCards(p, dc); addLog(`暗黒のファラオ'：${dc}枚ドロー${dc === 2 ? '（天啓）' : ''}！`, 'accent');
    } else if (cid === 'S2-097' && p.seals.length === 0) {
      declareWinner(p.pid, `[邪神トリックスター]ニャルラトホテプの天啓効果により特殊勝利！`); return u;
    } else if (cid === 'S2-100') {
      const aA = p.altar.filter(x => CARD_MAP[x.cid].name.includes("アフトゥ'")).length;
      const aG = p.grave.filter(x => CARD_MAP[x].name.includes("アフトゥ'")).length;
      const aM = [...p.matReady, ...p.matTapped].filter(x => CARD_MAP[x] && CARD_MAP[x].name.includes("アフトゥ'")).length;
      const aH = p.hand.filter(x => CARD_MAP[x].name.includes("アフトゥ'")).length;
      if (aA === 4 && p.altar.length === 4 && aG === 4 && p.grave.length === 4 && aM >= 4 && aH === 4 && p.hand.length === 4) {
        declareWinner(p.pid, `[蠢く密林]アフトゥ'の条件を達成し特殊勝利！`); return u;
      }
    } else if (cid === 'S2-047') {
      const exps = opp.altar.filter(x => CARD_MAP[x.cid].type === '探索者' && !x.silenced && !isStealthed(x) && !isUntargetable(x));
      if (exps.length) {
        const tgt = exps.sort((a, b) => effAtk(b) - effAtk(a))[0];
        tgt.silenced = true;
        addLog(`脳缶：相手の ${CARD_MAP[tgt.cid].name} の効果を封じた！`, 'accent');
      }
    } else if (cid === 'S2-086') {
      if (p.deck.length <= 20) { u.atkMod += 200; u.extraEnkei = true; addLog(`緑の男'：山札20枚以下→ATK+200＆恩恵獲得！`, 'accent'); }
    } else if (cid === 'S2-092') {
      if (virtualGrave(p) <= 10) { u.extraDeathlink = true; addLog(`嘆きもだえるもの'：贄10枚以下→道連れ獲得！`, 'accent'); }
    } else if (cid === 'S2-146') {
      if (p.hand.length <= 2) u.atkMod += 100;
      if (p.hand.length === 0) { u.extraEnkei = true; addLog(`[姿見し哀れなるもの]いけにえ：手札0枚→恩恵獲得！`, 'accent'); }
    } else if (cid === 'S2-158') {
      u.atkMod += (p.altar.length - 1) * 100;
      if (p.altar.some(x => x !== u && CARD_MAP[x.cid].name.includes('クトゥルフ'))) { u.atkMod += 500; u.extraDuo = true; addLog(`寵愛を受けし者：共鳴『クトゥルフ』→ATK+500＆デュオ獲得！`, 'accent'); }
    } else if (cid === 'S2-171') {
      const modCnt = p.altar.filter(hasAtkMod).length;
      if (modCnt > 0) { drawCards(p, modCnt); addLog(`[狂気への呼び声]クトゥルフ：ATK補正あり${modCnt}体→${modCnt}枚ドロー！`, 'accent'); }
    } else if (cid === 'S2-172') {
      const vg = virtualGrave(p);
      if (vg >= 5) u.extraDuo = true;
      if (vg >= 10) { [...p.altar, ...opp.altar].filter(x => x !== u && hasAtkMod(x)).forEach(x => destroyUnit(G.players[x.owner], x)); }
      if (vg >= 15) u.extraEnkei = true;
    } else if (cid === 'S2-102') {
      if (p.deck.length) p.matReady.push(p.deck.pop());
      const runS2102Tenkei = () => {
        if (p.seals.length === 0) {
          if (p.matTapped.length) p.grave.push(p.matTapped.pop());
          else {
            let ri = -1;
            for (let j = p.matReady.length - 1; j >= 0; j--) if (p.matReady[j] !== '__COIN__' && p.matReady[j] !== 'S2-097') { ri = j; break; }
            if (ri !== -1) p.grave.push(p.matReady.splice(ri, 1)[0]);
          }
          destroyOrExileOppMana(p, opp, 'grave', 1);
          addLog(`【天啓】赤の女王'：お互いのマナを1枚ずつ贄に置いた！`, 'accent');
        }
      };
      if (p.seals.length > 0) {
        queueOptionalConfirm(p, {
          title: "赤の女王'（任意効果）",
          desc: `自身のゴッドの封印${p.seals.length}枚をすべて外し、マナゾーンに置きますか？（解放は発動しません）`,
          yesLabel: '全封印をマナへ',
          noLabel: '外さない',
          autoYes: false,
          onYes: () => {
            const moved = p.seals.splice(0);
            p.matReady.push(...moved);
            addLog(`赤の女王'：自身の封印${moved.length}枚をすべてマナゾーンに置いた！（解放なし）`, 'danger');
            runS2102Tenkei();
          }
        });
      } else {
        runS2102Tenkei();
      }
    } else if (cid === 'S2-119') {
      drawCards(p, 1); u.atkMod += p.altar.length * 100;
    } else if (cid === 'S2-155' && p.hand.length === 0) {
      addLog(`[墓場からの腐臭]グール：手札0枚のため相手封印を1枚外す！`, 'accent'); breakSeals(opp, 1, u);
    } else if (cid === 'S2-157') {
      drawCards(p, 1);
    } else if (cid === 'S2-165' && virtualGrave(p) >= 50) {
      declareWinner(p.pid, `[破滅の風]ハスター降臨（贄50枚以上）により特殊勝利！`); return u;
    } else if (cid === 'S2-178' && p.signs.length > 0) {
      drawCards(p, p.signs.length);
    } else if (cid === 'S2-009') {
      const scnt = Math.min(5, p.grave.filter(g => CARD_MAP[g].name.includes('ショゴス')).length);
      if (scnt > 0) {
        queueOptionalConfirm(p, {
          title: '[独立する高度文明]古のもの（任意効果）',
          desc: `贄の「ショゴス」${scnt}枚をこのカードの下に置いてATK+${scnt * 100}しますか？`,
          yesLabel: `${scnt}枚を下に置く`,
          onYes: () => {
            const shogs = [];
            for (let i = p.grave.length - 1; i >= 0 && shogs.length < 5; i--) {
              if (CARD_MAP[p.grave[i]].name.includes('ショゴス')) shogs.push(p.grave.splice(i, 1)[0]);
            }
            if (shogs.length && p.altar.includes(u)) { u.atkMod += shogs.length * 100; addLog(`[独立する高度文明]古のもの：贄のショゴス${shogs.length}体を下に敷きATK+${shogs.length * 100}！`, 'accent'); }
          }
        });
      }
    } else if (cid === 'S2-015') {
      queueGravePick(p, { title: '[主人の声真似テケリ リ]ショゴス：贄から回収するカードを1枚選択（任意）', count: 1, optional: true, onConfirm: cids => { cids.forEach(got => { p.hand.push(got); addLog(`[主人の声真似テケリ リ]ショゴス：贄から ${CARD_MAP[got].name} を回収！`, 'accent'); }); } });
      if (p.altar.some(x => CARD_MAP[x.cid].name.includes('古のもの'))) u.extraEnkei = true;
    } else if (cid === 'S2-129') {
      [...opp.altar].forEach(ou => destroyUnit(opp, ou));
      destroyOrExileOppMana(p, opp, 'exile', 2);
      p.altar.forEach(au => { au.atkMod += 100; au.extraRevenge = true; });
      showCutin('伝説なる二柱 降臨', '相手盤面全破壊＆相手マナ2除外＆自軍ATK+100＆リベンジ付与！', 'S2-129');
    } else if (cid === 'S2-140') {
      const toFlip = [...p.signs];
      if (toFlip.length) {
        showCutin('神の秩序の番人 ノーデンス', `裏向きの印 ${toFlip.length} 枚を無条件・無コストで一括発動！`, 'S2-140');
        toFlip.forEach(scid => triggerSignEffect(p, opp, scid, true));
      }
    } else if (cid === 'S2-180') {
      if (p.altar.some(x => CARD_MAP[x.cid].name.includes('ノーデンス'))) {
        const si = p.grave.findIndex(g => CARD_MAP[g].type === '印');
        if (si !== -1) { p.signs.push(p.grave.splice(si, 1)[0]); addLog(`[ノーデンスに仕える]ナイトゴーント：贄から印を1枚裏向きで再セット！`, 'accent'); }
      }
    } else if (cid === 'S2-183') {
      const modded = p.altar.filter(hasAtkMod).length;
      if (modded >= 6) { [...opp.altar].forEach(ou => destroyUnit(opp, ou)); addLog(`[解放されし力]クトゥルフ：ATK補正あり6体以上→相手盤面全破壊！`, 'danger'); }
      else if (modded >= 2) { breakSeals(opp, 1, u); addLog(`[解放されし力]クトゥルフ：ATK補正あり2体以上→相手封印1枚外し！`, 'accent'); }
    }
    if (c.name.includes('∩')) {
      if (p.altar.some(x => x.cid === 'S2-164' && !x.silenced)) { drawCards(p, 1); addLog(`[配下を従えて]クトゥルフ：∩召喚により1ドロー！`, 'accent'); }
      if (p.altar.some(x => x.cid === 'S2-163' && !x.silenced) && p.deck.length) { p.grave.push(p.deck.pop()); }
      if (p.altar.some(x => x.cid === 'S2-181' && !x.silenced)) { u.atkMod += 100; }
    }
    if (freeSummon && opp.signs.includes('S2-075')) {
      triggerSignEffect(opp, p, 'S2-075');
    }
    const darkRoomOn = G.area && G.area.cid === 'S2-037';
    if (!isGhost && !darkRoomOn && p.altar.includes(u)) {
      const hasDaoModel = p.magicCircles.includes('S2-049');
      const hasDaoMatModel = p.magicCircles.includes('S2-043');
      const hasDaoAwakened = p.godId === 'S2-001' && p.seals.length === 0 && p.usedDaoMadnessTurn !== G.turn;
      if (hasDaoModel || hasDaoMatModel || hasDaoAwakened) {
        const isAuto = (G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective);
        if (isAuto) {
          const hasGospel = ['S2-039', 'S2-041', 'S2-042', 'S2-044', 'S2-051', 'S2-053', 'S2-057', 'S2-059', 'S2-130', 'S2-146', 'S2-155', 'S2-156'].includes(cid);
          if ((hasDaoAwakened && (hasGospel || (c.cost || 0) <= 3)) || (hasDaoModel && hasGospel)) {
            executeAllMadnessEffects(p, u);
          }
        } else {
          /* Human players can activate Madness at any time during their turn via #btn-madness-act */
        }
      }
    }
  }
  if (isGhost) {
    const gi = p.altar.indexOf(u);
    if (gi !== -1) p.altar.splice(gi, 1);
    return u;
  }
  const rideHosts = p.altar.filter(x => x !== u && isRideHost(x));
  const rideRiders = isRideHost(u) ? p.altar.filter(x => x !== u && !x.ridingUnder && x.detachedTurn !== G.turn) : [];
  if (cid === 'S2-068') {
    if (rideHosts.length > 0 && p.altar.includes(u)) {
      if (isAutoActor(p)) {
        const host = rideHosts[0];
        p.altar.splice(p.altar.indexOf(host), 1);
        u.ridingUnder = host.cid;
        u.ridingUnderTurn = host.summonedThisTurn ? G.turn : null;
        addLog(`【ライド】${c.name} が ${CARD_MAP[host.cid].name} の上にライドした！`, 'accent');
      } else {
        u._awaitingRide = true;
        pendingModalQueue.push({ type: 'ride_prompt', pid: p.pid, mode: 'new_rider', unitUid: u.uid, hostUids: rideHosts.map(h => h.uid) });
      }
    } else if (p.altar.includes(u)) {
      u.silenced = true;
      destroyUnit(p, u, 's2068_no_under');
    }
  } else if (p.altar.includes(u) && (rideHosts.length > 0 || rideRiders.length > 0)) {
    const isAuto = isAutoActor(p);
    if (isAuto) {
      if (rideHosts.length > 0 && !u.ridingUnder) {
        const host = rideHosts[0];
        if (effAtk(u) >= effAtk(host)) {
          p.altar.splice(p.altar.indexOf(host), 1);
          u.ridingUnder = host.cid;
          u.ridingUnderTurn = host.summonedThisTurn ? G.turn : null;
          addLog(`【ライド】${c.name} が ${CARD_MAP[host.cid].name} の上にライドした！`, 'accent');
        }
      } else if (rideRiders.length > 0) {
        const bestRider = [...rideRiders].sort((a, b) => effAtk(b) - effAtk(a))[0];
        if (effAtk(bestRider) >= effAtk(u)) {
          p.altar.splice(p.altar.indexOf(u), 1);
          bestRider.ridingUnder = u.cid;
          bestRider.ridingUnderTurn = G.turn;
          addLog(`【ライド】${CARD_MAP[bestRider.cid].name} が ${c.name} の上にライドした！`, 'accent');
        }
      }
    } else if (rideHosts.length > 0) {
      pendingModalQueue.push({ type: 'ride_prompt', pid: p.pid, mode: 'new_rider', unitUid: u.uid, hostUids: rideHosts.map(h => h.uid) });
    } else if (rideRiders.length > 0) {
      pendingModalQueue.push({ type: 'ride_prompt', pid: p.pid, mode: 'new_host', hostUid: u.uid, riderUids: rideRiders.map(r => r.uid) });
    }
  }
  checkStateDeaths(); return u;
}
function playArea(p, cid) {
  const prevAreaCid = G.area ? G.area.cid : null;
  if (G.area) destroyCurrentArea(true);
  G.area = { owner: p.pid, cid };
  SFX.spell();
  const ac = CARD_MAP[cid];
  addLog(`${p.label}がエリア ${ac.name} を展開！`, 'accent');
  queueEffectBanner({ tag: 'エリア展開', title: ac.name, desc: (ac.text || '').split('\n')[0].slice(0, 68), tone: 'gold', actor: p.label, duration: 1950 });
  if (cid === 'S2-152') {
    activateUndergroundTunnel();
    showCutin('グールの地下トンネル', 'お互いは贄を手札として利用する！（贄は0枚扱い）', 'S2-152');
    addLog(`【グールの地下トンネル】お互いの手札と贄を入れ替えた（エリア中は贄0枚扱い）！`, 'danger');
  }
  if (cid === 'S2-007' && prevAreaCid && CARD_MAP[prevAreaCid]?.name.includes('南極大陸')) {
    addLog(`【狂気山脈】南極大陸が破壊されたため相手の封印を1枚外す！`, 'accent');
    breakSeals(G.players[1 - p.pid], 1, null);
  }
  if (cid === 'S2-093') {
    for (const pl of G.players) {
      const oldMana = [...pl.matReady, ...pl.matTapped].filter(x => x !== '__COIN__');
      const oldGrave = [...pl.grave];
      pl.matReady = oldGrave; pl.matTapped = []; pl.grave = oldMana;
    }
    showCutin('幻夢境 展開', 'お互いのマナゾーンと贄がすべて入れ替わった！', 'S2-093');
    addLog(`【幻夢境(ドリームランド)】お互いのマナゾーンと贄のカードがすべて入れ替わった！`, 'accent');
  } else if (cid === 'S1-065' && p.deck.length) {
    p.grave.push(p.deck.pop()); addLog(`[暗き地下世界]クン=ヤンの効果で山札上1枚を贄に置いた！`, 'info');
  } else if (cid === 'S1-029' || cid === 'S1-030') {
    const dCnt = Math.min(2, p.hand.filter(x => CARD_MAP[x].name.includes('深き者ども') && CARD_MAP[x].type === '神話生物').length);
    if (dCnt > 0) {
      queueOptionalConfirm(p, {
        title: `${CARD_MAP[cid].name}（任意効果）`,
        desc: `手札から「深き者ども」を${dCnt}体、無コストで祭壇に出しますか？`,
        yesLabel: '無コストで出す',
        onYes: () => {
          for (let i = 0; i < 2; i++) {
            const di = p.hand.findIndex(x => CARD_MAP[x].name.includes('深き者ども') && CARD_MAP[x].type === '神話生物');
            if (di !== -1) { const [got] = p.hand.splice(di, 1); summonUnit(p, got, true, { source: 'hand' }); }
          }
        }
      });
    }
  }
  checkStateDeaths();
}
function playMagicCircle(p, cid) {
  const opp = G.players[1 - p.pid], c = CARD_MAP[cid];
  if (altarSlots(p) >= 6) { addLog(`祭壇が満杯（6枠上限）のため魔法陣 ${c.name} を配置できない`, 'info'); p.grave.push(cid); return; }
  p.magicCircles.push(cid); SFX.spell();
  addLog(`${p.label}が魔法陣 ${c.name} を配置！`, 'accent');
  queueEffectBanner({ tag: '魔法陣配置', title: c.name, desc: (c.text || '').replace(/\n/g, ' ').slice(0, 72), tone: 'violet', actor: p.label, duration: 1700 });
  if (cid === 'S1-031' && p.altar.length > 0) {
    const _s031Gospel = ['S2-039','S2-041','S2-042','S2-044','S2-051','S2-053','S2-057','S2-059','S2-155','S2-156'];
    const autoWorth = p.altar.some(x => (x.summonedThisTurn && _s031Gospel.includes(x.cid)) || x.cid === 'S1-087' || x.cid === 'S1-088' || effAtk(x) <= 150);
    queueOptionalConfirm(p, {
      title: `${c.name}（任意効果）`,
      desc: '自身の祭壇の神話生物・探索者を1体破壊しますか？（破壊した場合、山札から1枚引く）',
      yesLabel: '1体破壊して1ドロー',
      noLabel: '破壊しない',
      autoYes: autoWorth,
      onYes: () => {
        queueAllyUnitPick(p, {
          title: `${c.name}：破壊する味方ユニットを選択（1ドロー）`,
          autoSortFn: (a, b) => {
            const ag = (a.summonedThisTurn && _s031Gospel.includes(a.cid)) ? 1 : 0;
            const bg = (b.summonedThisTurn && _s031Gospel.includes(b.cid)) ? 1 : 0;
            if (ag !== bg) return bg - ag;
            return effAtk(a) - effAtk(b);
          },
          onConfirm: target => {
            destroyUnit(p, target);
            drawCards(p, 1);
            addLog(`${c.name}：${CARD_MAP[target.cid].name} を破壊して1枚ドロー！`, 'accent');
          }
        });
      }
    });
  } else if (cid === 'S2-032' && p.deck.length) {
    queueOptionalConfirm(p, {
      title: '[追憶の恐怖]ゾン・メザマレックの水晶（任意効果）',
      desc: '山札の上からカードを1枚手札に加えますか？',
      yesLabel: '1枚引く',
      onYes: () => { drawCards(p, 1); addLog(`[追憶の恐怖]ゾン・メザマレックの水晶：1枚ドロー！`, 'accent'); }
    });
  } else if (cid === 'S2-035' && p.deck.length) {
    queueOptionalConfirm(p, {
      title: '[生命誕生の軌跡]ゾン・メザマレックの水晶（任意効果）',
      desc: '山札の上から1枚をマナゾーンに置きますか？',
      yesLabel: 'マナに置く',
      onYes: () => { if (p.deck.length) { p.matReady.push(p.deck.pop()); addLog(`[生命誕生の軌跡]ゾン・メザマレックの水晶：山札上1枚をマナへ！`, 'accent'); } }
    });
  } else if (cid === 'S2-016') {
    const sacs = p.grave.filter(g => CARD_MAP[g].name.includes('いけにえ') && ['神話生物', '探索者'].includes(CARD_MAP[g].type) && (CARD_MAP[g].cost || 0) <= 4 && canFreeSummonCard(g, 'grave'));
    if (sacs.length >= 5) {
      const giveShuku = sacs.length >= 10;
      let summoned = 0;
      for (const sc of sacs) {
        if (altarSlots(p) >= 6 || p.noFreeSummonTurn >= G.turn) break;
        const gi = p.grave.indexOf(sc);
        if (gi !== -1) { p.grave.splice(gi, 1); const su = summonUnit(p, sc, true, { source: 'grave' }); if (su) { summoned++; if (giveShuku) su.extraShukufuku = true; } }
      }
      addLog(`【人類の反逆】贄のコスト4以下いけにえ${summoned}体を一斉無コスト召喚！`, 'accent');
    }
  } else if (cid === 'S1-025') {
    drawCards(p, 1);
    if (p.deck.length) { const m = p.deck.pop(); p.grave.push(m); addLog(`[揃いし破滅の時]星辰の変化：1枚引き1枚を贄に置いた`, 'info'); }
    const copies = p.magicCircles.filter(x => x === 'S1-025').length;
    if (copies >= 2) {
      queueOptionalConfirm(p, {
        title: '[揃いし破滅の時]星辰の変化（2枚揃い・任意効果）',
        desc: '自身のゴッドの封印を1つ外し、相手の祭壇のユニットをすべて破壊しますか？（発動の有無に関わらず、2枚の星辰の変化は贄に置かれます）',
        yesLabel: '封印1外し＆相手全破壊',
        noLabel: '発動せず贄に置く',
        onYes: () => {
          addLog(`【星辰の揃い】2枚の[揃いし破滅の時]が共鳴！ 自身の封印を1つ外し相手盤面をすべて破壊！`, 'danger');
          showCutin('揃いし破滅の時', '相手祭壇のユニットをすべて破壊！', 'S1-025');
          for (let k = 0; k < 2; k++) { const mi = p.magicCircles.indexOf('S1-025'); if (mi !== -1) p.grave.push(p.magicCircles.splice(mi, 1)[0]); }
          breakSeals(p, 1, null);
          [...opp.altar].forEach(ou => destroyUnit(opp, ou));
        },
        onNo: () => {
          for (let k = 0; k < 2; k++) { const mi = p.magicCircles.indexOf('S1-025'); if (mi !== -1) p.grave.push(p.magicCircles.splice(mi, 1)[0]); }
          addLog(`[揃いし破滅の時]星辰の変化：効果は発動せず2枚を贄に置いた`, 'info');
        }
      });
    }
  }
  checkStateDeaths();
}

function playRitual(p, cid) {
  const opp = G.players[1 - p.pid], c = CARD_MAP[cid];
  if (altarSlots(p) >= 6) { addLog(`祭壇が満杯（6枠上限）のため儀式 ${c.name} を開始できない`, 'info'); p.grave.push(cid); return; }
  p.rituals.push({ cid, turns: 0 }); SFX.spell();
  addLog(`${p.label}が儀式 ${c.name} を開始！`, 'accent');
  queueEffectBanner({ tag: '儀式開始', title: c.name, desc: (c.text || '').replace(/\n/g, ' ').slice(0, 72), tone: 'violet', actor: p.label, duration: 1850 });
  if (cid === 'S1-027') {
    drawCards(opp, 1);
    if (opp.hand.length > 1) {
      const keep = opp.hand.shift();
      while (opp.hand.length) pushExile(opp, opp.hand.pop());
      opp.hand.push(keep);
      addLog(`[終幕の星]星辰の変化：${opp.label}は1枚引き、手札1枚を残して全て除外！`, 'danger');
    }
  } else if (cid === 'S1-048') {
    queueAllyUnitPick(p, { title: '[集会開く]黄色の印の兄弟団：破壊する味方ユニットを選択', autoSortFn: (a, b) => effAtk(a) - effAtk(b), onConfirm: mine => { destroyUnit(p, mine); addLog(`黄色の印の兄弟団：味方の ${CARD_MAP[mine.cid].name} を破壊！`, 'info'); } });
    queueOppUnitPick(p, opp, { title: '[集会開く]黄色の印の兄弟団：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '黄色の印の兄弟団' });
  } else if (cid === 'S1-059') {
    if (p.deck.length) { pushExile(p, p.deck.pop()); addLog(`黄金の蜂蜜酒の製法：山札上1枚を除外（2ターン後に黄金の蜂蜜酒をサーチ）`, 'info'); }
  } else if (cid === 'S2-089') {
    addLog(`儀式・憎しみの像'：お互いのゴッドの封印を1枚外す（3T経過中に敗北を無効化＋追加ターン1回）！`, 'accent');
    breakSeals(p, 1, null); breakSeals(opp, 1, null);
  } else if (cid === 'S2-136') {
    drawCards(p, 1); addLog(`儀式・神の御戯れ：1ドロー（2T経過後に合計封印の半分を双方解除）！`, 'accent');
  }
  checkStateDeaths();
}

function executeS062Option(p, u, opt) {
  const opp = G.players[1 - p.pid];
  if (opt === 1) {
    for (let i = 0; i < 10; i++) if (p.deck.length) pushExile(p, p.deck.pop());
    addLog(`[加速する蜂蜜酒]ビヤーキー（選択肢①）：山札上10枚を除外！`, 'accent');
    const unitCands = p.grave.filter(g => ['神話生物','探索者'].includes(CARD_MAP[g].type) && (g !== 'S1-063' && g !== 'S1-052') && g !== 'S1-052');
    if (unitCands.length) {
      const pk = unitCands.sort((a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0))[0];
      p.grave.splice(p.grave.indexOf(pk), 1); summonUnit(p, pk, true, { source: 'grave' });
    }
    if (p.grave.length) p.matReady.push(p.grave.pop());
    if (p.grave.length) p.hand.push(p.grave.pop());
  } else {
    while (p.grave.length) pushExile(p, p.grave.pop());
    [...p.altar].filter(x => x !== u).forEach(x => { p.altar.splice(p.altar.indexOf(x), 1); pushExile(p, x.cid); });
    [...opp.altar].forEach(x => { opp.altar.splice(opp.altar.indexOf(x), 1); pushExile(opp, x.cid); });
    addLog(`[加速する蜂蜜酒]ビヤーキー（選択肢②）：自身の贄と他の全ユニットを除外し、相手封印を2つ外す！`, 'danger');
    breakSeals(opp, 2, null);
  }
  checkStateDeaths();
}

function resolveSpell(p, cid) {
  const opp = G.players[1 - p.pid], c = CARD_MAP[cid];
  SFX.spell();
  addLog(`${p.label}が呪文 ${c.name} を発動！`, 'info');
  queueEffectBanner({ tag: '呪文発動', title: c.name, desc: (c.text || '').replace(/\n/g, ' ').slice(0, 74), tone: 'violet', actor: p.label, duration: 2050 });
  if (cid === 'S1-053') { if (p.deck.length) p.matReady.push(p.deck.pop()); pushExile(p, cid); return; }
  else if (cid === 'S1-041') { for (let i = 0; i < 4; i++) if (p.grave.length) pushExile(p, p.grave.pop()); if (p.deck.length) p.matReady.push(p.deck.pop()); }
  else if (cid === 'S1-040') {
    for (let i = 0; i < 3; i++) if (p.grave.length) pushExile(p, p.grave.pop());
    queueGravePick(p, { title: '疾風：タップマナとして置く贄カードを1枚選択（任意）', count: 1, optional: true, onConfirm: cids => { cids.forEach(c => { p.matTapped.push(c); addLog(`疾風：贄の ${CARD_MAP[c].name} をタップ状態でマナゾーンへ！`, 'accent'); }); } });
  }
  else if (cid === 'S1-042') {
    for (let i = 0; i < 5; i++) if (p.grave.length) pushExile(p, p.grave.pop());
    const isAuto = (G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective);
    if (virtualGrave(p) >= 7 && opp.altar.length) {
      if (isAuto) queueOppUnitPick(p, opp, { title: '寒風：除外する相手ユニットを選択', effect: 'exile', filterFn: () => true, sourceName: '寒風' });
      else pendingModalQueue.push({ type: 's042_choice', pid: p.pid, oppPid: opp.pid });
    } else {
      drawCards(p, 1); for (let i = 0; i < 2; i++) if (p.deck.length) p.grave.push(p.deck.pop());
    }
  }
  else if (cid === 'S1-043') {
    for (let i = 0; i < 2; i++) if (p.deck.length) p.grave.push(p.deck.pop());
  }
  else if (cid === 'S1-039') { for (let i = 0; i < 5; i++) if (p.grave.length) pushExile(p, p.grave.pop()); breakSeals(opp, 1, null); }
  else if (cid === 'S1-095') drawCards(p, 2);
  else if (cid === 'S1-086') drawCards(p, 1);
  else if (cid === 'S1-085') {
    if (!p.hand.length) {
      drawCards(p, 2);
      addLog(`${p.label}は手札が0枚のため除外なしで山札から2枚引いた`, 'info');
    } else if ((G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective)) {
      let bestIdx = 0;
      let maxCost = -1;
      p.hand.forEach((hcid, idx) => {
        const hc = CARD_MAP[hcid];
        const sc = (hc && hc.cost != null ? hc.cost : 0);
        if (sc > maxCost) { maxCost = sc; bestIdx = idx; }
      });
      const [exiled] = p.hand.splice(bestIdx, 1);
      pushExile(p, exiled);
      addLog(`${p.label}が手札から ${CARD_MAP[exiled].name} を除外した`, 'info');
      drawCards(p, 2);
    } else {
      pendingModalQueue.push({ type: 's085_exile', pid: p.pid });
    }
  }
  else if (cid === 'S1-090') {
    if (opp.magicCircles.length) { const rm = opp.magicCircles.pop(); opp.grave.push(rm); addLog(`相手の魔法陣 ${CARD_MAP[rm].name} を破壊！`, 'accent'); }
    else if (G.area && G.area.owner === opp.pid) { addLog(`相手のエリア ${CARD_MAP[G.area.cid].name} を破壊！`, 'accent'); destroyCurrentArea(true); }
    else if (opp.signs.length) { const rm = opp.signs.pop(); opp.grave.push(rm); addLog(`相手の印を1つ破壊！`, 'accent'); }
    else { drawCards(p, 1); addLog(`対象がないため1ドロー！`, 'info'); }
  }
  else if (cid === 'S1-091') {
    for (let i = 0; i < 2; i++) if (opp.deck.length) opp.grave.push(opp.deck.pop());
    drawCards(p, 1);
  }
  else if (cid === 'S1-092') {
    p.altar.forEach(u => { u.stunned = false; u.stunLockedByUids = []; u.stunFreePermanent = false; u.immuneStun = true; });
    drawCards(p, 1); addLog(`自軍全体の硬直を解除し硬直免疫を付与＋1ドロー！`, 'accent');
  }
  else if (cid === 'S1-093') {
    queueAllyUnitPick(p, { title: '精神論：ATKダウン免疫＆ATK+100を付与する味方を選択', autoSortFn: (a, b) => effAtk(b) - effAtk(a), onConfirm: best => { best.immuneAtkDown = true; best.atkMod += 100; addLog(`精神論：${CARD_MAP[best.cid].name} にATKダウン免疫＆ATK+100を付与！`, 'accent'); } });
    p.matTapped.push(cid); checkStateDeaths(); return;
  }
  else if (cid === 'S1-096' && (p.hand.length || p.deck.length)) {
    if ((G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective)) {
      if (p.deck.length) {
        const milled = p.deck.pop();
        p.grave.push(milled); addLog(`${p.label}が山札から ${CARD_MAP[milled].name} を贄に置いた`, 'info');
      } else if (p.hand.length) {
        const [milled] = p.hand.splice(0, 1);
        p.grave.push(milled); addLog(`${p.label}が手札から ${CARD_MAP[milled].name} を贄に置いた`, 'info');
      }
    } else {
      pendingModalQueue.push({ type: 's096_sacrifice', pid: p.pid });
    }
  }
  else if (cid === 'S1-082') {
    queueOppUnitPick(p, opp, { title: `${c.name}：破壊するコスト5以下の相手ユニットを選択`, effect: 'destroy', filterFn: x => (CARD_MAP[x.cid].cost || 0) <= 5, sourceName: c.name });
  }
  else if (cid === 'RE1-003') {
    queueOppUnitPick(p, opp, { title: `${c.name}：除外する相手ユニットを選択`, effect: 'exile', filterFn: () => true, count: 2, sourceName: c.name });
  } else if (cid === 'RE1-004') {
    const oppMod = opp.altar.filter(hasAtkMod).sort((a,b) => effAtk(b) - effAtk(a));
    oppMod.slice(0, 2).forEach(x => destroyUnit(opp, x));
    addLog(`${c.name}：ATK補正のあるユニットを最大2体破壊！`, 'danger');
  } else if (cid === 'RE1-007') {
    if (virtualGrave(p) >= 15 && opp.altar.length >= 1) {
      queueOppUnitPick(p, opp, { title: 'RE：寒風：破壊する相手ユニットを選択（最大2体）', effect: 'destroy', filterFn: () => true, count: 2, sourceName: 'RE：寒風' });
    } else {
      drawCards(p, 1); for (let i = 0; i < 2; i++) if (p.deck.length) p.grave.push(p.deck.pop());
      addLog(`RE：寒風：1ドロー＆山札上2枚を贄に置いた`, 'accent');
    }
  } else if (cid === 'RE1-009') {
    queueAllyUnitPick(p, { title: 'RE：黄金の蜂蜜酒：破壊耐性を付与する味方ユニットを選択', autoSortFn: (a, b) => effAtk(b) - effAtk(a), onConfirm: ace => { ace.indestructibleUntilTurn = G.turn + 2; addLog(`RE：黄金の蜂蜜酒：${CARD_MAP[ace.cid].name} は次の自ターンまで破壊されない！`, 'accent'); } });
    queueGravePick(p, {
      title: 'RE：黄金の蜂蜜酒：贄から無コスト召喚するビヤーキーを選択（任意）',
      count: 1, optional: true,
      filterFn: g => CARD_MAP[g].name.includes('ビヤーキー') && CARD_MAP[g].type === '神話生物' && canFreeSummonCard(g, 'grave'),
      autoSortFn: (a, b) => (CARD_MAP[b].cost || 0) - (CARD_MAP[a].cost || 0),
      onConfirm: (picked) => { if (picked.length && altarSlots(p) < 6 && p.noFreeSummonTurn < G.turn) { summonUnit(p, picked[0], true, { source: 'grave', fromHoneyMead: true }); } }
    });
    const gi = p.grave.lastIndexOf('RE1-009');
    if (gi !== -1) p.matReady.push(p.grave.splice(gi, 1)[0]);
    else p.matReady.push('RE1-009');
    addLog(`RE：黄金の蜂蜜酒は使用後、マナゾーンへ置かれた`, 'accent');
    checkStateDeaths();
    return;
  } else if (cid === 'RE1-011') {
    queueOppUnitPick(p, opp, { title: `${c.name}：破壊するコスト7以上の相手ユニットを選択`, effect: 'destroy', filterFn: x => (CARD_MAP[x.cid].cost || 0) >= 7, sourceName: c.name });
  } else if (cid === 'S1-032') {
    queueOppUnitPick(p, opp, { title: `${c.name}：除外する相手ユニットを選択`, effect: 'exile', filterFn: () => true, count: 2, sourceName: c.name });
  }
  else if (cid === 'S1-054') opp.altar.filter(hasAtkMod).forEach(x => destroyUnit(opp, x));
  else if (cid === 'S1-056') {
    drawCards(p, 1); if (opp.hand.length) discardHandCardToGrave(opp, opp.hand.shift());
    if (virtualGrave(opp) >= 10) destroyOrExileOppMana(p, opp, 'grave', 1);
  }
  else if (cid === 'S1-067') { p.tsathUpgraded = true; showCutin('逆鱗発動', 'G・ツァトゥグアが0封印覚醒モードへ！', 'S1-003'); }
  else if (cid === 'S1-004') {
    drawCards(p, 1); if (p.deck.length) p.grave.push(p.deck.pop());
    p.rlyehBookActive = true;
    addLog(`[水底の案内本]ルルイエ異本：ATK600超の深き者ども・混血種に封印+1＆道連れを付与！`, 'accent');
    if (p.hand.includes('S1-005')) {
      queueOptionalConfirm(p, {
        title: '[水底の案内本]ルルイエ異本（任意効果）',
        desc: '手札から「[沈む都市]ルルイエ」を無コストで祭壇に出しますか？',
        yesLabel: 'ルルイエを出す',
        onYes: () => { const ri = p.hand.indexOf('S1-005'); if (ri !== -1) { p.hand.splice(ri, 1); playArea(p, 'S1-005'); } }
      });
    }
  }
  else if (cid === 'S1-024') {
    const expUnits = p.altar.filter(u => CARD_MAP[u.cid].type === '探索者' && (CARD_MAP[u.cid].cost || 0) === 1).slice(0, 3);
    const deepInGrave = p.grave.filter(g => CARD_MAP[g].name.includes('深き者ども') && CARD_MAP[g].type === '神話生物');
    const swCnt = Math.min(expUnits.length, deepInGrave.length);
    for (let k = 0; k < swCnt; k++) {
      const eu = expUnits[k];
      const ei = p.altar.indexOf(eu);
      if (ei !== -1) { p.altar.splice(ei, 1); p.grave.push(eu.cid); }
      const di = p.grave.findIndex(g => CARD_MAP[g].name.includes('深き者ども') && CARD_MAP[g].type === '神話生物');
      if (di !== -1) { const [got] = p.grave.splice(di, 1); summonUnit(p, got, true, { source: 'grave' }); }
    }
    addLog(`混血の運命：1コスト探索者${swCnt}体と贄の深き者ども${swCnt}体をスワップ！`, 'accent');
  } else if (cid === 'S1-026') {
    const modCnt = [...p.altar, ...opp.altar].filter(hasAtkMod).length;
    addLog(`[絶望の刻]星辰の変化：ATK変動ユニット${modCnt}体分、相手封印を外し自身の贄・手札を除外！`, 'danger');
    if (modCnt > 0) {
      breakSeals(opp, modCnt, null);
      for (let k = 0; k < modCnt; k++) {
        if (p.grave.length) pushExile(p, p.grave.pop());
        if (p.hand.length) pushExile(p, p.hand.pop());
      }
    }
  } else if (cid === 'S1-058') {
    queueAllyUnitPick(p, { title: '黄金の蜂蜜酒：破壊耐性を付与する味方ユニットを選択（最大2体）', autoSortFn: (a, b) => effAtk(b) - effAtk(a), onConfirm: ace => { ace.indestructibleUntilTurn = G.turn + 2; const second = p.altar.filter(x => x.uid !== ace.uid).sort((a,b) => effAtk(b) - effAtk(a))[0]; if (second) second.indestructibleUntilTurn = G.turn + 2; addLog(`黄金の蜂蜜酒：${CARD_MAP[ace.cid].name}${second ? '・' + CARD_MAP[second.cid].name : ''} は次の自ターンまで破壊されない！`, 'accent'); } });
    queueGravePick(p, {
      title: '黄金の蜂蜜酒：贄から無コスト召喚するビヤーキーを選択（任意）',
      count: 1,
      optional: true,
      filterFn: g => CARD_MAP[g].name.includes('ビヤーキー') && CARD_MAP[g].type === '神話生物' && canFreeSummonCard(g, 'grave'),
      autoSortFn: (a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0),
      onConfirm: cids => { if (cids[0]) summonUnit(p, cids[0], true, { source: 'grave', fromHoneyMead: true }); }
    });
  } else if (cid === 'S1-060') {
    p.noLoseUntilTurn = G.turn + 2;
    addLog(`[夜空に輝く]黄金の蜂蜜酒：次の自分のターン終了時まで敗北しない！`, 'accent');
    if (p.honeyMeadFetched) {
      queueGravePick(p, {
        title: '[夜空に輝く]黄金の蜂蜜酒：贄から無コスト召喚するビヤーキーを選択（任意）',
        count: 1,
        optional: true,
        filterFn: g => CARD_MAP[g].name.includes('ビヤーキー') && CARD_MAP[g].type === '神話生物' && canFreeSummonCard(g, 'grave'),
        autoSortFn: (a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0),
        onConfirm: cids => { if (cids[0]) summonUnit(p, cids[0], true, { source: 'grave', fromHoneyMead: true }); }
      });
    }
  } else if (cid === 'S1-079') {
    const cands = p.grave.filter(g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && canFreeSummonCard(g, 'grave'));
    if (cands.length && altarSlots(p) < 6 && p.noFreeSummonTurn < G.turn) {
      const pk = cands.sort((a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0))[0];
      p.grave.splice(p.grave.indexOf(pk), 1);
      const su = summonUnit(p, pk, true, { source: 'grave' });
      if (su) { su.extraGuardian = true; addLog(`[ツァトゥグアの記述]エイボンの書：${CARD_MAP[pk].name} を無コスト召喚し守護を付与！`, 'accent'); }
    }
    const eibon = p.altar.find(u => CARD_MAP[u.cid].name.includes('エイボン'));
    if (eibon) {
      queueOptionalConfirm(p, {
        title: '[ツァトゥグアの記述]エイボンの書（任意効果）',
        desc: `祭壇の「${CARD_MAP[eibon.cid].name}」をゲームから除外し、このカードを魔法陣へ変化させますか？`,
        yesLabel: '除外して魔法陣化',
        noLabel: '除外しない',
        onYes: () => {
          const ei = p.altar.indexOf(eibon);
          if (ei !== -1) {
            p.altar.splice(ei, 1); pushExile(p, eibon.cid);
            p.magicCircles.push('S1-079');
            addLog(`エイボンを除外し、[ツァトゥグアの記述]エイボンの書が魔法陣へ変化した！`, 'accent');
          } else {
            p.grave.push('S1-079');
          }
        },
        onNo: () => { p.grave.push('S1-079'); }
      });
      checkStateDeaths();
      return;
    }
  }
  else if (cid === 'S2-005') {
    while (p.hand.length) discardHandCardToGrave(p, p.hand.pop());
    drawCards(p, 1);
    const cands = p.grave.filter(g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && (CARD_MAP[g].cost || 0) <= 6 && canFreeSummonCard(g, 'grave'));
    cands.sort((a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0)).slice(0, 2).forEach(pk => {
      if (altarSlots(p) >= 6 || p.noFreeSummonTurn >= G.turn) return;
      const gi = p.grave.indexOf(pk);
      if (gi !== -1) { p.grave.splice(gi, 1); summonUnit(p, pk, true, { source: 'grave', silenced: true }); }
    });
    addLog(`【創世の刻】手札全捨て1ドロー＆贄からコスト6以下を最大2体、効果なしで無コスト召喚！（「効果なし扱い」は効果保持）`, 'accent');
  } else if (cid === 'S2-006') {
    const gi = p.grave.findIndex(g => CARD_MAP[g].name.includes('いけにえ'));
    if (gi !== -1) { const [got] = p.grave.splice(gi, 1); p.hand.push(got); addLog(`人類の創造：贄から ${CARD_MAP[got].name} を手札に回収！`, 'accent'); }
  } else if (cid === 'S2-040') {
    p.s2040Turn = G.turn;
    addLog(`【サーマーの儀式】このターン自軍が破壊されるたびに1ドロー！`, 'accent');
    if (G.area && G.area.cid === 'S2-037') {
      destroyCurrentArea(true);
      [...p.altar].forEach(u => destroyUnit(p, u));
      addLog(`【サーマーの儀式・共鳴】暗い部屋と自軍をすべて破壊した！`, 'danger');
    }
  } else if (cid === 'S2-061') {
    queueAllyUnitPick(p, {
      title: '輝くトラペゾヘドロン：破壊する味方探索者を選択',
      filterFn: x => CARD_MAP[x.cid].type === '探索者',
      autoSortFn: (a, b) => effAtk(a) - effAtk(b),
      onConfirm: exp => {
        destroyUnit(p, exp);
        queueAllyUnitPick(p, {
          title: '輝くトラペゾヘドロン：祝福＆道連れを付与する探索者を選択',
          filterFn: x => CARD_MAP[x.cid].type === '探索者',
          autoSortFn: (a, b) => effAtk(b) - effAtk(a),
          onConfirm: exp2 => { exp2.extraShukufuku = true; exp2.extraDeathlink = true; addLog(`輝くトラペゾヘドロン：${CARD_MAP[exp2.cid].name} に祝福＆道連れを付与！`, 'accent'); }
        });
      }
    });
    const wi = p.hand.indexOf('S2-062');
    if (wi !== -1) { p.hand.splice(wi, 1); summonUnit(p, 'S2-062', true, { source: 'hand' }); }
  } else if (cid === 'S2-091') {
    queueAllyUnitPick(p, {
      title: '矛盾する混沌：破壊する味方ユニットを選択（同コストを贄から発動）',
      autoSortFn: (a, b) => effAtk(a) - effAtk(b),
      onConfirm: sac => {
        const tc = CARD_MAP[sac.cid].cost || 0;
        destroyUnit(p, sac);
        queueGravePick(p, {
          title: `矛盾する混沌：贄から無コスト発動するコスト${tc}のカードを選択`,
          count: 1,
          filterFn: g => (CARD_MAP[g].cost || 0) === tc && g !== sac.cid && canFreeSummonCard(g, 'grave'),
          autoSortFn: (a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0),
          onConfirm: cids => {
            const got = cids[0]; if (!got) return;
            const gc = CARD_MAP[got];
            addLog(`【矛盾する混沌】同コスト(${tc})の ${gc.name} を贄から無コスト発動！`, 'accent');
            if (['神話生物', '探索者'].includes(gc.type)) summonUnit(p, got, true, { source: 'grave' });
            else if (gc.type === '呪文') resolveSpell(p, got);
            else if (gc.type === 'エリア') playArea(p, got);
            else if (gc.type === '魔法陣') playMagicCircle(p, got);
          }
        });
      }
    });
  } else if (cid === 'S2-124') {
    const elders = [];
    for (let i = p.grave.length - 1; i >= 0; i--) {
      if (CARD_MAP[p.grave[i]].name.includes('エルダーサイン') && p.grave[i] !== 'S2-124') elders.push(p.grave.splice(i, 1)[0]);
    }
    let setCnt = 0;
    elders.forEach(ec => {
      if (CARD_MAP[ec].type === '印') {
        if (altarSlots(p) < 6) {
          p.signs.push(ec);
          if (!Array.isArray(p.freeSigns)) p.freeSigns = [];
          p.freeSigns.push(ec);
          setCnt++;
        } else {
          p.grave.push(ec);
        }
      } else {
        resolveSpell(p, ec);
      }
    });
    addLog(`【[部屋にびっしり]エルダーサイン】贄のエルダーサイン${elders.length}枚を無コスト発動（印${setCnt}枚を0コストで伏せた）！`, 'accent');
  } else if (cid === 'S2-036') {
    if (opp.signs.includes('S2-046')) { if (triggerSignEffect(opp, p, 'S2-046')) { p.grave.push(cid); checkStateDeaths(); return; } }
    const hasCands = altarSlots(p) < 6 && p.noFreeSummonTurn < G.turn && p.grave.some(g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && canFreeSummonCard(g, 'grave'));
    if (hasCands) {
      queueGravePick(p, {
        title: `${CARD_MAP[cid].name}：贄から蘇生するユニットを選択`,
        count: 1,
        filterFn: g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && canFreeSummonCard(g, 'grave'),
        autoSortFn: (a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0),
        onConfirm: cids => { const pk = cids[0]; if (!pk) return; const su = summonUnit(p, pk, true, { source: 'grave' }); if (su) su.destroyAtTurnEnd = true; }
      });
    } else { p.matReady.push('__COIN__'); }
  } else if (cid === 'S2-038') {
    const maxC = p.altar.some(x => CARD_MAP[x.cid].name.includes('ミ=ゴ')) ? 7 : 5;
    queueOppUnitPick(p, opp, { title: `ミ=ゴの電気銃：コスト${maxC}以下の相手神話生物を破壊`, effect: 'destroy', filterFn: x => CARD_MAP[x.cid].type === '神話生物' && (CARD_MAP[x.cid].cost || 0) <= maxC, sourceName: 'ミ=ゴの電気銃' });
  } else if (cid === 'S2-048') {
    if (opp.deck.length) { const stolen = opp.deck.pop(); p.hand.push(stolen); addLog(`【次元移動】相手の山札上1枚を自分の手札に加えた！`, 'accent'); }
  } else if (cid === 'S2-050') {
    if (G.area) { addLog(`真実の贈り物：エリア ${CARD_MAP[G.area.cid].name} を破壊！`, 'accent'); destroyCurrentArea(true); }
    else if (opp.magicCircles.length) { const mc = opp.magicCircles.pop(); opp.grave.push(mc); addLog(`真実の贈り物：相手の魔法陣 ${CARD_MAP[mc].name} を破壊！`, 'accent'); }
    else if (p.altar.length) { queueAllyUnitPick(p, { title: '真実の贈り物：破壊する味方ユニットを選択', autoSortFn: (a, b) => effAtk(a) - effAtk(b), onConfirm: u => { destroyUnit(p, u); addLog(`真実の贈り物：味方の ${CARD_MAP[u.cid].name} を破壊！`, 'accent'); } }); }
  } else if (cid === 'S2-054') {
    for (const pl of G.players) { for (let k = 0; k < 3; k++) if (pl.grave.length) pl.deck.push(pl.grave.pop()); pl.deck = shuffle(pl.deck); drawCards(pl, 1); }
    addLog(`蘇生術：お互いの贄3枚を山札に戻し1ドロー！`, 'accent');
  } else if (cid === 'S2-066') {
    queueGravePick(p, { title: 'Queen in Red：除外する贄カードを1枚選択', count: 1, onConfirm: cids => { cids.forEach(c => { pushExile(p, c); addLog(`Queen in Red：贄の ${CARD_MAP[c].name} を除外`, 'info'); }); queueOppUnitPick(p, opp, { title: 'Queen in Red：マナゾーンに送る相手ユニットを選択', effect: 'to_mana', filterFn: () => true, sourceName: 'Queen in Red' }); } });
  } else if (cid === 'S2-088') {
    drawCards(p, 1); opp.noFreeSummonTurn = G.turn + 1; addLog(`這いよる霧'：1ドロー＆相手の無コスト召喚を制限！`, 'accent');
  } else if (cid === 'S2-104' || cid === 'S2-111') {
    const _gospelSet = ['S2-039','S2-041','S2-042','S2-044','S2-051','S2-053','S2-057','S2-059','S2-155','S2-156'];
    queueAllyUnitPick(p, {
      title: `${CARD_MAP[cid].name}：破壊する味方ユニットを選択（1ドロー）`,
      autoSortFn: (a, b) => {
        const ag = (a.summonedThisTurn && _gospelSet.includes(a.cid)) ? 1 : 0;
        const bg = (b.summonedThisTurn && _gospelSet.includes(b.cid)) ? 1 : 0;
        if (ag !== bg) return bg - ag;
        return effAtk(a) - effAtk(b);
      },
      onConfirm: u => { destroyUnit(p, u); drawCards(p, 1); addLog(`${CARD_MAP[cid].name}：${CARD_MAP[u.cid].name} を破壊して1ドロー！`, 'accent'); }
    });
  } else if (cid === 'S2-107') {
    queueGravePick(p, { title: '信仰の代償：除外する贄カードを1枚選択（2ドロー）', count: 1, onConfirm: cids => { cids.forEach(c => pushExile(p, c)); drawCards(p, 2); addLog(`信仰の代償：${CARD_MAP[cids[0]].name} を除外し2枚ドロー！`, 'accent'); } });
  } else if (cid === 'S2-109') {
    if (p.rituals && p.rituals.length) { p.rituals.forEach(r => r.turns += 1); addLog(`【移り行く歴史】自身の儀式の経過ターンを+1進めた！`, 'accent'); }
  } else if (cid === 'S2-112') {
    const extra = p.hand.length <= 2 ? 2 : 1; drawCards(p, extra);
  } else if (cid === 'S2-113') {
    drawCards(p, 1); drawCards(opp, 1);
  } else if (cid === 'S2-125') {
    queueOppUnitPick(p, opp, { title: '[不気味な模様]エルダーサイン：ATK1000以上の相手を破壊', effect: 'destroy', filterFn: x => effAtk(x) >= 1000, sourceName: '[不気味な模様]エルダーサイン' });
  } else if (cid === 'S2-127') {
    if (p.matTapped.length) pushExile(p, p.matTapped.pop()); else if (p.matReady.length) pushExile(p, p.matReady.pop());
    queueOppUnitPick(p, opp, { title: '[星描く]エルダーサイン：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '[星描く]エルダーサイン' });
  } else if (cid === 'S2-133') {
    if (G.area) { destroyCurrentArea(true); addLog(`祭壇の支配者：エリアを破壊！`, 'accent'); }
    else drawCards(p, 1);
  } else if (cid === 'S2-134') {
    drawCards(p, 5);
    queueHandPick(p, { title: '悦楽の恐怖：贄（墓地）に置く手札を3枚選択', desc: '5枚ドローしました。手札から3枚を選んで贄に置きます。', count: 3, onConfirm: cids => { cids.forEach(c => discardHandCardToGrave(p, c)); addLog(`悦楽の恐怖：${cids.map(c => CARD_MAP[c].name).join('・')} を贄に置いた`, 'info'); } });
  } else if (cid === 'S2-145') {
    if (p.altar.length > 0) {
      queueAllyUnitPick(p, {
        title: 'わからない恐怖：破壊する味方ユニットを選択',
        autoSortFn: (a, b) => effAtk(a) - effAtk(b),
        onConfirm: au => {
          destroyUnit(p, au);
          queueOppUnitPick(p, opp, { title: 'わからない恐怖：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: 'わからない恐怖' });
        }
      });
    } else {
      addLog(`わからない恐怖：自身の祭壇にユニットがいないため不発`, 'info');
    }
  } else if (cid === 'S2-148') {
    queueAllyUnitPick(p, { title: '墓への手招き：道連れを付与する味方ユニットを選択', autoSortFn: (a, b) => effAtk(a) - effAtk(b), onConfirm: au => { au.extraDeathlink = true; addLog(`墓への手招き：${CARD_MAP[au.cid].name} に道連れを付与！`, 'accent'); } });
  } else if (cid === 'S2-024') {
    if (isAutoActor(p)) {
      const x = Math.min(p.matReady.length, 2);
      if (x > 0) payCost(p, x, 'tap');
      p.nextMythosCreateMod = { bonusAtk: x * 100 };
      addLog(`生物の創造：次に出す神話生物は効果なし＆ATK+${x * 100}（追加コスト${x}）！`, 'accent');
    } else {
      pendingModalQueue.push({ type: 's2024_x_pick', pid: p.pid });
    }
  } else if (cid === 'S2-052') {
    const raw = getS2052RawCost(p);
    if (raw >= 30) {
      const cnt = opp.hand.length;
      while (opp.hand.length) discardHandCardToGrave(opp, opp.hand.pop());
      drawCards(p, 3);
      p.matReady.push('S2-052');
      addLog(`クルースチャ方程式'（無コスト発動・合計${raw}）：相手の手札${cnt}枚を全破壊し3枚ドロー！使用後マナゾーンへ！`, 'danger');
    } else {
      const dropCnt = Math.min(raw, opp.hand.length);
      for (let k = 0; k < dropCnt; k++) discardHandCardToGrave(opp, opp.hand.pop());
      pushExile(p, 'S2-052');
      addLog(`クルースチャ方程式'（コスト${raw}）：相手の手札${dropCnt}枚を贄に送り、除外！`, 'accent');
    }
    checkStateDeaths(); return;
  } else if (cid === 'S2-056') {
    const sacCnt = opp.altar.filter(u => CARD_MAP[u.cid].name.includes('いけにえ')).length;
    const dropCnt = Math.min(sacCnt, opp.hand.length);
    for (let k = 0; k < dropCnt; k++) discardHandCardToGrave(opp, opp.hand.pop());
    p.matReady.push('S2-056');
    addLog(`${c.name}：相手祭壇のいけにえ${sacCnt}体→相手手札${dropCnt}枚を贄に送り、マナゾーンへ！`, 'accent');
    checkStateDeaths(); return;
  } else if (cid === 'S2-105') {
    const bonus = p.grave.filter(g => CARD_MAP[g]?.name.includes('信仰の報酬')).length;
    drawCards(p, bonus + 1);
    addLog(`${c.name}：贄の信仰の報酬${bonus}枚→${bonus + 1}枚ドロー！`, 'accent');
  } else if (cid === 'S2-106') {
    if (p.deck.length) pushExile(p, p.deck.pop());
    const bonus = p.grave.filter(g => CARD_MAP[g]?.name.includes('信仰のファンファーレ')).length;
    drawCards(p, bonus + 1);
    addLog(`${c.name}：山札1枚除外＆贄の信仰のファンファーレ${bonus}枚→${bonus + 1}枚ドロー！`, 'accent');
  } else if (cid === 'S2-108') {
    drawCards(p, 2);
    p.endTurnDiscardCount = (p.endTurnDiscardCount || 0) + 2;
    addLog(`${c.name}：2枚ドロー！（自ターン終了時に2枚捨てる）`, 'accent');
  } else if (cid === 'S2-114') {
    drawCards(p, 3);
    queueOppUnitPick(p, opp, { title: '信仰の変化：ATK-100する相手神話生物を選択', effect: 'atk_down_100', filterFn: x => CARD_MAP[x.cid].type === '神話生物' && !x.immuneAtkDown, sourceName: '信仰の変化' });
    addLog(`${c.name}：3枚ドロー＆相手神話生物1体にATK-100！`, 'accent');
  } else if (cid === 'S2-116') {
    const keep = [], ret = [];
    for (const g of p.grave) {
      if (CARD_MAP[g]?.name.includes('いけにえ')) keep.push(g);
      else ret.push(g);
    }
    p.grave = keep;
    p.deck.push(...ret);
    p.deck = shuffle(p.deck);
    drawCards(p, 1);
    addLog(`${c.name}：いけにえ以外の贄${ret.length}枚を山札に戻してシャッフルし、1枚ドロー！`, 'accent');
  } else if (cid === 'S2-132') {
    const hasJack = p.altar.some(x => CARD_MAP[x.cid].name.includes('ジャック・オ・ランタン'));
    if (hasJack) {
      if (isAutoActor(p)) {
        const counts = new Map();
        opp.altar.forEach(x => {
          const xc = CARD_MAP[x.cid]?.cost;
          if (typeof xc === 'number') counts.set(xc, (counts.get(xc) || 0) + 1);
        });
        let pickCost = 2, bestN = -1;
        counts.forEach((n, k) => { if (n > bestN) { bestN = n; pickCost = k; } });
        if (!opp.lanternLockedCosts) opp.lanternLockedCosts = [];
        opp.lanternLockedCosts.push({ cost: pickCost, untilTurn: G.turn + 2 });
        addLog(`南瓜のランタン（共鳴）：コスト${pickCost}を次の自ターンまで封じた！`, 'accent');
      } else {
        pendingModalQueue.push({ type: 's2132_cost_pick', pid: p.pid, oppPid: opp.pid });
      }
    } else {
      queueOppUnitPick(p, opp, { title: '南瓜のランタン：封じる相手ユニットを選択', effect: 'lantern_lock', filterFn: () => true, sourceName: '南瓜のランタン' });
    }
  } else if (cid === 'S2-138') {
    const spellCnt = p.grave.filter(g => CARD_MAP[g]?.type === '呪文').length;
    const amt = spellCnt * 100;
    if (amt > 0) {
      queueOppUnitPick(p, opp, { title: `${c.name}：ATK-${amt}する相手ユニットを選択`, effect: 'atk_down_custom', amount: amt, filterFn: x => !x.immuneAtkDown, sourceName: c.name });
    } else {
      addLog(`${c.name}：贄に呪文がないためATK減少0`, 'info');
    }
    if (p.seals.length < opp.seals.length) {
      p.matReady.push('S2-138');
      addLog(`${c.name}：自身の封印が相手より少ないためマナゾーンへ！`, 'accent');
      checkStateDeaths(); return;
    }
  } else if (cid === 'S2-139') {
    const n = Math.min(2, opp.signs.length);
    for (let k = 0; k < n; k++) opp.grave.push(opp.signs.pop());
    p.matReady.push('S2-139');
    addLog(`${c.name}：相手の印を${n}つ贄に送り、マナゾーンへ！`, 'accent');
    checkStateDeaths(); return;
  } else if (cid === 'S2-144') {
    if (opp.signs.length) { opp.grave.push(opp.signs.pop()); addLog(`${c.name}：相手の印を1つ贄に送った！`, 'accent'); }
    else addLog(`${c.name}：相手の祭壇に印がないため不発`, 'info');
  } else if (cid === 'S2-149') {
    const hasGhoul = p.altar.some(u => CARD_MAP[u.cid].name.includes('グール'));
    const hasExp = p.grave.some(g => CARD_MAP[g]?.type === '探索者' && canFreeSummonCard(g, 'grave'));
    if (hasGhoul && hasExp && p.noFreeSummonTurn < G.turn) {
      queueAllyUnitPick(p, {
        title: `${c.name}：スワップする自身の「グール」を選択`,
        filterFn: u => CARD_MAP[u.cid].name.includes('グール'),
        autoSortFn: (a, b) => effAtk(a) - effAtk(b),
        onConfirm: gu => {
          queueGravePick(p, {
            title: `${c.name}：贄から出す探索者を選択`,
            count: 1,
            filterFn: g => CARD_MAP[g]?.type === '探索者' && canFreeSummonCard(g, 'grave'),
            autoSortFn: (a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0),
            onConfirm: cids => {
              const expCid = cids[0]; if (!expCid) return;
              const gi = p.altar.indexOf(gu);
              if (gi !== -1) { p.altar.splice(gi, 1); p.grave.push(gu.cid); }
              summonUnit(p, expCid, true, { source: 'grave' });
              addLog(`${c.name}：${CARD_MAP[gu.cid].name} と贄の ${CARD_MAP[expCid].name} をスワップ！`, 'accent');
            }
          });
        }
      });
    } else {
      addLog(`${c.name}：条件（祭壇のグール・贄の探索者・無コスト召喚可）を満たさないため不発`, 'info');
    }
  } else if (cid === 'S2-150') {
    if (p.hand.length >= 2) {
      queueOptionalConfirm(p, {
        title: `${c.name}（任意効果）`,
        desc: '手札から2枚をマナゾーンに置きますか？（置いた場合、マナから2枚を手札に加えます）',
        yesLabel: '2枚をマナへ→2枚回収',
        noLabel: '置かない',
        autoYes: (p.matReady.length + p.matTapped.filter(x => x !== '__COIN__').length) >= 0,
        onYes: () => {
          queueHandPick(p, {
            title: `${c.name}：マナに置く手札を2枚選択`,
            count: 2,
            autoPickFn: (valid, need) => [...valid].sort((a, b) => (CARD_MAP[b.cid]?.cost || 0) - (CARD_MAP[a.cid]?.cost || 0)).slice(0, need).map(x => x.idx),
            onConfirm: putCids => {
              putCids.forEach(mc => p.matReady.push(mc));
              addLog(`${c.name}：手札2枚（${putCids.map(x => CARD_MAP[x].name).join('・')}）をマナに置いた！`, 'accent');
              queueManaPick(p, {
                title: `${c.name}：手札に加えるマナを2枚選択`,
                count: 2,
                onConfirm: gotCids => {
                  gotCids.forEach(gc => p.hand.push(gc));
                  addLog(`${c.name}：マナ2枚（${gotCids.map(x => CARD_MAP[x].name).join('・')}）を手札に加えた！`, 'accent');
                }
              });
            }
          });
        }
      });
    } else {
      addLog(`${c.name}：手札が2枚未満のため効果を使えない`, 'info');
    }
  } else if (cid === 'S2-160') {
    const lost = p.sealsLostSinceLastTurnEnd || 0;
    const restoreCnt = Math.min(lost, Math.max(0, 6 - p.seals.length), p.deck.length);
    for (let k = 0; k < restoreCnt; k++) p.seals.push(p.deck.pop());
    pushExile(p, 'S2-160');
    addLog(`${c.name}：封印を${restoreCnt}枚付け直し（残${p.seals.length}枚）、ゲームから除外！`, 'accent');
    checkStateDeaths(); return;
  } else if (cid === 'S2-175') {
    drawCards(p, 1);
  } else if (cid === 'S2-177') {
    queueAllyUnitPick(p, { title: '神のギフト：恩恵を付与する味方ユニットを選択', autoSortFn: (a, b) => (b.summonedThisTurn && !hasEnkei(b) ? 1 : 0) - (a.summonedThisTurn && !hasEnkei(a) ? 1 : 0) || effAtk(b) - effAtk(a), onConfirm: tu => { tu.extraEnkei = true; addLog(`神のギフト：${CARD_MAP[tu.cid].name} に恩恵を付与！`, 'accent'); } });
  }
  p.grave.push(cid); checkStateDeaths();
}

function canTriggerKaihou(targetP, opp, sealCid) {
  const sc = CARD_MAP[sealCid];
  if (!sc) return false;
  if (['神話生物', '探索者'].includes(sc.type)) {
    return altarSlots(targetP) < 6 && targetP.noFreeSummonTurn < G.turn && canFreeSummonCard(sealCid, 'seal');
  }
  if (sealCid === 'S1-082') return opp.altar.some(u => !isStealthed(u) && !isUntargetable(u) && (CARD_MAP[u.cid].cost || 0) <= 5);
  if (sealCid === 'RE1-011') return opp.altar.some(u => !isStealthed(u) && !isUntargetable(u) && (CARD_MAP[u.cid].cost || 0) >= 7);
  if (sealCid === 'S1-042' || sealCid === 'RE1-007' || sealCid === 'S1-056' || sealCid === 'S2-175') return true;
  if (sealCid === 'S2-066') return targetP.grave.length > 0 && opp.altar.some(u => !isStealthed(u) && !isUntargetable(u));
  if (sealCid === 'S2-125') return opp.altar.some(u => !isStealthed(u) && !isUntargetable(u) && effAtk(u) >= 1000);
  if (sealCid === 'S2-127') return (targetP.matReady.length + targetP.matTapped.length) > 0 && opp.altar.some(u => !isStealthed(u) && !isUntargetable(u));
  if (sealCid === 'S2-145') return targetP.altar.length > 0 && opp.altar.some(u => !isStealthed(u) && !isUntargetable(u));
  if (sealCid === 'S2-183') return opp.altar.some(u => !u.immuneAtkDown);
  if (sealCid === 'S2-177') return targetP.altar.length > 0;
  return sc.type === '呪文';
}

function executeKaihouCard(targetP, opp, sealCid, frontPick = false) {
  const sc = CARD_MAP[sealCid];
  if (!sc) return;
  addLog(`【解放】${targetP.label}の ${sc.name} が発動！`, 'accent');
  showCutin('解放発動', `${targetP.label}：${sc.name}`, sealCid);
  if (sealCid === 'S2-183') {
    executeJihiEffect(targetP, 'S2-183', 6);
    return;
  }
  if (['神話生物', '探索者'].includes(sc.type)) {
    summonUnit(targetP, sealCid, true, { source: 'seal' });
  } else if (sealCid === 'RE1-007') {
    if (virtualGrave(targetP) >= 15 && opp.altar.length >= 1) {
      queueOppUnitPick(targetP, opp, { title: '【解放】RE：寒風：破壊する相手ユニットを選択（最大2体）', effect: 'destroy', filterFn: () => true, count: 2, sourceName: 'RE：寒風', front: frontPick });
    } else {
      drawCards(targetP, 1); for (let k = 0; k < 2; k++) if (targetP.deck.length) targetP.grave.push(targetP.deck.pop());
    }
    pushExile(targetP, sealCid);
  } else if (sealCid === 'S1-042') {
    if (virtualGrave(targetP) >= 7 && opp.altar.length) queueOppUnitPick(targetP, opp, { title: '【解放】寒風：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '【解放】寒風', front: frontPick });
    else { drawCards(targetP, 1); for (let k = 0; k < 2; k++) if (targetP.deck.length) targetP.grave.push(targetP.deck.pop()); }
    pushExile(targetP, sealCid);
  } else if (sealCid === 'S1-056') {
    drawCards(targetP, 1); if (opp.hand.length) discardHandCardToGrave(opp, opp.hand.shift());
    if (virtualGrave(opp) >= 10) destroyOrExileOppMana(targetP, opp, 'grave', 1);
    pushExile(targetP, sealCid);
  } else if (sc.type === '呪文') {
    resolveSpell(targetP, sealCid);
  } else {
    targetP.hand.push(sealCid);
  }
}

function tryTriggerS1084(defenderP, targetP, protectUnit) {
  if (!defenderP.signs.includes('S1-084') || !canAffordSign(defenderP, 'S1-084')) return false;
  const unit = protectUnit || [...defenderP.altar].sort((a, b) => effAtk(b) - effAtk(a))[0];
  if (!unit) return false;
  defenderP.signs.splice(defenderP.signs.indexOf('S1-084'), 1);
  if (!consumeFreeSign(defenderP, 'S1-084')) payCost(defenderP, CARD_MAP['S1-084'].cost || 4, 'tap');
  defenderP.grave.push('S1-084');
  unit.immuneGodEffect = true;
  drawCards(defenderP, 1);
  addLog(`【印発動】[岩石に描かれた不可解]エルダーサイン！ ${CARD_MAP[unit.cid].name} に『免疫：ゴッド効果』付与＋1ドロー！`, 'accent');
  return true;
}

function breakSeals(targetP, count, attacker) {
  if (isSealBreakBlocked()) {
    addLog(`チクタクマン'の効果により、このターンは封印を外せない！`, 'danger');
    return;
  }
  const opp = G.players[1 - targetP.pid];
  for (let i = 0; i < count; i++) {
    if (!targetP.seals.length) break;
    if (attacker && opp.altar.includes(attacker) && targetP.signs.includes('S1-046') && canAffordSign(targetP, 'S1-046')) {
      targetP.signs.splice(targetP.signs.indexOf('S1-046'), 1); if (!consumeFreeSign(targetP, 'S1-046')) payCost(targetP, 3, 'tap'); targetP.grave.push('S1-046');
      addLog(`${targetP.label}の黄の印が発動！ 攻撃者を破壊！`, 'danger'); destroyUnit(opp, attacker);
    }
    if (!targetP.seals.length) break;
    if (targetP.seals.length === 1 && attacker && targetP.signs.includes('S1-028') && canAffordSign(targetP, 'S1-028')) {
      targetP.signs.splice(targetP.signs.indexOf('S1-028'), 1); if (!consumeFreeSign(targetP, 'S1-028')) payCost(targetP, CARD_MAP['S1-028'].cost || 9, 'tap'); targetP.grave.push('S1-028');
      addLog(`【印発動】[祈りの刻み]星辰の変化！ 全ユニット破壊＆自身の贄全除外＆互いの封印を3枚へリセット！`, 'danger');
      showCutin('祈りの刻み', '全ユニット破壊＆互いの封印を3枚へ再構築！', 'S1-028');
      [...targetP.altar].forEach(u => destroyUnit(targetP, u));
      [...opp.altar].forEach(u => destroyUnit(opp, u));
      while (targetP.grave.length) pushExile(targetP, targetP.grave.pop());
      [targetP, opp].forEach(pl => {
        while (pl.seals.length > 3) pl.hand.push(pl.seals.pop());
        while (pl.seals.length < 3 && pl.deck.length) pl.seals.push(pl.deck.pop());
      });
      return;
    }
    const sealCid = targetP.seals.pop(), sc = CARD_MAP[sealCid];
    targetP.sealsLostSinceLastTurnEnd = (targetP.sealsLostSinceLastTurnEnd || 0) + 1;
    SFX.seal();
    addLog(`${targetP.label}の封印が外れた（残り${targetP.seals.length}枚）`, 'accent');

    if ((sc.kw || []).includes('解放') || sealCid === 'S2-183') {
      const isCpuDef = (G.mode === 'cpu' && targetP.pid === 1);
      const isRemoteDef = (G.mode === 'online' && targetP.pid !== G.perspective);
      if (!isCpuDef) {
        addLog(`${targetP.label}の封印から【解放】${sc.name} がめくられた！`, 'accent');
        const kTask = { type: 'kaihou_prompt', pid: targetP.pid, oppPid: opp.pid, cid: sealCid };
        if (isRemoteDef) { if (!Array.isArray(G.remotePendingModals)) G.remotePendingModals = []; G.remotePendingModals.push(kTask); showToast(`相手が【解放】${sc.name} の発動を選択中...`, 'warn'); }
        else pendingModalQueue.push(kTask);
      } else if (canTriggerKaihou(targetP, opp, sealCid)) {
        executeKaihouCard(targetP, opp, sealCid);
      } else {
        targetP.hand.push(sealCid);
      }
    } else targetP.hand.push(sealCid);

    if (targetP.godId === 'S2-001' && attacker && targetP.usedDaoCounterTurn !== G.turn) {
      const attP = G.players[attacker.owner];
      if (attP.altar.includes(attacker)) {
        tryTriggerS1084(attP, targetP, attacker);
        if (!attacker.immuneGodEffect) {
          SFX.god();
          const attCost = CARD_MAP[attacker.cid]?.cost || 0;
          if (attCost <= 2) {
            targetP.usedDaoCounterTurn = G.turn;
            showCutin('G・ダオロス ヴェールの代償', `封印を剥がした ${CARD_MAP[attacker.cid].name}（C${attCost}）が発狂し破壊！`, 'S2-001');
            addLog(`【G・ダオロス】コスト2以下の ${CARD_MAP[attacker.cid].name} を破壊した！（1T1回）`, 'danger');
            queueEffectBanner({ tag: 'G・ダオロス発動', title: 'ヴェールの代償（破壊）', desc: `${CARD_MAP[attacker.cid].name}（コスト${attCost}）を破壊！`, tone: 'crimson', actor: targetP.label, duration: 1750 });
            destroyUnit(attP, attacker);
          } else if (!attacker.immuneStun) {
            targetP.usedDaoCounterTurn = G.turn;
            attacker.stunned = true;
            attacker.stunFreePermanent = true;
            showCutin('G・ダオロス ヴェールの代償', `封印を剥がした ${CARD_MAP[attacker.cid].name}（C${attCost}）を永続硬直！`, 'S2-001');
            addLog(`【G・ダオロス】コスト3以上の ${CARD_MAP[attacker.cid].name} を永続硬直させた！（1T1回）`, 'danger');
            queueEffectBanner({ tag: 'G・ダオロス発動', title: 'ヴェールの代償（永続硬直）', desc: `${CARD_MAP[attacker.cid].name}（コスト${attCost}）を永続硬直！`, tone: 'violet', actor: targetP.label, duration: 1750 });
          }
        }
      }
    }
    if (targetP.godId === 'S2-002' && targetP.usedUbboTurn !== G.turn && targetP.noFreeSummonTurn < G.turn && altarSlots(targetP) < 6) {
      const rem = targetP.seals.length;
      const maxC = rem >= 4 ? 7 : (rem >= 2 ? 9 : 999);
      const cands = targetP.hand.filter(cid => {
        const cd = CARD_MAP[cid];
        return ['神話生物', '探索者'].includes(cd.type) && (typeof cd.cost === 'number' ? cd.cost : 99) <= maxC && canFreeSummonCard(cid, 'hand');
      });
      if (cands.length) {
        targetP.usedUbboTurn = G.turn;
        if (G.mode === 'cpu' && targetP.pid === 1) {
          const pk = [...cands].sort((a, b) => {
            const sa = (CARD_MAP[a].atk || 0) + (isTreatedAsVanillaByCard(targetP, a) && (CARD_MAP[a].text || '').trim() ? 150 : 0);
            const sb = (CARD_MAP[b].atk || 0) + (isTreatedAsVanillaByCard(targetP, b) && (CARD_MAP[b].text || '').trim() ? 150 : 0);
            return sb - sa;
          })[0];
          const hi = targetP.hand.indexOf(pk);
          if (hi !== -1) {
            targetP.hand.splice(hi, 1);
            const keepFx = isTreatedAsVanillaByCard(targetP, pk) && !!(CARD_MAP[pk].text || '').trim();
            addLog(`【G・ウボ=サスラ】手札から ${CARD_MAP[pk].name} を${keepFx ? '効果保持で' : '効果なしで'}無コスト召喚！（1T1回）`, 'accent');
            summonUnit(targetP, pk, true, { source: 'hand', silenced: true });
          }
        } else if (G.mode === 'online' && targetP.pid !== G.perspective) {
          if (!Array.isArray(G.remotePendingModals)) G.remotePendingModals = [];
          G.remotePendingModals.push({ type: 'ubbo_summon', pid: targetP.pid, maxC });
          showToast('相手が【G・ウボ=サスラ】の召喚対象を選択中...', 'warn');
        } else {
          pendingModalQueue.push({ type: 'ubbo_summon', pid: targetP.pid, maxC });
        }
      }
    }
    if (targetP.godId === 'S1-003' && !targetP.tsathUpgraded) {
      const rem = targetP.seals.length, allowSpells = targetP.magicCircles.includes('S1-080'), maxC = allowSpells ? (rem >= 4 ? 4 : (rem >= 2 ? 6 : 8)) : (rem >= 4 ? 5 : (rem >= 2 ? 7 : 9));
      const _tsFilter = cid => {
        const cd = CARD_MAP[cid];
        if ((cd.cost || 0) > maxC) return false;
        const isUnit = ['神話生物', '探索者'].includes(cd.type);
        if (isUnit) return canFreeSummonCard(cid, 'grave') && altarSlots(targetP) < 6 && targetP.noFreeSummonTurn < G.turn;
        if (allowSpells && ['魔法陣', '儀式'].includes(cd.type)) return altarSlots(targetP) < 6;
        return allowSpells && ['呪文', 'エリア'].includes(cd.type);
      };
      let cands = targetP.grave.filter(_tsFilter);
      if (cands.length === 0 && targetP.deck.length > 0) {
        const milled = targetP.deck.pop();
        targetP.grave.push(milled);
        addLog(`【G・ツァトゥグア】贄に対象がなかったため山札上1枚（${CARD_MAP[milled]?.name || milled}）を贄に送った`, 'accent');
        cands = targetP.grave.filter(_tsFilter);
      }
      if (cands.length) {
        if (G.mode === 'cpu' && targetP.pid === 1) {
          const pk = cands.sort((a, b) => ((CARD_MAP[b].atk || 0) + (['S1-075','S1-076','S1-077'].includes(b) ? 200 : 0)) - ((CARD_MAP[a].atk || 0) + (['S1-075','S1-076','S1-077'].includes(a) ? 200 : 0)))[0];
          executeTsathogguaRevive(targetP, pk);
        } else if (G.mode === 'online' && targetP.pid !== G.perspective) {
          if (!Array.isArray(G.remotePendingModals)) G.remotePendingModals = [];
          G.remotePendingModals.push({ type: 'tsathoggua', pid: targetP.pid, maxC, allowSpells });
          showToast('相手が【G・ツァトゥグア】の蘇生対象を選択中...', 'warn');
        } else pendingModalQueue.push({ type: 'tsathoggua', pid: targetP.pid, maxC, allowSpells });
      }
    }

    if (targetP.seals.length >= 1 && targetP.seals.length <= 3 && targetP.signs.includes('S2-137')) {
      triggerSignEffect(targetP, opp, 'S2-137');
    }
    if (targetP.seals.length === 0) {
      if (targetP.signs.includes('S2-025') && attacker) { triggerSignEffect(targetP, opp, 'S2-025'); }
      if (targetP.godId === 'S1-002' && !targetP.hasturTriggered) {
        targetP.hasturTriggered = true; SFX.god();
        tryTriggerS1084(opp, targetP, null);
        showCutin('黄衣の王 覚醒', '相手祭壇最大4体贄送り＋贄2・マナ1・手札2除外！', 'S1-002');
        addLog(`【G・ハスター覚醒】相手祭壇最大4体を贄送り＋贄2・マナ1・手札2除外＋互いの贄+15扱い！`, 'danger');
        [...opp.altar].filter(v => !v.immuneGodEffect).sort((a, b) => effAtk(b) - effAtk(a)).slice(0, 4).forEach(v => { opp.altar.splice(opp.altar.indexOf(v), 1); opp.grave.push(v.cid); });
        for (let k = 0; k < 2; k++) if (opp.grave.length) pushExile(opp, opp.grave.pop());
        destroyOrExileOppMana(targetP, opp, 'exile', 1);
        for (let k = 0; k < 2; k++) if (opp.hand.length) pushExile(opp, opp.hand.pop());
      } else if (targetP.godId === 'S2-001' && !targetP.daolothTriggered) {
        targetP.daolothTriggered = true; SFX.god();
        tryTriggerS1084(opp, targetP, null);
        showCutin('G・ダオロス 全解放', '相手盤面をすべて破壊＆このターン召喚ロック！', 'S2-001');
        addLog(`【G・ダオロス全解放】相手祭壇の生命系をすべて破壊！ 相手はこのターン祭壇に出せず、自軍は狂気：封印外し（1T1回）を獲得！`, 'danger');
        queueEffectBanner({ tag: 'G・ダオロス全解放', title: '盤面全破壊＆召喚ロック', desc: '相手の生命系をすべて破壊し、このターンの召喚を封じた！', tone: 'crimson', actor: targetP.label, duration: 1950 });
        [...opp.altar].filter(v => !v.immuneGodEffect).forEach(v => destroyUnit(opp, v));
        opp.cantSummonTurn = G.turn;
      } else if (targetP.godId === 'S1-003' && targetP.tsathUpgraded) {
        SFX.god();
        tryTriggerS1084(opp, targetP, null);
        showCutin('逆鱗・ツァトゥグア覚醒', '相手盤面を全て贄送り＆贄から2体無コスト召喚！', 'S1-003');
        [...opp.altar].filter(u => !u.immuneGodEffect).forEach(u => { opp.altar.splice(opp.altar.indexOf(u), 1); opp.grave.push(u.cid); });
        queueGravePick(targetP, {
          title: '逆鱗・G・ツァトゥグア：贄から無コスト召喚するユニットを2体選択',
          count: 2,
          filterFn: g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && canFreeSummonCard(g, 'grave'),
          autoSortFn: (a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0),
          onConfirm: cids => { cids.forEach(pk => summonUnit(targetP, pk, true, { source: 'grave' })); }
        });
      }
    }
  }
  checkStateDeaths();
}

function executeTsathogguaRevive(p, cid) {
  const idx = p.grave.indexOf(cid); if (idx === -1) return;
  p.grave.splice(idx, 1); const c = CARD_MAP[cid];
  addLog(`【G・ツァトゥグア】贄から ${c.name} を無コスト発動！`, 'accent');
  if (['神話生物', '探索者'].includes(c.type)) summonUnit(p, cid, true);
  else if (c.type === 'エリア') playArea(p, cid);
  else if (c.type === '魔法陣') p.magicCircles.push(cid);
  else if (c.type === '呪文') resolveSpell(p, cid);
}

function resolveAttackGod(attP, attU, defP) {
  if (attP.signs.includes('S2-135')) triggerSignEffect(attP, defP, 'S2-135');
  const canDouble = !attU.silenced && (attU.cid === 'S2-078' || (attU.cid === 'S2-029' && attP.magicCircles.some(m => CARD_MAP[m].name.includes('ゾン・メザマレックの水晶'))));
  if (canDouble && (attU.extraAttacks || 0) === 0) { attU.extraAttacks = 1; attU.attacked = false; }
  else { attU.attacked = true; }
  attU.revealed = true;
  attU.hasEverAttacked = true;
  if (attU.cid === 'S1-051') attU.atkMod -= 300;
  if (attP.altar.some(x => x.cid === 'RE1-008' && !x.silenced) && attP.hand.length > 0) { let lo = 0; attP.hand.forEach((cid, i) => { if ((CARD_MAP[cid].cost || 0) < (CARD_MAP[attP.hand[lo]].cost || 0)) lo = i; }); discardHandCardToGrave(attP, attP.hand.splice(lo, 1)[0]); }
  if (attP.altar.some(x => x.cid === 'S1-038' && !x.silenced) && attP.hand.length > 0) {
    queueHandPick(attP, {
      title: `${CARD_MAP['S1-038'].name}：攻撃のたびに除外する手札を1枚選択`,
      count: 1,
      autoPickFn: (valid, need) => [...valid].sort((a, b) => (CARD_MAP[a.cid]?.cost || 0) - (CARD_MAP[b.cid]?.cost || 0)).slice(0, need).map(x => x.idx),
      onConfirm: cids => { cids.forEach(ex => { pushExile(attP, ex); addLog(`${CARD_MAP['S1-038'].name}：攻撃時効果で ${CARD_MAP[ex].name} を除外`, 'info'); }); checkHandEmptyTriggers(attP); }
    });
  }
  SFX.attack();
  if (defP.seals.length === 0) {
    const ktIdx = defP.altar.findIndex(x => x.cid === 'S1-013');
    if (defP.godId === 'S1-001' && ktIdx !== -1) {
      const [kt] = defP.altar.splice(ktIdx, 1); pushExile(defP, kt.cid);
      addLog(`[輪廻のクトゥルフ]クティーラを除外し、敗北を回避した！`, 'accent');
    } else { declareWinner(attP.pid, `${attP.label}が封印0の相手ゴッドへトドメを刺した！`); return; }
  } else {
    const sp = sealPower(attU);
    addLog(`${CARD_MAP[attU.cid].name} が相手ゴッドへ攻撃！（封印-${sp}）`, 'accent');
    queueEffectBanner({ tag: 'ゴッドへ攻撃', title: CARD_MAP[attU.cid].name, desc: `${defP.label}の封印を${sp}枚破壊`, tone: 'crimson', actor: attP.label, duration: 1700 });
    breakSeals(defP, sp, attU);
    if (attU.cid === 'S1-078' && attP.altar.includes(attU)) destroyUnit(attP, attU);
  }
  checkStateDeaths();
}

function resolveBattle(attP, attU, defP, defU) {
  if (attP.signs.includes('S2-135')) triggerSignEffect(attP, defP, 'S2-135');
  const canDouble = !attU.silenced && (attU.cid === 'S2-078' || (attU.cid === 'S2-029' && attP.magicCircles.some(m => CARD_MAP[m].name.includes('ゾン・メザマレックの水晶'))));
  if (canDouble && (attU.extraAttacks || 0) === 0) { attU.extraAttacks = 1; attU.attacked = false; }
  else { attU.attacked = true; }
  attU.revealed = true;
  attU.hasEverAttacked = true;
  if (attP.altar.some(x => x.cid === 'RE1-008' && !x.silenced) && attP.hand.length > 0) { let lo = 0; attP.hand.forEach((cid, i) => { if ((CARD_MAP[cid].cost || 0) < (CARD_MAP[attP.hand[lo]].cost || 0)) lo = i; }); discardHandCardToGrave(attP, attP.hand.splice(lo, 1)[0]); }
  if (attP.altar.some(x => x.cid === 'S1-038' && !x.silenced) && attP.hand.length > 0) {
    queueHandPick(attP, {
      title: `${CARD_MAP['S1-038'].name}：攻撃のたびに除外する手札を1枚選択`,
      count: 1,
      autoPickFn: (valid, need) => [...valid].sort((a, b) => (CARD_MAP[a.cid]?.cost || 0) - (CARD_MAP[b.cid]?.cost || 0)).slice(0, need).map(x => x.idx),
      onConfirm: cids => { cids.forEach(ex => { pushExile(attP, ex); addLog(`${CARD_MAP['S1-038'].name}：攻撃時効果で ${CARD_MAP[ex].name} を除外`, 'info'); }); checkHandEmptyTriggers(attP); }
    });
  }
  if (!ignoresKago(attU) && !hasKago(defU)) {
    const kagoU = defP.altar.find(x => x !== defU && hasKago(x));
    if (kagoU) {
      addLog(`【加護】${CARD_MAP[kagoU.cid].name} が ${CARD_MAP[defU.cid].name} の身代わりとなって攻撃を受けた！`, 'accent');
      queueEffectBanner({ tag: '加護発動', title: CARD_MAP[kagoU.cid].name, desc: `${CARD_MAP[defU.cid].name}の身代わりとなって交戦！`, tone: 'gold', actor: defP.label, duration: 1550 });
      defU = kagoU;
    }
  }
  if (hasAttackShield(defU) && !ignoresAttackNegate(attU)) {
    defU.s2033ShieldUsed = true;
    addLog(`【攻撃無効】[祖を求めて]ゾン・メザマレックの加護により、${CARD_MAP[defU.cid].name} はこの攻撃を無効化した！`, 'accent');
    checkStateDeaths();
    return;
  }
  const attHadEnkei = hasRawEnkei(attU), attHadGuard = isGuardian(attU);
  const defHadEnkei = hasRawEnkei(defU), defHadGuard = isGuardian(defU);
  let aAtk = effAtk(attU);
  let dAtk = effAtk(defU);
  if (!attU.silenced && attU.cid === 'S2-067') aAtk += 100;
  if (!attU.silenced && attU.cid === 'S2-084' && isGuardian(defU)) aAtk += 500;
  if (!attU.silenced && attU.cid === 'S2-098' && hasRawEnkei(defU)) aAtk += 800;
  if (!defU.silenced && defU.cid === 'S2-076' && isGuardian(defU)) dAtk += 300;
  if (!defU.silenced && defU.cid === 'S2-090' && isGuardian(defU)) dAtk += (6 - defP.seals.length) * 100;
  if (!defU.silenced && defU.cid === 'S2-072') aAtk = Math.max(0, aAtk - (defP.seals.length === 0 ? 200 : 100));
  if (attU.cid === 'S1-073' && attU.freeSummon) {
    aAtk += 200;
    addLog(`[肥大する形なき者]無形の落とし子（無コスト召喚）：攻撃時ATK+200（ATK ${aAtk}）`, 'accent');
  }
  if (attU.cid === 'S1-015') { aAtk += 200; addLog(`[大団円]攻撃時ATK+200（ATK ${aAtk}）`, 'accent'); }
  if (attU.cid === 'S1-051') attU.atkMod -= 300;
  if (defU.cid === 'S1-051') defU.atkMod -= 200;
  SFX.attack();
  addLog(`戦闘：${CARD_MAP[attU.cid].name}(ATK ${aAtk}) → ${CARD_MAP[defU.cid].name}(ATK ${dAtk})`, 'info');
  const invertAtk = G.area && G.area.cid === 'S2-176';
  const attDies = (attU.cid === 'S1-094') || (invertAtk ? (aAtk >= dAtk) : (aAtk <= dAtk)) || isDeathlink(defU);
  const defDies = (defU.cid === 'S1-094') || (attU.possessingUnder === 'S2-103') || (invertAtk ? (aAtk <= dAtk) : (aAtk >= dAtk)) || isDeathlink(attU);
  const outcome = (defDies && attDies) ? '相打ち破壊' : defDies ? `${CARD_MAP[defU.cid].name} を破壊` : attDies ? `${CARD_MAP[attU.cid].name} が返り討ち` : '双方生存';
  queueEffectBanner({ tag: 'ユニット戦闘', title: `${CARD_MAP[attU.cid].name} (${aAtk}) → ${CARD_MAP[defU.cid].name} (${dAtk})`, desc: outcome, tone: 'crimson', actor: attP.label, duration: 1750 });
  if (defDies) { SFX.destroy(); destroyUnit(defP, defU, 'battle', attU, { enkei: attHadEnkei, guard: attHadGuard }); }
  if (attDies) { SFX.destroy(); destroyUnit(attP, attU, 'battle', defU, { enkei: defHadEnkei, guard: defHadGuard }); }
  if (defDies && !attU.silenced && attU.cid === 'S2-068' && attP.altar.includes(attU)) {
    attU.atkMod += 200;
    addLog(`[冒涜的な招来]無貌の神'：相手ユニット破壊によりATK+200！`, 'accent');
  }
  if (attDies && !defU.silenced && defU.cid === 'S2-068' && defP.altar.includes(defU)) {
    defU.atkMod += 200;
    addLog(`[冒涜的な招来]無貌の神'：相手ユニット破壊によりATK+200！`, 'accent');
  }
  if (defDies && !attU.silenced && attU.cid === 'S2-060' && attP.altar.includes(attU)) {
    attU.attacked = false;
    addLog(`血塗られた舌'：相手を破壊したためもう一度攻撃可能！`, 'accent');
  }
  if (defDies && !attU.silenced && (attU.cid === 'S2-057' || attU.cid === 'S2-074')) {
    addLog(`${CARD_MAP[attU.cid].name}：相手を破壊したため相手の封印を1枚外す！`, 'accent');
    breakSeals(defP, 1, attP.altar.includes(attU) ? attU : null);
  }
  if (defDies && hasPierce(attU)) {
    addLog(`【貫通】相手の封印を1枚外した！`, 'accent');
    breakSeals(defP, 1, attP.altar.includes(attU) ? attU : null);
  }
  if (defDies && hasRevenge(defU)) {
    addLog(`【リベンジ】${CARD_MAP[defU.cid].name} がバトル破壊されたため、${attP.label}の封印を1枚外す！`, 'accent');
    queueEffectBanner({ tag: 'リベンジ発動', title: CARD_MAP[defU.cid].name, desc: `${attP.label}の封印を1枚破壊！`, tone: 'crimson', actor: defP.label, duration: 1650 });
    breakSeals(attP, 1, null);
  }
  if (attDies && hasRevenge(attU)) {
    addLog(`【リベンジ】${CARD_MAP[attU.cid].name} がバトル破壊されたため、${defP.label}の封印を1枚外す！`, 'accent');
    queueEffectBanner({ tag: 'リベンジ発動', title: CARD_MAP[attU.cid].name, desc: `${defP.label}の封印を1枚破壊！`, tone: 'crimson', actor: attP.label, duration: 1650 });
    breakSeals(defP, 1, null);
  }
  checkStateDeaths();
}

function showVictoryModal() {
  const winP = G.players[G.winner];
  document.getElementById('victory-god-sigil').innerHTML = godSigilSvg(winP.godId, 44);
  document.getElementById('victory-title').textContent = `${winP.label} の勝利！`;
  document.getElementById('victory-desc').textContent = G.winReason;
  document.getElementById('modal-victory').classList.remove('hidden');
}

function declareWinner(pid, reason) {
  if (G.winner !== null) return;
  const loser = G.players[1 - pid];
  if (loser && loser.rituals) {
    const hateIdx = loser.rituals.findIndex(r => r.cid === 'S2-089' && r.turns === 3);
    if (hateIdx !== -1) {
      loser.grave.push(loser.rituals.splice(hateIdx, 1)[0].cid);
      loser.extraTurns = (loser.extraTurns || 0) + 1;
      SFX.god();
      showCutin("憎しみの像' 発動", `${loser.label}は敗北を無効化し、追加の自分のターンを1回獲得！`, 'S2-089');
      addLog(`【憎しみの像'】${loser.label}は敗北（${reason}）を無効化し、追加ターンを1回得た！`, 'danger');
      syncGameStateToPeer(); renderAll(); return;
    }
  }
  if (loser && loser.noLoseUntilTurn && loser.noLoseUntilTurn >= G.turn) {
    loser.pendingLoseReason = reason;
    addLog(`【夜空に輝く黄金の蜂蜜酒】${loser.label}は敗北条件（${reason}）を回避し続けている！`, 'accent');
    showToast(`${loser.label}は黄金の蜂蜜酒の効果で敗北しない！`, 'info');
    return;
  }
  G.winner = pid; G.winReason = reason; SFX.win();
  addLog(`🏆 ${G.players[pid].label}の勝利！ ${reason}`, 'accent');
  syncGameStateToPeer(); renderAll(); showVictoryModal();
}

function isMyControl() {
  if (!G || G.winner !== null || cpuBusy) return false;
  if (G.mode === 'online') {
    if (Array.isArray(G.mulliganDone) && (!G.mulliganDone[0] || !G.mulliganDone[1])) return false;
    if (Array.isArray(G.remotePendingModals) && G.remotePendingModals.length > 0) return false;
    return G.active === G.perspective;
  }
  if (G.mode === 'cpu') return G.active === 0;
  return true;
}

function getHandCap(p) {
  if (isUndergroundTunnelActive()) return 0;
  const base = (G && G.rules && G.rules.handCap) ? G.rules.handCap : 0;
  if (!base) return 0;
  if (G.area && G.area.owner === p.pid && G.area.cid === 'S1-045') return 7;
  return base;
}
function cleanupTurnEndState(p) {
  p.matReady = p.matReady.filter(x => x !== '__COIN__');
  p.matTapped = p.matTapped.filter(x => x !== '__COIN__');
  if ((p.endTurnDiscardCount || 0) > 0) {
    const n = Math.min(p.endTurnDiscardCount, p.hand.length);
    p.endTurnDiscardCount = 0;
    for (let k = 0; k < n; k++) {
      let hi = 0;
      p.hand.forEach((cid, i) => { if ((CARD_MAP[cid].cost || 0) > (CARD_MAP[p.hand[hi]].cost || 0)) hi = i; });
      discardHandCardToGrave(p, p.hand.splice(hi, 1)[0]);
    }
    if (n > 0) addLog(`【ターン終了効果】${p.label}が手札${n}枚を贄に送った`, 'info');
  }
  p.sealsLostSinceLastTurnEnd = 0;
  p.altar.forEach(u => {
    if (u.cid !== 'S1-094') u.immuneGodEffect = false;
    u.extraPierce = false;
  });
  [...p.altar].filter(u => u.cid === 'S1-089' || u.cid === 'S2-085' || u.destroyAtTurnEnd).forEach(u => { addLog(`${CARD_MAP[u.cid].name} はターン終了時に破壊された`, 'info'); destroyUnit(p, u); });
  p.altar.forEach(u => { if (u.cid === 'S2-169' && !u.silenced) u.atkMod -= 200; });
  G.players.forEach(pl => {
    pl.altar.forEach(u => {
      if (u.tempAtkUntilTurn && G.turn >= u.tempAtkUntilTurn) { u.tempAtkMod = 0; u.tempAtkUntilTurn = 0; }
      if (u.lanternLockedUntilTurn && G.turn >= u.lanternLockedUntilTurn) u.lanternLockedUntilTurn = 0;
    });
    if (pl.lanternLockedCosts && pl.lanternLockedCosts.length) {
      pl.lanternLockedCosts = pl.lanternLockedCosts.filter(lc => G.turn < lc.untilTurn);
    }
  });
  if (G.area && G.area.cid === 'S2-093') {
    const oldMana = [...p.matReady, ...p.matTapped].filter(x => x !== '__COIN__');
    const oldGrave = [...p.grave];
    p.matReady = oldGrave; p.matTapped = []; p.grave = oldMana;
    addLog(`【幻夢境】ターン終了時：${p.label}のマナゾーンと贄が入れ替わった！`, 'accent');
  }
  if (p.noLoseUntilTurn && G.turn >= p.noLoseUntilTurn) {
    p.noLoseUntilTurn = 0;
    if (p.pendingLoseReason) {
      const rsn = p.pendingLoseReason; p.pendingLoseReason = '';
      declareWinner(1 - p.pid, `[夜空に輝く]黄金の蜂蜜酒の効果終了：${rsn}`);
    }
  }
}
function applyStartOfTurnAreaTriggers(p) {
  const opp = G.players[1 - p.pid];
  while ((p.pendingReseal || 0) > 0) {
    p.pendingReseal -= 1;
    if (p.deck.length > 0 && p.seals.length < 6) {
      p.seals.push(p.deck.pop());
      addLog(`[肥大する形なき者]無形の落とし子の効果で${p.label}の封印を山札から1つ付け直した（残${p.seals.length}）`, 'accent');
    }
  }
  if (p.magicCircles.includes('S1-079')) {
    if (!p.s079Toggle) {
      p.s079Toggle = true;
      if (p.seals.length) { addLog(`魔法陣[ツァトゥグアの記述]エイボンの書：自身の封印を1つ外す！`, 'accent'); breakSeals(p, 1, null); }
    } else {
      p.s079Toggle = false;
      if (p.deck.length && p.seals.length < 6) { p.seals.push(p.deck.pop()); addLog(`魔法陣[ツァトゥグアの記述]エイボンの書：山札上から封印を1つ付け直した！`, 'accent'); }
    }
  }
  if (p.rituals && p.rituals.length) {
    for (let i = p.rituals.length - 1; i >= 0; i--) {
      const r = p.rituals[i];
      r.turns += 1;
      if (r.cid === 'S1-027' && r.turns >= 2) {
        drawCards(p, 2); drawCards(opp, 2);
        addLog(`儀式[終幕の星]星辰の変化（2T経過）：両プレイヤーが2枚ドロー！`, 'accent');
        p.grave.push(r.cid); p.rituals.splice(i, 1);
      } else if (r.cid === 'S1-048') {
        if (r.turns === 2) {
          addLog(`儀式[集会開く]黄色の印の兄弟団（2T経過）：相手封印を1つ外し、相手山札3枚を贄へ！`, 'accent');
          breakSeals(opp, 1, null);
          for (let k = 0; k < 3; k++) if (opp.deck.length) opp.grave.push(opp.deck.pop());
        } else if (r.turns >= 5) {
          while (opp.grave.length) pushExile(opp, opp.grave.pop());
          addLog(`儀式[集会開く]黄色の印の兄弟団（5T経過）：相手の贄をすべてゲームから除外！`, 'danger');
          p.grave.push(r.cid); p.rituals.splice(i, 1);
        }
      } else if (r.cid === 'S1-059' && r.turns >= 2) {
        const hi = p.deck.findIndex(x => x === 'RE1-009' || x === 'S1-058' || x === 'S1-060');
        if (hi !== -1) {
          const [got] = p.deck.splice(hi, 1); p.hand.push(got); p.deck = shuffle(p.deck);
          p.honeyMeadFetched = true;
          addLog(`儀式・黄金の蜂蜜酒の製法（2T経過）：山札から ${CARD_MAP[got].name} を手札に加えた！`, 'accent');
        }
        p.grave.push(r.cid); p.rituals.splice(i, 1);
      } else if (r.cid === 'S2-136' && r.turns >= 2) {
        const half = Math.floor((p.seals.length + opp.seals.length) / 2);
        addLog(`儀式・神の御戯れ（2T経過）：お互いの封印を${half}枚ずつ外す！`, 'danger');
        const pMiss = Math.max(0, half - p.seals.length), oMiss = Math.max(0, half - opp.seals.length);
        if (p.seals.length) breakSeals(p, Math.min(half, p.seals.length), null);
        if (opp.seals.length) breakSeals(opp, Math.min(half, opp.seals.length), null);
        for (let k = 0; k < pMiss; k++) if (p.hand.length) discardHandCardToGrave(p, p.hand.pop());
        for (let k = 0; k < oMiss; k++) if (opp.hand.length) discardHandCardToGrave(opp, opp.hand.pop());
        p.grave.push(r.cid); p.rituals.splice(i, 1);
      } else if (r.cid === 'S2-089' && r.turns >= 4) {
        addLog(`儀式・憎しみの像'の効果期間が終了した`, 'info');
        p.grave.push(r.cid); p.rituals.splice(i, 1);
      }
    }
  }
    if (G.area && G.area.owner === opp.pid && G.area.cid === 'S1-044') {
    let milled = 0;
    for (let i = 0; i < 2; i++) if (p.deck.length) { p.grave.push(p.deck.pop()); milled++; }
    if (milled > 0) addLog(`[風なびく]黒きハリ湖の効果で${p.label}の山札上${milled}枚が贄に置かれた`, 'accent');
  }
}
function finishEndTurnAfterCap() {
  const cur = G.players[G.active];
  G.forceEndTurn = false;
  if (cur.pid === 1 && G.mode === 'cpu') {
    const cpuCap = getHandCap(cur);
    while (cpuCap > 0 && cur.hand.length > cpuCap) {
      let hi = 0; cur.hand.forEach((cid, i) => { if ((CARD_MAP[cid].cost || 0) > (CARD_MAP[cur.hand[hi]].cost || 0)) hi = i; });
      const [disc] = cur.hand.splice(hi, 1); discardHandCardToGrave(cur, disc);
      addLog(`【手札上限】${cur.label}が ${CARD_MAP[disc].name} を贄に送った`, 'info');
    }
  }
  cleanupTurnEndState(cur);
  selectedAttackerUid = null; selectedHandIdx = null;
  G.turn += 1;
  if (cur.extraTurns > 0) {
    cur.extraTurns -= 1;
    addLog(`【追加ターン】${cur.label}が続けて自分のターンを行う！`, 'accent');
  } else {
    G.active = 1 - G.active;
  }
  G.matPlaced = false; G.actedMain = false;
  const p = G.players[G.active];
  p.matReady.push(...p.matTapped); p.matTapped = [];
  p.altar.forEach(u => { u.summonedThisTurn = false; u.attacked = false; u.extraAttacks = 0; });
  addLog(`--- ターン${G.turn}：${p.label}のターン ---`, 'system');
  const extraDraw = p.nextTurnExtraDraw || 0;
  p.nextTurnExtraDraw = 0;
  const s057Active = G.area && G.area.owner === p.pid && G.area.cid === 'S1-057';
  const totalDraw = turnDrawAmount(p) + extraDraw;
  if (s057Active && totalDraw >= 1) {
    if (totalDraw > 1 && !drawCards(p, totalDraw - 1)) return;
    if (G.mode === 'cpu' && p.pid === 1) {
      if (p.grave.length < 15 && p.deck.length >= 6) {
        let milled = 0;
        for (let k = 0; k < 3 && p.deck.length; k++) { p.grave.push(p.deck.pop()); milled++; }
        addLog(`【エリア】${CARD_MAP['S1-057'].name}：ドロー1枚の代わりに山札上${milled}枚を贄に置いた！`, 'accent');
      } else {
        if (!drawCards(p, 1)) return;
      }
    } else if (G.mode === 'online' && p.pid !== G.perspective) {
      if (!Array.isArray(G.remotePendingModals)) G.remotePendingModals = [];
      G.remotePendingModals.push({ type: 's057_draw_or_mill', pid: p.pid });
      showToast('相手が[黄衣の棲む都]カルコサの選択中...', 'warn');
    } else {
      pendingModalQueue.push({ type: 's057_draw_or_mill', pid: p.pid });
    }
  } else {
    if (!drawCards(p, totalDraw)) return;
  }
  applyStartOfTurnAreaTriggers(p);
  applyAutoMana(p);

  showTurnBanner(G.turn, p.label, G.active === G.perspective, p.godId);
  if (G.mode === 'online') {
    syncGameStateToPeer(); renderAll();
  } else if (G.mode === 'cpu' && G.active === 1) {
    renderAll(); runCpuTurn();
  } else {
    renderAll(); processModalQueue();
  }
}
function endTurn() {
  if (!isMyControl()) return;
  if (pendingModalQueue.length > 0) { showToast('効果の選択を完了してください', 'warn'); processModalQueue(); return; }
  const cur = G.players[G.active];
  if ((cur.endTurnDiscardCount || 0) > 0 && cur.hand.length > 0) {
    const discCnt = Math.min(cur.endTurnDiscardCount, cur.hand.length);
    cur.endTurnDiscardCount = 0;
    queueHandPick(cur, {
      title: `ターン終了時の手札破棄（${discCnt}枚）`,
      desc: `効果により手札を${discCnt}枚選んで贄に置きます。`,
      count: discCnt,
      onConfirm: cids => {
        cids.forEach(cid => discardHandCardToGrave(cur, cid));
        addLog(`【ターン終了効果】${cur.label}が ${cids.map(cid => CARD_MAP[cid].name).join('・')} を贄に送った`, 'info');
        const capAfter = getHandCap(cur);
        if (capAfter > 0 && cur.hand.length > capAfter) pendingModalQueue.push({ type: 'hand_cap_discard', pid: cur.pid, cap: capAfter });
        else G.forceEndTurn = true;
      }
    });
    processModalQueue();
    return;
  }
  cur.endTurnDiscardCount = 0;
  const cap = getHandCap(cur);
  if (cap > 0 && cur.hand.length > cap) {
    pendingModalQueue.push({ type: 'hand_cap_discard', pid: cur.pid, cap });
    processModalQueue();
    return;
  }
  finishEndTurnAfterCap();
}

function exileDiscountGraveCards(p, cid, paidCost) {
  const c = CARD_MAP[cid];
  const discount = Math.max(0, (c?.cost || 0) - paidCost);
  if (discount <= 0) return;
  if (cid === 'S1-018') {
    for (let k = 0; k < discount; k++) {
      const gi = p.grave.findIndex(g => CARD_MAP[g].name.includes('深き者ども'));
      if (gi !== -1) pushExile(p, p.grave.splice(gi, 1)[0]);
    }
  } else if (cid === 'S1-052') {
    for (let k = 0; k < discount; k++) {
      const gi = p.grave.findIndex(g => (CARD_MAP[g].kw || []).includes('守護'));
      if (gi !== -1) pushExile(p, p.grave.splice(gi, 1)[0]);
    }
  } else if (cid === 'S2-007') {
    for (let k = 0; k < discount; k++) {
      const gi = p.grave.findIndex(g => CARD_MAP[g].name.includes('南極大陸'));
      if (gi !== -1) pushExile(p, p.grave.splice(gi, 1)[0]);
    }
  } else if (cid === 'S2-129') {
    for (let k = 0; k < discount; k++) {
      const gi = p.grave.findIndex(g => { const gn = CARD_MAP[g].name; return gn.includes('深き者ども') || gn.includes('ビヤーキー') || gn.includes('黄色フードの少年'); });
      if (gi !== -1) pushExile(p, p.grave.splice(gi, 1)[0]);
    }
  }
}

function runCpuTurn() {
  if (!G || G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; return; }
  cpuBusy = true;
  cpuTurnCtx = { phase: 'mana', playSteps: 0, attackSteps: 0, nyarActChecked: false, madnessChecked: false, attackQueue: [] };
  scheduleMatchTimer(stepCpuTurn, paceMs(1150));
}

function stepCpuTurn() {
  if (!G || G.winner !== null || !cpuTurnCtx) { cpuBusy = false; cpuTurnCtx = null; if (G) renderAll(); return; }
  if (G.forceEndTurn) { G.forceEndTurn = false; cpuBusy = false; cpuTurnCtx = null; finishEndTurnAfterCap(); return; }
  if (pendingModalQueue.length > 0) { renderAll(); processModalQueue(); return; }
  const p = G.players[1], opp = G.players[0];

  // Phase 1: Mana placement (1 readable step)
  if (cpuTurnCtx.phase === 'mana') {
    cpuTurnCtx.phase = 'play';
    if (!G.matPlaced && p.hand.length && (usableManaCount(p) < 9 || p.hand.length > 5)) {
      let pickIdx = 0, bestVal = -9999;
      p.hand.forEach((cid, idx) => { const c = CARD_MAP[cid].cost || 0; const val = cid === 'S2-097' ? -9999 : (c > usableManaCount(p) + 2 ? c : -c * 0.1); if (val > bestVal) { bestVal = val; pickIdx = idx; } });
      p.matReady.push(p.hand.splice(pickIdx, 1)[0]); G.matPlaced = true;
      SFX.mana();
      addLog(`${p.label}がマナゾーンに1枚配置（マナ ${usableManaCount(p)}）`, 'info');
      queueEffectBanner({ tag: 'マナ配置', title: `${p.label}がマナを1枚追加`, desc: `使用可能マナ：${usableManaCount(p)}`, tone: 'mana', actor: p.label, duration: 1100 });
      checkHandEmptyTriggers(p);
      renderAll();
      scheduleMatchTimer(stepCpuTurn, paceMs(900));
      return;
    }
  }

  // Phase 2: Play 1 card per tick so the player can read every play & effect
  if (cpuTurnCtx.phase === 'play') {
    if (p.coinAvail && G.rules && G.rules.p2Coin && p.hand.some(cid => effectiveCost(p, cid) === usableManaCount(p) + 1)) {
      p.coinAvail = false; p.matReady.push('__COIN__'); SFX.mana();
      addLog(`【神託マナ】${p.label}が後攻専用ボーナスを使用（このターン使用可能マナ+1）`, 'accent');
      queueEffectBanner({ tag: '神託マナ', title: `${p.label}：神託マナ +1`, desc: 'このターンだけ使用可能マナが+1された', tone: 'mana', actor: p.label, duration: 1200 });
    }
    if (!cpuTurnCtx.nyarActChecked && p.godId === 'S2-003' && p.usedNyarActTurn !== G.turn && p.altar.length === 0 && !p.hand.some(cid => ['神話生物', '探索者'].includes(CARD_MAP[cid].type) && canPlayCard(p, cid).ok) && p.hand.length >= 2) {
      cpuTurnCtx.nyarActChecked = true;
      let di = 0; p.hand.forEach((cid, i) => { if ((CARD_MAP[cid].cost || 0) > (CARD_MAP[p.hand[di]].cost || 0)) di = i; });
      const [disc] = p.hand.splice(di, 1); discardHandCardToGrave(p, disc); p.usedNyarActTurn = G.turn; drawCards(p, 1);
      addLog(`【G・ニャルラトホテプ】${CARD_MAP[disc].name} を贄に置き1ドロー！`, 'accent');
      renderAll(); scheduleMatchTimer(stepCpuTurn, paceMs(900)); return;
    }
    const payMode = (p.godId !== 'S1-001' && p.matReady.length >= 6 && p.grave.length < 10) ? 'grave' : 'tap';
    if (cpuTurnCtx.playSteps < 5 && G.winner === null) {
      let bestIdx = -1, bestScore = -1, bestJihi = null, bestChk = null;
      p.hand.forEach((cid, idx) => {
        const c = CARD_MAP[cid];
        const chk = canPlayCard(p, cid);
        if (chk.ok) {
          let sc = -1;
          if (['神話生物', '探索者'].includes(c.type)) {
            sc = 50 + (c.cost || 0) * 10 + (c.atk || 0) * 0.05;
            if ((p.seals.length <= 2 || p.godId === 'S2-003') && (c.kw || []).includes('守護')) sc += 12;
            if (cid === 'S2-068' && !p.altar.some(isRideHost)) sc = -1;
            if (cid === 'S2-094' && opp.altar.length === 0) sc = -1;
            if (cid === 'S2-083' && (p.altar.length === 0 || opp.altar.length === 0)) sc = -1;
          } else if (c.type === 'エリア' && (!G.area || G.area.owner !== 1)) {
            sc = (cid === 'S2-152' && p.grave.length <= p.hand.length) ? -1 : 78;
          } else if (c.type === '魔法陣' && altarSlots(p) < 6 && p.magicCircles.filter(m => m === cid).length < 2) {
            sc = ['S2-032', 'S2-035', 'S2-049', 'S2-043', 'S1-009', 'S2-016'].includes(cid) ? 86 : 80;
          } else if (c.type === '儀式' && altarSlots(p) < 6 && !(p.rituals || []).some(r => r.cid === cid)) {
            sc = 74;
          } else if (c.type === '印' && altarSlots(p) < 6 && p.signs.length < 2) {
            sc = 68;
          } else if (c.type === '呪文') {
            const _gospelIds = ['S2-039','S2-041','S2-042','S2-044','S2-051','S2-053','S2-057','S2-059','S2-155','S2-156'];
            if (cid === 'S2-145' && (p.altar.length === 0 || opp.altar.length === 0)) sc = -1;
            else if (cid === 'S2-061' && !p.altar.some(u => CARD_MAP[u.cid].type === '探索者')) sc = -1;
            else if (cid === 'S2-177' && p.altar.length === 0) sc = -1;
            else if (cid === 'S2-066' && (p.grave.length === 0 || opp.altar.length === 0)) sc = -1;
            else if (cid === 'S2-125' && !opp.altar.some(u => effAtk(u) >= 1000)) sc = -1;
            else if ((cid === 'S2-104' || cid === 'S2-111') && !p.altar.some(u => (u.summonedThisTurn && _gospelIds.includes(u.cid)) || effAtk(u) <= 150)) sc = -1;
            else if (cid === 'S2-107' && p.grave.length === 0) sc = -1;
            else if (cid === 'S2-127' && (opp.altar.length === 0 || (p.matReady.length + p.matTapped.length) < 4)) sc = -1;
            else if (cid === 'S2-024' && !p.hand.some(hc => CARD_MAP[hc].type === '神話生物')) sc = -1;
            else if (cid === 'S2-052' && getS2052RawCost(p) < 30 && opp.hand.length === 0) sc = -1;
            else if (cid === 'S2-056' && opp.altar.filter(u => CARD_MAP[u.cid].name.includes('いけにえ')).length === 0) sc = -1;
            else if (cid === 'S2-132' && !p.altar.some(x => CARD_MAP[x.cid].name.includes('ジャック・オ・ランタン')) && opp.altar.length === 0) sc = -1;
            else if (cid === 'S2-138' && p.grave.filter(g => CARD_MAP[g]?.type === '呪文').length === 0 && p.seals.length >= opp.seals.length) sc = -1;
            else if (cid === 'S2-139' && opp.signs.length === 0) sc = -1;
            else if (cid === 'S2-144' && opp.signs.length === 0) sc = -1;
            else if (cid === 'S2-149' && (!p.altar.some(u => CARD_MAP[u.cid].name.includes('グール')) || !p.grave.some(g => CARD_MAP[g]?.type === '探索者' && canFreeSummonCard(g, 'grave')))) sc = -1;
            else if (cid === 'S2-150' && p.hand.length < 3) sc = -1;
            else if (cid === 'S2-160' && ((p.sealsLostSinceLastTurnEnd || 0) === 0 || p.seals.length >= 6)) sc = -1;
            else if (cid === 'S2-088') sc = (opp.godId === 'S1-003' || opp.godId === 'S2-002') ? 85 : 74;
            else sc = ['RE1-003','RE1-004','RE1-007','RE1-009','RE1-011','S1-053','S1-041','S1-032','S1-082','S2-038','S2-052','S2-066','S2-125','S2-127','S2-005','S2-036','S2-134','S2-160','S2-175'].includes(cid) ? 90 : 72;
          }
          if (sc > bestScore) { bestScore = sc; bestIdx = idx; bestJihi = null; bestChk = chk; }
        }
        const jAll = getJihiOptions(cid).filter(o => o.cost <= usableManaCount(p) && o.cost > 0);
        if (jAll.length > 0) {
          let jTop = null, jScore = -1;
          if (cid === 'S2-095') {
            if (p.grave.length < 15 && p.hand.length >= 4 && bestScore < 45) {
              jTop = jAll.find(o => o.cost === 3) || null;
              jScore = jTop ? 40 : -1;
            }
          } else if (cid === 'S2-067' || cid === 'S2-064') {
            const hi = jAll.filter(o => o.cost >= 3);
            if (hi.length > 0) {
              jTop = hi[0];
              if ((jTop.cost === 9 && opp.altar.length >= 2) || ([10, 6, 5].includes(jTop.cost) && opp.seals.length <= 2)) jScore = 94;
              else jScore = 56 + jTop.cost * 4;
            }
          } else if (!chk.ok) {
            jTop = jAll[0];
            jScore = 58 + jTop.cost * 4;
          }
          if (jTop && jScore > bestScore) { bestScore = jScore; bestIdx = idx; bestJihi = jTop; bestChk = null; }
        }
      });
      if (bestIdx !== -1) {
        cpuTurnCtx.playSteps += 1;
        const [cid] = p.hand.splice(bestIdx, 1), c = CARD_MAP[cid];
        if (bestJihi) {
          payCost(p, bestJihi.cost, 'tap');
          executeJihiEffect(p, cid, bestJihi.cost);
        } else if (c.type === '印') {
          p.signs.push(cid); SFX.mana();
          addLog(`${p.label}が裏向きの「印」をセットした`, 'info');
          queueEffectBanner({ tag: '印セット', title: '裏向きの「印」を配置', desc: '発動条件を満たすと自動発動する', tone: 'gold', actor: p.label, duration: 1350 });
        } else {
          const chkNow = bestChk;
          const useSacFree = chkNow.canSacFree && (!chkNow.canNormal || (c.cost || 0) >= 4);
          if (useSacFree) {
            const fsList = p.altar.filter(isFormlessSpawn).sort((a, b) => effAtk(a) - effAtk(b)).slice(0, chkNow.sacReq);
            fsList.forEach(fu => destroyUnit(p, fu));
            addLog(`${p.label}が祭壇の無形の落とし子${fsList.length}体を破壊して ${c.name} を無コスト召喚！`, 'accent');
            summonUnit(p, cid, true, { source: 'hand' });
          } else {
            const paidCost = chkNow.cost ?? effectiveCost(p, cid);
            exileDiscountGraveCards(p, cid, paidCost);
            payCost(p, paidCost, payMode);
            if (['神話生物', '探索者'].includes(c.type)) summonUnit(p, cid, paidCost === 0 && (c.cost || 0) > 0 && effectiveCost(p, cid) > 0, { source: 'hand' });
            else if (c.type === 'エリア') playArea(p, cid);
            else if (c.type === '魔法陣') playMagicCircle(p, cid);
            else if (c.type === '儀式') playRitual(p, cid);
            else if (c.type === '呪文') resolveSpell(p, cid);
          }
        }
        checkHandEmptyTriggers(p);
        renderAll();
        if (G.forceEndTurn) { G.forceEndTurn = false; cpuBusy = false; cpuTurnCtx = null; finishEndTurnAfterCap(); return; }
        if (pendingModalQueue.length > 0) { processModalQueue(); return; }
        if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
        const wait = (c.type === '呪文' || c.type === 'エリア') ? 1550 : 1200;
        scheduleMatchTimer(stepCpuTurn, paceMs(wait));
        return;
      }
    }
    if (p.signs.includes('S2-142') && canAffordSign(p, 'S2-142') && G.winner === null) {
      const lowOppCnt = opp.altar.filter(u => (CARD_MAP[u.cid]?.cost || 0) <= 6).length;
      if (lowOppCnt >= 2 || opp.seals.length === 1 || p.hand.length <= 2) {
        triggerSignEffect(p, opp, 'S2-142');
        renderAll();
        if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
        scheduleMatchTimer(stepCpuTurn, paceMs(1000));
        return;
      }
    }
    if (p.altar.some(u => u.cid === 'S2-069' && !u.silenced && !u.stunned && !isLanternLocked(u)) && p.s2069UsedTurn !== G.turn && p.hand.length >= 2 && p.deck.length >= 5 && G.winner === null) {
      activateS2069(p);
      renderAll();
      if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
      scheduleMatchTimer(stepCpuTurn, paceMs(1000));
      return;
    }
    const cpuNiekurai = getNiekuraiOptions(p);
    if (cpuNiekurai.length > 0 && G.winner === null) {
      executeNiekurai(p, cpuNiekurai[0].unit);
      renderAll();
      if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
      scheduleMatchTimer(stepCpuTurn, paceMs(950));
      return;
    }
    if (!cpuTurnCtx.nyarActChecked && p.godId === 'S2-003' && p.usedNyarActTurn !== G.turn && G.winner === null) {
      cpuTurnCtx.nyarActChecked = true;
      const killCands = opp.altar.filter(x => !x.immuneGodEffect && !isStealthed(x) && !isUntargetable(x) && effAtk(x) >= 400).sort((a, b) => effAtk(b) - effAtk(a));
      if (p.altar.length >= 1 && killCands.length && usableManaCount(p) >= 1 && p.deck.length >= 14) {
        p.usedNyarActTurn = G.turn; payCost(p, 1, 'tap');
        for (let k = 0; k < 4; k++) if (p.deck.length) pushExile(p, p.deck.pop());
        executeOppUnitEffect(p, opp, killCands[0], 'destroy', 'G・ニャルラトホテプ');
        renderAll(); scheduleMatchTimer(stepCpuTurn, paceMs(1100)); return;
      } else if (p.altar.length > 0 && opp.altar.length > 0) {
        const ace = [...p.altar].sort((a, b) => effAtk(b) - effAtk(a))[0];
        p.usedNyarActTurn = G.turn; ace.tempAtkMod = (ace.tempAtkMod || 0) + 500; ace.tempAtkUntilTurn = G.turn + 1;
        addLog(`【G・ニャルラトホテプ】${CARD_MAP[ace.cid].name} のATKを+500！`, 'accent');
        renderAll(); scheduleMatchTimer(stepCpuTurn, paceMs(900)); return;
      } else if (p.hand.length >= 2) {
        let di = 0; p.hand.forEach((cid, i) => { if ((CARD_MAP[cid].cost || 0) > (CARD_MAP[p.hand[di]].cost || 0)) di = i; });
        const [disc] = p.hand.splice(di, 1); discardHandCardToGrave(p, disc); p.usedNyarActTurn = G.turn; drawCards(p, 1);
        addLog(`【G・ニャルラトホテプ】${CARD_MAP[disc].name} を贄に置き1ドロー！`, 'accent');
        renderAll(); scheduleMatchTimer(stepCpuTurn, paceMs(900)); return;
      }
    }
    if (!cpuTurnCtx.madnessChecked && G.winner === null) {
      cpuTurnCtx.madnessChecked = true;
      const gospelIds = ['S2-039', 'S2-041', 'S2-042', 'S2-044', 'S2-051', 'S2-053', 'S2-057', 'S2-059', 'S2-130', 'S2-146', 'S2-155', 'S2-156'];
      const madCand = p.altar.find(u => {
        const opts = getUnitMadnessOptions(p, u);
        if (!opts.length) return false;
        const c = CARD_MAP[u.cid];
        const hasDaoGod = opts.some(o => o.key === 'god_dao');
        const hasS2070 = opts.some(o => o.key === 'unit_s2070');
        const isGospelNow = u.summonedThisTurn && gospelIds.includes(u.cid);
        const bigOpp = opp.altar.some(x => !isStealthed(x) && !isUntargetable(x) && effAtk(x) >= 400);
        return isGospelNow
          || (hasS2070 && bigOpp && (u.attacked || opp.altar.some(x => isGuardian(x) && effAtk(x) > effAtk(u))))
          || (hasDaoGod && (opp.seals.length <= 1 || ((c.cost || 0) <= 3 && (u.attacked || (u.summonedThisTurn && !hasEnkei(u))))));
      });
      if (madCand) {
        executeAllMadnessEffects(p, madCand);
        renderAll();
        if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
        scheduleMatchTimer(stepCpuTurn, paceMs(1000));
        return;
      }
    }
    if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
    cpuTurnCtx.attackQueue = p.altar.map(u => u.uid);
    cpuTurnCtx.phase = 'attack';
  }

  // Phase 3: Execute 1 attack per tick so battles & seal breaks are clear
  if (cpuTurnCtx.phase === 'attack') {
    while (cpuTurnCtx.attackQueue.length > 0 && cpuTurnCtx.attackSteps < 20 && G.winner === null) {
      const uid = cpuTurnCtx.attackQueue.shift();
      const u = p.altar.find(x => x.uid === uid);
      if (!canAttackAny(u)) continue;
      const validTargets = opp.altar.filter(x => canUnitAttackTarget(u, x, opp));
      const guardTargets = validTargets.filter(x => isGuardian(x));
      const mustKeepGuard = p.seals.length === 0 && isGuardian(u) && p.altar.filter(x => isGuardian(x)).length <= 1 && opp.altar.length > 0;
      if (guardTargets.length && !ignoresGuardian(u)) {
        const gt = guardTargets.sort((a, b) => effAtk(a) - effAtk(b))[0];
        if (mustKeepGuard && (effAtk(u) <= effAtk(gt) || isDeathlink(gt))) continue;
        if (effAtk(u) >= effAtk(gt) || isDeathlink(u) || u.cid === 'S2-096') tryAttackDeclareHook(p, u, opp, gt, () => resolveBattle(p, u, opp, gt));
        else continue;
      } else if (canAttackGodWithGuards(u, opp)) {
        tryAttackDeclareHook(p, u, opp, null, () => resolveAttackGod(p, u, opp));
      } else if (validTargets.length) {
        const tg = validTargets.sort((a, b) => effAtk(a) - effAtk(b))[0];
        if (mustKeepGuard && tg && (effAtk(u) <= effAtk(tg) || isDeathlink(tg))) continue;
        if (tg && (effAtk(u) >= effAtk(tg) || isDeathlink(u) || u.cid === 'S2-096')) tryAttackDeclareHook(p, u, opp, tg, () => resolveBattle(p, u, opp, tg));
        else continue;
      } else {
        continue;
      }
      cpuTurnCtx.attackSteps += 1;
      if (p.altar.includes(u) && canAttackAny(u)) cpuTurnCtx.attackQueue.unshift(u.uid);
      renderAll();
      if (G.forceEndTurn) { G.forceEndTurn = false; cpuBusy = false; cpuTurnCtx = null; finishEndTurnAfterCap(); return; }
      if (pendingModalQueue.length > 0) { processModalQueue(); return; }
      if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
      scheduleMatchTimer(stepCpuTurn, paceMs(1350));
      return;
    }
    if (G.winner === null && !G.forceEndTurn && p.godId === 'S2-003' && p.altar.length === 0 && !cpuTurnCtx.nyarPostAtkChecked) {
      cpuTurnCtx.nyarPostAtkChecked = true;
      let bi = -1, bs = -99999, bChk = null;
      p.hand.forEach((cid, i) => {
        const c = CARD_MAP[cid];
        if (!['神話生物', '探索者'].includes(c.type)) return;
        if (cid === 'S2-068' && !p.altar.some(isRideHost)) return;
        if (cid === 'S2-094' && opp.altar.length === 0) return;
        if (cid === 'S2-083' && (p.altar.length === 0 || opp.altar.length === 0)) return;
        const chk = canPlayCard(p, cid);
        if (!chk.ok) return;
        const sc = (c.atk || 0) + (c.cost || 0) * 20 + ((c.kw || []).includes('隠匿') ? -2000 : 1000);
        if (sc > bs) { bs = sc; bi = i; bChk = chk; }
      });
      if (bi !== -1) {
        const [cid] = p.hand.splice(bi, 1), c = CARD_MAP[cid];
        const paidCost = bChk.cost ?? effectiveCost(p, cid);
        exileDiscountGraveCards(p, cid, paidCost);
        payCost(p, paidCost, 'tap');
        summonUnit(p, cid, paidCost === 0 && (c.cost || 0) > 0 && effectiveCost(p, cid) > 0, { source: 'hand' });
        checkHandEmptyTriggers(p);
        renderAll();
        if (G.forceEndTurn) { G.forceEndTurn = false; cpuBusy = false; cpuTurnCtx = null; finishEndTurnAfterCap(); return; }
        if (pendingModalQueue.length > 0) { processModalQueue(); return; }
        if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
        scheduleMatchTimer(stepCpuTurn, paceMs(1100));
        return;
      }
    }
    cpuTurnCtx.phase = 'end';
    scheduleMatchTimer(stepCpuTurn, paceMs(650));
    return;
  }

  // Phase 4: Delegate turn handoff cleanly to finishEndTurnAfterCap (handles hand cap, extraTurns, extraAttacks reset)
  cpuBusy = false;
  cpuTurnCtx = null;
  if (G.winner === null) {
    finishEndTurnAfterCap();
    return;
  }
  renderAll();
  processModalQueue();
}

function commitPlayHandCard(p, idx, cid, cost, tapCount, graveIndices) {
  const c = CARD_MAP[cid];
  G.actedMain = true;
  p.hand.splice(idx, 1);
  selectedHandIdx = null;
  exileDiscountGraveCards(p, cid, cost);
  if (c.type === '印') {
    p.signs.push(cid);
    addLog(`${p.label}が裏向きの「印」をセットした`, 'info');
  } else {
    if (cost > 0) payCostMixed(p, tapCount, graveIndices);
    if (['神話生物', '探索者'].includes(c.type)) summonUnit(p, cid, cost === 0 && (c.cost || 0) > 0 && effectiveCost(p, cid) > 0, { source: 'hand' });
    else if (c.type === 'エリア') playArea(p, cid);
    else if (c.type === '魔法陣') playMagicCircle(p, cid);
    else if (c.type === '儀式') playRitual(p, cid);
    else if (c.type === '呪文') resolveSpell(p, cid);
  }
  if (G && G.winner === null && G.forceEndTurn) { G.forceEndTurn = false; finishEndTurnAfterCap(); return; }
  checkHandEmptyTriggers(p);
  syncGameStateToPeer(); renderAll(); processModalQueue();
}

function openCostPayModal(p, idx, cid, cost) {
  const c = CARD_MAP[cid];
  let graveCount = 0;
  let pickedGraveIdx = [];

  const syncPickedIndices = () => {
    pickedGraveIdx = pickedGraveIdx.filter(i => i >= 0 && i < p.matReady.length && p.matReady[i] !== 'S2-097').slice(0, graveCount);
    for (let i = 0; i < p.matReady.length && pickedGraveIdx.length < graveCount; i++) {
      if (p.matReady[i] !== 'S2-097' && !pickedGraveIdx.includes(i)) pickedGraveIdx.push(i);
    }
  };

  const renderPayModal = () => {
    const tapCount = cost - graveCount;
    syncPickedIndices();
    const presets = `
      <div class="flex flex-wrap gap-1.5">
        <button data-pay-preset="0" class="px-2.5 py-1 rounded-md text-[11px] font-bold border transition ${graveCount === 0 ? 'bg-[#192e26] border-[#6bb897] text-[#d6eee4]' : 'bg-white/[0.04] border-[#5c3b2e] text-[#d6c6af]'}">すべてタップ (${cost} / 0)</button>
        ${cost >= 2 ? `<button data-pay-preset="1" class="px-2.5 py-1 rounded-md text-[11px] font-bold border transition ${graveCount === 1 ? 'bg-[#c29642]/20 border-[#c29642] text-[#f7e6bd]' : 'bg-white/[0.04] border-[#5c3b2e] text-[#d6c6af]'}">タップ${cost - 1} ＋ 贄払い1</button>` : ''}
        <button data-pay-preset="${cost}" class="px-2.5 py-1 rounded-md text-[11px] font-bold border transition ${graveCount === cost ? 'bg-[#331c29] border-[#a66d88] text-[#f0dce6]' : 'bg-white/[0.04] border-[#5c3b2e] text-[#d6c6af]'}">すべて贄払い (0 / ${cost})</button>
      </div>`;

    const stepper = `
      <div class="grid grid-cols-2 gap-2.5">
        <div class="rounded-lg bg-[#120b09] border border-[#4d8570]/60 p-3 text-center space-y-2">
          <div class="text-[11px] font-bold text-[#85d1b0]">タップ（次ターン回復）</div>
          <div class="flex items-center justify-center gap-3">
            <button id="btn-tap-dec" class="w-8 h-8 rounded-md bg-white/[0.07] hover:bg-white/[0.14] text-sm font-black text-[#ece0cb] disabled:opacity-30" ${tapCount <= 0 ? 'disabled' : ''}>-</button>
            <span class="font-mono text-2xl font-black text-[#85d1b0] w-8">${tapCount}</span>
            <button id="btn-tap-inc" class="w-8 h-8 rounded-md bg-white/[0.07] hover:bg-white/[0.14] text-sm font-black text-[#ece0cb] disabled:opacity-30" ${tapCount >= cost ? 'disabled' : ''}>+</button>
          </div>
        </div>
        <div class="rounded-lg bg-[#120b09] border border-[#8a546d] p-3 text-center space-y-2">
          <div class="text-[11px] font-bold text-[#cfa5ba]">贄払い（マナを墓地へ）</div>
          <div class="flex items-center justify-center gap-3">
            <button id="btn-grv-dec" class="w-8 h-8 rounded-md bg-white/[0.07] hover:bg-white/[0.14] text-sm font-black text-[#ece0cb] disabled:opacity-30" ${graveCount <= 0 ? 'disabled' : ''}>-</button>
            <span class="font-mono text-2xl font-black text-[#cfa5ba] w-8">${graveCount}</span>
            <button id="btn-grv-inc" class="w-8 h-8 rounded-md bg-white/[0.07] hover:bg-white/[0.14] text-sm font-black text-[#ece0cb] disabled:opacity-30" ${graveCount >= cost ? 'disabled' : ''}>+</button>
          </div>
        </div>
      </div>`;

    const manaPicker = graveCount > 0 ? `
      <div class="space-y-1.5 pt-1">
        <div class="flex items-center justify-between text-[11px]">
          <span class="font-bold text-[#f0dce6]">贄に送るマナカードを選択 (${pickedGraveIdx.length} / ${graveCount}枚)</span>
          <span class="text-[10px] text-[#b5a289]">タップで変更可</span>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 max-h-44 overflow-y-auto pr-0.5 scrollbar-thin">
          ${p.matReady.map((mcid, mi) => {
            const mc = CARD_MAP[mcid], isPicked = pickedGraveIdx.includes(mi), blocked = mcid === 'S2-097';
            return `<button data-mana-pick="${mi}" ${blocked ? 'disabled' : ''} class="text-left px-2.5 py-2 rounded-lg border transition flex items-center justify-between gap-2 ${blocked ? 'opacity-40 bg-[#120b09] border-[#4c2f25] text-[#b5a289] cursor-not-allowed' : isPicked ? 'bg-[#331c29] border-[#a66d88] text-[#ece0cb]' : 'bg-[#120b09] border-[#5c3b2e] text-[#d6c6af] hover:border-[#845f4d]'}">
              <div class="min-w-0">
                <div class="text-xs font-bold truncate">${mc.name}</div>
                <div class="text-[10px] text-[#b5a289]">[${mc.type}${mc.atk !== null ? ` · ATK ${mc.atk}` : ''}]</div>
              </div>
              <span class="shrink-0 text-[10px] font-bold px-1.5 py-0.5 rounded ${blocked ? 'bg-white/[0.06] text-[#f0959a]' : isPicked ? 'bg-[#662a44] text-[#ece0cb]' : 'bg-white/[0.06] text-[#b5a289]'}">${blocked ? 'マナ不可' : isPicked ? '贄払い' : 'タップ'}</span>
            </button>`;
          }).join('')}
        </div>
      </div>` : `<div class="rounded-lg bg-white/[0.02] border border-[#4c2f25] px-3 py-2 text-[11px] text-[#b5a289]">贄払いを1以上にすると、どのマナカードを贄（墓地）へ送るか選べます。</div>`;

    openGenericModal(
      `コスト支払い：${c.name}（必要マナ ${cost}）`,
      `<div class="space-y-3">${presets}${stepper}${manaPicker}</div>`,
      `<button id="btn-pay-cancel" class="px-3.5 py-2 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] text-xs font-bold text-[#d6c6af]">キャンセル</button>
       <button id="btn-pay-confirm" class="px-4 py-2 rounded-lg bg-[#c29642] hover:bg-[#d4a957] text-xs font-black text-[#120b07]">タップ${tapCount}・贄払い${graveCount} でプレイ</button>`
    );

    document.querySelectorAll('[data-pay-preset]').forEach(b => b.addEventListener('click', () => { graveCount = Number(b.dataset.payPreset); renderPayModal(); }));
    document.getElementById('btn-tap-dec')?.addEventListener('click', () => { if (graveCount < cost) { graveCount++; renderPayModal(); } });
    document.getElementById('btn-tap-inc')?.addEventListener('click', () => { if (graveCount > 0) { graveCount--; renderPayModal(); } });
    document.getElementById('btn-grv-inc')?.addEventListener('click', () => { if (graveCount < cost) { graveCount++; renderPayModal(); } });
    document.getElementById('btn-grv-dec')?.addEventListener('click', () => { if (graveCount > 0) { graveCount--; renderPayModal(); } });
    document.querySelectorAll('[data-mana-pick]').forEach(b => b.addEventListener('click', () => {
      const mi = Number(b.dataset.manaPick);
      if (pickedGraveIdx.includes(mi)) {
        if (pickedGraveIdx.length > 1) pickedGraveIdx = pickedGraveIdx.filter(x => x !== mi);
      } else {
        if (pickedGraveIdx.length >= graveCount) pickedGraveIdx.shift();
        pickedGraveIdx.push(mi);
      }
      renderPayModal();
    }));
    document.getElementById('btn-pay-cancel')?.addEventListener('click', closeGenericModal);
    document.getElementById('btn-pay-confirm')?.addEventListener('click', () => {
      if (pickedGraveIdx.length !== graveCount) syncPickedIndices();
      closeGenericModal();
      commitPlayHandCard(p, idx, cid, cost, cost - graveCount, pickedGraveIdx);
    });
  };
  renderPayModal();
}

function playHandCard(idx, asMaterial = false, forcePayMode = 'tap') {
  if (!isMyControl() || activeBoardTarget) return;
  const p = G.players[G.active], cid = p.hand[idx]; if (!cid) return;
  if (asMaterial) {
    if (G.matPlaced || G.actedMain) { showToast('マナ配置はターン最初の1回のみです', 'warn'); return; }
    p.hand.splice(idx, 1); p.matReady.push(cid); G.matPlaced = true; selectedHandIdx = null;
    SFX.draw(); addLog(`${p.label}が ${CARD_MAP[cid].name} をマナに配置`, 'info');
    checkHandEmptyTriggers(p);
    syncGameStateToPeer(); renderAll(); processModalQueue(); return;
  }
  const chk = canPlayCard(p, cid); if (!chk.ok) { showToast(chk.reason, 'warn'); return; }
  if (!chk.canNormal && chk.canSacFree) {
    playHandCardSacrificeFree(idx);
    return;
  }
  const c = CARD_MAP[cid];
  if (c.type !== '印' && chk.cost > 0 && forcePayMode === 'ask') {
    openCostPayModal(p, idx, cid, chk.cost);
    return;
  }
  const tapCount = forcePayMode === 'grave' ? 0 : chk.cost;
  const graveIdx = forcePayMode === 'grave' ? p.matReady.map((m, i) => ({ m, i })).filter(x => x.m !== 'S2-097').slice(-chk.cost).map(x => x.i).reverse() : [];
  commitPlayHandCard(p, idx, cid, chk.cost, tapCount, graveIdx);
}

function executeSacrificeFreeSummon(p, idx, cid, targetUids) {
  const c = CARD_MAP[cid];
  const targets = targetUids.map(uid => p.altar.find(u => u.uid === uid)).filter(Boolean);
  G.actedMain = true;
  p.hand.splice(idx, 1);
  selectedHandIdx = null;
  targets.forEach(tu => destroyUnit(p, tu));
  addLog(`${p.label}が祭壇の無形の落とし子${targets.length}体を破壊し、${c.name} を無コスト召喚！`, 'accent');
  summonUnit(p, cid, true, { source: 'hand' });
  if (G && G.winner === null && G.forceEndTurn) { G.forceEndTurn = false; finishEndTurnAfterCap(); return; }
  syncGameStateToPeer(); renderAll(); processModalQueue();
}

function playHandCardSacrificeFree(idx) {
  if (!isMyControl() || activeBoardTarget) return;
  const p = G.players[G.active], cid = p.hand[idx]; if (!cid) return;
  const sacReq = getFormlessSacReq(cid);
  const cands = p.altar.filter(isFormlessSpawn);
  if (!sacReq || cands.length < sacReq) {
    showToast(`祭壇に「無形の落とし子」が${sacReq}体必要です（現在${cands.length}体）`, 'warn');
    return;
  }
  if (cands.length === sacReq) {
    executeSacrificeFreeSummon(p, idx, cid, cands.map(u => u.uid));
    return;
  }
  let picked = cands.slice(0, sacReq).map(u => u.uid);
  const renderSacModal = () => {
    const c = CARD_MAP[cid];
    const body = `
      <div class="space-y-2.5">
        <p class="text-[11px] text-[#d6c6af]">破壊する「無形の落とし子」を <b>${sacReq}体</b> 選んでください（選択中: <b class="text-[#cfa5ba]">${picked.length}/${sacReq}</b>）</p>
        <div class="space-y-1.5">
          ${cands.map(u => {
            const uc = CARD_MAP[u.cid], isSel = picked.includes(u.uid);
            return `<button data-sac-uid="${u.uid}" class="w-full text-left p-2.5 rounded-lg border transition flex items-center justify-between gap-2 ${isSel ? 'bg-[#2e1620] border-[#b07692] text-[#ece0cb]' : 'bg-[#120b09] border-[#5c3b2e] text-[#d6c6af] hover:border-[#845f4d]'}">
              <div class="min-w-0">
                <div class="font-bold text-xs truncate">${uc.name}</div>
                <div class="text-[10px] text-[#b5a289]">Cost ${uc.cost ?? '-'} · ATK ${effAtk(u)}</div>
              </div>
              <span class="shrink-0 text-[10px] font-bold px-2 py-0.5 rounded ${isSel ? 'bg-[#662a44] text-[#ece0cb]' : 'bg-white/[0.06] text-[#b5a289]'}">${isSel ? '破壊する' : '残す'}</span>
            </button>`;
          }).join('')}
        </div>
      </div>`;
    openGenericModal(
      `無コスト召喚：${c.name}`,
      body,
      `<button id="btn-sac-cancel" class="px-3 py-1.5 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] text-xs font-bold text-[#d6c6af]">キャンセル</button>
       <button id="btn-sac-confirm" class="px-4 py-1.5 rounded-lg bg-[#4f2035] hover:bg-[#662a44] disabled:opacity-40 text-xs font-extrabold text-[#ece0cb]" ${picked.length !== sacReq ? 'disabled' : ''}>${sacReq}体を破壊して無コスト召喚</button>`
    );
    document.querySelectorAll('[data-sac-uid]').forEach(btn => btn.addEventListener('click', () => {
      const uid = Number(btn.dataset.sacUid);
      if (picked.includes(uid)) picked = picked.filter(x => x !== uid);
      else if (picked.length < sacReq) picked.push(uid);
      else { picked.shift(); picked.push(uid); }
      renderSacModal();
    }));
    document.getElementById('btn-sac-cancel')?.addEventListener('click', closeGenericModal);
    document.getElementById('btn-sac-confirm')?.addEventListener('click', () => {
      if (picked.length !== sacReq) return;
      closeGenericModal();
      executeSacrificeFreeSummon(p, idx, cid, picked);
    });
  };
  renderSacModal();
}

function processModalQueue() {
  if (!G || G.winner !== null) { pendingModalQueue = []; cpuBusy = false; cpuTurnCtx = null; return; }
  if (!pendingModalQueue.length) {
    if (G.forceEndTurn) { G.forceEndTurn = false; cpuBusy = false; cpuTurnCtx = null; finishEndTurnAfterCap(); return; }
    if (cpuTurnCtx) scheduleMatchTimer(stepCpuTurn, paceMs(650));
    else if (G.mode === 'cpu' && G.active === 1 && !cpuBusy && G.winner === null) scheduleMatchTimer(runCpuTurn, paceMs(650));
    return;
  }
  const task = pendingModalQueue.shift();
  inMandatoryEffectModal = true;
  if (task.type === 'custom_mana_pick') {
    const p = G.players[task.pid];
    const cands = [];
    p.matReady.forEach((cid, idx) => { if (cid !== '__COIN__') cands.push({ zone: 'matReady', idx, cid, c: CARD_MAP[cid] }); });
    p.matTapped.forEach((cid, idx) => { if (cid !== '__COIN__') cands.push({ zone: 'matTapped', idx, cid, c: CARD_MAP[cid] }); });
    if (!cands.length) { inMandatoryEffectModal = false; processModalQueue(); return; }
    const need = Math.min(task.count || 1, cands.length);
    const chosen = new Set();
    const renderManaPick = () => {
      const desc = task.desc || `マナから${need}枚選んでください。`;
      const body = `<p class="text-xs text-[#d6c6af] mb-2">${desc}${need > 1 ? ` <span class="text-[#c29642] font-bold">(${chosen.size}/${need}枚)</span>` : ''} <span class="text-[10px] text-[#b5a289]">（「詳細」・ホバーで用語確認）</span></p>
        <div class="space-y-1.5 max-h-64 overflow-y-auto">${cands.map((x, k) => {
          const sel = chosen.has(k);
          const tag = x.zone === 'matReady' ? '未使用' : 'タップ済';
          return modalCardOptionHtml(x.cid, {
            dataAttrs: `data-cmp-k="${k}"`,
            cls: sel ? 'bg-[#1e382e] border-[#c29642] text-[#ece0cb]' : 'bg-[#120b09] hover:bg-[#241713] border-[#6b4535] text-[#ece0cb]',
            metaRightHtml: `<span class="text-[10px] text-[#b5a289]">${tag}</span><span class="text-[10px] font-mono text-[#e8c476] font-bold">C${x.c?.cost ?? '-'}</span>`
          });
        }).join('')}</div>`;
      const footer = need > 1 ? `<button id="btn-cmp-ok" ${chosen.size === need ? '' : 'disabled'} class="px-4 py-1.5 rounded bg-[#c29642] hover:bg-[#d4a957] disabled:opacity-35 text-xs font-extrabold text-[#120b07]">${need}枚を決定</button>` : '';
      openGenericModal(task.title, body, footer, { mandatory: true });
      const commitMana = (keys) => {
        closeGenericModal();
        const byZone = { matReady: [], matTapped: [] };
        keys.forEach(k => { const item = cands[k]; if (item) byZone[item.zone].push(item.idx); });
        const pickedCids = [];
        for (const z of ['matReady', 'matTapped']) {
          byZone[z].sort((a, b) => b - a).forEach(i => pickedCids.push(p[z].splice(i, 1)[0]));
        }
        task.onConfirm(pickedCids);
        checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
      };
      document.querySelectorAll('[data-cmp-k]').forEach(b => b.addEventListener('click', (e) => {
        if (e.target.closest('[data-open-detail-cid]')) return;
        const k = Number(b.dataset.cmpK);
        if (need === 1) { commitMana([k]); return; }
        if (chosen.has(k)) chosen.delete(k); else if (chosen.size < need) chosen.add(k);
        renderManaPick();
      }));
      document.getElementById('btn-cmp-ok')?.addEventListener('click', () => {
        if (chosen.size !== need) return;
        commitMana([...chosen]);
      });
    };
    renderManaPick();
    return;
  }
  if (task.type === 's021_area_pick') {
    const p = G.players[task.pid];
    const opts = getS021AreaOptions(p);
    if (!opts.length) { inMandatoryEffectModal = false; processModalQueue(); return; }
    const zLabel = z => z === 'hand' ? '手札' : z === 'deck' ? '山札' : '贄';
    const body = `<p class="text-xs text-[#d6c6af] mb-2">贄の「[クトゥルフ信仰]深き者ども」2枚を除外し、以下のエリアから1枚を無コストで展開します。</p>
      <div class="space-y-1.5">${opts.map(o => modalCardOptionHtml(o.cid, {
        dataAttrs: `data-s021-cid="${o.cid}" data-s021-from="${o.from}"`,
        cls: 'bg-[#120b09] hover:bg-[#14241e] border-[#4f8f75]/70',
        metaRightHtml: `<span class="text-[10px] font-bold text-[#85d1b0]">${zLabel(o.from)}から</span>`
      })).join('')}</div>`;
    openGenericModal('[クトゥルフ信仰]深き者ども：エリア無コスト展開', body, `<button id="btn-s021-skip" class="px-3 py-1.5 rounded bg-white/[0.06] text-xs font-bold text-[#d6c6af]">今は発動しない</button>`, { mandatory: true });
    document.querySelectorAll('[data-s021-cid]').forEach(b => b.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      closeGenericModal();
      activateS021Area(p, b.dataset.s021Cid, b.dataset.s021From);
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    document.getElementById('btn-s021-skip')?.addEventListener('click', () => { closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    return;
  }
  if (task.type === 's057_draw_or_mill') {
    const p = G.players[task.pid];
    const body = `<p class="text-xs text-[#ece0cb] leading-relaxed mb-3">[黄衣の棲む都]カルコサの効果：通常の残りドロー1枚の代わりに、山札の上から3枚を贄（墓地）に置いてもよい。</p>
      <div class="space-y-2">
        <button id="btn-s057-draw" class="w-full py-2.5 px-3 rounded-lg bg-[#c29642] hover:bg-[#d4a957] text-[#120b07] text-xs font-extrabold text-left">▶ 通常どおり残り1枚を引く（山札残${p.deck.length}枚）</button>
        <button id="btn-s057-mill" ${p.deck.length === 0 ? 'disabled' : ''} class="w-full py-2.5 px-3 rounded-lg bg-[#4f2035] hover:bg-[#662a44] disabled:opacity-35 text-[#ece0cb] text-xs font-extrabold text-left">▶ ドローを減らし、山札上${Math.min(3, p.deck.length)}枚を贄に置く</button>
      </div>`;
    openGenericModal('[黄衣の棲む都]カルコサ：ターン開始時選択', body, '', { mandatory: true });
    document.getElementById('btn-s057-draw')?.addEventListener('click', () => {
      closeGenericModal();
      drawCards(p, 1);
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-s057-mill')?.addEventListener('click', () => {
      closeGenericModal();
      let milled = 0;
      for (let k = 0; k < 3 && p.deck.length; k++) { p.grave.push(p.deck.pop()); milled++; }
      addLog(`【エリア】${CARD_MAP['S1-057'].name}：ドロー1枚の代わりに山札上${milled}枚を贄に置いた！`, 'accent');
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    return;
  }
  if (task.type === 's2024_x_pick') {
    const p = G.players[task.pid];
    const maxX = usableManaCount(p);
    const btns = Array.from({ length: maxX + 1 }, (_, x) =>
      `<button data-s2024-x="${x}" class="px-3 py-2 rounded-lg border border-[#5c3b2e] bg-[#120b09] hover:bg-[#1e382e] hover:border-[#6bb897] text-xs font-bold text-[#ece0cb]">X=${x}<span class="block text-[10px] text-[#85d1b0]">ATK+${x * 100}</span></button>`
    ).join('');
    openGenericModal('生物の創造：追加コストXを選択', `<p class="text-xs text-[#d6c6af] mb-2">次に出す神話生物はすべての効果を失い、支払ったXに応じてATK+X×100されます（使用可能マナ：${maxX}）。</p><div class="grid grid-cols-4 sm:grid-cols-6 gap-1.5">${btns}</div>`, '', { mandatory: true });
    document.querySelectorAll('[data-s2024-x]').forEach(b => b.addEventListener('click', () => {
      const x = Number(b.dataset.s2024X);
      closeGenericModal();
      if (x > 0) payCost(p, x, 'tap');
      p.nextMythosCreateMod = { bonusAtk: x * 100 };
      addLog(`生物の創造：次に出す神話生物は効果なし＆ATK+${x * 100}（追加コスト${x}）！`, 'accent');
      syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    return;
  }
  if (task.type === 's2132_cost_pick') {
    const p = G.players[task.pid], opp = G.players[task.oppPid];
    const presentCosts = new Set();
    opp.altar.forEach(u => { const xc = CARD_MAP[u.cid]?.cost; if (typeof xc === 'number') presentCosts.add(xc); });
    const costSet = new Set(Array.from({ length: 13 }, (_, i) => i));
    presentCosts.forEach(c => costSet.add(c));
    const sorted = [...costSet].sort((a, b) => a - b);
    const btns = sorted.map(cv => {
      const hit = presentCosts.has(cv);
      return `<button data-s2132-cost="${cv}" class="px-2.5 py-2 rounded-lg border text-xs font-bold ${hit ? 'bg-[#331c29] border-[#c29642] text-[#f7e6bd]' : 'bg-[#120b09] border-[#5c3b2e] text-[#d6c6af] hover:border-[#845f4d]'}">C${cv}${hit ? '<span class="block text-[9px] text-[#e8c476]">相手場</span>' : ''}</button>`;
    }).join('');
    openGenericModal('南瓜のランタン（共鳴）：封じるコストを選択', `<p class="text-xs text-[#d6c6af] mb-2">指定したコストの相手カードは次の自分のターンまで守護・攻撃・能力・祭壇への展開ができません。</p><div class="grid grid-cols-5 sm:grid-cols-7 gap-1.5">${btns}</div>`, '', { mandatory: true });
    document.querySelectorAll('[data-s2132-cost]').forEach(b => b.addEventListener('click', () => {
      const cv = Number(b.dataset.s2132Cost);
      closeGenericModal();
      if (!opp.lanternLockedCosts) opp.lanternLockedCosts = [];
      opp.lanternLockedCosts.push({ cost: cv, untilTurn: G.turn + 2 });
      addLog(`南瓜のランタン（共鳴）：コスト${cv}を次の自ターンまで封じた！`, 'accent');
      syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    return;
  }
  if (task.type === 'custom_hand_pick') {
    const p = G.players[task.pid];
    const cands = p.hand.map((cid, idx) => ({ cid, idx, c: CARD_MAP[cid] })).filter(x => task.filterFn(x.cid, x.idx));
    if (!cands.length) { inMandatoryEffectModal = false; processModalQueue(); return; }
    const need = Math.min(task.count || 1, cands.length);
    const chosen = new Set();
    const renderPick = () => {
      const desc = task.desc || `手札から${need}枚選んでください。`;
      const body = `<p class="text-xs text-[#d6c6af] mb-2">${desc}${need > 1 ? ` <span class="text-[#c29642] font-bold">(${chosen.size}/${need}枚)</span>` : ''} <span class="text-[10px] text-[#b5a289]">（「詳細」・ホバーで用語確認）</span></p>
        <div class="space-y-1.5 max-h-64 overflow-y-auto">${cands.map(x => {
          const sel = chosen.has(x.idx);
          return modalCardOptionHtml(x.cid, {
            dataAttrs: `data-chp-idx="${x.idx}"`,
            cls: sel ? 'bg-[#4f191d] border-[#c29642] text-[#ece0cb]' : 'bg-[#120b09] hover:bg-[#241713] border-[#6b4535] text-[#ece0cb]',
            metaRightHtml: `<span class="text-[10px] font-mono text-[#e8c476] font-bold">C${x.c.cost ?? '-'}</span>${x.c.atk !== null ? `<span class="text-[10px] font-mono text-[#85d1b0] font-bold">ATK ${x.c.atk}</span>` : ''}`
          });
        }).join('')}</div>`;
      const footer = need > 1 ? `<button id="btn-chp-ok" ${chosen.size === need ? '' : 'disabled'} class="px-4 py-1.5 rounded bg-[#c29642] hover:bg-[#d4a957] disabled:opacity-35 text-xs font-extrabold text-[#120b07]">${need}枚を決定</button>` : '';
      openGenericModal(task.title, body, footer, { mandatory: true });
      document.querySelectorAll('[data-chp-idx]').forEach(b => b.addEventListener('click', (e) => {
        if (e.target.closest('[data-open-detail-cid]')) return;
        const idx = Number(b.dataset.chpIdx);
        if (need === 1) {
          closeGenericModal();
          const [cid] = p.hand.splice(idx, 1);
          task.onConfirm([cid]);
          checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
          return;
        }
        if (chosen.has(idx)) chosen.delete(idx); else if (chosen.size < need) chosen.add(idx);
        renderPick();
      }));
      document.getElementById('btn-chp-ok')?.addEventListener('click', () => {
        if (chosen.size !== need) return;
        closeGenericModal();
        const sortedDesc = [...chosen].sort((a, b) => b - a);
        const pickedCids = sortedDesc.map(i => p.hand.splice(i, 1)[0]).reverse();
        task.onConfirm(pickedCids);
        checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
      });
    };
    renderPick();
    return;
  }
  if (task.type === 'custom_ally_pick') {
    const p = G.players[task.pid];
    const cands = p.altar.filter(u => task.filterFn(u));
    if (!cands.length) { inMandatoryEffectModal = false; processModalQueue(); return; }
    const body = `<p class="text-xs text-[#d6c6af] mb-2">${task.desc || '対象の味方ユニットを1体選んでください。'} <span class="text-[10px] text-[#b5a289]">（「詳細」・ホバーで用語確認）</span></p>
      <div class="space-y-1.5 max-h-64 overflow-y-auto">${cands.map(u => {
        const c = CARD_MAP[u.cid];
        return modalCardOptionHtml(u.cid, {
          dataAttrs: `data-cap-uid="${u.uid}"`,
          cls: 'bg-[#120b09] hover:bg-[#241713] border-[#6b4535]',
          metaRightHtml: `<span class="text-[10px] font-mono text-[#e8c476] font-bold">C${c.cost ?? '-'}</span><span class="text-[10px] font-mono text-[#c29642] font-bold">ATK ${effAtk(u)}</span>`
        });
      }).join('')}</div>`;
    openGenericModal(task.title, body, '', { mandatory: true });
    document.querySelectorAll('[data-cap-uid]').forEach(b => b.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      const uid = Number(b.dataset.capUid);
      const u = p.altar.find(x => x.uid === uid);
      closeGenericModal();
      if (u) task.onConfirm(u);
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    return;
  }
  if (task.type === 'custom_grave_pick') {
    const p = G.players[task.pid];
    const cands = p.grave.map((cid, idx) => ({ cid, idx, c: CARD_MAP[cid] })).filter(x => task.filterFn(x.cid, x.idx));
    if (!cands.length) { inMandatoryEffectModal = false; processModalQueue(); return; }
    const need = Math.min(task.count || 1, cands.length);
    const chosen = new Set();
    const renderPick = () => {
      const desc = task.desc || `贄（墓地）から${need}枚選んでください。`;
      const body = `<p class="text-xs text-[#d6c6af] mb-2">${desc}${need > 1 ? ` <span class="text-[#c29642] font-bold">(${chosen.size}/${need}枚)</span>` : ''} <span class="text-[10px] text-[#b5a289]">（「詳細」・ホバーで用語確認）</span></p>
        <div class="space-y-1.5 max-h-64 overflow-y-auto">${cands.map(x => {
          const sel = chosen.has(x.idx);
          return modalCardOptionHtml(x.cid, {
            dataAttrs: `data-cgp-idx="${x.idx}"`,
            cls: sel ? 'bg-[#4f191d] border-[#c29642] text-[#ece0cb]' : 'bg-[#120b09] hover:bg-[#241713] border-[#6b4535] text-[#ece0cb]',
            metaRightHtml: `<span class="text-[10px] font-mono text-[#e8c476] font-bold">C${x.c.cost ?? '-'}</span>${x.c.atk !== null ? `<span class="text-[10px] font-mono text-[#85d1b0] font-bold">ATK ${x.c.atk}</span>` : ''}`
          });
        }).join('')}</div>`;
      const skipBtn = task.optional ? `<button id="btn-cgp-skip" class="px-3 py-1.5 rounded bg-white/[0.06] hover:bg-white/[0.12] text-xs font-bold text-[#d6c6af]">発動しない</button>` : '';
      const okBtn = need > 1 ? `<button id="btn-cgp-ok" ${chosen.size === need ? '' : 'disabled'} class="px-4 py-1.5 rounded bg-[#c29642] hover:bg-[#d4a957] disabled:opacity-35 text-xs font-extrabold text-[#120b07]">${need}枚を決定</button>` : '';
      openGenericModal(task.title, body, `${skipBtn}${okBtn}`, { mandatory: true });
      document.getElementById('btn-cgp-skip')?.addEventListener('click', () => { closeGenericModal(); renderAll(); processModalQueue(); });
      document.querySelectorAll('[data-cgp-idx]').forEach(b => b.addEventListener('click', (e) => {
        if (e.target.closest('[data-open-detail-cid]')) return;
        const idx = Number(b.dataset.cgpIdx);
        if (need === 1) {
          closeGenericModal();
          const [cid] = p.grave.splice(idx, 1);
          task.onConfirm([cid]);
          checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
          return;
        }
        if (chosen.has(idx)) chosen.delete(idx); else if (chosen.size < need) chosen.add(idx);
        renderPick();
      }));
      document.getElementById('btn-cgp-ok')?.addEventListener('click', () => {
        if (chosen.size !== need) return;
        closeGenericModal();
        const sortedDesc = [...chosen].sort((a, b) => b - a);
        const pickedCids = sortedDesc.map(i => p.grave.splice(i, 1)[0]).reverse();
        task.onConfirm(pickedCids);
        checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
      });
    };
    renderPick();
    return;
  }
  if (task.type === 'custom_confirm') {
    const body = `<p class="text-xs text-[#ece0cb] leading-relaxed">${task.desc}</p>`;
    const footer = `<button id="btn-cconf-no" class="px-3.5 py-1.5 rounded bg-white/[0.06] hover:bg-white/[0.12] text-xs font-bold text-[#d6c6af]">${task.noLabel || '発動しない'}</button>
      <button id="btn-cconf-yes" class="px-4 py-1.5 rounded bg-[#c29642] hover:bg-[#d4a957] text-xs font-extrabold text-[#120b07]">${task.yesLabel || '発動する'}</button>`;
    openGenericModal(task.title, body, footer, { mandatory: true });
    document.getElementById('btn-cconf-no')?.addEventListener('click', () => {
      closeGenericModal();
      if (task.onNo) task.onNo();
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-cconf-yes')?.addEventListener('click', () => {
      closeGenericModal();
      task.onYes();
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    return;
  }
  if (task.type === 'possess_host_pick') {
    const p = G.players[task.pid];
    const hosts = (task.hostUids || []).map(id => p.altar.find(x => x.uid === id)).filter(x => x && !x.possessingUnder);
    if (!hosts.length) { inMandatoryEffectModal = false; processModalQueue(); return; }
    const pName = CARD_MAP[task.possessCid]?.name || task.possessCid;
    const body = `<p class="text-xs text-[#d6c6af] mb-2">【憑依】<b class="text-[#ece0cb]">${pName}</b> を憑依させる味方ユニットを選んでください（上のATKは-100されます）。</p>
      <div class="space-y-1.5 max-h-64 overflow-y-auto">${hosts.map(h => modalCardOptionHtml(h.cid, {
        dataAttrs: `data-pos-host="${h.uid}"`,
        cls: 'bg-[#120b09] hover:bg-[#331c29] border-[#8a546d]',
        metaRightHtml: `<span class="text-[10px] font-mono text-[#c29642] font-bold">ATK ${effAtk(h)} → ${effAtk(h) - 100}</span>`
      })).join('')}</div>`;
    openGenericModal(`憑依先の選択：${pName}`, body, '', { mandatory: true });
    document.querySelectorAll('[data-pos-host]').forEach(b => b.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      const host = p.altar.find(x => x.uid === Number(b.dataset.posHost));
      closeGenericModal();
      if (host) attachPossess(p, host, task.possessCid);
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    return;
  }
  if (task.type === 's2058_sac_pick') {
    const p = G.players[task.pid];
    const u = p.altar.find(x => x.uid === task.uid);
    const cands = p.altar.filter(x => x !== u);
    if (!u || !cands.length) { inMandatoryEffectModal = false; processModalQueue(); return; }
    const chosen = new Set();
    const renderSac = () => {
      const gain = [...chosen].reduce((s, uid) => { const cu = p.altar.find(x => x.uid === uid); return s + (cu ? Math.max(0, effAtk(cu)) : 0); }, 0);
      const body = `<p class="text-xs text-[#d6c6af] mb-2">破壊する味方ユニットを好きな数選んでください（合計 <b class="text-[#85d1b0]">ATK+${gain}</b>）。</p>
        <div class="space-y-1.5 max-h-64 overflow-y-auto">${cands.map(cu => {
          const sel = chosen.has(cu.uid);
          return modalCardOptionHtml(cu.cid, {
            dataAttrs: `data-s2058-uid="${cu.uid}"`,
            cls: sel ? 'bg-[#4f191d] border-[#c29642]' : 'bg-[#120b09] hover:bg-[#241713] border-[#6b4535]',
            metaRightHtml: `<span class="text-[10px] font-mono text-[#85d1b0] font-bold">ATK ${effAtk(cu)}</span>`
          });
        }).join('')}</div>`;
      openGenericModal('[透明な吸血鬼]星の精：破壊する味方を選択', body, `<button id="btn-s2058-skip" class="px-3 py-1.5 rounded bg-white/[0.06] text-xs font-bold text-[#d6c6af]">破壊しない</button><button id="btn-s2058-ok" class="px-4 py-1.5 rounded bg-[#9e1d24] hover:bg-[#b5252d] text-xs font-extrabold text-[#ece0cb]">${chosen.size}体破壊 (+${gain})</button>`, { mandatory: true });
      document.querySelectorAll('[data-s2058-uid]').forEach(b => b.addEventListener('click', (e) => {
        if (e.target.closest('[data-open-detail-cid]')) return;
        const uid = Number(b.dataset.s2058Uid);
        if (chosen.has(uid)) chosen.delete(uid); else chosen.add(uid);
        renderSac();
      }));
      document.getElementById('btn-s2058-skip')?.addEventListener('click', () => { closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue(); });
      document.getElementById('btn-s2058-ok')?.addEventListener('click', () => {
        closeGenericModal();
        let total = 0;
        [...chosen].forEach(uid => { const cu = p.altar.find(x => x.uid === uid); if (cu) { total += Math.max(0, effAtk(cu)); destroyUnit(p, cu); } });
        if (total > 0 && p.altar.includes(u)) { u.atkMod += total; addLog(`[透明な吸血鬼]星の精：味方${chosen.size}体を破壊しATK+${total}！`, 'accent'); }
        checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
      });
    };
    renderSac();
    return;
  }
  if (task.type === 's2074_x_pick') {
    const p = G.players[task.pid];
    const u = p.altar.find(x => x.uid === task.uid);
    const maxX = usableManaCount(p);
    if (!u || maxX <= 0) { inMandatoryEffectModal = false; processModalQueue(); return; }
    const btns = Array.from({ length: maxX + 1 }, (_, x) =>
      `<button data-s2074-x="${x}" class="px-3 py-2 rounded-lg border border-[#5c3b2e] bg-[#120b09] hover:bg-[#1e382e] hover:border-[#6bb897] text-xs font-bold text-[#ece0cb]">X=${x}<span class="block text-[10px] text-[#85d1b0]">ATK+${x * 100}</span></button>`
    ).join('');
    openGenericModal("黒い雄牛'：追加コストXを選択", `<p class="text-xs text-[#d6c6af] mb-2">追加で支払ったコスト×100だけATKが上昇します（使用可能マナ：${maxX}）。</p><div class="grid grid-cols-4 sm:grid-cols-6 gap-1.5">${btns}</div>`, '', { mandatory: true });
    document.querySelectorAll('[data-s2074-x]').forEach(b => b.addEventListener('click', () => {
      const x = Number(b.dataset.s2074X);
      closeGenericModal();
      if (x > 0 && p.altar.includes(u)) { payCost(p, x, 'tap'); u.atkMod += x * 100; addLog(`黒い雄牛'：追加コスト${x}→ATK+${x * 100}！`, 'accent'); }
      syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    return;
  }
  if (task.type === 's2174_forest_exile') {
    const p = G.players[task.pid];
    const opts = [];
    p.hand.forEach((cid, idx) => opts.push({ zone: 'hand', idx, cid, label: '手札' }));
    p.matReady.forEach((cid, idx) => { if (cid !== '__COIN__') opts.push({ zone: 'matReady', idx, cid, label: 'マナ' }); });
    p.matTapped.forEach((cid, idx) => { if (cid !== '__COIN__') opts.push({ zone: 'matTapped', idx, cid, label: 'タップマナ' }); });
    p.grave.forEach((cid, idx) => opts.push({ zone: 'grave', idx, cid, label: '贄' }));
    if (!opts.length) { inMandatoryEffectModal = false; processModalQueue(); return; }
    const body = `<p class="text-xs text-[#d6c6af] mb-2">エリア「深緑の森」の効果：手札・マナ・贄からカードを1枚ゲームから除外できます（任意）。</p>
      <div class="space-y-1.5 max-h-64 overflow-y-auto">${opts.map((o, k) => modalCardOptionHtml(o.cid, {
        dataAttrs: `data-s2174-k="${k}"`,
        cls: 'bg-[#120b09] hover:bg-[#381316] border-[#5c3b2e]',
        metaRightHtml: `<span class="text-[10px] font-bold text-[#e8c476]">${o.label}</span>`
      })).join('')}</div>`;
    openGenericModal('深緑の森：カードを1枚除外（任意）', body, `<button id="btn-s2174-skip" class="px-3 py-1.5 rounded bg-white/[0.06] text-xs font-bold text-[#d6c6af]">除外しない</button>`, { mandatory: true });
    document.getElementById('btn-s2174-skip')?.addEventListener('click', () => { closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    document.querySelectorAll('[data-s2174-k]').forEach(b => b.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      const o = opts[Number(b.dataset.s2174K)];
      closeGenericModal();
      if (o && p[o.zone] && p[o.zone][o.idx] === o.cid) {
        const [ex] = p[o.zone].splice(o.idx, 1);
        pushExile(p, ex);
        addLog(`深緑の森：${o.label}の ${CARD_MAP[ex].name} を除外した`, 'info');
        if (o.zone === 'hand') checkHandEmptyTriggers(p);
      }
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    return;
  }
  if (task.type === 's2183_choice') {
    const p = G.players[task.pid], opp = G.players[task.oppPid];
    const body = `<p class="text-xs text-[#d6c6af] mb-2">[解放されし力]クトゥルフ：発動する効果を選んでください。</p>
      <div class="space-y-2">
        <button id="btn-s2183-single" class="w-full text-left px-3 py-2.5 rounded bg-[#9e1d24] hover:bg-[#b5252d] text-xs font-bold text-[#ece0cb]">▶ 相手ユニット1体のATKを-600する</button>
        <button id="btn-s2183-all" class="w-full text-left px-3 py-2.5 rounded bg-[#4f2035] hover:bg-[#662a44] text-xs font-bold text-[#ece0cb]">▶ このターン相手の全ユニットのATKを-200する</button>
      </div>`;
    openGenericModal('[解放されし力]クトゥルフ（慈悲6 / 解放）', body, '', { mandatory: true });
    document.getElementById('btn-s2183-single')?.addEventListener('click', () => { closeGenericModal(); executeS2183Effect(p, opp, 'single'); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    document.getElementById('btn-s2183-all')?.addEventListener('click', () => { closeGenericModal(); executeS2183Effect(p, opp, 'all'); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    return;
  }
  if (task.type === 'silence_sign_pick') {
    const p = G.players[task.pid], opp = G.players[1 - p.pid];
    const body = `<p class="text-xs text-[#d6c6af] mb-2">【沈黙の印】発動！以下の3つから1つを選んでください。</p><div class="space-y-1.5">
      <button id="sil-opt-1" class="w-full text-left px-3 py-2 rounded bg-[#17100d] hover:bg-[#241713] border border-[#6b4535] text-xs font-bold text-[#ece0cb]">▶ ① 山札からカードを2枚引く</button>
      <button id="sil-opt-2" class="w-full text-left px-3 py-2 rounded bg-[#17100d] hover:bg-[#241713] border border-[#a68036] text-xs font-bold text-[#e8c476]">▶ ② 相手のゴッドの封印を1枚外す</button>
      <button id="sil-opt-3" class="w-full text-left px-3 py-2 rounded bg-[#63161b] hover:bg-[#7d1b22] border border-[#b84a50] text-xs font-bold text-[#ece0cb]">▶ ③ 相手の祭壇にいるコスト6以下の神話生物・探索者をすべて破壊する</button>
    </div>`;
    openGenericModal('【沈黙の印】効果選択', body);
    document.getElementById('sil-opt-1')?.addEventListener('click', () => { closeGenericModal(); drawCards(p, 2); addLog(`【沈黙の印】2枚ドロー！`, 'accent'); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    document.getElementById('sil-opt-2')?.addEventListener('click', () => { closeGenericModal(); breakSeals(opp, 1, null); addLog(`【沈黙の印】相手の封印を1枚外した！`, 'danger'); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    document.getElementById('sil-opt-3')?.addEventListener('click', () => { closeGenericModal(); [...opp.altar].filter(u => (CARD_MAP[u.cid]?.cost || 0) <= 6).forEach(u => destroyUnit(opp, u)); addLog(`【沈黙の印】コスト6以下の相手ユニットをすべて破壊！`, 'danger'); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    return;
  }
  if (task.type === 'ubbo_summon') {
    const p = G.players[task.pid];
    const cands = p.hand.map((cid, idx) => ({ cid, idx, c: CARD_MAP[cid] })).filter(x => ['神話生物', '探索者'].includes(x.c.type) && (typeof x.c.cost === 'number' ? x.c.cost : 99) <= task.maxC && canFreeSummonCard(x.cid, 'hand'));
    if (!cands.length || altarSlots(p) >= 6 || p.noFreeSummonTurn >= G.turn) { syncGameStateToPeer(); processModalQueue(); return; }
    const body = `<p class="text-xs text-[#d6c6af] mb-2">手札からコスト${task.maxC === 999 ? '無制限' : task.maxC + '以下'}の生命系を1体、<b class="text-[#ece0cb]">効果なし</b>で無コスト召喚できます（<span class="text-[#85d1b0]">「効果なしとして扱う」カードは効果保持</span>）。 <span class="text-[10px] text-[#b5a289]">（「詳細」・ホバーで全文確認）</span></p>
      <div class="space-y-1.5 max-h-64 overflow-y-auto">${cands.map(x => {
        const keepFx = isTreatedAsVanillaByCard(p, x.cid) && !!(x.c.text && x.c.text.trim());
        const keepBadge = keepFx ? `<span class="text-[9px] px-1.5 py-0.5 rounded bg-[#1d3b2e] border border-[#4f8f75] text-[#85d1b0] font-bold">効果保持</span>` : '';
        return modalCardOptionHtml(x.cid, {
          dataAttrs: `data-ubbo-idx="${x.idx}"`,
          cls: 'bg-[#14211b] hover:bg-[#1d3028] border-[#4f8f75]',
          metaRightHtml: `${keepBadge}<span class="text-[10px] font-mono text-[#92c99e] font-bold">C${x.c.cost}</span><span class="text-[10px] font-mono text-[#c29642] font-bold">ATK ${x.c.atk}</span>`
        });
      }).join('')}</div>`;
    openGenericModal('【G・ウボ=サスラ】原初の生物を召喚', body, `<button id="btn-ubbo-skip" class="px-3 py-1.5 rounded bg-white/10 text-xs">出さない</button>`, { mandatory: true });
    document.getElementById('btn-ubbo-skip')?.addEventListener('click', () => { closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    document.querySelectorAll('[data-ubbo-idx]').forEach(b => b.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      const idx = Number(b.dataset.ubboIdx); closeGenericModal();
      const [cid] = p.hand.splice(idx, 1);
      const keepFx = isTreatedAsVanillaByCard(p, cid) && !!(CARD_MAP[cid].text || '').trim();
      addLog(`【G・ウボ=サスラ】手札から ${CARD_MAP[cid].name} を${keepFx ? '効果保持で' : '効果なしで'}無コスト召喚！`, 'accent');
      summonUnit(p, cid, true, { source: 'hand', silenced: true });
      syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    return;
  }
  if (task.type === 'nyar_opening_kaihou') {
    const p = G.players[task.pid];
    const body = `<p class="text-xs text-[#d6c6af] mb-2">開幕で外れた封印の中に「解放」持ちがありました。最大1枚を無コストで発動できます。</p>
      <div class="space-y-1.5">${task.cands.map((cid, i) => `<button data-nyar-k="${i}" class="w-full text-left px-3 py-2 rounded bg-[#2b1113] hover:bg-[#3a161a] border border-[#b84a50] text-xs"><b class="text-[#f0959a]">${CARD_MAP[cid].name}</b><div class="text-[10px] text-[#d6c6af] mt-0.5">${CARD_MAP[cid].text}</div></button>`).join('')}</div>`;
    openGenericModal('【G・ニャルラトホテプ開幕】解放を1枚選択', body, `<button id="btn-nyark-skip" class="px-3 py-1.5 rounded bg-white/10 text-xs">発動しない</button>`);
    document.getElementById('btn-nyark-skip')?.addEventListener('click', () => { closeGenericModal(); renderAll(); processModalQueue(); });
    document.querySelectorAll('[data-nyar-k]').forEach(b => b.addEventListener('click', () => {
      const cid = task.cands[Number(b.dataset.nyarK)]; closeGenericModal();
      const opp = G.players[1 - p.pid];
      const gi = p.grave.lastIndexOf(cid); if (gi !== -1) p.grave.splice(gi, 1);
      executeKaihouCard(p, opp, cid, true);
      syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    return;
  }
  if (task.type === 'dao_madness_prompt') {
    const p = G.players[task.pid], opp = G.players[1 - p.pid], u = p.altar.find(x => x.uid === task.unitUid);
    if (!u) { processModalQueue(); return; }
    const cname = CARD_MAP[u.cid].name;
    let btns = '';
    if (task.hasDaoAwakened) btns += `<button id="btn-mad-god" class="w-full text-left px-3 py-2 rounded bg-[#1e262e] hover:bg-[#28333d] border border-[#5a758a] text-xs font-bold text-[#ece0cb]">⚡ G・ダオロス狂気（1T1回）：自壊して相手封印を1枚外す</button>`;
    if (task.hasDaoModel) btns += `<button id="btn-mad-draw" class="w-full text-left px-3 py-2 rounded bg-[#17100d] hover:bg-[#241713] border border-[#6b4535] text-xs font-bold text-[#ece0cb]">⚡ ダオロスの模型：自壊して1ドロー</button>`;
    if (task.hasDaoMatModel) btns += `<button id="btn-mad-mana" class="w-full text-left px-3 py-2 rounded bg-[#17100d] hover:bg-[#241713] border border-[#6b4535] text-xs font-bold text-[#ece0cb]">⚡ 狂気の造形：自壊してこのカードをマナに置く</button>`;
    openGenericModal(`【狂気発動選択】${cname}`, `<p class="text-xs text-[#d6c6af] mb-2">${cname} を自壊させて狂気効果を発動しますか？（福音持ちなら同時に福音も発動します）</p><div class="space-y-1.5">${btns}</div>`, `<button id="btn-mad-skip" class="px-3 py-1.5 rounded bg-white/10 text-xs">場に残す</button>`);
    document.getElementById('btn-mad-skip')?.addEventListener('click', () => { closeGenericModal(); renderAll(); processModalQueue(); });
    document.getElementById('btn-mad-god')?.addEventListener('click', () => { closeGenericModal(); p.usedDaoMadnessTurn = G.turn; addLog(`【G・ダオロス狂気】${cname} 自壊→相手封印1外し！`, 'accent'); destroyUnit(p, u); breakSeals(opp, 1, null); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    document.getElementById('btn-mad-draw')?.addEventListener('click', () => { closeGenericModal(); addLog(`【ダオロスの模型・狂気】${cname} 自壊→1ドロー！`, 'accent'); destroyUnit(p, u); drawCards(p, 1); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    document.getElementById('btn-mad-mana')?.addEventListener('click', () => { closeGenericModal(); addLog(`【狂気の造形・狂気】${cname} 自壊→マナゾーンへ！`, 'accent'); destroyUnit(p, u); const gi = p.grave.lastIndexOf(u.cid); if (gi !== -1) p.matReady.push(p.grave.splice(gi, 1)[0]); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    return;
  }
  if (task.type === 'kaihou_prompt') {
    const p = G.players[task.pid], opp = G.players[task.oppPid], c = CARD_MAP[task.cid];
    const canKanpuDestroy = virtualGrave(p) >= 7 && opp.altar.length > 0;
    const canRun = canTriggerKaihou(p, opp, task.cid);
    let btnsHtml = '';
    if (task.cid === 'S1-042') {
      btnsHtml = `
        <button id="btn-kaihou-kanpu-draw" class="w-full py-2.5 px-3 rounded-lg bg-[#c29642] hover:bg-[#d4a957] text-[#120b07] text-xs font-extrabold transition text-left">⚡ 解放①：山札から1枚手札に加え、2枚を贄に置く（使用後は除外）</button>
        ${canKanpuDestroy
          ? `<button id="btn-kaihou-kanpu-destroy" class="w-full py-2.5 px-3 rounded-lg bg-[#9e1d24] hover:bg-[#b5252d] text-[#ece0cb] text-xs font-extrabold transition text-left">⚡ 解放②：相手のユニット1体を選んで破壊（贄7枚以上・使用後は除外）</button>`
          : `<div class="p-2 rounded-lg bg-white/[0.03] border border-[#5c3b2e] text-[11px] text-[#b5a289]">解放②（相手1体破壊）は自分の贄7枚以上＆相手盤面ありで選択可能（現在 贄${virtualGrave(p)}枚）</div>`}
        <button id="btn-kaihou-hand" class="w-full py-2 px-3 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] border border-[#5c3b2e] text-[#ece0cb] text-xs font-bold transition text-left">✋ 発動せず手札に加える</button>`;
    } else {
      const isUnit = ['神話生物', '探索者'].includes(c.type);
      const runDesc = isUnit ? '無コストで祭壇に出す' : (['S1-056', 'RE1-007'].includes(task.cid) ? '効果を発動 → 使用後は除外' : '効果を発動 → 使用後は贄へ');
      btnsHtml = `
        ${canRun
          ? `<button id="btn-kaihou-run" class="w-full py-2.5 px-3 rounded-lg bg-[#c29642] hover:bg-[#d4a957] text-[#120b07] text-xs font-extrabold transition text-left">⚡ 解放を発動する（${runDesc}）</button>`
          : `<div class="p-2.5 rounded-lg bg-white/[0.03] border border-[#5c3b2e] text-[11px] text-[#b5a289]">現在、発動条件（対象／祭壇空き枠／コスト）を満たしていません。</div>`}
        <button id="btn-kaihou-hand" class="w-full py-2 px-3 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] border border-[#5c3b2e] text-[#ece0cb] text-xs font-bold transition text-left">✋ 発動せず手札に加える</button>`;
    }
    const bodyHtml = `
      <div class="space-y-3">
        <div class="p-3 rounded-lg bg-[#120b09] border border-[#c29642]/40 space-y-1.5">
          <div class="flex items-center justify-between gap-2">
            <span class="font-bold text-[#e8c476] text-sm">${c.name}</span>
            <span class="text-[10px] px-2 py-0.5 rounded bg-[#c29642]/20 text-[#e8c476] font-bold">解放（無コスト任意発動）</span>
          </div>
          <div class="text-[11px] text-[#d6c6af] leading-relaxed whitespace-pre-line">${(c.text || '').replace(/ \/ /g, '\n')}</div>
        </div>
        <div class="space-y-2">${btnsHtml}</div>
      </div>`;
    openGenericModal(`⚡【解放】${p.label}の封印から「${c.name}」がめくられました`, bodyHtml, '', { mandatory: true });
    document.getElementById('btn-kaihou-hand')?.addEventListener('click', () => {
      closeGenericModal();
      p.hand.push(task.cid);
      addLog(`${p.label}は【解放】${c.name}を発動せず手札に加えた`, 'info');
      syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-kaihou-run')?.addEventListener('click', () => {
      closeGenericModal();
      executeKaihouCard(p, opp, task.cid, true);
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-kaihou-kanpu-draw')?.addEventListener('click', () => {
      closeGenericModal();
      addLog(`【解放】${p.label}の寒風（1ドロー＆2枚贄）が発動！`, 'accent');
      showCutin('解放発動', `${p.label}：寒風`, task.cid);
      drawCards(p, 1); for (let k = 0; k < 2; k++) if (p.deck.length) p.grave.push(p.deck.pop());
      pushExile(p, task.cid);
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-kaihou-kanpu-destroy')?.addEventListener('click', () => {
      closeGenericModal();
      addLog(`【解放】${p.label}の寒風（相手1体破壊）が発動！`, 'accent');
      showCutin('解放発動', `${p.label}：寒風`, task.cid);
      pushExile(p, task.cid);
      queueOppUnitPick(p, opp, { title: '【解放】寒風：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '【解放】寒風', front: true });
      syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    return;
  } else if (task.type === 's042_choice') {
    const p = G.players[task.pid], opp = G.players[task.oppPid];
    openGenericModal('寒風：発動する効果を選択', `
      <div class="space-y-2">
        <button id="btn-s042-draw" class="w-full py-2.5 px-3 rounded-lg bg-[#c29642] hover:bg-[#d4a957] text-[#120b07] text-xs font-extrabold transition text-left">▶ 山札から1枚手札に加え、2枚を贄に置く</button>
        <button id="btn-s042-destroy" class="w-full py-2.5 px-3 rounded-lg bg-[#9e1d24] hover:bg-[#b5252d] text-[#ece0cb] text-xs font-extrabold transition text-left">▶ 相手のユニット1体を選んで除外する（贄7枚以上）</button>
      </div>`);
    document.getElementById('btn-s042-draw')?.addEventListener('click', () => {
      closeGenericModal();
      drawCards(p, 1); for (let k = 0; k < 2; k++) if (p.deck.length) p.grave.push(p.deck.pop());
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-s042-destroy')?.addEventListener('click', () => {
      closeGenericModal();
      queueOppUnitPick(p, opp, { title: '寒風：除外する相手ユニットを選択', effect: 'exile', filterFn: () => true, sourceName: '寒風', front: true });
      syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    return;
  }
  if (task.type === 'tsathoggua') {
    const p = G.players[task.pid];
    const cands = [...new Set(p.grave.filter(cid => {
      const cd = CARD_MAP[cid];
      if ((cd.cost || 0) > task.maxC) return false;
      const isUnit = ['神話生物', '探索者'].includes(cd.type);
      if (isUnit) return canFreeSummonCard(cid, 'grave') && altarSlots(p) < 6 && p.noFreeSummonTurn < G.turn;
      if (task.allowSpells && ['魔法陣', '儀式'].includes(cd.type)) return altarSlots(p) < 6;
      return task.allowSpells && ['呪文', 'エリア'].includes(cd.type);
    }))];
    if (!cands.length) { syncGameStateToPeer(); processModalQueue(); return; }
    openGenericModal(
      `G・ツァトゥグア効果：贄からコスト${task.maxC}以下を無コスト発動`,
      `<p class="text-[11px] text-[#d6c6af] mb-2">カードをクリックで無コスト発動 ／ <b class="text-[#ece0cb]">「詳細」ボタン・ホバー・右クリック</b>で全文と用語解説を確認できます。</p>
      <div class="space-y-1.5">${cands.map(cid => {
        const c = CARD_MAP[cid];
        return modalCardOptionHtml(cid, {
          dataAttrs: `data-tsath-cid="${cid}"`,
          cls: 'bg-[#120b09] hover:bg-[#2e1620] border-[#5c3b2e] hover:border-[#b07692]',
          metaRightHtml: `<span class="text-[11px] font-mono text-[#e8c476] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="text-[11px] font-mono text-[#85d1b0] font-bold">ATK ${c.atk}</span>` : ''}`
        });
      }).join('')}</div>`,
      `<button id="btn-skip-tsath" class="px-3 py-1.5 rounded-lg bg-[#241713] hover:bg-[#33211b] text-xs font-bold text-[#d6c6af]">発動しない</button>`,
      { mandatory: true }
    );
    document.querySelectorAll('[data-tsath-cid]').forEach(btn => btn.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      closeGenericModal(); executeTsathogguaRevive(p, btn.dataset.tsathCid); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    document.getElementById('btn-skip-tsath')?.addEventListener('click', () => { closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue(); });
  } else if (task.type === 's096_sacrifice') {
    const p = G.players[task.pid];
    if (!p.hand.length && !p.deck.length) { processModalQueue(); return; }
    const deckBtnHtml = p.deck.length
      ? `<button id="btn-s096-deck-top" class="w-full py-2.5 px-3 rounded-lg bg-[#c29642] hover:bg-[#d4a957] text-[#120b07] text-xs font-extrabold transition flex items-center justify-between gap-2">
          <span>🎴 山札の上から1枚を贄に置く（ランダム）</span>
          <span class="font-mono text-[11px] opacity-80">残り${p.deck.length}枚</span>
        </button>`
      : `<div class="p-2 rounded-lg bg-white/[0.03] border border-[#5c3b2e] text-[11px] text-[#b5a289] text-center">山札にカードがありません</div>`;
    const handListHtml = p.hand.length
      ? `<div class="text-[11px] font-bold text-[#d6c6af] pt-2 border-t border-[#4c2f25]">または手札から1枚選んで贄に置く（${p.hand.length}枚）</div>
         <div class="space-y-1.5">${p.hand.map((cid, idx) => {
          const c = CARD_MAP[cid];
          return modalCardOptionHtml(cid, {
            dataAttrs: `data-s096-hand-idx="${idx}"`,
            cls: 'bg-[#120b09] hover:bg-[#29151e] border-[#5c3b2e] hover:border-[#a66d88]',
            metaRightHtml: `<span class="text-[11px] font-mono text-[#e8c476] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="text-[11px] font-mono text-[#85d1b0] font-bold">ATK ${c.atk}</span>` : ''}`
          });
        }).join('')}</div>`
      : '<p class="text-[#b5a289] py-2 text-center text-[11px]">手札にカードがありません。</p>';
    openGenericModal('我が神に生贄を：山札（ランダム）または手札から1枚を贄に置く', `<div class="space-y-2.5">${deckBtnHtml}${handListHtml}</div>`);
    document.getElementById('btn-s096-deck-top')?.addEventListener('click', () => {
      if (p.deck.length) {
        const movedCid = p.deck.pop();
        p.grave.push(movedCid);
        addLog(`${p.label}が山札の上から ${CARD_MAP[movedCid].name} を贄に置いた`, 'info');
        showToast(`「${CARD_MAP[movedCid].name}」を贄に置きました`, 'info');
      }
      checkStateDeaths(); closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.querySelectorAll('[data-s096-hand-idx]').forEach(btn => btn.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      const hIdx = Number(btn.dataset.s096HandIdx);
      if (hIdx >= 0 && hIdx < p.hand.length) {
        const [movedCid] = p.hand.splice(hIdx, 1);
        discardHandCardToGrave(p, movedCid);
        addLog(`${p.label}が手札から ${CARD_MAP[movedCid].name} を贄に置いた`, 'info');
      }
      checkStateDeaths(); closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
  } else if (task.type === 's085_exile') {
    const p = G.players[task.pid];
    if (!p.hand.length) {
      drawCards(p, 2);
      addLog(`${p.label}は手札が0枚のため除外なしで山札から2枚引いた`, 'info');
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
      return;
    }
    const handListHtml = `<p class="text-[11px] text-[#d6c6af] leading-relaxed">ゲームから除外する手札を1枚選んでください。除外した後、山札から2枚引きます。</p>
      <div class="space-y-1.5">${p.hand.map((cid, idx) => {
        const c = CARD_MAP[cid];
        return modalCardOptionHtml(cid, {
          dataAttrs: `data-s085-hand-idx="${idx}"`,
          cls: 'bg-[#120b09] hover:bg-[#29151e] border-[#5c3b2e] hover:border-[#c29642]/70',
          metaRightHtml: `<span class="text-[11px] font-mono text-[#e8c476] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="text-[11px] font-mono text-[#85d1b0] font-bold">ATK ${c.atk}</span>` : ''}`
        });
      }).join('')}</div>`;
    openGenericModal('信仰のファンファーレ：除外する手札を1枚選択', `<div class="space-y-2.5">${handListHtml}</div>`);
    document.querySelectorAll('[data-s085-hand-idx]').forEach(btn => btn.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      const hIdx = Number(btn.dataset.s085HandIdx);
      if (hIdx >= 0 && hIdx < p.hand.length) {
        const [exiledCid] = p.hand.splice(hIdx, 1);
        pushExile(p, exiledCid);
        addLog(`${p.label}が手札から ${CARD_MAP[exiledCid].name} を除外した`, 'info');
        drawCards(p, 2);
        showToast(`「${CARD_MAP[exiledCid].name}」を除外して2枚ドローしました`, 'info');
      }
      checkHandEmptyTriggers(p);
      checkStateDeaths(); closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
  } else if (task.type === 'ride_prompt') {
    const p = G.players[task.pid];
    if (task.mode === 'new_host') {
      const host = p.altar.find(x => x.uid === task.hostUid);
      const riders = (task.riderUids || []).map(id => p.altar.find(x => x.uid === id)).filter(x => x && !x.ridingUnder);
      if (!host || !riders.length) { inMandatoryEffectModal = false; processModalQueue(); return; }
      const body = `<p class="text-xs text-[#ece0cb] leading-relaxed mb-2">召喚した <b class="text-[#85d1b0]">${CARD_MAP[host.cid].name}</b> の上に、祭壇の味方ユニットを【ライド】させますか？<br><span class="text-[11px] text-[#b5a289]">ライド中は上のユニットが破壊される際、下のカードが身代わりとなって破壊されます。</span></p>
        <div class="space-y-1.5">${riders.map(r => `<button data-ride-rider="${r.uid}" class="w-full text-left px-3 py-2 rounded bg-[#14241e] hover:bg-[#1e382e] border border-[#4f8f75] text-xs flex justify-between items-center"><span class="font-bold text-[#ece0cb]">${CARD_MAP[r.cid].name} を上にライド</span><span class="font-mono text-[#c29642]">ATK ${effAtk(r)}</span></button>`).join('')}</div>`;
      openGenericModal(`ライド確認：${CARD_MAP[host.cid].name}`, body, `<button id="btn-ride-no" class="px-3 py-1.5 rounded-lg bg-white/[0.06] text-xs font-bold text-[#d6c6af]">そのまま並べる</button>`, { mandatory: true });
      document.querySelectorAll('[data-ride-rider]').forEach(b => b.addEventListener('click', () => {
        const rider = p.altar.find(x => x.uid === Number(b.dataset.rideRider));
        const hi = p.altar.indexOf(host);
        if (rider && hi !== -1) {
          p.altar.splice(hi, 1);
          rider.ridingUnder = host.cid;
          rider.ridingUnderTurn = host.summonedThisTurn ? G.turn : null;
          rider._awaitingRide = false;
          SFX.spell();
          addLog(`【ライド】${CARD_MAP[rider.cid].name} が ${CARD_MAP[host.cid].name} の上にライドした！`, 'accent');
          queueEffectBanner({ tag: 'ライド', title: CARD_MAP[rider.cid].name, desc: `${CARD_MAP[host.cid].name}の上に騎乗！`, tone: 'gold', actor: p.label, duration: 1500 });
        }
        checkStateDeaths(); closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue();
      }));
      document.getElementById('btn-ride-no')?.addEventListener('click', () => { closeGenericModal(); checkStateDeaths(); renderAll(); processModalQueue(); });
    } else {
      const u = p.altar.find(x => x.uid === task.unitUid);
      const hosts = (task.hostUids || [task.hostUid]).map(id => p.altar.find(x => x.uid === id)).filter(Boolean);
      if (!u || !hosts.length) { inMandatoryEffectModal = false; processModalQueue(); return; }
      const body = `<p class="text-xs text-[#ece0cb] leading-relaxed mb-2"><b class="text-[#ece0cb]">${CARD_MAP[u.cid].name}</b> を祭壇の【ライド】持ちユニットの上に重ねますか？<br><span class="text-[11px] text-[#b5a289]">ライド中は破壊される際に下のカードが身代わりとなって破壊されます。</span></p>
        <div class="space-y-1.5">${hosts.map(h => `<button data-ride-host="${h.uid}" class="w-full text-left px-3 py-2 rounded bg-[#14241e] hover:bg-[#1e382e] border border-[#4f8f75] text-xs flex justify-between items-center"><span class="font-bold text-[#9cd4bc]">${CARD_MAP[h.cid].name} の上にライド</span><span class="font-mono text-[#b5a289]">ATK ${effAtk(h)}</span></button>`).join('')}</div>`;
      openGenericModal(`ライド確認：${CARD_MAP[u.cid].name}`, body, `<button id="btn-ride-no" class="px-3 py-1.5 rounded-lg bg-white/[0.06] text-xs font-bold text-[#d6c6af]">そのまま並べる</button>`, { mandatory: true });
      document.querySelectorAll('[data-ride-host]').forEach(b => b.addEventListener('click', () => {
        const host = p.altar.find(x => x.uid === Number(b.dataset.rideHost));
        const hi = host ? p.altar.indexOf(host) : -1;
        if (host && hi !== -1) {
          p.altar.splice(hi, 1);
          u.ridingUnder = host.cid;
          u.ridingUnderTurn = host.summonedThisTurn ? G.turn : null;
          u._awaitingRide = false;
          SFX.spell();
          addLog(`【ライド】${CARD_MAP[u.cid].name} が ${CARD_MAP[host.cid].name} の上にライドした！`, 'accent');
          queueEffectBanner({ tag: 'ライド', title: CARD_MAP[u.cid].name, desc: `${CARD_MAP[host.cid].name}の上に騎乗！`, tone: 'gold', actor: p.label, duration: 1500 });
        }
        checkStateDeaths(); closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue();
      }));
      document.getElementById('btn-ride-no')?.addEventListener('click', () => { u._awaitingRide = false; closeGenericModal(); checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    }
    } else if (task.type === 's061_grave_to_hand') {
    const p = G.players[task.pid];
    if (!p.grave.length) { processModalQueue(); return; }
    const uniq = [...new Set(p.grave)];
    openGenericModal(
      '[星間宇宙飛行]ビヤーキー：贄から1枚を手札に加える（任意）',
      `<div class="space-y-1.5">${uniq.map(cid => {
        const c = CARD_MAP[cid];
        return modalCardOptionHtml(cid, {
          dataAttrs: `data-s061-cid="${cid}"`,
          cls: 'bg-[#120b09] hover:bg-[#2e200e] border-[#5c3b2e] hover:border-[#c29642]',
          metaRightHtml: `<span class="text-[11px] font-mono text-[#e8c476] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="text-[11px] font-mono text-[#85d1b0] font-bold">ATK ${c.atk}</span>` : ''}`
        });
      }).join('')}</div>`,
      `<button id="btn-s061-skip" class="px-3 py-1.5 rounded-lg bg-white/[0.06] text-xs font-bold text-[#d6c6af]">回収しない</button>`
    );
    document.querySelectorAll('[data-s061-cid]').forEach(btn => btn.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      const gi = p.grave.indexOf(btn.dataset.s061Cid);
      if (gi !== -1) { const [got] = p.grave.splice(gi, 1); p.hand.push(got); addLog(`[星間宇宙飛行]ビヤーキー：贄から ${CARD_MAP[got].name} を手札に加えた`, 'accent'); }
      closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    document.getElementById('btn-s061-skip')?.addEventListener('click', () => { closeGenericModal(); processModalQueue(); });
  } else if (task.type === 's062_choice') {
    const p = G.players[task.pid], u = p.altar.find(x => x.uid === task.uid);
    openGenericModal(
      '[加速する蜂蜜酒]ビヤーキー：発動する効果を選択',
      `<div class="space-y-2">
        <button id="btn-s062-opt1" class="w-full text-left p-3 rounded-lg bg-[#120b09] hover:bg-[#2e200e] border border-[#a68036] text-xs text-[#ece0cb] space-y-1"><div class="font-bold text-[#e8c476]">▶ 選択肢①：山札上10枚除外</div><div>贄から1枚を無コスト召喚、1枚をマナへ、1枚を手札へ加える。</div></button>
        <button id="btn-s062-opt2" class="w-full text-left p-3 rounded-lg bg-[#120b09] hover:bg-[#381316] border border-[#c74a51] text-xs text-[#ece0cb] space-y-1"><div class="font-bold text-[#f0959a]">▶ 選択肢②：自身の贄を全除外</div><div>このカード以外の全ユニットを除外し、相手の封印を2つ外す。</div></button>
      </div>`
    );
    document.getElementById('btn-s062-opt1')?.addEventListener('click', () => { closeGenericModal(); executeS062Option(p, u, 1); syncGameStateToPeer(); renderAll(); processModalQueue(); });
    document.getElementById('btn-s062-opt2')?.addEventListener('click', () => { closeGenericModal(); executeS062Option(p, u, 2); syncGameStateToPeer(); renderAll(); processModalQueue(); });
  } else if (task.type === 's069_fuse') {
    const p = G.players[task.pid];
    const altarFs = p.altar.filter(isFormlessSpawn);
    if (!altarFs.length) { processModalQueue(); return; }
    let pickedUids = altarFs.map(u => u.uid);
    const renderS069 = () => {
      const totCost = altarFs.filter(u => pickedUids.includes(u.uid)).reduce((s, u) => s + (CARD_MAP[u.cid].cost || 0), 0);
      const summonPool = [...new Set([...p.hand, ...p.grave].filter(g => isFormlessSpawn(g) && (CARD_MAP[g].cost || 0) <= totCost))];
      openGenericModal(
        '[1つに溶けゆく]無形の落とし子：破壊する落とし子を選択',
        `<div class="space-y-2.5">
          <div class="text-[11px] text-[#d6c6af]">破壊する祭壇の落とし子を選択（合計コスト: <b class="text-[#cfa5ba]">${totCost}</b>）</div>
          <div class="space-y-1">${altarFs.map(u => {
            const on = pickedUids.includes(u.uid), uc = CARD_MAP[u.cid];
            return `<button data-s069-uid="${u.uid}" class="w-full text-left px-2.5 py-1.5 rounded border text-xs flex justify-between ${on ? 'bg-[#2e1620] border-[#b07692] text-[#ece0cb]' : 'bg-[#120b09] border-[#5c3b2e] text-[#b5a289]'}"><span>${uc.name} (Cost ${uc.cost ?? 0})</span><span>${on ? '破壊する' : '残す'}</span></button>`;
          }).join('')}</div>
          <div class="text-[11px] font-bold text-[#85d1b0] pt-1 border-t border-[#5c3b2e]">無コスト召喚できる落とし子（コスト${totCost}以下）</div>
          <div class="space-y-1.5">${summonPool.length ? summonPool.map(cid => {
            const c = CARD_MAP[cid];
            const srcTag = p.hand.includes(cid) ? '手札' : '贄';
            return modalCardOptionHtml(cid, {
              dataAttrs: `data-s069-sum="${cid}"`,
              cls: 'bg-[#14241e] hover:bg-[#1e382e] border-[#4f8f75] text-[#ece0cb]',
              prefixHtml: `<span class="text-[10px] text-[#85d1b0] font-bold shrink-0">[${srcTag}]</span>`,
              metaRightHtml: `<span class="font-mono text-[10px] text-[#e8c476] font-bold">C${c.cost ?? 0}</span><span class="font-mono text-[10px] text-[#85d1b0] font-bold">ATK ${c.atk ?? 0}</span>`
            });
          }).join('') : '<div class="text-[11px] text-[#b5a289]">条件を満たす落とし子が手札・贄にありません</div>'}</div>
        </div>`,
        `<button id="btn-s069-skip" class="px-3 py-1.5 rounded-lg bg-white/[0.06] text-xs font-bold text-[#d6c6af]">発動しない</button>`
      );
      document.querySelectorAll('[data-s069-uid]').forEach(b => b.addEventListener('click', () => {
        const uid = Number(b.dataset.s069Uid);
        pickedUids = pickedUids.includes(uid) ? pickedUids.filter(x => x !== uid) : [...pickedUids, uid];
        renderS069();
      }));
      document.querySelectorAll('[data-s069-sum]').forEach(b => b.addEventListener('click', (e) => {
        if (e.target.closest('[data-open-detail-cid]')) return;
        const cid = b.dataset.s069Sum;
        closeGenericModal();
        altarFs.filter(u => pickedUids.includes(u.uid)).forEach(fu => destroyUnit(p, fu));
        const hi = p.hand.indexOf(cid);
        if (hi !== -1) p.hand.splice(hi, 1); else { const gi = p.grave.indexOf(cid); if (gi !== -1) p.grave.splice(gi, 1); }
        addLog(`[1つに溶けゆく]無形の落とし子：${CARD_MAP[cid].name} を無コスト召喚！`, 'accent');
        summonUnit(p, cid, true, { source: hi !== -1 ? 'hand' : 'grave' });
        syncGameStateToPeer(); renderAll(); processModalQueue();
      }));
      document.getElementById('btn-s069-skip')?.addEventListener('click', () => { closeGenericModal(); processModalQueue(); });
    };
    renderS069();
    } else if (task.type === 's072_hand_to_mana') {
    const p = G.players[task.pid];
    if (!p.hand.length) { processModalQueue(); return; }
    const rows = p.hand.map((cid, idx) => {
      const c = CARD_MAP[cid];
      return modalCardOptionHtml(cid, {
        dataAttrs: `data-s072-mana-idx="${idx}"`,
        cls: 'bg-[#120b09] hover:bg-[#14241e] border-[#5c3b2e] hover:border-[#6bb897]/60',
        metaRightHtml: `<span class="text-[11px] font-mono text-[#e8c476] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="text-[11px] font-mono text-[#85d1b0] font-bold">ATK ${c.atk}</span>` : ''}`
      });
    }).join('');
    openGenericModal(
      '[不定形なる塊]無形の落とし子：手札から1枚をマナゾーンに置く（任意）',
      `<div class="space-y-1.5">${rows}</div>`,
      `<button id="btn-s072-skip" class="px-3.5 py-1.5 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] text-xs font-bold text-[#d6c6af]">置かない</button>`
    );
    document.querySelectorAll('[data-s072-mana-idx]').forEach(btn => btn.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      const hIdx = Number(btn.dataset.s072ManaIdx);
      if (hIdx >= 0 && hIdx < p.hand.length) {
        const [mc] = p.hand.splice(hIdx, 1);
        p.matReady.push(mc); SFX.mana();
        addLog(`[不定形なる塊]無形の落とし子の効果で ${CARD_MAP[mc].name} をマナゾーンに置いた！`, 'accent');
      }
      closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    document.getElementById('btn-s072-skip')?.addEventListener('click', () => {
      closeGenericModal(); renderAll(); processModalQueue();
    });
  } else if (task.type === 'mulligan_prompt') {
    const p = G.players[task.pid];
    const isFirst = G.firstPid === task.pid;
    const selected = new Set();
    const orderCallout = isFirst
      ? `<div class="rounded-lg border border-[#c29642] bg-[#3d2b10]/55 px-3 py-2 flex flex-wrap items-center justify-between gap-2 text-xs"><span class="font-extrabold text-[#e8c476]">ランダム抽選：あなたは【先攻】です</span><span class="text-[11px] text-[#f7e6bd]">${G.rules && G.rules.firstTurnDraw ? '先攻1Tドローあり' : '1ターン目ドローなし'}</span></div>`
      : `<div class="rounded-lg border border-[#4f8f75] bg-[#14241e]/90 px-3 py-2 flex flex-wrap items-center justify-between gap-2 text-xs"><span class="font-extrabold text-[#85d1b0]">ランダム抽選：あなたは【後攻】です</span><span class="text-[11px] text-[#d6eee4]">1T目2ドロー ／ 神託マナ(+1)あり</span></div>`;
    const bodyHtml = `<div class="space-y-2.5">
      ${orderCallout}
      <div class="flex items-center justify-between gap-2 text-[11px] text-[#d6c6af]">
        <span>初期手札から山札に戻して引き直したいカードを選択してください（0枚のまま確定も可）。</span>
        <span id="mul-sel-count" class="shrink-0 font-mono font-bold text-[#e8c476]">選択中: 0枚</span>
      </div>
      <div id="mulligan-list" class="space-y-2">${p.hand.map((cid, idx) => {
        const c = CARD_MAP[cid];
        const vis = typeVisual(c.type);
        const parsed = parseCardAbilities(c.text, c.kw || []);
        const kwTags = parsed.standaloneKws.map(k => abilityBadgeHtml(k, { size: 'sm' })).join('');
        const entriesHtml = renderAbilityEntriesHtml(parsed.entries, false)
          || (!parsed.standaloneKws.length ? '<p class="text-[11px] text-[#b5a289]">（効果なし）</p>' : '');
        const glossaryKeys = [...new Set([...parsed.standaloneKws, ...(c.kw || [])])].filter(k => KEYWORD_GLOSSARY[k]);
        const glossaryHtml = glossaryKeys.length ? `
          <div data-mul-gloss="${idx}" class="hidden mt-2 pt-2 border-t border-[#4c2f25] space-y-1.5 bg-[#17100d]/80 rounded p-2">
            ${glossaryKeys.map(k => `<div class="flex items-start gap-2"><span class="shrink-0 mt-0.5">${abilityBadgeHtml(k, { size: 'sm' })}</span><span class="text-[10px] text-[#d6c6af] leading-snug">${KEYWORD_GLOSSARY[k]}</span></div>`).join('')}
          </div>` : '';
        return `<div data-mul-idx="${idx}" data-mul-cid="${cid}" role="button" tabindex="0" class="w-full text-left rounded-md bg-[#120b09] hover:bg-[#1e130f] border border-[#4c2f25] overflow-hidden cursor-pointer transition">
          <div class="p-2.5 space-y-1.5">
            <div class="flex items-start justify-between gap-2">
              <div class="min-w-0 flex items-center flex-wrap gap-1.5">
                <span class="mul-chk inline-block w-4 text-center text-[#b5a289] font-bold">☐</span>
                <span class="cost-crest shrink-0">${c.cost ?? '-'}</span>
                <span class="font-bold text-[#ece0cb] text-[13px] leading-snug">${c.name}</span>
                <span class="px-1.5 py-0.5 rounded border text-[10px] font-bold ${vis.badge}">${c.type}</span>
                ${c.atk !== null ? `<span class="font-mono text-[11px] font-bold text-[#85d1b0]">ATK ${c.atk}</span>` : ''}
                ${kwTags}
              </div>
              <div class="flex items-center gap-1.5 shrink-0">
                <span class="mul-badge hidden px-1.5 py-0.5 rounded bg-[#c29642]/20 border border-[#c29642]/50 text-[10px] font-bold text-[#e8c476]">引き直し</span>
                ${glossaryKeys.length ? `<button type="button" data-mul-gloss-btn="${idx}" class="px-1.5 py-0.5 rounded bg-white/[0.06] hover:bg-white/[0.14] border border-[#5c3b2e] text-[10px] text-[#d6c6af]">用語</button>` : ''}
              </div>
            </div>
            <div class="pl-5 space-y-1">${entriesHtml}${glossaryHtml}</div>
          </div>
        </div>`;
      }).join('')}</div>
    </div>`;
    openGenericModal(`初期マリガン（あなたは${G.firstPid === task.pid ? '先攻' : '後攻'}）`, bodyHtml, `<button id="btn-mul-keep" type="button" class="px-3 py-1.5 rounded bg-white/[0.06] hover:bg-white/[0.12] border border-[#5c3b2e] text-xs font-bold text-[#ece0cb] whitespace-nowrap">このまま開始</button><button id="btn-mul-confirm" type="button" class="px-3.5 py-1.5 rounded bg-[#c29642] hover:bg-[#d4a957] text-xs font-extrabold text-[#120b07] whitespace-nowrap">引き直す</button>`);
    const syncMulUi = () => {
      const cntEl = document.getElementById('mul-sel-count');
      if (cntEl) cntEl.textContent = `選択中: ${selected.size}枚`;
      const confBtn = document.getElementById('btn-mul-confirm');
      if (confBtn) confBtn.textContent = selected.size > 0 ? `${selected.size}枚引き直す` : '引き直す';
    };
    document.querySelectorAll('[data-mul-gloss-btn]').forEach(gbtn => gbtn.addEventListener('click', (e) => {
      e.stopPropagation();
      const idx = gbtn.dataset.mulGlossBtn;
      const box = document.querySelector(`[data-mul-gloss="${idx}"]`);
      if (box) box.classList.toggle('hidden');
    }));
    document.querySelectorAll('[data-mul-idx]').forEach(cardEl => {
      const toggleCard = () => {
        const idx = Number(cardEl.dataset.mulIdx);
        const badge = cardEl.querySelector('.mul-badge');
        if (selected.has(idx)) {
          selected.delete(idx);
          cardEl.classList.remove('border-[#c29642]', 'bg-[#291a12]');
          cardEl.querySelector('.mul-chk').textContent = '☐';
          cardEl.querySelector('.mul-chk').classList.remove('text-[#e8c476]');
          if (badge) badge.classList.add('hidden');
        } else {
          selected.add(idx);
          cardEl.classList.add('border-[#c29642]', 'bg-[#291a12]');
          cardEl.querySelector('.mul-chk').textContent = '☑';
          cardEl.querySelector('.mul-chk').classList.add('text-[#e8c476]');
          if (badge) badge.classList.remove('hidden');
        }
        syncMulUi();
      };
      cardEl.addEventListener('click', toggleCard);
      cardEl.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggleCard(); } });
      cardEl.addEventListener('mouseenter', () => { if (cardEl.dataset.mulCid) inspectCard(cardEl.dataset.mulCid); });
    });
    const finishLocalMulligan = (swappedCount) => {
      if (G.mode === 'online') {
        if (!Array.isArray(G.mulliganDone)) G.mulliganDone = [true, true];
        G.mulliganDone[p.pid] = true;
        sendNet({ type: 'MULLIGAN_DONE', pid: p.pid, hand: [...p.hand], deck: [...p.deck], swapped: swappedCount });
        if (!G.mulliganDone[1 - p.pid]) showToast('相手のマリガン完了を待っています…', 'info');
        else showToast('両者のマリガンが完了しました！対戦開始！', 'info');
        renderAll();
      } else if (swappedCount > 0) {
        renderAll();
      }
    };
    document.getElementById('btn-mul-keep')?.addEventListener('click', () => {
      closeGenericModal();
      finishLocalMulligan(0);
      processModalQueue();
    });
    document.getElementById('btn-mul-confirm')?.addEventListener('click', () => {
      closeGenericModal();
      const idxs = [...selected].sort((a, b) => b - a);
      if (idxs.length > 0) {
        idxs.forEach(i => p.deck.push(p.hand.splice(i, 1)[0]));
        p.deck = shuffle(p.deck);
        drawCards(p, idxs.length);
        addLog(`${p.label}が初期マリガンで${idxs.length}枚引き直した`, 'info');
      }
      finishLocalMulligan(idxs.length);
      processModalQueue();
    });
  } else if (task.type === 'hand_cap_discard') {
    const p = G.players[task.pid];
    const cap = task.cap;
    const need = p.hand.length - cap;
    if (need <= 0) { finishEndTurnAfterCap(); return; }
    const selected = new Set();
    const bodyHtml = `<div class="space-y-2.5">
      <div class="text-[11px] text-[#d6c6af]">ターン終了時の手札上限は <b class="text-[#c29642]">${cap}枚</b> です。贄（墓地）へ送るカードを <b id="hcap-rem" class="text-[#cfa0b8]">${need}枚</b> 選んでください。</div>
      <div class="space-y-1.5">${p.hand.map((cid, idx) => {
        const c = CARD_MAP[cid];
        return modalCardOptionHtml(cid, {
          dataAttrs: `data-hcap-idx="${idx}"`,
          cls: 'bg-[#120b09] hover:bg-[#29151e] border-[#5c3b2e]',
          prefixHtml: `<span class="hcap-chk inline-block w-4 text-center text-[#b5a289] shrink-0">☐</span>`,
          metaRightHtml: `<span class="font-mono text-[11px] text-[#e8c476] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="font-mono text-[11px] text-[#85d1b0] font-bold">ATK ${c.atk}</span>` : ''}`
        });
      }).join('')}</div>
    </div>`;
    openGenericModal(`手札上限調整（${need}枚を贄へ）`, bodyHtml, `<button id="btn-hcap-confirm" disabled class="px-4 py-1.5 rounded bg-[#4f2035] hover:bg-[#662a44] disabled:opacity-35 text-xs font-extrabold text-[#ece0cb]">選択したカードを贄へ送ってターン終了</button>`);
    document.querySelectorAll('[data-hcap-idx]').forEach(btn => btn.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      const idx = Number(btn.dataset.hcapIdx);
      if (selected.has(idx)) { selected.delete(idx); btn.classList.remove('border-[#c48da8]', 'bg-[#29151e]'); btn.querySelector('.hcap-chk').textContent = '☐'; }
      else if (selected.size < need) { selected.add(idx); btn.classList.add('border-[#c48da8]', 'bg-[#29151e]'); btn.querySelector('.hcap-chk').textContent = '☑'; }
      document.getElementById('hcap-rem').textContent = `${need - selected.size}枚`;
      document.getElementById('btn-hcap-confirm').disabled = selected.size !== need;
    }));
    document.getElementById('btn-hcap-confirm')?.addEventListener('click', () => {
      if (selected.size !== need) return;
      closeGenericModal();
      const idxs = [...selected].sort((a, b) => b - a);
      const names = [];
      idxs.forEach(i => { const [cid] = p.hand.splice(i, 1); discardHandCardToGrave(p, cid); names.push(CARD_MAP[cid].name); });
      addLog(`【手札上限】${p.label}が ${names.join('・')} を贄に送った`, 'info');
      finishEndTurnAfterCap();
    });
  } else if (task.type === 'pick_opp_unit') {
    const oppP = G.players[task.oppPid];
    const alive = oppP.altar.filter(u => task.uids.includes(u.uid));
    if (!alive.length || task.remaining <= 0) { activeBoardTarget = null; renderAll(); processModalQueue(); return; }
    activeBoardTarget = task;
    selectedAttackerUid = null;
    selectedHandIdx = null;
    renderAll();
    showToast(`${task.title}（赤枠の相手ユニットをクリック）`, 'warn');
  }
}

// ---------------- Rendering ----------------
let selectedLobbyStarterIdx = 0;

function renderLobbyGodCards() {
  const el = document.getElementById('lobby-god-cards');
  el.innerHTML = STARTER_DECKS.map((d, i) => {
    const th = godTheme(d.god_id);
    const god = CARD_MAP[d.god_id];
    const isSel = selectedLobbyStarterIdx === i;
    return `<div data-pick-god="${i}" role="button" tabindex="0" aria-pressed="${isSel ? 'true' : 'false'}" aria-label="${d.name}を選択" class="group text-left rounded-md border cursor-pointer ${isSel ? 'border-[#c29642] bg-[#221410] ring-1 ring-[#c29642]/50' : 'border-[#4c2f25] bg-[#120b09] hover:border-[#845f4d]'} overflow-hidden transition flex flex-col">
      <div class="p-3.5 flex gap-3 items-start flex-1">
        <div class="w-11 h-11 rounded bg-[#0c0706] border border-[#5c3b2e] flex items-center justify-center shrink-0">${godSigilSvg(d.god_id, 30)}</div>
        <div class="min-w-0 flex-1 space-y-1">
          <div class="flex items-center justify-between gap-1">
            <span class="text-[10px] font-bold ${th.accent}">${th.tag}</span>
            <span class="text-[10px] font-mono text-[#b5a289] shrink-0">${isSel ? '選択中' : '50枚'}</span>
          </div>
          <div class="font-serif-jp text-sm font-bold text-[#ece0cb] leading-snug truncate">${d.name}</div>
          <p class="text-[11px] text-[#b5a289] line-clamp-2 leading-relaxed">${god.text.replace(/\n/g, ' ')}</p>
          <div class="pt-1 flex justify-end">
            <button type="button" data-god-detail="${d.god_id}" class="px-2 py-0.5 rounded bg-white/[0.06] hover:bg-white/[0.14] border border-[#5c3b2e] text-[10px] font-semibold text-[#ece0cb] transition">詳細</button>
          </div>
        </div>
      </div>
    </div>`;
  }).join('');
  el.querySelectorAll('[data-god-detail]').forEach(btn => btn.addEventListener('click', (e) => {
    e.stopPropagation();
    showFloatingInspector(btn.dataset.godDetail, null, e.clientX || 0, true);
  }));
  el.querySelectorAll('[data-pick-god]').forEach(card => {
    const pick = () => {
      const idx = Number(card.dataset.pickGod);
      selectedLobbyStarterIdx = idx;
      const sel = document.getElementById('p2p-deck');
      if (sel) sel.value = `starter:${idx}`;
      renderLobbyGodCards();
      updateLobbyActiveDeckUI();
      if (conn && conn.open) {
        localReady = false;
        const myName = (document.getElementById('p2p-name')?.value || '').trim() || (netRole === 'host' ? 'ホスト' : 'ゲスト');
        sendNet({ type: 'HELLO', name: myName, deck: netRole === 'guest' ? resolveDeckSpec(sel ? sel.value : `starter:${idx}`) : null, ready: false });
        updateP2pOnlineUI();
      }
      showToast(`${STARTER_DECKS[idx].name} を使用デッキにセットしました`);
    };
    card.addEventListener('click', (e) => { if (e.target.closest('button')) return; pick(); });
    card.addEventListener('keydown', (e) => { if ((e.key === 'Enter' || e.key === ' ') && !e.target.closest('button')) { e.preventDefault(); pick(); } });
  });
}

let _lastTapKey = '', _lastTapTime = 0;
function isDoubleTap(key) {
  const now = Date.now();
  const hit = (_lastTapKey === key) && (now - _lastTapTime <= 360);
  if (hit) { _lastTapKey = ''; _lastTapTime = 0; }
  else { _lastTapKey = key; _lastTapTime = now; }
  return hit;
}

function getUnitGrantedEffects(u) {
  if (!u || !G) return [];
  const p = G.players[u.owner], opp = G.players[1 - u.owner], c = CARD_MAP[u.cid];
  if (!p || !opp || !c) return [];
  const list = [];
  const areaCid = G.area ? G.area.cid : null;
  const areaName = areaCid && CARD_MAP[areaCid] ? CARD_MAP[areaCid].name : 'エリア';

  // 魔法陣からの付与効果
  const s1031Cnt = p.magicCircles.filter(m => m === 'S1-031').length;
  if (s1031Cnt > 0) list.push({ src: `魔法陣：${CARD_MAP['S1-031']?.name || 'S1-031'}${s1031Cnt > 1 ? ` ×${s1031Cnt}` : ''}`, text: `ATK +${100 * s1031Cnt}`, tone: 'buff' });
  if (isVanillaUnit(u) && p.magicCircles.includes('S2-035')) list.push({ src: `魔法陣：${CARD_MAP['S2-035']?.name || 'S2-035'}`, text: '守護を付与', tone: 'buff' });
  if (c.name.includes('いけにえ') && p.magicCircles.includes('S2-016')) list.push({ src: `魔法陣：${CARD_MAP['S2-016']?.name || '人類の反逆'}`, text: '道連れを付与', tone: 'buff' });
  if (c.name.includes('いけにえ') && p.magicCircles.includes('S2-023')) list.push({ src: `魔法陣：${CARD_MAP['S2-023']?.name || 'S2-023'}`, text: `基礎ATKを反転（${Math.max(0, 1000 - (c.atk || 0))}）`, tone: 'info' });
  const daoModelCnt = p.magicCircles.filter(m => m === 'S2-049').length;
  if (daoModelCnt > 0) list.push({ src: `魔法陣：${CARD_MAP['S2-049']?.name || 'ダオロスの模型'}${daoModelCnt > 1 ? ` ×${daoModelCnt}` : ''}`, text: `狂気：山札から1ドロー${daoModelCnt > 1 ? `（×${daoModelCnt}重複）` : ''}`, tone: 'buff' });
  const madSculptCnt = p.magicCircles.filter(m => m === 'S2-043').length;
  if (madSculptCnt > 0) list.push({ src: `魔法陣：${CARD_MAP['S2-043']?.name || '狂気の造形'}${madSculptCnt > 1 ? ` ×${madSculptCnt}` : ''}`, text: '狂気：このカードをマナゾーンに置く', tone: 'buff' });
  if (c.name.includes('いけにえ') && p.magicCircles.includes('S2-115')) list.push({ src: `魔法陣：${CARD_MAP['S2-115']?.name || '叡智の石板'}`, text: effAtk(u) > 400 ? '貫通・リベンジを付与' : '貫通を付与', tone: 'buff' });
  if (p.rlyehBookActive && (c.name.includes('深き者ども') || c.name.includes('混血種')) && effAtk(u) > 600) list.push({ src: 'ルルイエ異本', text: '封印破壊+1・道連れを付与', tone: 'buff' });
  if (opp.magicCircles.includes('S1-009') && opp.altar.some(x => x.cid === 'S1-008') && !u.immuneAtkDown) {
    const topTarget = [...p.altar].sort((a, b) => (CARD_MAP[b.cid].atk || 0) - (CARD_MAP[a.cid].atk || 0))[0];
    if (topTarget && topTarget.uid === u.uid) list.push({ src: `相手魔法陣：${CARD_MAP['S1-009']?.name || 'イソグサ像'}`, text: 'ATK -200', tone: 'debuff' });
  }

  // エリアからの付与効果
  if (areaCid === 'S1-005' && c.name.includes('深き者ども')) list.push({ src: `エリア：${areaName}`, text: 'ATK +100', tone: 'buff' });
  if (areaCid === 'S1-029' && c.name === '[クトゥルフ信仰]深き者ども') list.push({ src: `エリア：${areaName}`, text: 'ATK +300・守護を付与', tone: 'buff' });
  if (areaCid === 'S1-065' && u.freeSummon) list.push({ src: `エリア：${areaName}`, text: '無コスト召喚により ATK +100', tone: 'buff' });
  if (areaCid === 'S1-066' && u.freeSummon && c.type === '神話生物') list.push({ src: `エリア：${areaName}`, text: '無コスト召喚により 道連れを付与', tone: 'buff' });
  if (areaCid === 'S1-057' && (c.name.includes('ツァール') || c.name.includes('ロイガー'))) list.push({ src: `エリア：${areaName}`, text: 'ATK +100・守護を付与', tone: 'buff' });
  if (G.area && G.area.owner === opp.pid && areaCid === 'S1-030' && !u.immuneAtkDown) {
    const dCnt = opp.altar.filter(x => CARD_MAP[x.cid].name.includes('深き者ども')).length;
    if (dCnt > 0) list.push({ src: `相手エリア：${areaName}`, text: `ATK -${100 * dCnt}（相手の深き者ども ${dCnt}体）`, tone: 'debuff' });
  }
  if (areaCid === 'S2-028' && G.area.owner === p.pid) {
    const bonus = p.altar.some(x => CARD_MAP[x.cid].name.includes('古のもの')) ? 200 : 100;
    list.push({ src: `エリア：${areaName}`, text: `ATK +${bonus}`, tone: 'buff' });
  }
  if (areaCid === 'S2-184' && (c.name.includes("'") || c.name.includes('ニャルラトホテプ'))) list.push({ src: `エリア：${areaName}`, text: '守護・道連れを付与', tone: 'buff' });

  // ゴッド・他ユニットからの常在効果
  if (p.godId === 'S2-003' && !isStealthed(u) && !u.immuneGodEffect) list.push({ src: 'G・ニャルラトホテプ', text: '守護を付与', tone: 'buff' });
  if (p.godId === 'S2-001' && p.seals.length === 0) list.push({ src: 'G・ダオロス（全解放）', text: '狂気：相手のゴッドの封印を1枚外す（1T1回）', tone: 'buff' });
  if (opp.godId === 'S1-001' && !u.immuneAtkDown && !u.immuneGodEffect) {
    if (opp.seals.length === 0) {
      list.push({ src: '相手G・クトゥルフ（全解放）', text: 'ATK -200（下限0）', tone: 'debuff' });
    } else {
      const isBoosted = opp.altar.some(x => x.cid === 'S1-018') && areaCid === 'S1-005';
      list.push({ src: '相手G・クトゥルフ', text: isBoosted ? 'ATK -400（ルルイエ＋ダゴン＆ハイドラ共鳴）' : 'ATK -200（下限50）', tone: 'debuff' });
    }
  }
  if (c.name.includes('深き者ども') && p.altar.some(x => x.cid === 'S1-017' && !x.stunned)) list.push({ src: 'ハイドラ', text: '守護を付与', tone: 'buff' });
  if (c.name.includes('深き者ども') && p.altar.some(x => x.cid === 'S1-018' && !x.stunned && !x.silenced)) list.push({ src: 'ダゴン＆ハイドラ', text: '恩恵を付与', tone: 'buff' });
  if (isVanillaUnit(u) && p.altar.some(x => x.cid === 'S2-030' && !x.stunned && !x.silenced) && p.magicCircles.some(m => CARD_MAP[m].name.includes('ゾン・メザマレックの水晶'))) list.push({ src: 'ゾン・メザマレック共鳴', text: '恩恵を付与', tone: 'buff' });
  const s2020Cnt = isVanillaUnit(u) ? p.altar.filter(x => x.cid === 'S2-020' && !x.stunned && !x.silenced).length : 0;
  if (s2020Cnt > 0) list.push({ src: `${CARD_MAP['S2-020']?.name || 'S2-020'}${s2020Cnt > 1 ? ` ×${s2020Cnt}` : ''}`, text: `効果なし強化：ATK +${300 * s2020Cnt}`, tone: 'buff' });
  const s2117Cnt = c.name.includes('いけにえ') ? p.altar.filter(x => x.cid === 'S2-117' && !x.stunned && !x.silenced).length : 0;
  if (s2117Cnt > 0) list.push({ src: `${CARD_MAP['S2-117']?.name || 'S2-117'}${s2117Cnt > 1 ? ` ×${s2117Cnt}` : ''}`, text: `ATK +${100 * s2117Cnt}`, tone: 'buff' });
  if (!u.immuneAtkDown) {
    const s2014Cnt = opp.altar.filter(x => x.cid === 'S2-014' && !x.stunned && !x.silenced).length;
    if (s2014Cnt > 0) list.push({ src: `相手：${CARD_MAP['S2-014']?.name || 'S2-014'}${s2014Cnt > 1 ? ` ×${s2014Cnt}` : ''}`, text: `ATK -${50 * s2014Cnt}`, tone: 'debuff' });
    const s2172Cnt = opp.altar.filter(x => x.cid === 'S2-172' && !x.stunned && !x.silenced).length;
    if (s2172Cnt > 0) list.push({ src: `相手：${CARD_MAP['S2-172']?.name || 'S2-172'}${s2172Cnt > 1 ? ` ×${s2172Cnt}` : ''}`, text: `ATK -${100 * s2172Cnt}`, tone: 'debuff' });
  }

  // 個別付与フラグ・状態
  if (u.atkMod) list.push({ src: '永続ATK補正', text: `ATK ${u.atkMod > 0 ? '+' : ''}${u.atkMod}`, tone: u.atkMod > 0 ? 'buff' : 'debuff' });
  if (u.tempAtkMod) list.push({ src: '一時ATK補正', text: `ATK ${u.tempAtkMod > 0 ? '+' : ''}${u.tempAtkMod}`, tone: u.tempAtkMod > 0 ? 'buff' : 'debuff' });
  if (u.extraGuardian) list.push({ src: '効果付与', text: '守護', tone: 'buff' });
  if (u.extraEnkei) list.push({ src: '効果付与', text: '恩恵', tone: 'buff' });
  if (u.extraShukufuku) list.push({ src: '効果付与', text: '祝福', tone: 'buff' });
  if (u.extraDeathlink) list.push({ src: '効果付与', text: '道連れ', tone: 'buff' });
  if (u.extraDuo) list.push({ src: '効果付与', text: 'デュオ', tone: 'buff' });
  if (u.extraPierce) list.push({ src: '効果付与', text: '貫通', tone: 'buff' });
  if (u.immuneGodEffect) list.push({ src: '効果付与', text: '免疫：ゴッド効果', tone: 'buff' });
  if (u.indestructibleUntilTurn && G.turn <= u.indestructibleUntilTurn) list.push({ src: '効果付与', text: '破壊耐性（破壊されない）', tone: 'buff' });
  if (u.stunned) list.push({ src: '状態異常', text: (u.stunLockedByUids && u.stunLockedByUids.length && !u.stunFreePermanent) ? '硬直（攻撃・能力不可・ガタノソアが場を離れると解除）' : '硬直（永続：攻撃・能力不可・ターン経過で解除されない）', tone: 'debuff' });
  if (isLanternLocked(u)) list.push({ src: '南瓜のランタン', text: '守護・攻撃・能力不可（次の自ターンまで）', tone: 'debuff' });
  if (p.onlyFreeAttackTurn === G.turn && !u.freeSummon) list.push({ src: '[狂気呼ぶ蠢き]ツァトゥグアの落とし子', text: 'このターン攻撃・封印外し不可（通常召喚）', tone: 'debuff' });
  if (u.immuneOwnBuff) list.push({ src: '固有特性', text: '免疫：自身の効果によるバフ／全ゴッド効果免疫', tone: 'info' });
  if (hasAttackShield(u)) list.push({ src: '[祖を求めて]ゾン・メザマレック', text: '次に受ける攻撃を無効化', tone: 'buff' });
  if (ignoresKago(u)) list.push({ src: '免疫：加護', text: '加護の身代わりを無視して攻撃', tone: 'buff' });
  if (isSealBreakBlocked()) list.push({ src: "チクタクマン'", text: 'このターンお互いに封印を外せない', tone: 'debuff' });
  if (u.cid === 'S2-179' && opp.altar.filter(hasAtkMod).length >= 6) list.push({ src: '固有能力（条件達成）', text: '狂気：相手のATK補正あり生命系をすべて破壊', tone: 'buff' });
  if (p.altar.some(x => x !== u && x.cid === 'S2-121' && !x.silenced && !x.stunned && !isLanternLocked(x))) list.push({ src: '[食用人間]いけにえ', text: '破壊される際、代わりに贄へ置かれる', tone: 'buff' });
  if (u.ridingUnder) list.push({ src: 'ライド騎乗', text: `下に ${CARD_MAP[u.ridingUnder]?.name || 'ユニット'}（破壊時の身代わり・封印破壊+1）`, tone: 'info' });
  if (u.possessingUnder) list.push({ src: '憑依', text: `下に ${CARD_MAP[u.possessingUnder]?.name || '憑依カード'}（ATK-100・破壊時に乖離）`, tone: 'debuff' });
  if (u.isDetached) list.push({ src: '乖離状態', text: u.detachedTurn === G.turn ? '祝福付与（このターンはライド・封印外し不可）' : '乖離済', tone: 'info' });
  if (u.cid === 'S2-153') list.push({ src: '贄喰らい1', text: u.s2153Unlocked ? '解除済（攻撃・封印外し可）' : '未解除（攻撃・封印外し不可）', tone: u.s2153Unlocked ? 'buff' : 'debuff' });
  if (u.cid === 'S2-103') list.push({ src: '段階強化（上限1300）', text: '300:貫通 / 500:デュオ / 1000:祝福', tone: 'info' });
  if (u.freeSummon) list.push({ src: '召喚状態', text: '無コスト召喚', tone: 'info' });
  return list;
}

function inspectCard(cid, unitInst = null) {
  const c = CARD_MAP[cid]; if (!c) return;
  const vis = typeVisual(c.type);
  document.getElementById('insp-id').textContent = c.id;
  const isSilenced = !!(unitInst && unitInst.silenced);
  const eff = unitInst ? effAtk(unitInst) : null;
  const atkHtml = c.atk !== null
    ? (unitInst && eff !== c.atk
      ? `<span class="line-through text-[#b5a289] text-xs mr-1">${c.atk}</span><span class="${eff < c.atk ? 'text-[#ff9ca1]' : 'text-[#85d1b0]'} font-black text-base">${eff}</span>`
      : `<span class="text-[#ece0cb] font-black text-base">${c.atk}</span>`)
    : '<span class="text-[#b5a289]">—</span>';

  const parsed = parseCardAbilities(c.text, c.kw || []);
  const printedTags = parsed.standaloneKws.map(k => isSilenced
    ? `<span class="inline-flex opacity-45 line-through decoration-[#c74a51] decoration-2" title="効果なし状態のため無効">${abilityBadgeHtml(k, { size: 'md' })}</span>`
    : abilityBadgeHtml(k, { size: 'md' }));
  const statusTags = [];
  if (isSilenced) statusTags.push(abilityBadgeHtml('効果なし', { size: 'md' }));
  if (unitInst && unitInst.stunned) statusTags.push(abilityBadgeHtml('硬直', { size: 'md' }));
  const isMemai = !!(unitInst && unitInst.summonedThisTurn && !hasEnkei(unitInst) && !hasShukufuku(unitInst));
  if (isMemai) statusTags.push(abilityBadgeHtml('眩暈', { size: 'md' }));
  if (unitInst && unitInst.immuneGodEffect) statusTags.push(abilityBadgeHtml('免疫：ゴッド効果', { size: 'md' }));
  if (unitInst && unitInst.freeSummon) statusTags.push(abilityBadgeHtml('無コスト召喚', { size: 'md' }));
  const tags = [...statusTags, ...printedTags];

  const grantedList = unitInst ? getUnitGrantedEffects(unitInst) : [];
  const grantedHtml = grantedList.length ? `
        <div class="space-y-1">
          <div class="text-[9px] font-bold tracking-wider text-[#85d1b0] uppercase">付与効果（${grantedList.length}）</div>
          <div class="rounded bg-[#14211b] border border-[#4d8570]/60 p-2 space-y-1.5">
            ${grantedList.map(g => {
              const toneCls = g.tone === 'debuff' ? 'text-[#f0959a] border-[#9e2b33]/70 bg-[#2e1013]' : (g.tone === 'buff' ? 'text-[#d6eee4] border-[#4d8570]/50 bg-[#4f8f75]/10' : 'text-[#d6c6af] border-[#5c3b2e] bg-white/[0.04]');
              return `<div class="rounded px-2 py-1 border ${toneCls} text-[10px] leading-snug"><div class="text-[9px] opacity-80 font-bold">${g.src}</div><div class="font-semibold">${g.text}</div></div>`;
            }).join('')}
          </div>
        </div>` : '';

  const glossaryKeys = [...new Set([...parsed.standaloneKws, ...(c.kw || []), ...(isSilenced ? ['効果なし'] : []), ...(isMemai ? ['眩暈'] : []), ...(unitInst && unitInst.immuneGodEffect ? ['免疫：ゴッド効果'] : [])])].filter(k => KEYWORD_GLOSSARY[k]);
  const glossaryHtml = glossaryKeys.map(k => `
    <div class="flex items-start gap-2 pt-1.5 first:pt-0">
      <span class="shrink-0 mt-0.5">${abilityBadgeHtml(k, { size: 'sm' })}</span>
      <span class="text-[10px] text-[#d6c6af] leading-snug">${KEYWORD_GLOSSARY[k]}</span>
    </div>`).join('');

  const bodyEntriesHtml = renderAbilityEntriesHtml(parsed.entries, false);
  const inspHtml = `
    <div class="rounded-md border border-[#5c3b2e] bg-[#120b09] overflow-hidden">
      <div class="p-3 space-y-2.5">
        <div class="flex items-start gap-2.5">
          ${c.is_god ? `<div class="w-10 h-10 rounded-lg bg-[#17100d] border border-[#5c3b2e] flex items-center justify-center shrink-0">${godSigilSvg(c.id, 28)}</div>`
            : `<span class="cost-crest shrink-0 mt-0.5">${c.cost ?? '-'}</span>`}
          <div class="min-w-0 flex-1">
            <div class="font-serif-jp font-bold text-sm text-[#ece0cb] leading-snug">${c.name}</div>
            <div class="mt-1 flex flex-wrap items-center gap-1"><span class="px-1.5 py-0.5 rounded border text-[10px] font-bold ${vis.badge}">${c.type}</span>${isSilenced ? `<span class="px-1.5 py-0.5 rounded border border-[#4d8570] bg-[#192e26] text-[10px] font-bold text-[#92c99e]">効果なし状態</span>` : ''}</div>
          </div>
        </div>
        <div class="grid grid-cols-2 gap-1.5 text-[11px]">
          <div class="rounded bg-[#17100d] border border-[#4c2f25] px-2.5 py-1.5 flex items-center justify-between">
            <span class="text-[#b5a289]">コスト</span>
            <b class="text-[#e8c476] text-sm font-mono">${c.cost ?? '—'}</b>
          </div>
          <div class="rounded bg-[#17100d] border border-[#4c2f25] px-2.5 py-1.5 flex items-center justify-between">
            <span class="text-[#b5a289]">ATK</span>
            <span class="font-mono">${atkHtml}</span>
          </div>
        </div>
        ${tags.length ? `<div class="space-y-1">
          <div class="text-[9px] font-bold tracking-wider text-[#b5a289] uppercase">キーワード能力</div>
          <div class="flex flex-wrap gap-1">${tags.join('')}</div>
        </div>` : ''}
        ${bodyEntriesHtml ? `<div class="space-y-1">
          <div class="text-[9px] font-bold tracking-wider ${isSilenced ? 'text-[#f0959a]' : 'text-[#b5a289]'} uppercase">${isSilenced ? '効果テキスト（効果なしにより無効）' : '効果テキスト'}</div>
          <div class="rounded bg-[#120b09] border ${isSilenced ? 'border-[#9e2b33]/70 opacity-55 line-through decoration-[#c74a51]' : 'border-[#4c2f25]'} p-2.5 space-y-2">${bodyEntriesHtml}</div>
        </div>` : (!tags.length ? `<div class="rounded bg-[#120b09] border border-[#4c2f25] p-2 text-[11px] text-[#b5a289]">（能力なし）</div>` : '')}
        ${grantedHtml}
        ${glossaryHtml ? `<div class="pt-2 border-t border-[#4c2f25] space-y-1.5">
          <div class="text-[9px] font-bold tracking-wider text-[#b5a289] uppercase">キーワード解説</div>
          <div class="space-y-1.5 divide-y divide-white/[0.05]">${glossaryHtml}</div>
        </div>` : ''}
        ${c.flavor ? `<div class="rounded bg-[#120b09] border-l-2 border-[#c29642]/60 px-2.5 py-2 text-[11px] font-serif-jp italic text-[#d6c6af] leading-relaxed">「${c.flavor.replace(/^「|」$/g, '')}」</div>` : ''}
        ${c.note ? `<div class="rounded bg-[#192e26] border border-[#4d8570]/60 p-2 text-[10px] text-[#d6eee4]"><b class="text-[#85d1b0]">バランス調整</b><div class="mt-0.5 text-[#d6eee4]">${c.note}</div></div>` : ''}
      </div>
    </div>
  `;
  document.getElementById('inspector-body').innerHTML = inspHtml;
  
}

function showFloatingInspector(cid, unitObj = null, anchorX = 0, pin = false) {
  inspectCard(cid, unitObj);
  pinnedInspect = pin;
  const box = document.getElementById('floating-inspector');
  if (!box) return;
  document.getElementById('fi-pin-label').textContent = pin ? 'カード詳細（スクロール可・外クリック/Escで閉）' : 'カード詳細（右クリックで固定・スクロール）';
  box.classList.toggle('pointer-events-auto', pin);
  box.classList.toggle('pointer-events-none', !pin);
  document.getElementById('btn-close-inspector')?.classList.toggle('hidden', !pin);
  if (window.innerWidth < 640) {
    box.style.left = '8px'; box.style.right = '8px'; box.style.width = 'auto';
  } else if (anchorX > window.innerWidth * 0.5) {
    box.style.left = '16px'; box.style.right = 'auto'; box.style.width = '312px';
  } else {
    box.style.right = '16px'; box.style.left = 'auto'; box.style.width = '312px';
  }
  box.classList.remove('hidden');
  const bodyEl = document.getElementById('inspector-body');
  if (bodyEl) bodyEl.scrollTop = 0;
}
function hideFloatingInspector(force = false) {
  clearTimeout(hoverInspTimer);
  if (pinnedInspect && !force) return;
  pinnedInspect = false;
  const box = document.getElementById('floating-inspector');
  if (box) {
    box.classList.add('hidden', 'pointer-events-none');
    box.classList.remove('pointer-events-auto');
  }
}
function bindDetailEvents(el, cid, unitObj = null) {
  el.addEventListener('mouseenter', (e) => {
    if (pinnedInspect || !document.getElementById('chk-hover-inspect')?.checked) return;
    const x = e.clientX;
    clearTimeout(hoverInspTimer);
    hoverInspTimer = setTimeout(() => showFloatingInspector(cid, unitObj, x, false), 260);
  });
  el.addEventListener('mouseleave', () => {
    clearTimeout(hoverInspTimer);
    if (!pinnedInspect) hideFloatingInspector(false);
  });
  el.addEventListener('contextmenu', (e) => {
    e.preventDefault();
    showFloatingInspector(cid, unitObj, e.clientX, true);
  });
  el.addEventListener('dblclick', (e) => {
    e.stopPropagation();
    showFloatingInspector(cid, unitObj, e.clientX, true);
  });
}

function renderUnitCard(u, isMine) {
  const c = CARD_MAP[u.cid], atk = effAtk(u);
  const canAtk = isMine && isMyControl() && !activeBoardTarget && canAttackAny(u);
  const isSel = selectedAttackerUid === u.uid;
  const opp = G.players[1 - G.perspective];
  const selAtt = selectedAttackerUid !== null ? G.players[G.perspective].altar.find(x => x.uid === selectedAttackerUid) : null;
  const isAtkTarget = !isMine && selAtt !== null && canUnitAttackTarget(selAtt, u, opp);
  const isEffTarget = !isMine && activeBoardTarget !== null && activeBoardTarget.oppPid === opp.pid && activeBoardTarget.uids.includes(u.uid);
  const isValidTarget = isAtkTarget || isEffTarget;
  const isDim = isMine && !canAtk && !isSel;
  const guardOn = isGuardian(u);
  const auraCls = [
    guardOn ? 'card-guardian' : '',
    u.immuneGodEffect ? 'card-ward' : '',
    u.stunned ? 'card-stunned' : '',
    isDeathlink(u) ? 'card-deathlink' : '',
    hasPierce(u) ? 'card-pierce' : '',
    isStealthed(u) ? 'card-stealth' : '',
    hasKago(u) ? 'card-kago' : ''
  ].filter(Boolean).join(' ');
  const stateCls = isSel ? 'card-selected' : isValidTarget ? 'card-target' : canAtk ? 'card-attackable' : isDim ? 'is-dim' : '';

  const kws = [];
  if (u.stunned) kws.push('硬直');
  if (guardOn) kws.push('守護');
  if (u.silenced) kws.push('効果なし');
  if (hasEnkei(u) && u.summonedThisTurn) kws.push('恩恵');
  else if (hasShukufuku(u) && u.summonedThisTurn) kws.push('祝福');
  if (isDeathlink(u)) kws.push('道連れ');
  if (hasPierce(u)) kws.push('貫通');
  if (u.immuneGodEffect) kws.push('神免疫');
  if (hasRevenge(u)) kws.push('リベンジ');
  if (isStealthed(u)) kws.push('隠匿');
  if (hasKago(u)) kws.push('加護');
  if (u.ridingUnder || isRideHost(u)) kws.push('ライド');
  if (sealPower(u) >= 2) kws.push(`封印${sealPower(u)}`);
  if (!u.stunned && u.summonedThisTurn && !hasEnkei(u) && !hasShukufuku(u)) kws.push('眩暈');
  else if (!u.stunned && u.attacked) kws.push('行動済');
  if (kws.length < 2) {
    for (const tr of extractCardTriggerTags(c)) {
      if (tr !== '登場時' && !kws.includes(tr)) { kws.push(tr); if (kws.length >= 2) break; }
    }
  }

  const wm = primaryCardWatermark(c, u);
  const crestRail = renderCardCrestRail(kws);
  const kwHtml = kws.slice(0, 2).map(k => abilityBadgeHtml(k, { size: 'sm' })).join('');
  const atkColor = atk < (c.atk || 0) ? 'text-[#ff9ca1]' : (atk > (c.atk || 0) ? 'text-[#85d1b0]' : 'text-[#f3e8d4]');

  const ariaLabel = `${isMine ? '自分' : '相手'} ${c.name} コスト${c.cost ?? '-'} ATK${atk}${kws.length ? ' ' + kws.slice(0, 3).join('・') : ''}`.replace(/"/g, '&quot;');
  return `<div data-unit-uid="${u.uid}" data-unit-mine="${isMine ? '1' : '0'}" role="button" tabindex="0" aria-label="${ariaLabel}" class="tcg-card ${auraCls} ${stateCls}">
    <div class="card-wm" style="color:${wm.color};">${wm.svg}</div>
    ${crestRail}
    <div class="card-content flex items-start justify-between gap-1">
      <span class="cost-crest shrink-0">${c.cost ?? '-'}</span>
      <span class="inline-flex items-center gap-0.5 text-[9px] font-bold text-[#4a3527] truncate">${typeIconSvg(c.type, 10)}<span>${c.type}</span></span>
    </div>
    <div class="card-content my-auto py-0.5 min-w-0">
      <div class="font-serif-jp text-[11px] font-bold text-[#1b120e] leading-tight line-clamp-2">${c.name}</div>
      ${u.stunned ? `<div class="mt-0.5 px-1.5 py-0.5 rounded bg-[#63161b] border border-[#c74a51] text-[8.5px] font-extrabold text-[#fcebe8] text-center tracking-wider">硬直中（行動不可）</div>` : ''}
      ${u.ridingUnder ? `<div class="mt-0.5 px-1.5 py-0.5 rounded bg-[#192e26] border border-[#4d8570] text-[8.5px] font-bold text-[#d6eee4] truncate" title="ライド身代わり：${CARD_MAP[u.ridingUnder]?.name || ''}">騎乗: ${CARD_MAP[u.ridingUnder]?.name || ''}</div>` : ''}
      ${u.possessingUnder ? `<div class="mt-0.5 px-1.5 py-0.5 rounded bg-[#331c29] border border-[#8a546d] text-[8.5px] font-bold text-[#f0dce6] truncate" title="憑依：${CARD_MAP[u.possessingUnder]?.name || ''}">憑依: ${CARD_MAP[u.possessingUnder]?.name || ''}</div>` : ''}
      ${u.isDetached ? `<div class="mt-0.5 px-1.5 py-0.5 rounded bg-[#221f33] border border-[#6b618c] text-[8.5px] font-bold text-[#dcd9ed] truncate">乖離</div>` : ''}
      ${kwHtml ? `<div class="flex flex-wrap gap-0.5 mt-1">${kwHtml}</div>` : ''}
    </div>
    <div class="card-content flex items-end justify-between gap-1">
      <span class="text-[9px] num text-[#4a3527] whitespace-nowrap">${u.cid}</span>
      <span class="atk-plate ${atkColor} shrink-0">${swordIconSvg(11)}<span>${atk}</span></span>
    </div>
  </div>`;
}

function renderMagicCircleCard(cid, isMine, idx) {
  const c = CARD_MAP[cid];
  if (!c) return '';
  const wm = primaryCardWatermark(c, null);
  const ariaLabel = `${isMine ? '自分' : '相手'} 魔法陣 ${c.name} コスト${c.cost ?? '-'}`.replace(/"/g, '&quot;');
  return `<div data-mc-cid="${cid}" data-mc-mine="${isMine ? '1' : '0'}" data-mc-idx="${idx}" role="button" tabindex="0" aria-label="${ariaLabel}" class="tcg-card tcg-card-mc cursor-pointer">
    <div class="card-wm" style="color:${wm.color};">${wm.svg}</div>
    <div class="card-content flex items-start justify-between gap-1">
      <span class="cost-crest shrink-0">${c.cost ?? '-'}</span>
      <span class="inline-flex items-center gap-0.5 text-[9px] font-bold text-[#e3bcd1] truncate">${typeIconSvg('魔法陣', 10)}<span>魔法陣</span></span>
    </div>
    <div class="card-content my-auto py-0.5">
      <div class="font-serif-jp text-[11px] font-bold text-[#f2e5d2] leading-snug line-clamp-2">${c.name}</div>
      <div class="flex flex-wrap gap-1 mt-1"><span class="px-1.5 py-0.5 rounded bg-[#331c29] border border-[#8a546d] text-[9px] font-bold text-[#f0dce6]">設置中</span></div>
    </div>
    <div class="card-content flex items-end justify-between gap-1">
      <span class="text-[9px] num text-[#d4b4c0]">${cid}</span>
      <span class="px-1.5 py-0.5 rounded bg-[#331c29] border border-[#8a546d] text-[9px] font-bold text-[#f0dce6]">常駐</span>
    </div>
  </div>`;
}

function emptyAltarHtml(label) {
  return `<div class="px-6 py-4 rounded border border-dashed border-[#4c2f25] text-[11px] text-[#b5a289] font-serif-jp">${label}</div>`;
}

function renderAll() {
  if (!G) return;
  const me = G.players[G.perspective], opp = G.players[1 - G.perspective], myTurn = isMyControl();

  document.getElementById('mode-badge').textContent = G.mode === 'online' ? `オンライン · ${currentRoomId}` : 'CPU練習戦';
  const trBadge = document.getElementById('test-rules-badge');
  if (trBadge) {
    const rTxt = formatRulesSummary(G.rules);
    trBadge.textContent = rTxt;
    trBadge.classList.toggle('hidden', !rTxt);
  }
  document.getElementById('turn-badge').textContent = `TURN ${G.turn}`;
  document.getElementById('btn-end-turn').disabled = !myTurn || !!activeBoardTarget;
  const coinBtn = document.getElementById('btn-p2-coin');
  if (coinBtn) coinBtn.classList.toggle('hidden', !(me.coinAvail && G.rules && G.rules.p2Coin && myTurn && !activeBoardTarget && G.winner === null));

  const promptEl = document.getElementById('center-prompt');
  const cancelBtn = document.getElementById('btn-cancel-action');
  const targetBanner = document.getElementById('board-target-banner');
  if (targetBanner) {
    if (activeBoardTarget) {
      const remNote = activeBoardTarget.remaining > 1 ? `（あと${activeBoardTarget.remaining}体）` : '';
      targetBanner.textContent = `${activeBoardTarget.title}${remNote} — 赤枠の相手ユニットをクリック`;
      targetBanner.classList.remove('hidden');
    } else {
      targetBanner.classList.add('hidden');
    }
  }
  if (G.winner !== null) {
    promptEl.textContent = `決着：${G.players[G.winner].label}の勝利`;
    promptEl.className = 'text-[11px] font-bold text-[#c29642] truncate';
    cancelBtn.classList.add('hidden');
  } else if (activeBoardTarget) {
    const remNote = activeBoardTarget.remaining > 1 ? `（あと${activeBoardTarget.remaining}体）` : '';
    promptEl.textContent = `${activeBoardTarget.title}${remNote} — 赤枠の相手ユニットをクリック`;
    promptEl.className = 'text-[11px] font-extrabold text-[#f0959a] truncate';
    cancelBtn.classList.add('hidden');
  } else if (G.mode === 'online' && Array.isArray(G.mulliganDone) && (!G.mulliganDone[0] || !G.mulliganDone[1])) {
    promptEl.textContent = !G.mulliganDone[G.perspective] ? '初期マリガンを選択してください…' : '相手の初期マリガン完了を待っています…';
    promptEl.className = 'text-[11px] font-bold text-[#e8c476] truncate';
    cancelBtn.classList.add('hidden');
  } else if (!myTurn) {
    promptEl.textContent = `${G.players[G.active].label}のターン待機中…`;
    promptEl.className = 'text-[11px] font-semibold text-[#b5a289] truncate';
    cancelBtn.classList.add('hidden');
  } else if (selectedAttackerUid !== null) {
    const au = me.altar.find(x => x.uid === selectedAttackerUid);
    const hasG = opp.altar.some(x => isGuardian(x));
    promptEl.textContent = hasG
      ? `${au ? CARD_MAP[au.cid].name : ''}で攻撃：赤枠の「守護」をクリック`
      : `${au ? CARD_MAP[au.cid].name : ''}で攻撃：赤枠の相手ユニット または 相手ゴッドをクリック`;
    promptEl.className = 'text-[11px] font-extrabold text-[#f0959a] truncate';
    cancelBtn.classList.remove('hidden');
  } else if (!G.matPlaced && !G.actedMain) {
    promptEl.textContent = '手札クリックで「マナに置く」または「プレイ」 ／ 右クリック・ホバーで詳細';
    promptEl.className = 'text-[11px] font-bold text-[#6bb897] truncate';
    cancelBtn.classList.add('hidden');
  } else {
    promptEl.textContent = '左クリック：プレイ・攻撃 ／ 右クリック・ホバー：カード詳細';
    promptEl.className = 'text-[11px] font-bold text-[#c29642] truncate';
    cancelBtn.classList.add('hidden');
  }

  const renderGod = (pl, prefix) => {
    const btn = document.getElementById(`${prefix}-god-card`);
    const selAtt = selectedAttackerUid !== null ? me.altar.find(x => x.uid === selectedAttackerUid) : null;
    const canHitOppGod = prefix === 'opp' && selAtt !== null && !activeBoardTarget && canAttackGodWithGuards(selAtt, opp);
    btn.className = `group text-left pr-2.5 pl-1.5 py-1 rounded border border-[#4c2f25] bg-[#17100d] transition flex items-center gap-2 min-w-0 ${pl.seals.length === 0 ? 'god-awakened' : ''} ${canHitOppGod ? 'card-target cursor-pointer' : ''}`;
    document.getElementById(`${prefix}-god-sigil`).innerHTML = godSigilSvg(pl.godId, 22);
    document.getElementById(`${prefix}-god-name`).textContent = CARD_MAP[pl.godId].name;
    document.getElementById(`${prefix}-player-label`).textContent = pl.label;
    const orderBadge = document.getElementById(`${prefix}-order-badge`);
    if (orderBadge) {
      const plFirst = pl.pid === G.firstPid;
      orderBadge.textContent = plFirst ? '先攻' : '後攻';
      orderBadge.className = plFirst
        ? 'shrink-0 px-1 py-0.5 rounded text-[9px] font-bold leading-none bg-[#3d2b10] border border-[#c29642]/70 text-[#e8c476]'
        : 'shrink-0 px-1 py-0.5 rounded text-[9px] font-bold leading-none bg-[#192e26] border border-[#4f8f75]/70 text-[#85d1b0]';
    }
    document.getElementById(`${prefix}-seals-bar`).innerHTML = Array.from({ length: 6 }, (_, i) =>
      `<span class="seal-diamond ${i < pl.seals.length ? 'seal-intact' : 'seal-broken'}" title="封印 ${i + 1}"></span>`
    ).join('');
    document.getElementById(`${prefix}-seals-text`).textContent = pl.seals.length === 0 ? '0/6 覚醒' : `${pl.seals.length}/6`;
  };
  renderGod(me, 'my'); renderGod(opp, 'opp');

  const oppSleeves = document.getElementById('opp-hand-sleeves');
  if (oppSleeves) {
    if (G.area && G.area.cid === 'S2-147') {
      oppSleeves.className = 'flex items-center gap-1 max-w-[160px] sm:max-w-[260px] overflow-x-auto scrollbar-thin';
      oppSleeves.innerHTML = opp.hand.map((cid, idx) => `<button type="button" data-opp-hand-cid="${cid}" class="shrink-0 px-1.5 py-0.5 rounded border border-[#845f4d] bg-[#1a110e] hover:border-[#c29642] text-[9px] text-[#ece0cb] whitespace-nowrap">${CARD_MAP[cid]?.name || cid}</button>`).join('');
      oppSleeves.querySelectorAll('[data-opp-hand-cid]').forEach(b => {
        bindDetailEvents(b, b.dataset.oppHandCid);
        b.addEventListener('click', (e) => { e.stopPropagation(); showFloatingInspector(b.dataset.oppHandCid, null, e.clientX, true); });
      });
    } else {
      const oppShow = Math.min(7, opp.hand.length);
      oppSleeves.className = 'flex items-center -space-x-1.5';
      oppSleeves.innerHTML = Array.from({ length: oppShow }, (_, idx) => {
        const rot = (idx - (oppShow - 1) / 2) * 2.5;
        return `<span class="sleeve-back" style="transform: rotate(${rot}deg)"></span>`;
      }).join('');
    }
  }

  const vgMe = virtualGrave(me), vgOpp = virtualGrave(opp);
  document.getElementById('opp-hand-cnt').textContent = opp.hand.length;
  document.getElementById('opp-deck-cnt').textContent = opp.deck.length;
  document.getElementById('opp-mat-cnt').textContent = `${usableManaCount(opp)}/${opp.matReady.length + opp.matTapped.length}`;
  const tunnelTag = isUndergroundTunnelActive() ? ' (地下トンネル:0扱い)' : '';
  document.getElementById('opp-grave-cnt').textContent = (vgOpp > opp.grave.length ? `${opp.grave.length}(+${vgOpp - opp.grave.length})` : opp.grave.length) + tunnelTag;
  document.getElementById('opp-exile-cnt').textContent = opp.exile.length;

  document.getElementById('my-deck-cnt').textContent = me.deck.length;
  document.getElementById('my-mat-cnt').textContent = `${usableManaCount(me)} / ${me.matReady.length + me.matTapped.length}`;
  document.getElementById('my-grave-cnt').textContent = (vgMe > me.grave.length ? `${me.grave.length}(+${vgMe - me.grave.length})` : me.grave.length) + tunnelTag;
  document.getElementById('my-exile-cnt').textContent = me.exile.length;
  document.getElementById('my-hand-cnt').textContent = me.hand.length;

  document.getElementById('btn-s070-revive').classList.toggle('hidden', !(myTurn && !activeBoardTarget && me.grave.includes('S1-070') && me.grave.filter(g => CARD_MAP[g].name.includes('無形の落とし子')).length >= 3));
  const canS021 = myTurn && !activeBoardTarget && me.altar.some(u => u.cid === 'S1-021' && !u.silenced && !u.stunned) && getS021AreaOptions(me).length > 0;
  document.getElementById('btn-s021-area')?.classList.toggle('hidden', !canS021);
  const canS2069 = myTurn && !activeBoardTarget && me.altar.some(u => u.cid === 'S2-069' && !u.silenced && !u.stunned && !isLanternLocked(u)) && me.s2069UsedTurn !== G.turn && me.hand.length > 0 && me.deck.length > 0;
  document.getElementById('btn-s2069-act')?.classList.toggle('hidden', !canS2069);
  const canS2142 = myTurn && !activeBoardTarget && me.signs.includes('S2-142') && canAffordSign(me, 'S2-142');
  document.getElementById('btn-s2142-sign')?.classList.toggle('hidden', !canS2142);
  const canNiekurai = myTurn && !activeBoardTarget && getNiekuraiOptions(me).length > 0;
  document.getElementById('btn-niekurai-act')?.classList.toggle('hidden', !canNiekurai);
  const canS009 = myTurn && !activeBoardTarget && altarSlots(me) < 6 && me.magicCircles.includes('S1-009') && me.s009UsedTurn !== G.turn && me.grave.some(g => ['神話生物','探索者'].includes(CARD_MAP[g].type) && !(CARD_MAP[g].text || '').includes('贄から出せない') && effectiveCost(me, g) <= usableManaCount(me));
  document.getElementById('btn-s009-revive')?.classList.toggle('hidden', !canS009);
  const canNyar = myTurn && !activeBoardTarget && me.godId === 'S2-003' && me.usedNyarActTurn !== G.turn;
  document.getElementById('btn-nyar-act')?.classList.toggle('hidden', !canNyar);
  const canMadness = myTurn && !activeBoardTarget && me.altar.some(u => getUnitMadnessOptions(me, u).length > 0);
  document.getElementById('btn-madness-act')?.classList.toggle('hidden', !canMadness);
  const canRideNow = myTurn && !activeBoardTarget && me.altar.some(h => isRideHost(h) && me.altar.some(r => r !== h && !r.ridingUnder && r.detachedTurn !== G.turn));
  document.getElementById('btn-ride-act')?.classList.toggle('hidden', !canRideNow);

  const renderExtras = (pl, elId) => {
    const parts = [];
    if (pl.signs.length) parts.push(`<span class="px-1.5 py-0.5 rounded bg-[#c29642]/15 border border-[#c29642]/45 text-[#e8c476]">伏せ印 ×${pl.signs.length}</span>`);
    if (pl.rituals && pl.rituals.length) parts.push(`<span class="px-1.5 py-0.5 rounded bg-[#1e262e] border border-[#5a758a] text-[#b4cde0]">儀式: ${pl.rituals.map(r => `${CARD_MAP[r.cid].name}(${r.turns}T)`).join(', ')}</span>`);
    document.getElementById(elId).innerHTML = parts.join('');
  };
  renderExtras(opp, 'opp-extras'); renderExtras(me, 'my-extras');

  const areaSlot = document.getElementById('shared-area-slot');
  if (G.area) {
    const ac = CARD_MAP[G.area.cid];
    areaSlot.innerHTML = `<button id="btn-inspect-area" class="font-serif-jp font-bold text-[#ece0cb] hover:text-[#c29642] transition">${ac.name} <span class="text-[10px] text-[#b5a289] font-sans">(${G.players[G.area.owner].label})</span></button>`;
    const ab = document.getElementById('btn-inspect-area');
    bindDetailEvents(ab, G.area.cid);
    ab.addEventListener('click', (e) => { e.stopPropagation(); showFloatingInspector(G.area.cid, null, e.clientX, true); });
  } else areaSlot.textContent = '共有エリアなし';

  const oppAltarHtml = opp.altar.map(u => renderUnitCard(u, false)).join('') + opp.magicCircles.map((cid, i) => renderMagicCircleCard(cid, false, i)).join('');
  const myAltarHtml = me.altar.map(u => renderUnitCard(u, true)).join('') + me.magicCircles.map((cid, i) => renderMagicCircleCard(cid, true, i)).join('');
  document.getElementById('opp-altar').innerHTML = oppAltarHtml || emptyAltarHtml('相手の祭壇にカードはありません');
  document.getElementById('my-altar').innerHTML = myAltarHtml || emptyAltarHtml('手札から神話生物・探索者・魔法陣を出すとここに並びます');
  document.querySelectorAll('[data-mc-cid]').forEach(el => {
    const cid = el.dataset.mcCid;
    bindDetailEvents(el, cid);
    const openMc = (x = 0) => showFloatingInspector(cid, null, x, true);
    el.addEventListener('click', (e) => { e.stopPropagation(); openMc(e.clientX); });
    el.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); openMc(0); } });
  });

  document.querySelectorAll('[data-unit-uid]').forEach(el => {
    const uid = Number(el.dataset.unitUid), isMine = el.dataset.unitMine === '1';
    const u = (isMine ? me : opp).altar.find(x => x.uid === uid);
    if (!u) return;
    bindDetailEvents(el, u.cid, u);
    const activateUnit = (clientX = 0) => {
      // 1. Board-direct effect target pick (destroy / stun / exile, including mid-CPU 解放!)
      if (!isMine && activeBoardTarget && activeBoardTarget.oppPid === opp.pid && activeBoardTarget.uids.includes(uid)) {
        const task = activeBoardTarget;
        const actorP = G.players[task.pid], oppP = G.players[task.oppPid];
        activeBoardTarget = null;
        executeOppUnitEffect(actorP, oppP, u, task.effect, task.sourceName, task.sourceUid, task.amount || 0);
        if (task.remaining > 1) {
          const nextUids = task.uids.filter(id => id !== uid);
          if (oppP.altar.some(x => nextUids.includes(x.uid))) {
            pendingModalQueue.unshift({ ...task, uids: nextUids, remaining: task.remaining - 1 });
          }
        }
        syncGameStateToPeer(); renderAll(); processModalQueue();
        return;
      }
      if (!myTurn || activeBoardTarget) {
        if (activeBoardTarget) showToast('効果対象を選択中：赤枠の相手ユニットをクリックしてください', 'warn');
        showFloatingInspector(u.cid, u, clientX, true);
        return;
      }
      if (isMine) {
        const canAtk = canAttackAny(u);
        if (!canAtk) { showToast('このユニットはこのターン攻撃できません', 'warn'); return; }
        selectedHandIdx = null;
        selectedAttackerUid = (selectedAttackerUid === uid) ? null : uid;
        renderAll();
      } else if (selectedAttackerUid !== null) {
        const au = me.altar.find(x => x.uid === selectedAttackerUid);
        if (!canUnitAttackTarget(au, u, opp)) {
          if (isStealthed(u) && !ignoresStealth(au)) showToast('「隠匿」を持つユニットは攻撃されるまで対象に選べません', 'warn');
          else if (cannotBeAttackedByUnits(u)) showToast('このユニットは他の神話生物・探索者に攻撃されません', 'warn');
          else showToast('守護を持つユニットを先に攻撃してください', 'warn');
          return;
        }
        selectedAttackerUid = null;
        if (!G.matPlaced && !G.actedMain) G.actedMain = true;
        tryAttackDeclareHook(me, au, opp, u, () => resolveBattle(me, au, opp, u));
        if (G && G.winner === null && G.forceEndTurn) { G.forceEndTurn = false; finishEndTurnAfterCap(); return; }
        syncGameStateToPeer(); renderAll(); processModalQueue();
      } else {
        showFloatingInspector(u.cid, u, clientX, true);
      }
    };
    el.addEventListener('click', (e) => { e.stopPropagation(); activateUnit(e.clientX); });
    el.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); activateUnit(0); } });
  });

  // Hand Dock with automatic overlap for 7+ cards
  const handEl = document.getElementById('my-hand');
  const overlapPx = me.hand.length >= 7 ? Math.min(48, (me.hand.length - 5) * 9) : 0;
  handEl.innerHTML = me.hand.map((cid, idx) => {
    const c = CARD_MAP[cid], chk = canPlayCard(me, cid);
    const canMana = myTurn && !G.matPlaced && !G.actedMain && !activeBoardTarget;
    const playable = myTurn && !activeBoardTarget && chk.ok;
    const sel = selectedHandIdx === idx;
    const isDim = myTurn && !playable && !canMana && !sel;
    const stateCls = sel ? 'card-selected' : (playable || canMana) ? 'card-playable' : isDim ? 'is-dim' : '';
    const handBadges = [...(c.kw || [])];
    for (const tr of extractCardTriggerTags(c)) {
      if (!handBadges.includes(tr)) handBadges.push(tr);
    }
    const kwList = c.kw || [];
    const handAura = [
      kwList.includes('守護') ? 'card-guardian' : '',
      kwList.includes('道連れ') ? 'card-deathlink' : '',
      kwList.includes('貫通') ? 'card-pierce' : '',
      kwList.includes('隠匿') ? 'card-stealth' : '',
      kwList.includes('加護') ? 'card-kago' : ''
    ].filter(Boolean).join(' ');
    const wm = primaryCardWatermark(c, null);
    const crestRail = renderCardCrestRail(kwList);
    const kwHtml = handBadges.slice(0, 2).map(k => abilityBadgeHtml(k, { size: 'sm' })).join('');
    const marginStyle = idx === 0 ? '' : `margin-left: ${overlapPx ? -overlapPx : 8}px;`;
    const handAria = `手札 ${c.name} コスト${chk.cost ?? c.cost ?? '-'}${c.atk !== null ? ' ATK' + c.atk : ''}`.replace(/"/g, '&quot;');
    const isSpell = ['呪文','エリア','印','魔法陣','儀式'].includes(c.type);
    const metaCls = isSpell ? 'text-[#d4b4a8]' : 'text-[#4a3527]';
    const nameCls = isSpell ? 'text-[#f2e5d2]' : 'text-[#1b120e]';
    return `<div style="${marginStyle} z-index: ${sel ? 45 : idx + 1};">
      <div data-hand-idx="${idx}" role="button" tabindex="0" aria-label="${handAria}" class="tcg-card hand-card ${handAura} ${isSpell ? 'is-spell' : ''} ${stateCls}">
        <div class="card-wm" style="color:${wm.color};">${wm.svg}</div>
        ${crestRail}
        <div class="card-content flex items-start justify-between gap-1">
          <span class="cost-crest shrink-0">${chk.cost ?? c.cost ?? '-'}</span>
          <span class="inline-flex items-center gap-0.5 text-[9px] font-bold ${metaCls} truncate">${typeIconSvg(c.type, 10)}<span>${c.type}</span></span>
        </div>
        <div class="card-content my-auto py-0.5">
          <div class="font-serif-jp text-[11px] font-bold ${nameCls} leading-snug line-clamp-2">${c.name}</div>
          ${kwHtml ? `<div class="flex flex-wrap gap-1 mt-1">${kwHtml}</div>` : ''}
        </div>
        <div class="card-content flex items-end justify-between gap-1">
          <span class="text-[9px] num ${metaCls} whitespace-nowrap">${cid}</span>
          ${c.atk !== null ? `<span class="atk-plate text-[#f3e8d4] shrink-0">${swordIconSvg(11)}<span>${c.atk}</span></span>` : `<span class="inline-flex items-center gap-0.5 text-[10px] font-bold text-[#e3b562] shrink-0">${typeIconSvg(c.type, 10)}<span>${c.type === '印' ? '伏せ' : '詠唱'}</span></span>`}
        </div>
      </div>
    </div>`;
  }).join('');

  handEl.querySelectorAll('[data-hand-idx]').forEach(el => {
    const idx = Number(el.dataset.handIdx), cid = me.hand[idx];
    if (!cid) return;
    bindDetailEvents(el, cid);
    const activateHand = (clientX = 0) => {
      if (!myTurn || activeBoardTarget) {
        if (activeBoardTarget) showToast('効果対象を選択中：赤枠の相手ユニットをクリックしてください', 'warn');
        showFloatingInspector(cid, null, clientX, true);
        return;
      }
      selectedAttackerUid = null;
      selectedHandIdx = (selectedHandIdx === idx) ? null : idx;
      renderAll();
    };
    el.addEventListener('click', (e) => { e.stopPropagation(); activateHand(e.clientX); });
    el.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); activateHand(0); } });
  });

  // Inline Hand Action Popover
  const pop = document.getElementById('hand-popover');
  if (myTurn && !activeBoardTarget && selectedHandIdx !== null && me.hand[selectedHandIdx]) {
    const cid = me.hand[selectedHandIdx], c = CARD_MAP[cid], chk = canPlayCard(me, cid);
    const canMana = !G.matPlaced && !G.actedMain;
    document.getElementById('pop-card-title').textContent = c.name;
    const manaBtn = document.getElementById('pop-btn-mana');
    manaBtn.classList.remove('hidden');
    manaBtn.disabled = !canMana;
    manaBtn.style.opacity = canMana ? '1' : '0.42';
    manaBtn.textContent = canMana ? 'マナに置く' : (G.matPlaced ? 'マナ配置済' : '行動後はマナ配置不可');
    const pBtn = document.getElementById('pop-btn-play');
    const sacBtn = document.getElementById('pop-btn-sacfree');
    const normalOk = chk.ok && (chk.canNormal !== false);
    pBtn.disabled = !normalOk;
    pBtn.style.opacity = normalOk ? '1' : '0.38';
    pBtn.textContent = !normalOk ? (chk.canSacFree ? `通常召喚(マナ${chk.cost}不足)` : chk.reason) : (c.type === '印' ? '裏向きで伏せる' : (chk.cost === 0 ? 'コスト0でプレイ' : `マナ${chk.cost}タップでプレイ`));
    if (sacBtn) {
      sacBtn.classList.toggle('hidden', !chk.canSacFree);
      if (chk.canSacFree) sacBtn.textContent = `落とし子${chk.sacReq}体破壊で無コスト召喚`;
    }
    const jihiBtn = document.getElementById('pop-btn-jihi');
    if (jihiBtn) {
      const jOpts = getJihiOptions(cid).filter(o => o.cost <= usableManaCount(me));
      jihiBtn.classList.toggle('hidden', jOpts.length === 0);
      if (jOpts.length > 0) jihiBtn.textContent = `慈悲発動 (${jOpts[0].cost}〜${jOpts[jOpts.length - 1].cost}マナ)`;
    }
    document.getElementById('pop-btn-mixed').classList.toggle('hidden', !(normalOk && c.type !== '印' && chk.cost > 0));
    pop.classList.remove('hidden');
  } else {
    pop.classList.add('hidden');
  }

  const logEl = document.getElementById('battle-log');
  const logHtml = G.logs.map(l => {
    const kind = l.kind || l.type || 'info';
    const msg = l.msg ?? l.text ?? '';
    const turnTag = l.turn ? `<span class="num text-[10px] opacity-70 mr-1">[T${l.turn}]</span>` : '';
    const cls = kind === 'system' ? 'text-[#c29642] font-bold pt-1.5 border-t border-[#4c2f25]'
      : kind === 'danger' ? 'text-[#f0959a] font-semibold'
      : kind === 'accent' ? 'text-[#e8c476]'
      : 'text-[#d6c6af]';
    return `<div class="${cls}">${turnTag}${msg}</div>`;
  }).join('');
  if (logEl) logEl.innerHTML = logHtml;
  const tickerEl = document.getElementById('log-ticker-text');
  if (tickerEl) tickerEl.textContent = (G.logs[0] && (G.logs[0].msg ?? G.logs[0].text)) || '対局準備完了';
}

let inMandatoryEffectModal = false;
let genericModalMandatory = false;
let genericModalPaused = false;

function modalCardOptionHtml(cid, { dataAttrs = '', cls = 'bg-[#120b09] hover:bg-[#241713] border-[#6b4535]', prefixHtml = '', metaRightHtml = '' } = {}) {
  const c = CARD_MAP[cid];
  if (!c) return '';
  const kws = (c.kw || []).map(k => abilityBadgeHtml(k, { size: 'sm' })).join('');
  const fullText = String(c.text || '').trim().replace(/ \/ /g, '\n') || '（能力なし）';
  return `<div role="button" tabindex="0" data-card-detail-cid="${cid}" ${dataAttrs} class="w-full text-left p-2.5 rounded-lg border transition cursor-pointer ${cls}">
    <div class="flex items-start justify-between gap-2">
      <div class="min-w-0 flex items-center flex-wrap gap-1.5">
        ${prefixHtml}
        <span class="font-bold text-[#ece0cb] text-xs leading-snug">${c.name}</span>
        <span class="text-[10px] text-[#b5a289] shrink-0">[${c.type}]</span>
        ${kws}
      </div>
      <div class="flex items-center gap-1.5 shrink-0">
        ${metaRightHtml}
        <button type="button" data-open-detail-cid="${cid}" class="px-2 py-0.5 rounded bg-white/[0.08] hover:bg-[#c29642] hover:text-[#120b07] border border-[#6b4535] text-[10px] font-bold text-[#ece0cb] transition shrink-0">詳細</button>
      </div>
    </div>
    <div class="mt-1.5 text-[11px] text-[#d6c6af] leading-relaxed whitespace-pre-line">${fullText}</div>
  </div>`;
}

function openGenericModal(title, bodyHtml, footerHtml = '', opts = {}) {
  const isMandatory = opts.mandatory !== undefined ? !!opts.mandatory : inMandatoryEffectModal;
  genericModalMandatory = isMandatory;
  genericModalPaused = false;
  document.getElementById('modal-generic-title').textContent = title;
  const bodyEl = document.getElementById('modal-generic-body');
  bodyEl.innerHTML = bodyHtml;
  document.getElementById('modal-generic-footer').innerHTML = footerHtml;
  document.getElementById('modal-generic').classList.remove('hidden');
  document.getElementById('modal-resume-bar')?.classList.add('hidden');
  const inDuel = G && !document.getElementById('view-duel')?.classList.contains('hidden');
  const peekBtn = document.getElementById('btn-peek-board');
  if (peekBtn) peekBtn.classList.toggle('hidden', !inDuel);
  const closeBtn = document.getElementById('btn-close-generic');
  if (closeBtn) closeBtn.title = isMandatory ? '一時非表示にして盤面を確認' : '閉じる';
  bodyEl.querySelectorAll('[data-card-detail-cid]').forEach(el => {
    const cid = el.dataset.cardDetailCid;
    bindDetailEvents(el, cid, null);
    if (el.getAttribute('role') === 'button') {
      el.addEventListener('keydown', (e) => {
        if ((e.key === 'Enter' || e.key === ' ') && !e.target.closest('[data-open-detail-cid]')) {
          e.preventDefault();
          el.click();
        }
      });
    }
  });
  bodyEl.querySelectorAll('[data-open-detail-cid]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      showFloatingInspector(btn.dataset.openDetailCid, null, e.clientX || 0, true);
    });
  });
}
function pauseGenericModal(fromCloseBtn = false) {
  const m = document.getElementById('modal-generic');
  if (!m || m.classList.contains('hidden')) return;
  genericModalPaused = true;
  m.classList.add('hidden');
  const bar = document.getElementById('modal-resume-bar');
  const lbl = document.getElementById('modal-resume-title');
  if (lbl) lbl.textContent = `一時非表示中：${document.getElementById('modal-generic-title').textContent}`;
  if (bar) bar.classList.remove('hidden');
  if (fromCloseBtn) showToast('盤面確認モードに切り替えました（下のボタンから選択に戻れます）', 'info');
}
function resumeGenericModal() {
  if (!genericModalPaused) return;
  genericModalPaused = false;
  document.getElementById('modal-resume-bar')?.classList.add('hidden');
  document.getElementById('modal-generic')?.classList.remove('hidden');
}
function closeGenericModal() {
  inMandatoryEffectModal = false;
  genericModalMandatory = false;
  genericModalPaused = false;
  hideFloatingInspector(true);
  document.getElementById('modal-generic').classList.add('hidden');
  document.getElementById('modal-resume-bar')?.classList.add('hidden');
}

function showZoneModal(title, cidList) {
  if (genericModalPaused) { showToast('効果の選択中は先に「選択画面に戻る」から処理してください', 'warn'); return; }
  const counts = {}; cidList.forEach(c => counts[c] = (counts[c] || 0) + 1);
  const hint = cidList.length ? '<p class="text-[10px] text-[#b5a289] mb-1">カードをクリックまたはホバーすると詳細を確認できます。</p>' : '';
  const rows = Object.entries(counts).map(([cid, cnt]) => {
    const c = CARD_MAP[cid];
    if (!c) return '';
    return `<button type="button" data-zone-cid="${cid}" class="w-full text-left p-2 rounded-lg bg-[#120b09] hover:bg-[#241612] border border-[#4c2f25] hover:border-[#c29642]/70 flex items-center justify-between gap-2 transition cursor-pointer"><div class="min-w-0"><b class="text-[#ece0cb]">${c.name}</b> <span class="text-[10px] text-[#b5a289]">[${c.type} / Cost ${c.cost ?? '-'}${c.atk !== null ? ' / ATK ' + c.atk : ''}]</span></div><div class="flex items-center gap-1.5 shrink-0"><span class="text-[10px] text-[#c29642]/80">詳細</span><span class="px-2 py-0.5 rounded bg-[#241713] text-[#e8c476] font-bold">×${cnt}</span></div></button>`;
  }).join('') || '<p class="text-[#b5a289]">カードはありません。</p>';
  openGenericModal(`${title}（計${cidList.length}枚）`, hint + rows, '', { mandatory: false });
  document.querySelectorAll('[data-zone-cid]').forEach(btn => {
    const cid = btn.dataset.zoneCid;
    bindDetailEvents(btn, cid, null);
    btn.addEventListener('click', (e) => { e.stopPropagation(); showFloatingInspector(cid, null, e.clientX, true); });
  });
}

function cardMaxCopies(cid) {
  const c = CARD_MAP[cid];
  return (c && c.deck_rules && c.deck_rules.max_copies) ? c.deck_rules.max_copies : 4;
}
const BUILDER_TYPE_ORDER = { '神話生物': 0, '探索者': 1, '呪文': 2, '魔法陣': 3, 'エリア': 4, '儀式': 5, '印': 6, 'ゴッド': 7 };
const BUILDER_TYPE_DOT = { '神話生物': '#7bc4a5', '探索者': '#e0b760', '呪文': '#e36d73', '魔法陣': '#c48da8', 'エリア': '#a3bed4', '儀式': '#d4a957', '印': '#f0959a' };
function getFilteredBuilderCards() {
  const q = (document.getElementById('db-search')?.value || '').trim().toLowerCase();
  const tp = document.getElementById('db-type')?.value || 'ALL';
  const cf = document.getElementById('db-cost')?.value || 'ALL';
  const sf = document.getElementById('db-set')?.value || 'ALL';
  const kf = document.getElementById('db-kw')?.value || 'ALL';
  const sortMode = document.getElementById('db-sort')?.value || 'cost_asc';
  const counts = Object.fromEntries(customDeck.cards);
  const filtered = ALL_CARDS.filter(c => {
    if (sf !== 'ALL' && (c.set || 'S1') !== sf) return false;
    if (tp !== 'ALL' && c.type !== tp) return false;
    if (builderFilterUsableOnly && tp !== 'ゴッド' && (c.is_god || isForbiddenByGod(c.id, customDeck.god_id))) return false;
    if (builderFilterInDeckOnly && (counts[c.id] || 0) <= 0) return false;
    const nc = typeof c.cost === 'number' ? c.cost : null;
    if (cf === '0-2' && (nc === null || nc > 2)) return false;
    if (cf === '3-4' && (nc === null || nc < 3 || nc > 4)) return false;
    if (cf === '5-6' && (nc === null || nc < 5 || nc > 6)) return false;
    if (cf === '7+' && (nc === null || nc < 7)) return false;
    if (kf !== 'ALL') {
      const kwArr = c.kw || [];
      if (!kwArr.includes(kf) && !(c.text || '').includes(kf)) return false;
    }
    if (q && !(c.name.toLowerCase().includes(q) || (c.text || '').toLowerCase().includes(q) || (c.kw || []).join(' ').toLowerCase().includes(q))) return false;
    return true;
  });
  if (sortMode === 'cost_asc') {
    filtered.sort((a, b) => (a.cost ?? 99) - (b.cost ?? 99) || ((BUILDER_TYPE_ORDER[a.type] ?? 9) - (BUILDER_TYPE_ORDER[b.type] ?? 9)) || a.id.localeCompare(b.id));
  } else if (sortMode === 'cost_desc') {
    filtered.sort((a, b) => (b.cost ?? -1) - (a.cost ?? -1) || a.id.localeCompare(b.id));
  } else if (sortMode === 'atk_desc') {
    filtered.sort((a, b) => (b.atk ?? -1) - (a.atk ?? -1) || (a.cost ?? 99) - (b.cost ?? 99) || a.id.localeCompare(b.id));
  } else if (sortMode === 'count_desc') {
    filtered.sort((a, b) => (counts[b.id] || 0) - (counts[a.id] || 0) || (a.cost ?? 99) - (b.cost ?? 99) || a.id.localeCompare(b.id));
  }
  return filtered;
}
function resetBuilderFilters() {
  const sEl = document.getElementById('db-search'); if (sEl) sEl.value = '';
  const tEl = document.getElementById('db-type'); if (tEl) tEl.value = 'ALL';
  const sfEl = document.getElementById('db-set'); if (sfEl) sfEl.value = 'ALL';
  const cfEl = document.getElementById('db-cost'); if (cfEl) cfEl.value = 'ALL';
  const kfEl = document.getElementById('db-kw'); if (kfEl) kfEl.value = 'ALL';
  const soEl = document.getElementById('db-sort'); if (soEl) soEl.value = 'cost_asc';
  builderFilterUsableOnly = true;
  builderFilterInDeckOnly = false;
  syncBuilderFilterPillUI();
  renderBuilderCatalog();
}
function syncBuilderFilterPillUI() {
  const usableBtn = document.getElementById('btn-filter-usable');
  if (usableBtn) {
    usableBtn.setAttribute('aria-pressed', builderFilterUsableOnly ? 'true' : 'false');
    usableBtn.classList.toggle('is-active', builderFilterUsableOnly);
  }
  const inDeckBtn = document.getElementById('btn-filter-indeck');
  if (inDeckBtn) {
    inDeckBtn.setAttribute('aria-pressed', builderFilterInDeckOnly ? 'true' : 'false');
    inDeckBtn.classList.toggle('is-active', builderFilterInDeckOnly);
  }
  const q = (document.getElementById('db-search')?.value || '').trim();
  const clearBtn = document.getElementById('btn-db-search-clear');
  if (clearBtn) clearBtn.classList.toggle('hidden', q.length === 0);
  const hasFilter = q.length > 0
    || (document.getElementById('db-type')?.value || 'ALL') !== 'ALL'
    || (document.getElementById('db-set')?.value || 'ALL') !== 'ALL'
    || (document.getElementById('db-cost')?.value || 'ALL') !== 'ALL'
    || (document.getElementById('db-kw')?.value || 'ALL') !== 'ALL'
    || !builderFilterUsableOnly
    || builderFilterInDeckOnly;
  const resetBtn = document.getElementById('btn-db-reset-filters');
  if (resetBtn) resetBtn.classList.toggle('hidden', !hasFilter);
}
function renderBuilderCatalog() {
  const gridEl = document.getElementById('db-grid');
  if (!gridEl) return;
  const prevScroll = gridEl.scrollTop;
  syncBuilderFilterPillUI();
  const filtered = getFilteredBuilderCards();
  const cntEl = document.getElementById('db-count');
  if (cntEl) cntEl.textContent = `${filtered.length}件`;
  const counts = Object.fromEntries(customDeck.cards);
  if (!filtered.length) {
    gridEl.innerHTML = `<div class="col-span-full surface-inset rounded-xl p-8 text-center space-y-2">
      <div class="text-xs font-bold text-[#ece0cb]">条件に一致するカードがありません</div>
      <p class="text-[11px] text-[#b5a289]">検索語やフィルタ条件を緩めてお試しください。</p>
      <button id="btn-empty-reset-filters" type="button" class="px-3 py-1.5 rounded-lg bg-[#c29642]/20 hover:bg-[#c29642]/30 border border-[#c29642]/60 text-[11px] font-bold text-[#f7e6bd] transition">フィルタをリセット</button>
    </div>`;
    document.getElementById('btn-empty-reset-filters')?.addEventListener('click', resetBuilderFilters);
    return;
  }
  gridEl.innerHTML = filtered.map(c => {
    const cnt = counts[c.id] || 0, vis = typeVisual(c.type);
    const maxC = cardMaxCopies(c.id);
    const maxLabel = maxC >= 50 ? '∞' : String(maxC);
    const quickLabel = (cnt >= maxC && maxC < 50) ? '0枚' : (maxC >= 50 ? '+4' : `${maxC}枚`);
    const parsed = parseCardAbilities(c.text, c.kw || []);
    const kwRow = parsed.standaloneKws.length
      ? `<div class="flex flex-wrap gap-1">${parsed.standaloneKws.map(k => abilityBadgeHtml(k, { size: 'sm' })).join('')}</div>`
      : '';
    const bodyHtml = parsed.entries.length
      ? `<div class="bg-[#120b09] border border-[#4c2f25] rounded px-2 py-1.5 flex-1 space-y-1.5">${renderAbilityEntriesHtml(parsed.entries, true)}</div>`
      : `<div class="flex-1 flex items-center text-[10px] text-[#b5a289] px-1">${parsed.standaloneKws.length ? 'キーワード能力のみ' : '（能力なし）'}</div>`;
    const wm = primaryCardWatermark(c, null);
    const bAria = `${c.name} ${c.type} コスト${c.cost ?? 'G'}${c.atk !== null ? ' ATK' + c.atk : ''}`.replace(/"/g, '&quot;');
    const safeName = escHtml(c.name);
    return `<div data-builder-cid="${c.id}" role="button" tabindex="0" aria-label="${bAria}の詳細を表示" class="builder-card${cnt > 0 ? ' is-in-deck' : ''}">
      <div class="card-wm card-wm-builder" style="color:${wm.color};">${wm.svg}</div>
      <div class="card-content p-2.5 flex-1 flex flex-col gap-2">
        <div class="flex items-start gap-2">
          <span class="cost-crest shrink-0">${c.cost ?? 'G'}</span>
          <div class="min-w-0 flex-1">
            <div class="font-bold text-xs text-[#ece0cb] leading-snug line-clamp-2">${safeName}</div>
            <div class="flex items-center gap-1.5 mt-1 flex-wrap">
              <span class="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[9px] font-bold border ${vis.badge}">${typeIconSvg(c.type, 10)}<span>${c.type}</span></span>
              ${c.atk !== null ? `<span class="inline-flex items-center gap-0.5 text-[10px] font-mono text-[#d6c6af]">${swordIconSvg(10)}<b class="text-[#ece0cb] font-bold">${c.atk}</b></span>` : ''}
              ${c.set === 'RE1' ? '<span class="px-1.5 py-0.5 rounded bg-[#1c2630] text-[#b4cde0] border border-[#4a6275] text-[9px] font-bold tracking-wider">RE1</span>' : ''}${c.note && c.set !== 'RE1' ? '<span class="px-1 py-0.5 rounded bg-[#192e26] text-[#85d1b0] border border-[#4d8570]/60 text-[9px] font-bold">調整済</span>' : ''}
            </div>
          </div>
        </div>
        ${kwRow}
        ${bodyHtml}
        <div class="flex items-center justify-between gap-1 pt-1.5 border-t border-[#4c2f25]">
          ${c.is_god ? `<button type="button" data-set-god="${c.id}" class="w-full py-1 rounded bg-[#c29642]/15 hover:bg-[#c29642]/25 border border-[#c29642]/40 text-[11px] font-bold text-[#e8c476] transition">ゴッドに設定</button>`
          : (isForbiddenByGod(c.id, customDeck.god_id) ? `<span class="text-[10px] font-bold text-[#f0959a]">ゴッド同名不可</span><span class="text-[10px] text-[#b5a289] tabular-nums">${cnt}/0</span>`
            : `<span class="text-[11px] text-[#b5a289] tabular-nums">投入 <b data-card-cnt="${c.id}" class="text-[#ece0cb]">${cnt}</b>/${maxLabel}</span><div class="flex gap-1"><button type="button" data-dec="${c.id}" ${cnt <= 0 ? 'disabled' : ''} aria-label="${safeName}を1枚減らす" class="w-6 h-6 rounded bg-white/[0.06] hover:bg-white/[0.12] disabled:opacity-30 border border-[#5c3b2e] text-xs font-bold text-[#ece0cb] transition">-</button><button type="button" data-inc="${c.id}" ${cnt >= maxC ? 'disabled' : ''} aria-label="${safeName}を1枚追加" class="w-6 h-6 rounded bg-[#192e26] hover:bg-[#234d3e] disabled:opacity-30 border border-[#4f8f75] text-xs font-bold text-[#d6eee4] transition">+</button><button type="button" data-max="${c.id}" aria-label="${safeName}の枚数を一括調整" class="h-6 px-1.5 rounded bg-[#1c1310] hover:bg-[#2c1f1a] border border-[#6b4535] text-[10px] font-bold text-[#e8c476] transition tabular-nums">${quickLabel}</button></div>`)}
        </div>
      </div>
    </div>`;
  }).join('');

  gridEl.querySelectorAll('[data-builder-cid]').forEach(cardEl => {
    const cid = cardEl.dataset.builderCid;
    bindDetailEvents(cardEl, cid);
    cardEl.addEventListener('click', (e) => {
      if (e.target.closest('button')) return;
      if (e.shiftKey) { changeDeckCard(cid, 1); return; }
      showFloatingInspector(cid, null, e.clientX, true);
    });
    cardEl.addEventListener('contextmenu', (e) => {
      const c = CARD_MAP[cid];
      if (!c || c.is_god || isForbiddenByGod(cid, customDeck.god_id)) return;
      const curCnt = (customDeck.cards.find(([id]) => id === cid) || [null, 0])[1];
      if (curCnt > 0) {
        e.preventDefault();
        changeDeckCard(cid, -1);
      }
    });
    cardEl.addEventListener('keydown', (e) => {
      if ((e.key === 'Enter' || e.key === ' ') && !e.target.closest('button')) {
        e.preventDefault();
        showFloatingInspector(cid, null, 0, true);
      }
    });
  });
  gridEl.querySelectorAll('[data-inc]').forEach(b => b.addEventListener('click', (e) => { e.stopPropagation(); changeDeckCard(b.dataset.inc, 1); }));
  gridEl.querySelectorAll('[data-dec]').forEach(b => b.addEventListener('click', (e) => { e.stopPropagation(); changeDeckCard(b.dataset.dec, -1); }));
  gridEl.querySelectorAll('[data-max]').forEach(b => b.addEventListener('click', (e) => { e.stopPropagation(); toggleMaxDeckCard(b.dataset.max); }));
  gridEl.querySelectorAll('[data-set-god]').forEach(b => b.addEventListener('click', (e) => { e.stopPropagation(); setBuilderGod(b.dataset.setGod); }));
  gridEl.scrollTop = prevScroll;
}
function syncBuilderCatalogCard(cid) {
  const cardEl = document.querySelector(`.builder-card[data-builder-cid="${cid}"]`);
  if (!cardEl) return;
  const entry = customDeck.cards.find(([id]) => id === cid);
  const cnt = entry ? entry[1] : 0;
  const maxC = cardMaxCopies(cid);
  cardEl.classList.toggle('is-in-deck', cnt > 0);
  const cntEl = cardEl.querySelector(`[data-card-cnt="${cid}"]`);
  if (cntEl) cntEl.textContent = String(cnt);
  const decBtn = cardEl.querySelector(`[data-dec="${cid}"]`);
  if (decBtn) decBtn.disabled = cnt <= 0;
  const incBtn = cardEl.querySelector(`[data-inc="${cid}"]`);
  if (incBtn) incBtn.disabled = cnt >= maxC;
  const maxBtn = cardEl.querySelector(`[data-max="${cid}"]`);
  if (maxBtn) maxBtn.textContent = (cnt >= maxC && maxC < 50) ? '0枚' : (maxC >= 50 ? '+4' : `${maxC}枚`);
}
function renderBuilderDeckPane() {
  const dnEl = document.getElementById('builder-deck-name');
  if (dnEl && document.activeElement !== dnEl) dnEl.value = customDeck.name || 'カスタムデッキ';
  const linked = getLinkedSavedDeck();
  const dirty = isBuilderDirty();
  const saveStatusEl = document.getElementById('builder-save-status');
  if (saveStatusEl) {
    if (!linked) {
      saveStatusEl.textContent = '未保存';
      saveStatusEl.className = 'shrink-0 px-1.5 py-0.5 rounded text-[10px] font-bold bg-[#1c1310] text-[#b5a289] border border-[#5c3b2e]';
    } else if (dirty) {
      saveStatusEl.textContent = '未保存の変更';
      saveStatusEl.className = 'shrink-0 px-1.5 py-0.5 rounded text-[10px] font-bold bg-[#3d2b10] text-[#e8c476] border border-[#a68036]';
    } else {
      saveStatusEl.textContent = '保存済';
      saveStatusEl.className = 'shrink-0 px-1.5 py-0.5 rounded text-[10px] font-bold bg-[#192e26] text-[#85d1b0] border border-[#4d8570]/60';
    }
  }
  const saveBtn = document.getElementById('btn-save-deck');
  if (saveBtn) saveBtn.textContent = linked ? '上書き保存' : '保存';

  setBuilderSavedTab(builderSavedPanelTab);
  renderSavedDecks();

  const godSel = document.getElementById('builder-god-select');
  if (godSel) godSel.value = customDeck.god_id;
  const godNameEl = document.getElementById('builder-god-name');
  if (godNameEl && CARD_MAP[customDeck.god_id]) godNameEl.textContent = CARD_MAP[customDeck.god_id].name;
  const godSigEl = document.getElementById('builder-god-sigil');
  if (godSigEl) godSigEl.innerHTML = godSigilSvg(customDeck.god_id, 24);

  const total = customDeck.cards.reduce((s, [, n]) => s + n, 0);
  const badge = document.getElementById('deck-valid-badge');
  if (badge) {
    badge.textContent = `${total} / 50 ${total === 50 ? 'OK' : ''}`;
    badge.className = total === 50
      ? 'shrink-0 px-2 py-0.5 rounded text-[11px] font-mono font-bold tabular-nums bg-[#192e26] text-[#85d1b0] border border-[#4d8570]'
      : (total > 50
        ? 'shrink-0 px-2 py-0.5 rounded text-[11px] font-mono font-bold tabular-nums bg-[#421317] text-[#f0959a] border border-[#9e2b33]'
        : 'shrink-0 px-2 py-0.5 rounded text-[11px] font-mono font-bold tabular-nums bg-[#3d2b10] text-[#e8c476] border border-[#a68036]');
  }
  const mobDeckBtn = document.getElementById('btn-bmobile-deck');
  if (mobDeckBtn) mobDeckBtn.textContent = `編成中デッキ (${total}/50)${dirty ? ' ●' : ''}`;

  // Compact cost curve + type breakdown
  const statsEl = document.getElementById('builder-stats');
  if (statsEl) {
    const buckets = [0, 0, 0, 0, 0, 0];
    const bucketLabels = ['0-1', '2', '3', '4', '5', '6+'];
    let tMyth = 0, tExp = 0, tSpell = 0, tOther = 0;
    for (const [cid, cnt] of customDeck.cards) {
      const c = CARD_MAP[cid];
      if (!c) continue;
      const cost = typeof c.cost === 'number' ? c.cost : 0;
      const bi = cost <= 1 ? 0 : cost >= 6 ? 5 : cost - 1;
      buckets[bi] += cnt;
      if (c.type === '神話生物') tMyth += cnt;
      else if (c.type === '探索者') tExp += cnt;
      else if (c.type === '呪文') tSpell += cnt;
      else tOther += cnt;
    }
    const maxB = Math.max(1, ...buckets);
    statsEl.innerHTML = `<div class="grid grid-cols-6 gap-1 items-end h-10 pt-1">
      ${buckets.map((n, i) => {
        const hPct = n > 0 ? Math.max(16, Math.round((n / maxB) * 100)) : 4;
        return `<div class="flex flex-col items-center gap-0.5 h-full justify-end">
          <span class="text-[9px] font-mono leading-none tabular-nums ${n > 0 ? 'text-[#ece0cb] font-bold' : 'text-[#756455]'}">${n}</span>
          <div class="w-full rounded-sm ${n > 0 ? 'bg-[#c29642]/80' : 'bg-[#2c1f1a]'}" style="height:${hPct}%;max-height:24px;"></div>
        </div>`;
      }).join('')}
    </div>
    <div class="grid grid-cols-6 gap-1 text-center text-[9px] font-mono text-[#b5a289] leading-none">${bucketLabels.map(l => `<span>${l}</span>`).join('')}</div>
    <div class="flex flex-wrap items-center justify-between gap-x-2 gap-y-0.5 pt-1 border-t border-[#4c2f25]/60 text-[10px] text-[#d6c6af] tabular-nums">
      <span><span class="inline-block w-1.5 h-1.5 rounded-full bg-[#7bc4a5] mr-1"></span>神話 <b>${tMyth}</b></span>
      <span><span class="inline-block w-1.5 h-1.5 rounded-full bg-[#e0b760] mr-1"></span>探索 <b>${tExp}</b></span>
      <span><span class="inline-block w-1.5 h-1.5 rounded-full bg-[#e36d73] mr-1"></span>呪文 <b>${tSpell}</b></span>
      <span><span class="inline-block w-1.5 h-1.5 rounded-full bg-[#c48da8] mr-1"></span>陣・他 <b>${tOther}</b></span>
    </div>`;
  }

  const hint = document.getElementById('builder-deck-hint');
  const bCpu = document.getElementById('btn-builder-play-cpu');
  const bOnl = document.getElementById('btn-builder-play-online');
  if (hint) {
    if (total === 50) { hint.textContent = '50枚OK！下のボタンからすぐ対戦できます'; hint.className = 'text-[11px] text-[#85d1b0] font-semibold text-center'; }
    else if (total < 50) { hint.textContent = `あと ${50 - total} 枚追加すると対戦できます（現在 ${total} / 50）`; hint.className = 'text-[11px] text-[#e8c476] font-semibold text-center'; }
    else { hint.textContent = `${total - 50} 枚多すぎます（ちょうど50枚にしてください）`; hint.className = 'text-[11px] text-[#f0959a] font-semibold text-center'; }
  }
  if (bCpu) bCpu.disabled = (total !== 50);
  if (bOnl) bOnl.disabled = (total !== 50);

  const listSortBtn = document.getElementById('btn-builder-list-sort');
  if (listSortBtn) listSortBtn.textContent = builderListSort === 'type' ? '種別順' : 'コスト順';

  const listEl = document.getElementById('builder-list');
  if (!listEl) return;
  const prevListScroll = listEl.scrollTop;
  const sorted = [...customDeck.cards].sort((a, b) => {
    const ca = CARD_MAP[a[0]], cb = CARD_MAP[b[0]];
    if (builderListSort === 'type') {
      return ((BUILDER_TYPE_ORDER[ca.type] ?? 9) - (BUILDER_TYPE_ORDER[cb.type] ?? 9)) || ((ca.cost ?? 99) - (cb.cost ?? 99)) || ca.id.localeCompare(cb.id);
    }
    return ((ca.cost ?? 99) - (cb.cost ?? 99)) || ((BUILDER_TYPE_ORDER[ca.type] ?? 9) - (BUILDER_TYPE_ORDER[cb.type] ?? 9)) || ca.id.localeCompare(cb.id);
  });
  listEl.innerHTML = sorted.map(([cid, cnt]) => {
    const c = CARD_MAP[cid];
    const safeName = escHtml(c.name);
    const dotColor = BUILDER_TYPE_DOT[c.type] || '#b5a289';
    const maxC = cardMaxCopies(cid);
    return `<div data-list-cid="${cid}" class="flex items-center justify-between gap-1.5 px-2 py-1 rounded bg-[#120b09] hover:bg-[#1a110e] border border-[#4c2f25] cursor-pointer transition">
      <div class="min-w-0 flex-1 flex items-center gap-1.5">
        <span class="inline-block w-1.5 h-1.5 rounded-full shrink-0" style="background:${dotColor};"></span>
        <span class="text-[#e8c476] font-mono font-bold shrink-0 tabular-nums">[${c.cost ?? '-'}]</span>
        <span class="truncate text-[#ece0cb]">${safeName}</span>
      </div>
      <div class="flex items-center gap-0.5 shrink-0">
        <button type="button" data-ldec="${cid}" aria-label="${safeName}を1枚減らす" class="w-6 h-6 rounded bg-[#241713] hover:bg-[#33211b] text-[#ece0cb] font-bold">-</button>
        <span class="w-4 text-center font-bold tabular-nums">${cnt}</span>
        <button type="button" data-linc="${cid}" ${cnt >= maxC ? 'disabled' : ''} aria-label="${safeName}を1枚追加" class="w-6 h-6 rounded bg-[#241713] hover:bg-[#33211b] disabled:opacity-30 text-[#ece0cb] font-bold">+</button>
        <button type="button" data-lrem="${cid}" aria-label="${safeName}をすべて外す" class="w-5 h-6 rounded text-[#b5a289] hover:text-[#f0959a] hover:bg-[#421317]/60 text-xs font-bold">×</button>
      </div>
    </div>`;
  }).join('') || '<p class="text-[#b5a289] text-center py-4">カードを追加してください</p>';
  listEl.querySelectorAll('[data-list-cid]').forEach(rowEl => {
    const cid = rowEl.dataset.listCid;
    bindDetailEvents(rowEl, cid);
    rowEl.addEventListener('click', (e) => {
      if (e.target.closest('button')) return;
      showFloatingInspector(cid, null, e.clientX, true);
    });
  });
  listEl.querySelectorAll('[data-linc]').forEach(b => b.addEventListener('click', (e) => { e.stopPropagation(); changeDeckCard(b.dataset.linc, 1); }));
  listEl.querySelectorAll('[data-ldec]').forEach(b => b.addEventListener('click', (e) => { e.stopPropagation(); changeDeckCard(b.dataset.ldec, -1); }));
  listEl.querySelectorAll('[data-lrem]').forEach(b => b.addEventListener('click', (e) => { e.stopPropagation(); removeDeckCard(b.dataset.lrem); }));
  listEl.scrollTop = prevListScroll;
}
function renderBuilder() {
  renderBuilderCatalog();
  renderBuilderDeckPane();
}

function setBuilderGod(newGodId) {
  customDeck.god_id = newGodId;
  const before = customDeck.cards.length;
  customDeck.cards = customDeck.cards.filter(([cid]) => !isForbiddenByGod(cid, newGodId));
  if (customDeck.cards.length < before) {
    showToast(`ゴッドと同名不可のカード ${before - customDeck.cards.length}種を外しました`, 'warn');
  }
  builderHasUnsavedEdits = true;
  saveCustomDeck();
  populateDeckSelects();
  renderBuilder();
}
function afterBuilderCardCountChange(cid) {
  builderHasUnsavedEdits = true;
  saveCustomDeck();
  populateDeckSelects();
  const sortMode = document.getElementById('db-sort')?.value || 'cost_asc';
  if (builderFilterInDeckOnly || sortMode === 'count_desc') renderBuilderCatalog();
  else syncBuilderCatalogCard(cid);
  renderBuilderDeckPane();
}
function changeDeckCard(cid, delta) {
  if (delta > 0 && isForbiddenByGod(cid, customDeck.god_id)) {
    showToast('ゴッドと同名のカードはデッキに入れられません', 'warn');
    return;
  }
  const map = new Map(customDeck.cards);
  const maxC = cardMaxCopies(cid);
  const cur = map.get(cid) || 0;
  const next = Math.max(0, Math.min(maxC, cur + delta));
  if (next === cur) return;
  if (next === 0) map.delete(cid); else map.set(cid, next);
  customDeck.cards = Array.from(map.entries());
  afterBuilderCardCountChange(cid);
}
function toggleMaxDeckCard(cid) {
  if (isForbiddenByGod(cid, customDeck.god_id)) {
    showToast('ゴッドと同名のカードはデッキに入れられません', 'warn');
    return;
  }
  const map = new Map(customDeck.cards);
  const maxC = cardMaxCopies(cid);
  const cur = map.get(cid) || 0;
  const next = (maxC >= 50) ? (cur + 4) : (cur >= maxC ? 0 : maxC);
  if (next === 0) map.delete(cid); else map.set(cid, next);
  customDeck.cards = Array.from(map.entries());
  afterBuilderCardCountChange(cid);
}
function removeDeckCard(cid) {
  const map = new Map(customDeck.cards);
  if (!map.has(cid)) return;
  map.delete(cid);
  customDeck.cards = Array.from(map.entries());
  afterBuilderCardCountChange(cid);
}
function updateLobbyActiveDeckUI() {
  const sel = document.getElementById('p2p-deck');
  const val = sel ? sel.value : 'starter:0';
  const nextStarterIdx = val.startsWith('starter:') ? Number(val.split(':')[1]) : -1;
  if (nextStarterIdx !== selectedLobbyStarterIdx) {
    selectedLobbyStarterIdx = nextStarterIdx;
    renderLobbyGodCards();
  }
  const spec = resolveDeckSpec(val);
  const cnt = spec && Array.isArray(spec.cards) ? spec.cards.reduce((s, [, n]) => s + n, 0) : 0;
  const tag = document.getElementById('lobby-deck-tag');
  if (tag) {
    if (val === 'custom') { tag.textContent = '★ カスタム編集中'; tag.classList.remove('hidden'); }
    else if (val.startsWith('saved:')) { tag.textContent = '★ 保存済みデッキ'; tag.classList.remove('hidden'); }
    else { tag.classList.add('hidden'); }
  }
  const cntPill = document.getElementById('lobby-deck-count-pill');
  if (cntPill) {
    cntPill.textContent = cnt === 50 ? '50枚 OK' : `${cnt} / 50枚`;
    cntPill.className = cnt === 50
      ? 'text-[10px] font-mono font-bold px-1.5 py-0.5 rounded bg-[#192e26] text-[#85d1b0] border border-[#4d8570]'
      : 'text-[10px] font-mono font-bold px-1.5 py-0.5 rounded bg-[#3d2b10] text-[#e8c476] border border-[#a68036]';
  }
  const sigEl = document.getElementById('lobby-active-deck-sigil');
  if (sigEl && spec) sigEl.innerHTML = godSigilSvg(spec.god_id, 24);
  const cpuSig = document.getElementById('cpu-my-deck-sigil');
  const cpuName = document.getElementById('cpu-my-deck-name');
  if (cpuSig && spec) cpuSig.innerHTML = godSigilSvg(spec.god_id, 18);
  if (cpuName && spec) cpuName.textContent = spec.name || 'カスタムデッキ';
  updateP2pOnlineUI();
}
function updateLobbyDeckTag() {
  updateLobbyActiveDeckUI();
}
function populateDeckSelects(forceP2pVal = null, forceCpuVal = null) {
  const p2pEl = document.getElementById('p2p-deck');
  const cpuEl = document.getElementById('cpu-opp-deck');
  const bCpuEl = document.getElementById('builder-cpu-opp-deck');
  const prevP2p = forceP2pVal || (p2pEl && p2pEl.value) || 'starter:0';
  const prevCpu = forceCpuVal || (cpuEl && cpuEl.value) || (bCpuEl && bCpuEl.value) || 'starter:1';
  const savedOpts = savedDecks
    .filter(d => d.cards.reduce((s, [, n]) => s + n, 0) === 50)
    .map(d => `<option value="saved:${d.id}">[保存] ${d.name}</option>`);
  const customTotal = customDeck.cards.reduce((s, [, n]) => s + n, 0);
  const customLabel = `[編集中] ${customDeck.name || 'カスタムデッキ'}${customTotal === 50 ? '' : ` (${customTotal}枚)`}`;
  const opts = [
    ...STARTER_DECKS.map((d, i) => `<option value="starter:${i}">${d.name}</option>`),
    ...savedOpts,
    `<option value="custom">${customLabel}</option>`
  ].join('');
  const cpuOpts = `<option value="random">ランダム（6柱から抽選）</option>` + opts;
  if (p2pEl) { p2pEl.innerHTML = opts; p2pEl.value = [...p2pEl.options].some(o => o.value === prevP2p) ? prevP2p : 'starter:0'; }
  if (cpuEl) { cpuEl.innerHTML = cpuOpts; cpuEl.value = [...cpuEl.options].some(o => o.value === prevCpu) ? prevCpu : 'starter:1'; }
  if (bCpuEl) { bCpuEl.innerHTML = cpuOpts; bCpuEl.value = cpuEl ? cpuEl.value : ([...bCpuEl.options].some(o => o.value === prevCpu) ? prevCpu : 'starter:1'); }
  updateLobbyActiveDeckUI();
}

function parseDeckImportPayload(raw) {
  const text = (raw || '').trim();
  if (!text) throw new Error('入力が空です');

  // 1) Try JSON directly or Base64-encoded JSON
  let obj = null;
  if (text.startsWith('{')) {
    obj = JSON.parse(text);
  } else if (/^[A-Za-z0-9+\/=\s]+$/.test(text) && text.length >= 24) {
    try { obj = JSON.parse(decodeURIComponent(escape(atob(text.replace(/\s+/g, ''))))); } catch (e) {}
  }

  if (obj && typeof obj === 'object') {
    const godId = obj.god_id || obj.god || obj.god_card?.card_id || 'S1-001';
    if (!CARD_MAP[godId] || !CARD_MAP[godId].is_god) throw new Error('ゴッドIDが不正です');
    const rawCards = Array.isArray(obj.cards) ? obj.cards : [];
    const counts = new Map();
    for (const entry of rawCards) {
      let cid = null, cnt = 1;
      if (Array.isArray(entry)) { cid = entry[0]; cnt = Number(entry[1] || 1); }
      else if (entry && typeof entry === 'object') { cid = entry.card_id || entry.id; cnt = Number(entry.count || entry.qty || 1); }
      else if (typeof entry === 'string') { cid = entry; cnt = 1; }
      if (cid && CARD_MAP[cid] && !CARD_MAP[cid].is_god && !isForbiddenByGod(cid, godId) && cnt > 0) {
        const maxC = cardMaxCopies(cid);
        counts.set(cid, Math.min(maxC, (counts.get(cid) || 0) + cnt));
      }
    }
    if (counts.size === 0) throw new Error('有効なカードが見つかりません');
    return { name: String(obj.name || 'インポートデッキ').slice(0, 28), god_id: godId, cards: [...counts.entries()] };
  }

  // 2) Fallback: Plain-text deck list (e.g. "S1-001", "S1-020 x4", "4 深き者ども", "# デッキ名")
  let name = 'インポートデッキ';
  let godId = null;
  const counts = new Map();
  const lines = text.split(/\r?\n/).map(l => l.trim()).filter(Boolean);
  for (const line of lines) {
    if (line.startsWith('#') || line.startsWith('//')) {
      const n = line.replace(/^[#\/\s]+/, '').trim();
      if (n && name === 'インポートデッキ') name = n.slice(0, 28);
      continue;
    }
    const idMatch = line.match(/\b((?:S1|S2|RE1)-\d{3})\b/i);
    let card = idMatch ? CARD_MAP[idMatch[1].toUpperCase()] : null;
    let cnt = 1;
    const cntSuffix = line.match(/[x×\*]\s*(\d+)\s*$/i) || line.match(/(\d+)\s*枚?\s*$/);
    const cntPrefix = line.match(/^(\d+)\s*[x×\*]?\s+/i);
    if (cntSuffix && (!idMatch || cntSuffix[1] !== idMatch[1].split('-')[1])) cnt = Number(cntSuffix[1]);
    else if (cntPrefix) cnt = Number(cntPrefix[1]);

    if (!card) {
      const cleaned = line
        .replace(/^(\d+)\s*[x×\*]?\s+/i, '')
        .replace(/\s*[x×\*]\s*\d+\s*$/i, '')
        .replace(/\s+\d+\s*枚?\s*$/, '')
        .trim();
      card = ALL_CARDS.find(c => c.name === cleaned) || ALL_CARDS.find(c => c.name.includes(cleaned) && cleaned.length >= 2);
    }
    if (!card) continue;
    if (card.is_god) { godId = card.id; continue; }
    const maxC = cardMaxCopies(card.id);
    counts.set(card.id, Math.min(maxC, (counts.get(card.id) || 0) + Math.max(1, Math.min(maxC, cnt))));
  }
  if (counts.size === 0) throw new Error('デッキコードまたはカードリストを認識できませんでした');
  const finalGod = godId || 'S1-001';
  const filteredCards = [...counts.entries()].filter(([cid]) => !isForbiddenByGod(cid, finalGod));
  if (filteredCards.length === 0) throw new Error('有効なカードが見つかりません（ゴッド同名不可）');
  return { name, god_id: finalGod, cards: filteredCards };
}

function openDeckImportModal(target = 'builder') {
  const isCpu = target === 'cpu';
  const title = isCpu ? 'CPU用カスタムデッキをインポート' : 'カスタムデッキのインポート';
  const body = `
    <div class="space-y-2.5 text-xs">
      <p class="text-[11px] text-[#b5a289] leading-relaxed">
        <strong class="text-[#ece0cb]">デッキコード（Base64）</strong>・<strong class="text-[#ece0cb]">JSON</strong>・<strong class="text-[#ece0cb]">一括バックアップJSON</strong>・<strong class="text-[#ece0cb]">テキストリスト</strong>（例：<code class="text-[#e8c476]">S1-001</code> / <code class="text-[#e8c476]">S1-020 x4</code>）のすべてに対応しています。
      </p>
      <div class="flex items-center gap-2">
        <label class="px-3 py-1.5 rounded-lg bg-white/[0.07] hover:bg-white/[0.13] border border-[#6b4535] text-[11px] font-semibold text-[#ece0cb] cursor-pointer transition">
          .json / .txt ファイルを選択
          <input type="file" id="import-deck-file" accept=".json,.txt,application/json,text/plain" class="hidden" />
        </label>
        <span id="import-file-name" class="text-[11px] text-[#b5a289] truncate">ファイル未選択（下の枠へ直接貼り付けも可）</span>
      </div>
      <textarea id="import-deck-ta" aria-label="インポートするデッキコード・JSON・カードリスト" rows="6" placeholder="ここにデッキコード、JSON、またはカードリストを貼り付け…" class="w-full bg-[#120b09] border border-[#845f4d] rounded-lg p-2.5 font-mono text-[11px] text-[#ece0cb] focus:border-[#c29642]"></textarea>
      <label class="flex items-center gap-2 text-[11px] text-[#d6c6af] select-none cursor-pointer">
        <input type="checkbox" id="import-deck-autosave" checked class="accent-[#c29642]" />
        <span>50枚揃っていれば「保存済みデッキ」へ自動登録する（自分・CPUの両方で選択可能）</span>
      </label>
    </div>`;
  const footer = `<button id="btn-do-import-deck" class="px-4 py-1.5 rounded-lg bg-[#c29642] hover:bg-[#d4a957] text-xs font-bold text-[#120b07] transition">${isCpu ? '読み込んでCPUにセット' : 'インポートする'}</button>`;
  openGenericModal(title, body, footer);

  document.getElementById('import-deck-file')?.addEventListener('change', (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    document.getElementById('import-file-name').textContent = f.name;
    const reader = new FileReader();
    reader.onload = () => {
      const ta = document.getElementById('import-deck-ta');
      if (ta) ta.value = String(reader.result || '');
    };
    reader.readAsText(f, 'utf-8');
  });

  document.getElementById('btn-do-import-deck')?.addEventListener('click', () => {
    try {
      const rawVal = document.getElementById('import-deck-ta')?.value || '';
      const backupDecks = parseDeckBackupPayload(rawVal);
      if (backupDecks) {
        if (!backupDecks.length) { showToast('バックアップ内に有効なデッキがありません', 'warn'); return; }
        backupDecks.forEach(bd => {
          const idIdx = savedDecks.findIndex(d => d.id === bd.id);
          const nameIdx = savedDecks.findIndex(d => d.name === bd.name);
          const tIdx = idIdx !== -1 ? idIdx : nameIdx;
          if (tIdx !== -1) savedDecks[tIdx] = { ...bd, id: savedDecks[tIdx].id };
          else savedDecks.unshift(bd);
        });
        persistSavedDecks();
        populateDeckSelects();
        renderSavedDecks();
        renderBuilderDeckPane();
        closeGenericModal();
        showToast(`${backupDecks.length}件の保存済みデッキを復元しました！`);
        return;
      }
      const parsed = parseDeckImportPayload(rawVal);
      const total = parsed.cards.reduce((s, [, n]) => s + n, 0);
      const autoSave = document.getElementById('import-deck-autosave')?.checked;
      let savedId = null;

      if (autoSave && total === 50) {
        const existingIdx = savedDecks.findIndex(d => d.name === parsed.name);
        const snap = {
          id: existingIdx !== -1 ? savedDecks[existingIdx].id : makeDeckSlotId(),
          name: parsed.name,
          god_id: parsed.god_id,
          cards: parsed.cards.map(x => [...x]),
          updatedAt: Date.now()
        };
        if (existingIdx !== -1) savedDecks[existingIdx] = snap;
        else savedDecks.unshift(snap);
        savedId = snap.id;
        persistSavedDecks();
      }

      if (isCpu) {
        if (total !== 50) {
          showToast(`CPU用デッキはちょうど50枚必要です（読み込んだ枚数: ${total}枚）`, 'warn');
          return;
        }
        populateDeckSelects(null, savedId ? `saved:${savedId}` : null);
        if (!savedId) {
          customDeck = parsed;
          builderHasUnsavedEdits = true;
          saveCustomDeck();
          populateDeckSelects(null, 'custom');
        }
        renderSavedDecks();
        closeGenericModal();
        showToast(`CPUデッキに「${parsed.name}」をセットしました！`);
      } else {
        customDeck = { ...parsed, id: savedId || null };
        builderHasUnsavedEdits = !savedId;
        saveCustomDeck();
        const nameInp = document.getElementById('builder-deck-name');
        if (nameInp) nameInp.value = customDeck.name;
        renderBuilder();
        populateDeckSelects(savedId ? `saved:${savedId}` : 'custom');
        closeGenericModal();
        showToast(total === 50
          ? `「${parsed.name}」（50枚）をインポート${savedId ? '＆保存' : ''}しました！`
          : `「${parsed.name}」（${total}枚）を読み込みました（50枚に調整して保存してください）`);
      }
    } catch (err) {
      showToast(err.message || 'デッキの読み込みに失敗しました', 'danger');
    }
  });
}
function resolveDeckSpec(val) {
  if (val === 'random') {
    return STARTER_DECKS[Math.floor(Math.random() * STARTER_DECKS.length)];
  }
  if (val && val.startsWith('saved:')) {
    const found = savedDecks.find(d => d.id === val.slice(6));
    if (found) return found;
  }
  return val === 'custom' ? customDeck : STARTER_DECKS[Number((val || 'starter:0').split(':')[1] || 0)];
}
function flashCopyBtnFeedback(btnEl) {
  if (!btnEl) return;
  if (!btnEl.dataset.origText) btnEl.dataset.origText = btnEl.textContent;
  btnEl.textContent = 'コピー済 ✓';
  if (btnEl._copyResetTimer) clearTimeout(btnEl._copyResetTimer);
  btnEl._copyResetTimer = setTimeout(() => {
    btnEl.textContent = btnEl.dataset.origText;
  }, 1800);
}
function copyText(str, btnEl = null) {
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(str).then(() => { flashCopyBtnFeedback(btnEl); showToast('クリップボードにコピーしました！'); }).catch(() => fallbackCopy(str, btnEl));
  else fallbackCopy(str, btnEl);
}
function fallbackCopy(str, btnEl = null) {
  const ta = document.createElement('textarea'); ta.value = str; document.body.appendChild(ta); ta.select();
  try { document.execCommand('copy'); flashCopyBtnFeedback(btnEl); showToast('コピーしました！'); } catch (e) {} ta.remove();
}
function switchTab(name) {
  if (name === 'duel' && (!hasActiveMatch || !G)) {
    name = 'lobby';
  }
  ['lobby', 'duel', 'builder', 'rules'].forEach(t => {
    const viewEl = document.getElementById(`view-${t}`);
    if (viewEl) viewEl.classList.toggle('hidden', t !== name);
    const tabEl = document.getElementById(`tab-${t}`);
    if (tabEl) {
      tabEl.className = t === name
        ? 'nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-bold transition bg-[#c29642] text-[#120b07] shadow-sm text-center whitespace-nowrap'
        : 'nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-semibold transition text-[#b5a289] hover:text-[#ece0cb] hover:bg-white/[0.04] text-center whitespace-nowrap';
    }
  });
  document.getElementById('main-header')?.classList.toggle('hidden', name === 'duel');
  document.body.classList.toggle('overflow-hidden', name === 'duel');
  if (name !== 'duel') {
    closeGenericModal();
    hideFloatingInspector(true);
    document.getElementById('modal-duel-rules')?.classList.add('hidden');
    document.getElementById('modal-leave-duel')?.classList.add('hidden');
    document.getElementById('log-drawer')?.classList.add('hidden');
  }
  if (name === 'builder') renderBuilder();
  if (name === 'lobby') populateDeckSelects();
  if (name === 'duel' && G) renderAll();
}

window.addEventListener('DOMContentLoaded', () => {
  lucide.createIcons();
  renderLobbyGodCards();
  populateDeckSelects();
(function renderRulesGuideWidgets() {
  // Sub-tab switcher inside Rules view
  const tabBtns = document.querySelectorAll('[data-rules-tab]');
  const panels = document.querySelectorAll('.rules-panel');
  const setRulesTab = (target) => {
    tabBtns.forEach(b => {
      const active = b.dataset.rulesTab === target;
      b.setAttribute('aria-selected', active ? 'true' : 'false');
      b.className = active
        ? 'rules-tab-btn px-3 py-1.5 rounded-lg text-xs font-bold bg-[#c29642] text-[#120b07] transition'
        : 'rules-tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold bg-white/[0.05] text-[#d6c6af] hover:bg-white/[0.10] border border-[#5c3b2e] transition';
    });
    panels.forEach(p => p.classList.toggle('hidden', p.id !== `rules-panel-${target}`));
  };
  tabBtns.forEach(b => b.addEventListener('click', () => setRulesTab(b.dataset.rulesTab)));

  const kwEl = document.getElementById('rules-keyword-legend');
  if (kwEl) {
    const items = [
      ['守護', 'defense', '場にいる間、相手はゴッドへ直接攻撃不可（カード右上に盾マーク）。'],
      ['恩恵', 'offense', '眩暈を無視して、場に出たターンからユニット・ゴッドへすぐ攻撃可能。'],
      ['祝福', 'set2', '召喚したターンから相手の神話生物・探索者へ攻撃できる（ゴッド直接攻撃は不可）。'],
      ['貫通', 'offense', '攻撃で相手ユニットをバトル破壊すると、相手の封印も1枚外す。'],
      ['道連れ', 'offense', 'バトルで破壊された時、ATKに関わらず交戦した相手も破壊する。'],
      ['解放', 'defense', '自分の封印からめくられた時、マナを払わずその場で即発動可能。'],
      ['リベンジ', 'defense', 'バトルで破壊された時、相手の封印を1枚外す反撃能力。'],
      ['隠匿', 'defense', '一度攻撃するまで相手の攻撃・効果対象に選ばれない潜伏状態。'],
      ['加護', 'defense', '他の味方ユニットへの攻撃を身代わりとなって受ける。'],
      ['ライド', 'defense', '別ユニットに騎乗し、破壊時に下のカードが身代わりになる。'],
      ['デュオ', 'offense', 'ゴッド攻撃時に封印を2枚外す（トリオ=3 / カルテット=4 / クインテット=5 / セクステット=6）。'],
      ['免疫：○○', 'defense', '指定された○○（ゴッド効果・ATKダウン・硬直など）による効果を受けない耐性。'],
      ['共鳴', 'offense', '指定名称のカードが場にあると追加効果や強化が発動する。'],
      ['狂気', 'set2', '自ターンの任意のタイミングで自壊して発動。複数の狂気効果は重複し、すべて同時に発動する。'],
      ['福音', 'set2', '祭壇に出たターン中に破壊された時に追加効果が発動する（狂気と好相性）。'],
      ['天啓', 'set2', '自分のゴッドの封印がすべて外れている（残り0枚）時に有効になる効果。'],
      ['慈悲', 'set2', '通常コストを払わず、指定の慈悲コストを支払って手札から呪文扱いで発動できる。'],
      ['効果なし', 'set2', '能力を持たない、または効果を失った原初状態。ウボ=サスラ系シナジーの対象（「効果なしとして扱う」カードは効果なしで出しても自身の効果を失わない）。'],
      ['贄喰らい', 'set2', '自分の祭壇の「いけにえ」魔法陣を指定枚数破壊して発動する効果。'],
      ['憑依', 'set2', '自身の祭壇のユニットの下に強制で重ね、上カードのATKを-100して憑依効果を発動。重複憑依は不可。'],
      ['乖離', 'set2', '憑依先（またはライド身代わり）が破壊されると場に出て祝福と乖離効果を得る。そのターンはライド・封印外し不可。'],
      ['眩暈', 'defense', '祭壇に出たターンは攻撃できない状態。次の自分ターン開始時に解除される（恩恵・祝福なら即攻撃可）。'],
      ['硬直', 'defense', '石化や拘束などで攻撃・能力使用ができなくなっている状態（ターン経過では解除されない。石化解除の魔法や付与元の退場等で解除）。'],
      ['無コスト召喚', 'offense', '祭壇の《無形の落とし子》等を指定条件で破壊・消費してコスト0で召喚。']
    ];
    let activeCat = 'all';
    const searchEl = document.getElementById('rules-kw-search');
    const renderKw = () => {
      const q = (searchEl?.value || '').trim().toLowerCase();
      const filtered = items.filter(([k, cat, desc]) =>
        (activeCat === 'all' || cat === activeCat) &&
        (!q || k.toLowerCase().includes(q) || desc.toLowerCase().includes(q))
      );
      kwEl.innerHTML = filtered.length
        ? filtered.map(([k, , desc]) =>
            `<div class="flex items-start gap-2 p-2 rounded bg-[#120b09]/70 border border-[#4c2f25]"><span class="shrink-0 mt-0.5">${abilityBadgeHtml(k, { size: 'md' })}</span><span>${desc}</span></div>`
          ).join('')
        : '<div class="col-span-full text-center text-[#b5a289] py-4">該当するキーワードがありません。</div>';
    };
    document.querySelectorAll('[data-rules-kw-cat]').forEach(btn => btn.addEventListener('click', () => {
      activeCat = btn.dataset.rulesKwCat;
      document.querySelectorAll('[data-rules-kw-cat]').forEach(b => {
        const on = b.dataset.rulesKwCat === activeCat;
        b.className = on
          ? 'rules-kw-cat-btn px-2.5 py-1 rounded text-[11px] font-bold bg-[#c29642] text-[#120b07]'
          : 'rules-kw-cat-btn px-2.5 py-1 rounded text-[11px] font-semibold bg-white/[0.06] text-[#d6c6af] hover:bg-white/[0.12]';
      });
      renderKw();
    }));
    searchEl?.addEventListener('input', renderKw);
    renderKw();
  }

  const typeEl = document.getElementById('rules-card-types');
  if (typeEl) {
    const types = [
      ['ゴッド', 'デッキの主役。封印が3枚以下になると覚醒して切り札能力を解放。'],
      ['神話生物', '主力アタッカー。強力なATKやキーワード能力で戦う。'],
      ['探索者', '人間側の協力者。ドロー・サーチ・補助や呪文連携が得意。'],
      ['呪文', '使い切りの魔法。除去・ドロー・強化などを即座に発動。'],
      ['エリア', '戦場全体に影響する地形。両者で1枚共有（新しく出すと上書き）。'],
      ['魔法陣', '祭壇に残り続け、毎ターンや条件達成時に効果を発揮。'],
      ['儀式', '祭壇に設置し、指定ターン経過後に大技が発動する。'],
      ['印', '裏向きでセットし、相手の攻撃や召喚に反応して自動発動する罠。']
    ];
    typeEl.innerHTML = types.map(([t, desc]) =>
      `<div class="flex items-start gap-2"><span class="shrink-0 inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-white/[0.06] border border-[#5c3b2e] text-[#ece0cb] text-[10px] font-bold mt-0.5">${typeIconSvg(t, 11)}<span>${t}</span></span><span>${desc}</span></div>`
    ).join('');
  }

  const godEl = document.getElementById('rules-starter-gods');
  if (godEl) {
    const gods = [
      {
        id: 'S1-001', deckId: 'S1-STARTER-CTHULHU',
        name: 'クトゥルフ（深海の呼び声）',
        tag: '第一弾 · バランス＆盤面制圧（初心者おすすめ）',
        color: 'border-[#4d8570]', tagColor: 'text-[#7bc4a5]',
        desc: '相手ユニットのATKを下げてバトルで有利を取り、《深き者ども》で手堅く押し切る王道デッキ。初めての方に一番おすすめです。'
      },
      {
        id: 'S1-002', deckId: 'S1-STARTER-HASTUR',
        name: 'ハスター（黄衣の旋風）',
        tag: '第一弾 · コンボ＆一掃逆転',
        color: 'border-[#a68036]', tagColor: 'text-[#e0b760]',
        desc: '贄（墓地）を肥やして《カルコサ》や除外コンボを展開。全解放時の最大4体一掃で一気に盤面をひっくり返します。'
      },
      {
        id: 'S1-003', deckId: 'S1-STARTER-TSATHOGGUA',
        name: 'ツァトゥグア（地底の増殖）',
        tag: '第一弾 · 蘇生＆物量展開',
        color: 'border-[#8a546d]', tagColor: 'text-[#cfa5ba]',
        desc: '封印が外れるたびに贄から即蘇生！《無形の落とし子》を並べて無コスト召喚へつなぐ粘り強い展開力が持ち味です。'
      },
      {
        id: 'S2-001', deckId: 'S2-ST-DAO',
        name: 'ダオロス（狂気と福音のヴェール）',
        tag: '第二弾 · カウンター＆狂気・福音',
        color: 'border-[#5a758a]', tagColor: 'text-[#a3bed4]',
        desc: '封印を外した相手ユニットを1T1回、コスト2以下なら破壊・3以上なら永続硬直させるカウンター型。全解放で相手盤面を一掃＆召喚封じし、狂気・福音で畳みかけます。'
      },
      {
        id: 'S2-002', deckId: 'S2-ST-UBO',
        name: 'ウボ=サスラ（原初の造物主）',
        tag: '第二弾 · 原初バニラ大量展開',
        color: 'border-[#5a8564]', tagColor: 'text-[#92c99e]',
        desc: '封印が外れた時（1T1回）、手札からコスト7以下／9以下／無制限の生命系を「効果なし」で無コスト召喚！「効果なしとして扱う」カード（共鳴・エリア含む）は効果を保持したまま出せるため、原初生物を並べて圧倒的な盤面圧を作ります。'
      },
      {
        id: 'S2-003', deckId: 'S2-ST-NYAR',
        name: 'ニャルラトホテプ（這いよる混沌）',
        tag: '第二弾 · 開幕封印0＆ルール改変',
        color: 'border-[#9e1d24]', tagColor: 'text-[#f0959a]',
        desc: '開幕から封印がすべて外れて始まる変則ゴッド。常時ルール書き換え＆全体守護と、11段階の慈悲や天啓で相手を翻弄します。'
      }
    ];
    godEl.innerHTML = gods.map(g => `
      <div class="surface-inset rounded-lg p-3.5 border ${g.color} flex flex-col justify-between gap-2.5">
        <div class="space-y-2">
          <div class="flex items-center gap-2.5">
            <div class="shrink-0 w-9 h-9 rounded-lg bg-black/35 border border-[#5c3b2e] flex items-center justify-center">${godSigilSvg(g.id, 26)}</div>
            <div class="min-w-0">
              <div class="font-bold text-[#ece0cb] leading-snug">${g.name}</div>
              <div class="text-[10px] font-semibold ${g.tagColor}">${g.tag}</div>
            </div>
          </div>
          <p class="text-[#d6c6af]">${g.desc}</p>
        </div>
        <button type="button" data-rules-try-deck="${g.deckId}" class="w-full py-1.5 rounded bg-white/[0.06] hover:bg-[#c29642] hover:text-[#120b07] border border-[#5c3b2e] text-[11px] font-bold text-[#ece0cb] transition">このデッキでCPU戦を試す</button>
      </div>
    `).join('');
    godEl.querySelectorAll('[data-rules-try-deck]').forEach(btn => btn.addEventListener('click', () => {
      const idx = STARTER_DECKS.findIndex(d => d.id === btn.dataset.rulesTryDeck);
      const targetIdx = idx >= 0 ? idx : 0;
      const sel = document.getElementById('p2p-deck');
      if (sel) sel.value = `starter:${targetIdx}`;
      selectedLobbyStarterIdx = targetIdx;
      renderLobbyGodCards();
      document.getElementById('btn-start-cpu-quick')?.click();
    }));
  }

  document.getElementById('btn-rules-start-cpu')?.addEventListener('click', () => {
    document.getElementById('btn-start-cpu-quick')?.click();
  });
  document.getElementById('btn-rules-to-lobby')?.addEventListener('click', () => {
    switchTab('lobby');
  });

  // In-duel quick rules modal
  const drModal = document.getElementById('modal-duel-rules');
  const drKwList = document.getElementById('duel-rules-kw-list');
  const drKwSearch = document.getElementById('duel-rules-kw-search');
  const drTypeList = document.getElementById('duel-rules-type-list');
  const drTabs = document.querySelectorAll('[data-dr-tab]');
  const drPanels = document.querySelectorAll('.dr-panel');
  const setDrTab = (target) => {
    drTabs.forEach(b => {
      const on = b.dataset.drTab === target;
      b.setAttribute('aria-selected', on ? 'true' : 'false');
      b.className = on
        ? 'dr-tab-btn px-2.5 py-1 rounded-md text-xs font-bold bg-[#c29642] text-[#120b07]'
        : 'dr-tab-btn px-2.5 py-1 rounded-md text-xs font-semibold bg-white/[0.06] text-[#d6c6af] hover:bg-white/[0.12]';
    });
    drPanels.forEach(p => p.classList.toggle('hidden', p.id !== `dr-panel-${target}`));
  };
  drTabs.forEach(b => b.addEventListener('click', () => setDrTab(b.dataset.drTab)));

  const renderDrKw = () => {
    if (!drKwList) return;
    const q = (drKwSearch?.value || '').trim().toLowerCase();
    const entries = Object.entries(KEYWORD_GLOSSARY).filter(([k, desc]) =>
      !q || k.toLowerCase().includes(q) || desc.toLowerCase().includes(q)
    );
    drKwList.innerHTML = entries.length
      ? entries.map(([k, desc]) =>
          `<div class="flex items-start gap-2 p-2 rounded bg-[#120b09]/80 border border-[#4c2f25]"><span class="shrink-0 mt-0.5">${abilityBadgeHtml(k, { size: 'sm' })}</span><span class="text-[11px]">${desc}</span></div>`
        ).join('')
      : '<div class="col-span-full text-center text-[#b5a289] py-4">該当する用語がありません。</div>';
  };
  drKwSearch?.addEventListener('input', renderDrKw);
  if (drTypeList && typeEl) drTypeList.innerHTML = typeEl.innerHTML;

  const openDuelRules = () => {
    renderDrKw();
    if (drTypeList && typeEl && !drTypeList.innerHTML.trim()) drTypeList.innerHTML = typeEl.innerHTML;
    drModal?.classList.remove('hidden');
  };
  const closeDuelRules = () => drModal?.classList.add('hidden');
  document.getElementById('btn-rules-duel')?.addEventListener('click', openDuelRules);
  document.getElementById('btn-close-duel-rules')?.addEventListener('click', closeDuelRules);
  document.getElementById('btn-close-duel-rules-foot')?.addEventListener('click', closeDuelRules);
  drModal?.addEventListener('click', (e) => { if (e.target === drModal) closeDuelRules(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && drModal && !drModal.classList.contains('hidden')) closeDuelRules(); });
})();
  renderBuilder();
  loadCustomSfxFromDb();
  setLobbyMode('cpu');
  setP2pRoleTab('host');
  updateP2pOnlineUI();

  try {
    const roomParam = normalizeRoomCode(new URLSearchParams(window.location.search).get('room'));
    if (roomParam) {
      const inp = document.getElementById('join-room-input');
      if (inp) inp.value = roomParam;
      const codeEl = document.getElementById('p2p-invite-room-code');
      if (codeEl) codeEl.textContent = roomParam;
      document.getElementById('p2p-invite-banner')?.classList.remove('hidden');
      setLobbyMode('online');
      setP2pRoleTab('guest');
      setTimeout(() => {
        document.getElementById('lobby-match-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 150);
      showToast(`招待ルーム ${roomParam} を検出しました！`);
    }
  } catch (e) {}

  document.getElementById('tab-lobby').addEventListener('click', () => switchTab('lobby'));
  document.getElementById('tab-builder').addEventListener('click', () => switchTab('builder'));
  document.getElementById('tab-rules').addEventListener('click', () => switchTab('rules'));
  document.getElementById('btn-lobby-to-builder')?.addEventListener('click', () => switchTab('builder'));
  const openOnlineFromPill = () => {
    if (!document.getElementById('view-duel')?.classList.contains('hidden')) return;
    switchTab('lobby');
    setLobbyMode('online');
    document.getElementById('lobby-match-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };
  document.getElementById('online-status-pill')?.addEventListener('click', openOnlineFromPill);
  document.getElementById('online-status-pill-m')?.addEventListener('click', openOnlineFromPill);
  document.getElementById('btn-lobby-mode-cpu')?.addEventListener('click', () => setLobbyMode('cpu'));
  document.getElementById('btn-lobby-mode-online')?.addEventListener('click', () => setLobbyMode('online'));
  document.getElementById('btn-p2p-role-host')?.addEventListener('click', () => setP2pRoleTab('host'));
  document.getElementById('btn-p2p-role-guest')?.addEventListener('click', () => setP2pRoleTab('guest'));

  const toggleSound = () => {
    soundEnabled = !soundEnabled;
    const ic = `<i data-lucide="${soundEnabled ? 'volume-2' : 'volume-x'}" class="w-4 h-4" aria-hidden="true"></i>`;
    const icSm = `<i data-lucide="${soundEnabled ? 'volume-2' : 'volume-x'}" class="w-3.5 h-3.5" aria-hidden="true"></i>`;
    ['btn-sound', 'btn-sound-m'].forEach(id => { const el = document.getElementById(id); if (el) el.innerHTML = ic; });
    const sd = document.getElementById('btn-sound-duel'); if (sd) sd.innerHTML = icSm;
    lucide.createIcons(); showToast(soundEnabled ? '効果音：オン' : '効果音：オフ');
  };
  document.getElementById('btn-sound').addEventListener('click', toggleSound);
  document.getElementById('btn-sound-m')?.addEventListener('click', toggleSound);
  document.getElementById('btn-sfx-config-m')?.addEventListener('click', openSfxModal);

  const setBuilderMobilePane = (pane) => {
    const cat = document.getElementById('builder-catalog-pane'), deck = document.getElementById('builder-deck-pane');
    const bCat = document.getElementById('btn-bmobile-catalog'), bDeck = document.getElementById('btn-bmobile-deck');
    if (pane === 'catalog') {
      cat.classList.remove('hidden'); deck.classList.add('hidden'); deck.classList.remove('flex');
      bCat.className = 'py-1.5 rounded-md text-xs font-bold bg-[#c29642] text-[#120b07]';
      bDeck.className = 'py-1.5 rounded-md text-xs font-semibold text-[#b5a289]';
    } else {
      cat.classList.add('hidden'); deck.classList.remove('hidden'); deck.classList.add('flex');
      bDeck.className = 'py-1.5 rounded-md text-xs font-bold bg-[#c29642] text-[#120b07]';
      bCat.className = 'py-1.5 rounded-md text-xs font-semibold text-[#b5a289]';
    }
  };
  document.getElementById('btn-bmobile-catalog')?.addEventListener('click', () => setBuilderMobilePane('catalog'));
  document.getElementById('btn-bmobile-deck')?.addEventListener('click', () => setBuilderMobilePane('deck'));

  document.getElementById('btn-create-room').addEventListener('click', createOnlineRoom);
  document.getElementById('btn-copy-room-id').addEventListener('click', (e) => copyText(currentRoomId, e.currentTarget));
  document.getElementById('btn-copy-room-url').addEventListener('click', (e) => copyText(`${window.location.href.split('?')[0].split('#')[0]}?room=${encodeURIComponent(currentRoomId)}`, e.currentTarget));
  document.getElementById('btn-cancel-host-room')?.addEventListener('click', () => { destroyPeer(); showToast('ルームを閉じました', 'info'); });
  document.getElementById('btn-join-room').addEventListener('click', () => joinOnlineRoom(document.getElementById('join-room-input').value));
  document.getElementById('join-room-input')?.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); joinOnlineRoom(e.currentTarget.value); } });
  document.getElementById('btn-cancel-join-room')?.addEventListener('click', () => { destroyPeer(); showToast('接続をキャンセルしました', 'info'); });
  document.getElementById('btn-p2p-disconnect')?.addEventListener('click', () => { destroyPeer(); showToast('ルームから退室しました', 'info'); });
  document.getElementById('btn-p2p-ready')?.addEventListener('click', toggleP2pReady);
  document.getElementById('btn-p2p-start').addEventListener('click', () => startOnlineMatch(false));
  const syncLobbyMetaOnChange = () => {
    updateP2pOnlineUI();
    if (!conn || !conn.open) return;
    localReady = false;
    const myName = document.getElementById('p2p-name').value.trim() || (netRole === 'host' ? 'ホスト' : 'ゲスト');
    sendNet({ type: 'HELLO', name: myName, deck: netRole === 'guest' ? resolveDeckSpec(document.getElementById('p2p-deck').value) : null, ready: false });
    updateP2pOnlineUI();
  };
  document.getElementById('p2p-deck')?.addEventListener('change', syncLobbyMetaOnChange);
  document.getElementById('p2p-name')?.addEventListener('change', syncLobbyMetaOnChange);

  document.getElementById('btn-start-cpu-quick').addEventListener('click', () => {
    const oppVal = document.getElementById('cpu-opp-deck').value;
    const myDeck = resolveDeckSpec(document.getElementById('p2p-deck').value);
    const oppDeck = resolveDeckSpec(oppVal);
    const myCnt = myDeck.cards.reduce((s, [, n]) => s + n, 0);
    const oppCnt = oppDeck.cards.reduce((s, [, n]) => s + n, 0);
    if (myCnt !== 50) { showToast(`使用デッキはちょうど50枚にしてください（現在${myCnt}枚）`, 'warn'); return; }
    if (oppCnt !== 50) { showToast(`CPU使用デッキはちょうど50枚にしてください（現在${oppCnt}枚）`, 'warn'); return; }
    const myName = document.getElementById('p2p-name').value.trim() || 'あなた';
    const oppLabel = oppVal === 'random' ? 'CPU' : `CPU（${oppDeck.name || 'カスタム'}）`;
    initGame('cpu', myDeck, oppDeck, myName, oppLabel, false);
    switchTab('duel');
  });
  document.getElementById('btn-import-cpu-deck')?.addEventListener('click', () => openDeckImportModal('cpu'));
  document.getElementById('cpu-opp-deck')?.addEventListener('change', (e) => {
    const bCpu = document.getElementById('builder-cpu-opp-deck');
    if (bCpu) bCpu.value = e.target.value;
  });
  document.getElementById('builder-cpu-opp-deck')?.addEventListener('change', (e) => {
    const lCpu = document.getElementById('cpu-opp-deck');
    if (lCpu) lCpu.value = e.target.value;
  });

  document.getElementById('btn-rematch').addEventListener('click', () => {
    document.getElementById('modal-victory').classList.add('hidden');
    if (G.mode === 'online') { if (netRole === 'host') startOnlineMatch(true); else { sendNet({ type: 'REMATCH_REQ' }); showToast('再戦リクエストを送りました'); } }
    else if (lastMatchConfig) initGame(lastMatchConfig.mode, lastMatchConfig.p1Spec, lastMatchConfig.p2Spec, lastMatchConfig.p1Name, lastMatchConfig.p2Name, lastMatchConfig.privacyCurtain, false, getSelectedRules());
  });
  document.getElementById('btn-victory-lobby').addEventListener('click', () => {
    const lm = (G && G.mode === 'online') ? 'online' : 'cpu';
    abortActiveMatchAndReturnToLobby({ lobbyMode: lm });
  });

  document.getElementById('btn-duel-lobby').addEventListener('click', () => {
    hideFloatingInspector(true);
    if (G && G.winner === null) {
      const msgEl = document.getElementById('leave-duel-msg');
      if (msgEl) {
        msgEl.textContent = G.mode === 'online'
          ? 'オンライン対戦を終了してロビーへ戻ります。相手の画面にも終了が通知され、接続（ルーム）は維持されます。よろしいですか？'
          : '進行中のCPU練習戦を終了してロビーへ戻ります。盤面の進行状況は破棄されます。よろしいですか？';
      }
      document.getElementById('modal-leave-duel')?.classList.remove('hidden');
    } else {
      const lm = (G && G.mode === 'online') ? 'online' : 'cpu';
      abortActiveMatchAndReturnToLobby({ lobbyMode: lm });
    }
  });
  document.getElementById('btn-leave-duel-cancel')?.addEventListener('click', () => {
    document.getElementById('modal-leave-duel')?.classList.add('hidden');
  });
  document.getElementById('btn-leave-duel-confirm')?.addEventListener('click', () => {
    const isOnline = !!(G && G.mode === 'online');
    abortActiveMatchAndReturnToLobby({ notifyPeer: isOnline, lobbyMode: isOnline ? 'online' : 'cpu' });
    showToast('対戦を終了してロビーへ戻りました', 'info');
  });
  document.getElementById('modal-leave-duel')?.addEventListener('click', (e) => {
    if (e.target.id === 'modal-leave-duel') e.currentTarget.classList.add('hidden');
  });
  document.getElementById('floating-inspector')?.addEventListener('click', (e) => e.stopPropagation());
  document.getElementById('btn-close-inspector')?.addEventListener('click', (e) => { e.stopPropagation(); hideFloatingInspector(true); });
  document.getElementById('btn-sound-duel').addEventListener('click', toggleSound);
  document.getElementById('btn-speed-duel').addEventListener('click', (e) => {
    fastPace = !fastPace;
    e.currentTarget.textContent = fastPace ? '演出:速め' : '演出:通常';
    showToast(fastPace ? '効果演出・CPU進行：速め' : '効果演出・CPU進行：通常（読みやすさ優先）');
  });
  document.getElementById('btn-open-log').addEventListener('click', (e) => { e.stopPropagation(); document.getElementById('log-drawer').classList.toggle('hidden'); });
  document.getElementById('btn-close-log').addEventListener('click', () => document.getElementById('log-drawer').classList.add('hidden'));
  document.getElementById('btn-cancel-action').addEventListener('click', (e) => { e.stopPropagation(); selectedAttackerUid = null; selectedHandIdx = null; renderAll(); });
  document.getElementById('pop-btn-mana').addEventListener('click', (e) => { e.stopPropagation(); if (selectedHandIdx !== null) playHandCard(selectedHandIdx, true); });
  document.getElementById('pop-btn-play').addEventListener('click', (e) => { e.stopPropagation(); if (selectedHandIdx !== null) playHandCard(selectedHandIdx, false, 'tap'); });
  document.getElementById('pop-btn-sacfree').addEventListener('click', (e) => { e.stopPropagation(); if (selectedHandIdx !== null) playHandCardSacrificeFree(selectedHandIdx); });
  document.getElementById('pop-btn-jihi')?.addEventListener('click', (e) => {
    e.stopPropagation();
    if (!isMyControl() || selectedHandIdx === null) return;
    const me = G.players[G.perspective], idx = selectedHandIdx, cid = me.hand[idx];
    if (!cid) return;
    const opts = getJihiOptions(cid).filter(o => o.cost <= usableManaCount(me));
    if (!opts.length) return;
    const body = `<p class="text-xs text-[#d6c6af] mb-2">現在使用可能なマナ（${usableManaCount(me)}）で発動できる慈悲効果を選択してください。</p>
      <div class="space-y-1.5 max-h-72 overflow-y-auto">${opts.map((o, i) => `<button data-jihi-i="${i}" class="w-full text-left px-3 py-2 rounded bg-[#14211b] hover:bg-[#1d3028] border ${i === 0 ? 'border-[#c29642]/60' : 'border-[#6b4535]'} text-xs"><b class="text-[#e8c476]">慈悲(${o.cost})</b> <span class="text-[#ece0cb]">${o.desc}</span></button>`).join('')}</div>`;
    openGenericModal(`【慈悲発動】${CARD_MAP[cid].name}`, body, `<button id="btn-jihi-cancel" class="px-3 py-1.5 rounded bg-white/10 text-xs">キャンセル</button>`);
    document.getElementById('btn-jihi-cancel')?.addEventListener('click', closeGenericModal);
    document.querySelectorAll('[data-jihi-i]').forEach(b => b.addEventListener('click', () => {
      const opt = opts[Number(b.dataset.jihiI)];
      closeGenericModal();
      selectedHandIdx = null;
      if (!G.matPlaced && !G.actedMain) G.actedMain = true;
      if (opt.cost > 0) payCost(me, opt.cost, 'tap');
      me.hand.splice(idx, 1);
      executeJihiEffect(me, cid, opt.cost);
      checkHandEmptyTriggers(me);
      syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
  });
  document.getElementById('pop-btn-mixed').addEventListener('click', (e) => { e.stopPropagation(); if (selectedHandIdx !== null) playHandCard(selectedHandIdx, false, 'ask'); });
  document.getElementById('pop-btn-detail').addEventListener('click', (e) => {
    e.stopPropagation();
    const me = G.players[G.perspective];
    if (selectedHandIdx !== null && me.hand[selectedHandIdx]) showFloatingInspector(me.hand[selectedHandIdx], null, e.clientX, true);
  });
  document.getElementById('btn-end-turn').addEventListener('click', endTurn);
  document.getElementById('my-god-card').addEventListener('click', (e) => { e.stopPropagation(); showFloatingInspector(G.players[G.perspective].godId, null, e.clientX, true); });
  document.getElementById('opp-god-card').addEventListener('click', (e) => {
    e.stopPropagation();
    const me = G.players[G.perspective], opp = G.players[1 - G.perspective];
    if (isMyControl() && !activeBoardTarget && selectedAttackerUid !== null) {
      const au = me.altar.find(x => x.uid === selectedAttackerUid);
      if (au && canAttackGodWithGuards(au, opp)) {
        selectedAttackerUid = null;
        if (!G.matPlaced && !G.actedMain) G.actedMain = true;
        tryAttackDeclareHook(me, au, opp, null, () => resolveAttackGod(me, au, opp));
        if (G && G.winner === null && G.forceEndTurn) { G.forceEndTurn = false; finishEndTurnAfterCap(); return; }
        syncGameStateToPeer(); renderAll(); processModalQueue(); return;
      }
    }
    showFloatingInspector(opp.godId, null, e.clientX, true);
  });
  document.getElementById('view-duel').addEventListener('click', () => {
    if (selectedHandIdx !== null || selectedAttackerUid !== null) {
      selectedHandIdx = null; selectedAttackerUid = null; renderAll();
    }
    hideFloatingInspector(true);
  });

  document.getElementById('btn-my-mat').addEventListener('click', () => { const me = G.players[G.perspective]; showZoneModal('自分のマナ', [...me.matReady, ...me.matTapped]); });
  document.getElementById('btn-my-grave').addEventListener('click', () => showZoneModal('自分の贄', G.players[G.perspective].grave));
  document.getElementById('btn-my-exile').addEventListener('click', () => showZoneModal('自分の除外', G.players[G.perspective].exile));
  document.getElementById('btn-opp-grave').addEventListener('click', () => showZoneModal('相手の贄', G.players[1 - G.perspective].grave));
  document.getElementById('btn-opp-exile').addEventListener('click', () => showZoneModal('相手の除外', G.players[1 - G.perspective].exile));
  document.getElementById('btn-close-generic').addEventListener('click', () => {
    if (genericModalMandatory) { pauseGenericModal(true); return; }
    closeGenericModal();
  });
  document.getElementById('btn-peek-board')?.addEventListener('click', () => pauseGenericModal(false));
  document.getElementById('btn-resume-generic')?.addEventListener('click', resumeGenericModal);

  document.getElementById('btn-ride-act')?.addEventListener('click', () => {
    if (!isMyControl() || activeBoardTarget) return;
    const me = G.players[G.perspective];
    const hosts = me.altar.filter(h => isRideHost(h));
    const pairs = [];
    hosts.forEach(h => {
      me.altar.filter(r => r !== h && !r.ridingUnder && r.detachedTurn !== G.turn).forEach(r => pairs.push({ h, r }));
    });
    if (!pairs.length) { showToast('現在ライドできる組み合わせがありません', 'info'); return; }
    const body = `<p class="text-xs text-[#d6c6af] mb-2">【ライド】持ちユニットの上に味方ユニットを重ねます。破壊される際、下のカードが身代わりになります。</p>
      <div class="space-y-1.5 max-h-72 overflow-y-auto">${pairs.map(({ h, r }) => `<button data-man-ride-h="${h.uid}" data-man-ride-r="${r.uid}" class="w-full text-left px-3 py-2 rounded bg-[#14241e] hover:bg-[#1e382e] border border-[#4f8f75] text-xs flex justify-between items-center gap-2">
        <span><b class="text-[#ece0cb]">${CARD_MAP[r.cid].name}</b> <span class="text-[#85d1b0]">→</span> <b class="text-[#9cd4bc]">${CARD_MAP[h.cid].name}</b> の上にライド</span>
        <span class="font-mono text-[10px] text-[#c29642] shrink-0">ATK ${effAtk(r)}</span>
      </button>`).join('')}</div>`;
    openGenericModal('【ライド実行】組み合わせを選択', body, `<button id="btn-man-ride-cancel" class="px-3 py-1.5 rounded bg-white/10 text-xs">閉じる</button>`, { mandatory: false });
    document.getElementById('btn-man-ride-cancel')?.addEventListener('click', closeGenericModal);
    document.querySelectorAll('[data-man-ride-h]').forEach(b => b.addEventListener('click', () => {
      const h = me.altar.find(x => x.uid === Number(b.dataset.manRideH));
      const r = me.altar.find(x => x.uid === Number(b.dataset.manRideR));
      closeGenericModal();
      if (h && r && !r.ridingUnder && r.detachedTurn !== G.turn) {
        const hi = me.altar.indexOf(h);
        if (hi !== -1) {
          me.altar.splice(hi, 1);
          r.ridingUnder = h.cid;
          r.ridingUnderTurn = h.summonedThisTurn ? G.turn : null;
          if (!G.matPlaced && !G.actedMain) G.actedMain = true;
          SFX.spell();
          addLog(`【ライド】${CARD_MAP[r.cid].name} が ${CARD_MAP[h.cid].name} の上にライドした！`, 'accent');
          queueEffectBanner({ tag: 'ライド', title: CARD_MAP[r.cid].name, desc: `${CARD_MAP[h.cid].name}の上に騎乗！`, tone: 'gold', actor: me.label, duration: 1500 });
        }
      }
      syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
  });

  document.getElementById('btn-madness-act')?.addEventListener('click', () => {
    if (!isMyControl() || activeBoardTarget) return;
    const me = G.players[G.perspective];
    const items = [];
    me.altar.forEach(u => {
      const opts = getUnitMadnessOptions(me, u);
      if (opts.length) items.push({ u, opts });
    });
    if (!items.length) { showToast('現在発動できる狂気効果はありません', 'info'); return; }
    const body = `<p class="text-xs text-[#d6c6af] mb-2">対象ユニットを自壊させ、持っている<b class="text-[#ece0cb]">すべての狂気効果を重複して同時発動</b>します。（福音持ちなら同時に福音も発動）</p>
      <div class="space-y-2 max-h-72 overflow-y-auto">${items.map(({ u, opts }) => {
        const c = CARD_MAP[u.cid];
        return `<button data-mad-uid="${u.uid}" class="w-full text-left p-2.5 rounded-lg bg-[#29151e] hover:bg-[#381d29] border border-[#a66d88] space-y-1.5 transition">
          <div class="flex items-center justify-between text-xs"><span class="font-bold text-[#ece0cb]">⚡ [${c.cost ?? '-'}] ${c.name} を自壊させて全発動</span><span class="font-mono text-[#c29642]">ATK ${effAtk(u)}</span></div>
          <ul class="space-y-0.5 pl-3 text-[11px] text-[#f0dce6] list-disc">${opts.map(o => `<li>${o.label}</li>`).join('')}</ul>
        </button>`;
      }).join('')}</div>`;
    openGenericModal('【狂気発動】自壊させるユニットを選択（効果重複）', body, `<button id="btn-mad-cancel" class="px-3 py-1.5 rounded bg-white/10 text-xs">閉じる</button>`, { mandatory: false });
    document.getElementById('btn-mad-cancel')?.addEventListener('click', closeGenericModal);
    document.querySelectorAll('[data-mad-uid]').forEach(b => b.addEventListener('click', () => {
      const uid = Number(b.dataset.madUid);
      const u = me.altar.find(x => x.uid === uid);
      closeGenericModal();
      if (u) executeAllMadnessEffects(me, u);
      syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
  });

  document.getElementById('btn-nyar-act')?.addEventListener('click', () => {
    if (!isMyControl()) return;
    const me = G.players[G.perspective], opp = G.players[1 - G.perspective];
    if (me.godId !== 'S2-003' || me.usedNyarActTurn === G.turn) return;
    const can1 = usableManaCount(me) >= 1 && me.deck.length >= 4 && opp.altar.some(x => !x.immuneGodEffect);
    const can2 = me.hand.length >= 1;
    const can3 = me.hand.length >= 2 && me.deck.length >= 1;
    const can4 = me.altar.length >= 1;
    const body = `<p class="text-xs text-[#d6c6af] mb-2">1ターンに1回、以下の4つから1つを選んで発動できます。</p><div class="space-y-1.5">
      <button id="nyar-opt-1" ${can1 ? '' : 'disabled'} class="w-full text-left px-3 py-2 rounded bg-[#63161b] hover:bg-[#7d1b22] disabled:opacity-35 border border-[#b84a50] text-xs font-bold text-[#ece0cb]">▶ ① 1マナ＋山札4枚除外 → 相手ユニット1体を贄送り（免疫：ゴッド効果有効）</button>
      <button id="nyar-opt-2" ${can2 ? '' : 'disabled'} class="w-full text-left px-3 py-2 rounded bg-[#17100d] hover:bg-[#241713] disabled:opacity-35 border border-[#6b4535] text-xs font-bold text-[#ece0cb]">▶ ② 手札1枚を贄に置き、1枚ドロー</button>
      <button id="nyar-opt-3" ${can3 ? '' : 'disabled'} class="w-full text-left px-3 py-2 rounded bg-[#17100d] hover:bg-[#241713] disabled:opacity-35 border border-[#6b4535] text-xs font-bold text-[#ece0cb]">▶ ③ 手札2枚を除外し、山札上1枚をマナゾーンへ</button>
      <button id="nyar-opt-4" ${can4 ? '' : 'disabled'} class="w-full text-left px-3 py-2 rounded bg-[#17100d] hover:bg-[#241713] disabled:opacity-35 border border-[#6b4535] text-xs font-bold text-[#ece0cb]">▶ ④ 相手ターン終了時まで味方1体のATKを+500</button>
    </div>`;
    openGenericModal('【G・ニャルラトホテプ】混沌の策謀（1T1回）', body, `<button id="nyar-opt-cancel" class="px-3 py-1.5 rounded bg-white/10 text-xs">閉じる</button>`);
    document.getElementById('nyar-opt-cancel')?.addEventListener('click', closeGenericModal);
    document.getElementById('nyar-opt-1')?.addEventListener('click', () => {
      closeGenericModal(); me.usedNyarActTurn = G.turn; payCost(me, 1, 'tap');
      for (let k = 0; k < 4; k++) if (me.deck.length) pushExile(me, me.deck.pop());
      queueOppUnitPick(me, opp, { title: 'G・ニャルラトホテプ：贄に送る相手ユニットを選択', effect: 'destroy', filterFn: x => !x.immuneGodEffect, sourceName: 'G・ニャルラトホテプ' });
      syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('nyar-opt-2')?.addEventListener('click', () => {
      const listHtml = `<p class="text-xs text-[#d6c6af] mb-2">贄（墓地）に置く手札を1枚選んでください（その後1枚ドロー）。</p><div class="space-y-1.5">${me.hand.map((cid, idx) => {
        const c = CARD_MAP[cid];
        return modalCardOptionHtml(cid, {
          dataAttrs: `data-nyar2-idx="${idx}" data-nyar2-cid="${cid}"`,
          cls: 'bg-[#120b09] hover:bg-[#29151e] border-[#5c3b2e] hover:border-[#c48da8]',
          metaRightHtml: `<span class="font-mono text-[11px] text-[#e8c476] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="font-mono text-[11px] text-[#85d1b0] font-bold">ATK ${c.atk}</span>` : ''}`
        });
      }).join('')}</div>`;
      openGenericModal('【混沌の策謀 ②】贄に置く手札を1枚選択', listHtml, `<button id="btn-nyar2-cancel" class="px-3 py-1.5 rounded bg-white/10 text-xs">キャンセル</button>`);
      document.getElementById('btn-nyar2-cancel')?.addEventListener('click', closeGenericModal);
      document.querySelectorAll('[data-nyar2-idx]').forEach(btn => {
        btn.addEventListener('click', (e) => {
          if (e.target.closest('[data-open-detail-cid]')) return;
          const idx = Number(btn.dataset.nyar2Idx);
          closeGenericModal();
          me.usedNyarActTurn = G.turn;
          const [disc] = me.hand.splice(idx, 1);
          discardHandCardToGrave(me, disc);
          drawCards(me, 1);
          addLog(`【G・ニャルラトホテプ】${CARD_MAP[disc].name} を贄に置き1ドロー！`, 'accent');
          syncGameStateToPeer(); renderAll(); processModalQueue();
        });
      });
    });
    document.getElementById('nyar-opt-3')?.addEventListener('click', () => {
      const picked = new Set();
      const listHtml = `<div class="space-y-2">
        <div class="text-xs text-[#d6c6af]">除外する手札を <b id="nyar3-rem" class="text-[#f0959a]">2枚</b> 選んでください（山札上1枚をマナゾーンへ）。</div>
        <div class="space-y-1.5">${me.hand.map((cid, idx) => {
          const c = CARD_MAP[cid];
          return modalCardOptionHtml(cid, {
            dataAttrs: `data-nyar3-idx="${idx}" data-nyar3-cid="${cid}"`,
            cls: 'bg-[#120b09] hover:bg-[#381316] border-[#5c3b2e]',
            prefixHtml: `<span class="nyar3-chk inline-block w-4 text-center text-[#b5a289] shrink-0">☐</span>`,
            metaRightHtml: `<span class="font-mono text-[11px] text-[#e8c476] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="font-mono text-[11px] text-[#85d1b0] font-bold">ATK ${c.atk}</span>` : ''}`
          });
        }).join('')}</div>
      </div>`;
      openGenericModal('【混沌の策謀 ③】除外する手札を2枚選択', listHtml, `<button id="btn-nyar3-cancel" class="px-3 py-1.5 rounded bg-white/10 text-xs">キャンセル</button><button id="btn-nyar3-confirm" disabled class="px-4 py-1.5 rounded bg-[#9e1d24] hover:bg-[#b5252d] disabled:opacity-35 text-xs font-extrabold text-[#ece0cb]">選択した2枚を除外してマナ+1</button>`);
      document.getElementById('btn-nyar3-cancel')?.addEventListener('click', closeGenericModal);
      document.querySelectorAll('[data-nyar3-idx]').forEach(btn => {
        btn.addEventListener('click', (e) => {
          if (e.target.closest('[data-open-detail-cid]')) return;
          const idx = Number(btn.dataset.nyar3Idx);
          if (picked.has(idx)) {
            picked.delete(idx);
            btn.classList.remove('border-[#b8252c]', 'bg-[#421317]');
            btn.querySelector('.nyar3-chk').textContent = '☐';
          } else if (picked.size < 2) {
            picked.add(idx);
            btn.classList.add('border-[#b8252c]', 'bg-[#421317]');
            btn.querySelector('.nyar3-chk').textContent = '☑';
          }
          const remEl = document.getElementById('nyar3-rem');
          if (remEl) remEl.textContent = `${2 - picked.size}枚`;
          const conf = document.getElementById('btn-nyar3-confirm');
          if (conf) conf.disabled = picked.size !== 2;
        });
      });
      document.getElementById('btn-nyar3-confirm')?.addEventListener('click', () => {
        if (picked.size !== 2) return;
        closeGenericModal();
        me.usedNyarActTurn = G.turn;
        const idxs = [...picked].sort((a, b) => b - a);
        const names = [];
        idxs.forEach(i => { const [ex] = me.hand.splice(i, 1); pushExile(me, ex); names.push(CARD_MAP[ex].name); });
        if (me.deck.length) me.matReady.push(me.deck.pop());
        addLog(`【G・ニャルラトホテプ】${names.join('・')} を除外し山札上1枚をマナゾーンへ！`, 'accent');
        checkHandEmptyTriggers(me);
        syncGameStateToPeer(); renderAll(); processModalQueue();
      });
    });
    document.getElementById('nyar-opt-4')?.addEventListener('click', () => {
      const listHtml = `<p class="text-xs text-[#d6c6af] mb-2">相手ターン終了時までATKを+500する味方ユニットを1体選んでください。</p><div class="space-y-1.5">${me.altar.map(u => {
        const cur = effAtk(u);
        return modalCardOptionHtml(u.cid, {
          dataAttrs: `data-nyar4-uid="${u.uid}" data-nyar4-cid="${u.cid}"`,
          cls: 'bg-[#120b09] hover:bg-[#14241e]/80 border-[#5c3b2e] hover:border-[#4f8f75]',
          metaRightHtml: `<span class="font-mono text-[11px] text-[#85d1b0] font-bold">ATK ${cur} → ${cur + 500}</span>`
        });
      }).join('')}</div>`;
      openGenericModal('【混沌の策謀 ④】ATK+500する味方ユニットを選択', listHtml, `<button id="btn-nyar4-cancel" class="px-3 py-1.5 rounded bg-white/10 text-xs">キャンセル</button>`);
      document.getElementById('btn-nyar4-cancel')?.addEventListener('click', closeGenericModal);
      document.querySelectorAll('[data-nyar4-uid]').forEach(btn => {
        const u = me.altar.find(x => x.uid === Number(btn.dataset.nyar4Uid));
        btn.addEventListener('click', (e) => {
          if (e.target.closest('[data-open-detail-cid]')) return;
          closeGenericModal();
          if (!u) return;
          me.usedNyarActTurn = G.turn;
          u.tempAtkMod = (u.tempAtkMod || 0) + 500;
          u.tempAtkUntilTurn = G.turn + 1;
          addLog(`【G・ニャルラトホテプ】${CARD_MAP[u.cid].name} のATKを相手ターン終了時まで+500！`, 'accent');
          syncGameStateToPeer(); renderAll();
        });
      });
    });
  });
  document.getElementById('btn-s009-revive')?.addEventListener('click', () => {
    if (!isMyControl() || activeBoardTarget) return;
    const me = G.players[G.perspective];
    if (!me.magicCircles.includes('S1-009') || me.s009UsedTurn === G.turn || altarSlots(me) >= 6) return;
    const cands = [...new Set(me.grave.filter(g => ['神話生物','探索者'].includes(CARD_MAP[g].type) && !(CARD_MAP[g].text || '').includes('贄から出せない') && effectiveCost(me, g) <= usableManaCount(me)))];
    if (!cands.length) { showToast('コストを支払って贄から出せるユニットがいません', 'warn'); return; }
    openGenericModal(
      '[テレパシー媒体]イソグサ像：コストを支払って贄から召喚（1ターンに1度）',
      `<div class="space-y-1.5">${cands.map(cid => {
        const c = CARD_MAP[cid], cst = effectiveCost(me, cid);
        return modalCardOptionHtml(cid, {
          dataAttrs: `data-s009-cid="${cid}"`,
          cls: 'bg-[#120b09] hover:bg-[#14241e] border-[#4c2f25] hover:border-[#6bb897] text-[#ece0cb]',
          metaRightHtml: `<span class="font-mono text-[11px] text-[#e8c476] font-bold">Cost ${cst}</span><span class="font-mono text-[11px] text-[#85d1b0] font-bold">ATK ${c.atk ?? 0}</span>`
        });
      }).join('')}</div>`,
      `<button id="btn-s009-cancel" class="px-3 py-1.5 rounded-lg bg-white/[0.06] text-xs font-bold text-[#d6c6af]">キャンセル</button>`
    );
    document.querySelectorAll('[data-s009-cid]').forEach(btn => btn.addEventListener('click', (e) => {
      if (e.target.closest('[data-open-detail-cid]')) return;
      const cid = btn.dataset.s009Cid, cst = effectiveCost(me, cid);
      const gi = me.grave.indexOf(cid);
      if (gi !== -1) {
        me.grave.splice(gi, 1);
        payCost(me, cst, 'tap');
        me.s009UsedTurn = G.turn;
        G.actedMain = true;
        summonUnit(me, cid, false, { source: 'grave' });
      }
      closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    document.getElementById('btn-s009-cancel')?.addEventListener('click', closeGenericModal);
  });
  document.getElementById('btn-s2069-act')?.addEventListener('click', () => {
    if (!isMyControl() || activeBoardTarget) return;
    const me = G.players[G.perspective];
    if (activateS2069(me)) { syncGameStateToPeer(); renderAll(); processModalQueue(); }
  });
  document.getElementById('btn-niekurai-act')?.addEventListener('click', () => {
    if (!isMyControl() || activeBoardTarget) return;
    const me = G.players[G.perspective];
    const opts = getNiekuraiOptions(me);
    if (!opts.length) return;
    if (opts.length === 1) {
      executeNiekurai(me, opts[0].unit);
      syncGameStateToPeer(); renderAll(); processModalQueue();
      return;
    }
    const body = `<p class="text-xs text-[#d6c6af] mb-2">発動する【贄喰らい】効果を選んでください。</p><div class="space-y-1.5">${opts.map((o, i) => `<button data-nk-i="${i}" class="w-full text-left px-3 py-2 rounded bg-[#120b09] hover:bg-[#381316] border border-[#b84a50] text-xs font-bold text-[#ece0cb]">${CARD_MAP[o.unit.cid].name}：${o.label}</button>`).join('')}</div>`;
    openGenericModal('【贄喰らい】発動選択', body, `<button id="btn-nk-cancel" class="px-3 py-1.5 rounded bg-white/10 text-xs">キャンセル</button>`);
    document.getElementById('btn-nk-cancel')?.addEventListener('click', closeGenericModal);
    document.querySelectorAll('[data-nk-i]').forEach(b => b.addEventListener('click', () => {
      const opt = opts[Number(b.dataset.nkI)];
      closeGenericModal();
      if (opt) executeNiekurai(me, opt.unit);
      syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
  });
  document.getElementById('btn-s2142-sign')?.addEventListener('click', () => {
    if (!isMyControl() || activeBoardTarget) return;
    const me = G.players[G.perspective], opp = G.players[1 - G.perspective];
    if (!me.signs.includes('S2-142') || !canAffordSign(me, 'S2-142')) return;
    triggerSignEffect(me, opp, 'S2-142');
    syncGameStateToPeer(); renderAll(); processModalQueue();
  });
  document.getElementById('btn-s021-area')?.addEventListener('click', () => {
    if (!isMyControl() || activeBoardTarget) return;
    const me = G.players[G.perspective];
    if (!me.altar.some(u => u.cid === 'S1-021' && !u.silenced && !u.stunned) || !getS021AreaOptions(me).length) return;
    pendingModalQueue.push({ type: 's021_area_pick', pid: me.pid });
    processModalQueue();
  });
  document.getElementById('btn-s070-revive').addEventListener('click', () => {
    if (!isMyControl()) return;
    const me = G.players[G.perspective];
    if (!me.grave.includes('S1-070')) return;
    if (me.grave.filter(g => CARD_MAP[g].name.includes('無形の落とし子')).length < 3) return;
    me.grave.splice(me.grave.indexOf('S1-070'), 1); pushExile(me, 'S1-070');
    addLog(`[不定形の存在]無形の落とし子 を除外して贄効果を発動！`, 'accent');
    queueGravePick(me, {
      title: '[不定形の存在]無形の落とし子：追加で除外する落とし子を1体選択',
      count: 1,
      filterFn: g => CARD_MAP[g].name.includes('無形の落とし子'),
      autoSortFn: (a, b) => (CARD_MAP[a].atk || 0) - (CARD_MAP[b].atk || 0),
      onConfirm: cids => {
        if (cids[0]) { pushExile(me, cids[0]); addLog(`贄の ${CARD_MAP[cids[0]].name} を除外`, 'info'); }
        queueGravePick(me, {
          title: '[不定形の存在]無形の落とし子：無コスト召喚する落とし子を1体選択',
          count: 1,
          filterFn: g => CARD_MAP[g].name.includes('無形の落とし子'),
          autoSortFn: (a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0),
          onConfirm: rev => { if (rev[0]) summonUnit(me, rev[0], true, { source: 'grave' }); }
        });
      }
    });
    syncGameStateToPeer(); renderAll(); processModalQueue();
  });

  document.getElementById('chat-form').addEventListener('submit', (e) => {
    e.preventDefault(); const inp = document.getElementById('chat-input'), txt = inp.value.trim(); if (!txt || !G) return;
    const sender = G.players[G.perspective].label; addLog(`💬 ${sender}: ${txt}`, 'accent');
    if (G.mode === 'online') sendNet({ type: 'CHAT', sender, text: txt }); inp.value = ''; renderAll();
  });

  document.getElementById('btn-share-state').addEventListener('click', () => {
    const code = btoa(unescape(encodeURIComponent(JSON.stringify(G))));
    openGenericModal('盤面スナップショット共有', `<p class="text-[#d6c6af]">コードをコピーして友人に送るか、貼り付けて盤面を復元できます。</p><textarea id="share-state-ta" aria-label="盤面スナップショットコード" rows="5" class="w-full bg-[#120b09] border border-[#845f4d] rounded-lg p-2 font-mono text-[10px] text-[#a3bed4]">${code}</textarea>`,
      `<button id="btn-copy-state" class="px-3 py-1.5 rounded-lg bg-[#9e1d24] hover:bg-[#b5252d] border border-[#c74a51]/60 text-xs font-bold text-[#f5ece2]">コピー</button><button id="btn-load-state" class="px-3 py-1.5 rounded-lg bg-[#234d3e] hover:bg-[#2d614e] border border-[#4f8f75]/60 text-xs font-bold text-[#f5ece2]">復元</button>`);
    document.getElementById('btn-copy-state').addEventListener('click', () => copyText(document.getElementById('share-state-ta').value));
    document.getElementById('btn-load-state').addEventListener('click', () => { try { G = JSON.parse(decodeURIComponent(escape(atob(document.getElementById('share-state-ta').value.trim())))); closeGenericModal(); renderAll(); showToast('盤面を復元しました！'); } catch (e) { showToast('コードが不正です', 'danger'); } });
  });

  ['db-search', 'db-type', 'db-cost', 'db-set', 'db-sort', 'db-kw'].forEach(id => document.getElementById(id)?.addEventListener('input', renderBuilderCatalog));
  ['db-type', 'db-cost', 'db-set', 'db-sort', 'db-kw'].forEach(id => document.getElementById(id)?.addEventListener('change', renderBuilderCatalog));
  document.getElementById('btn-db-search-clear')?.addEventListener('click', () => {
    const sEl = document.getElementById('db-search');
    if (sEl) { sEl.value = ''; sEl.focus(); }
    renderBuilderCatalog();
  });
  document.getElementById('btn-filter-usable')?.addEventListener('click', () => {
    builderFilterUsableOnly = !builderFilterUsableOnly;
    renderBuilderCatalog();
  });
  document.getElementById('btn-filter-indeck')?.addEventListener('click', () => {
    builderFilterInDeckOnly = !builderFilterInDeckOnly;
    renderBuilderCatalog();
  });
  document.getElementById('btn-db-reset-filters')?.addEventListener('click', resetBuilderFilters);
  document.getElementById('btn-sd-tab-saved')?.addEventListener('click', () => setBuilderSavedTab('saved'));
  document.getElementById('btn-sd-tab-starters')?.addEventListener('click', () => setBuilderSavedTab('starters'));
  document.getElementById('btn-backup-all-decks')?.addEventListener('click', exportAllSavedDecksJson);
  document.getElementById('btn-builder-inspect-god')?.addEventListener('click', (e) => {
    showFloatingInspector(customDeck.god_id, null, e.clientX, true);
  });
  document.getElementById('btn-builder-list-sort')?.addEventListener('click', () => {
    builderListSort = builderListSort === 'cost' ? 'type' : 'cost';
    renderBuilderDeckPane();
  });
  document.getElementById('builder-god-select').addEventListener('change', (e) => { setBuilderGod(e.target.value); });
  document.querySelectorAll('.btn-load-starter').forEach(b => b.addEventListener('click', () => {
    const st = STARTER_DECKS[Number(b.dataset.loadStarter)];
    if (!st) return;
    confirmUnsavedBuilderSwitch(() => {
      customDeck = { id: null, name: makeUniqueDeckName(`${st.name}（改）`), god_id: st.god_id, cards: st.cards.map(x => [...x]) };
      builderHasUnsavedEdits = false;
      saveCustomDeck();
      populateDeckSelects();
      renderBuilder();
      showToast(`${st.name} を新規下書きとして読み込みました`);
    });
  }));
  document.getElementById('btn-save-deck')?.addEventListener('click', saveCurrentDeckToSlot);
  document.getElementById('btn-save-as-deck')?.addEventListener('click', () => saveCurrentDeckAsNew());
  document.getElementById('btn-new-deck')?.addEventListener('click', startNewEmptyDeck);
  document.getElementById('builder-deck-name')?.addEventListener('input', (e) => {
    customDeck.name = e.target.value;
    builderHasUnsavedEdits = true;
    saveCustomDeck();
    renderBuilderDeckPane();
  });
  document.getElementById('builder-deck-name')?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { e.preventDefault(); saveCurrentDeckToSlot(); }
  });
  document.getElementById('btn-clear-deck').addEventListener('click', () => {
    const total = customDeck.cards.reduce((s, [, n]) => s + n, 0);
    if (total === 0) return;
    openGenericModal(
      '編集中のデッキをクリアしますか？',
      `<p class="text-xs text-[#d6c6af] leading-relaxed">現在編成中の <strong class="text-[#ece0cb]">${escHtml(customDeck.name || 'カスタムデッキ')}</strong>（計${total}枚）を空にします。保存済みデッキは残ります。</p>`,
      `<button id="btn-clear-cancel" type="button" class="px-3 py-1.5 rounded bg-white/[0.06] hover:bg-white/[0.12] border border-[#5c3b2e] text-xs font-semibold text-[#ece0cb]">キャンセル</button><button id="btn-clear-ok" type="button" class="px-3.5 py-1.5 rounded bg-[#9e1d24] hover:bg-[#b5252d] text-xs font-bold text-[#ece0cb]">デッキをクリア</button>`,
      { mandatory: false }
    );
    document.getElementById('btn-clear-cancel')?.addEventListener('click', closeGenericModal);
    document.getElementById('btn-clear-ok')?.addEventListener('click', () => {
      customDeck.cards = [];
      builderHasUnsavedEdits = true;
      saveCustomDeck();
      populateDeckSelects();
      renderBuilder();
      closeGenericModal();
      showToast('編成中のデッキをクリアしました', 'info');
    });
  });
  document.getElementById('btn-export-deck').addEventListener('click', (e) => copyText(encodeDeckCode(customDeck), e.currentTarget));
  document.getElementById('btn-download-deck')?.addEventListener('click', () => {
    const safeName = (customDeck.name || 'custom_deck').replace(/[\\\/:*?"<>|]/g, '_');
    const blob = new Blob([JSON.stringify(customDeck, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = `${safeName}.json`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    showToast(`「${safeName}.json」を書き出しました`);
  });
  document.getElementById('btn-import-deck').addEventListener('click', () => openDeckImportModal('builder'));
  document.getElementById('btn-sfx-config').addEventListener('click', openSfxModal);
  document.getElementById('btn-sfx-config-duel').addEventListener('click', openSfxModal);
  document.getElementById('btn-close-sfx-modal').addEventListener('click', () => document.getElementById('modal-sfx-settings').classList.add('hidden'));
  document.getElementById('modal-sfx-settings').addEventListener('click', (e) => { if (e.target.id === 'modal-sfx-settings') e.currentTarget.classList.add('hidden'); });
  document.getElementById('btn-reset-all-sfx').addEventListener('click', () => {
    const cnt = Object.keys(customSfxMap).length;
    if (cnt === 0) { showToast('差し替え済みのカスタムSEはありません', 'info'); return; }
    document.getElementById('modal-sfx-settings').classList.add('hidden');
    openGenericModal(
      'すべてのカスタム効果音を初期化しますか？',
      `<p class="text-xs text-[#d6c6af] leading-relaxed">ブラウザに保存されている <strong class="text-[#ece0cb]">${cnt}件</strong> のカスタムMP3/WAVを削除し、内蔵SEへ戻します。この操作は取り消せません。</p>`,
      `<button id="btn-sfx-reset-cancel" type="button" class="px-3 py-1.5 rounded bg-white/[0.06] hover:bg-white/[0.12] border border-[#5c3b2e] text-xs font-semibold text-[#ece0cb]">キャンセル</button><button id="btn-sfx-reset-ok" type="button" class="px-3.5 py-1.5 rounded bg-[#9e1d24] hover:bg-[#b5252d] text-xs font-bold text-[#ece0cb]">すべて初期音に戻す</button>`,
      { mandatory: false }
    );
    document.getElementById('btn-sfx-reset-cancel')?.addEventListener('click', () => { closeGenericModal(); openSfxModal(); });
    document.getElementById('btn-sfx-reset-ok')?.addEventListener('click', () => { closeGenericModal(); clearAllCustomSfx(); openSfxModal(); });
  });
  document.getElementById('p2p-deck').addEventListener('change', updateLobbyDeckTag);
  document.getElementById('btn-p2-coin')?.addEventListener('click', () => {
    if (!G || !isMyControl()) return;
    const me = G.players[G.perspective];
    if (!me.coinAvail) return;
    me.coinAvail = false; me.matReady.push('__COIN__'); SFX.mana();
    addLog(`【神託マナ】${me.label}が後攻専用ボーナスを使用（このターン使用可能マナ+1）`, 'accent');
    queueEffectBanner({ tag: '神託マナ', title: '神託マナ発動 (+1)', desc: 'このターンだけ使用可能マナが+1された', tone: 'mana', actor: me.label, duration: 1300 });
    syncGameStateToPeer(); renderAll();
  });

  document.getElementById('btn-builder-play-cpu').addEventListener('click', () => {
    const total = customDeck.cards.reduce((s, [, n]) => s + n, 0);
    if (total !== 50) { showToast(`デッキはちょうど50枚にしてください（現在${total}枚）`, 'warn'); return; }
    const oppVal = document.getElementById('builder-cpu-opp-deck')?.value || document.getElementById('cpu-opp-deck').value;
    const oppDeck = resolveDeckSpec(oppVal);
    const oppCnt = oppDeck.cards.reduce((s, [, n]) => s + n, 0);
    if (oppCnt !== 50) { showToast(`CPU使用デッキはちょうど50枚にしてください（現在${oppCnt}枚）`, 'warn'); return; }
    const selVal = (getLinkedSavedDeck() && !isBuilderDirty()) ? `saved:${customDeck.id}` : 'custom';
    saveCustomDeck();
    populateDeckSelects(selVal, oppVal);
    const myName = document.getElementById('p2p-name').value.trim() || 'あなた';
    const oppLabel = oppVal === 'random' ? 'CPU' : `CPU（${oppDeck.name || 'カスタム'}）`;
    initGame('cpu', customDeck, oppDeck, myName, oppLabel, false);
    switchTab('duel');
    showToast(oppVal === 'random' ? 'カスタムデッキ vs CPU（ランダム）で練習戦を開始しました！' : `カスタムデッキ vs ${oppDeck.name || 'CPU'} で練習戦を開始しました！`);
  });
  document.getElementById('btn-builder-play-online').addEventListener('click', () => {
    const total = customDeck.cards.reduce((s, [, n]) => s + n, 0);
    if (total !== 50) { showToast(`デッキはちょうど50枚にしてください（現在${total}枚）`, 'warn'); return; }
    const selVal = (getLinkedSavedDeck() && !isBuilderDirty()) ? `saved:${customDeck.id}` : 'custom';
    saveCustomDeck();
    populateDeckSelects(selVal);
    switchTab('lobby');
    setLobbyMode('online');
    document.getElementById('lobby-match-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    showToast('デッキを使用デッキにセットしました！そのままルーム作成・参加できます');
  });
});

document.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') {
    const bv = document.getElementById('view-builder');
    if (bv && !bv.classList.contains('hidden')) {
      e.preventDefault();
      saveCurrentDeckToSlot();
      return;
    }
  }
  if (e.key === 'Escape') {
    const leaveM = document.getElementById('modal-leave-duel');
    if (leaveM && !leaveM.classList.contains('hidden')) { leaveM.classList.add('hidden'); return; }
    const sfxM = document.getElementById('modal-sfx-settings');
    if (sfxM && !sfxM.classList.contains('hidden')) { sfxM.classList.add('hidden'); return; }
    const drM = document.getElementById('modal-duel-rules');
    if (drM && !drM.classList.contains('hidden')) { drM.classList.add('hidden'); return; }
    const fi = document.getElementById('floating-inspector');
    if (fi && !fi.classList.contains('hidden')) { hideFloatingInspector(true); return; }
    const genM = document.getElementById('modal-generic');
    if (genM && !genM.classList.contains('hidden')) {
      if (!genericModalMandatory) closeGenericModal();
      return;
    }
    const logD = document.getElementById('log-drawer');
    if (logD && !logD.classList.contains('hidden')) { logD.classList.add('hidden'); return; }
    if (!document.getElementById('view-duel').classList.contains('hidden') && G && isMyControl()) {
      selectedHandIdx = null; selectedAttackerUid = null; renderAll();
    }
    return;
  }
  if (document.getElementById('view-duel').classList.contains('hidden')) return;
  if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) return;
  if (!G || !isMyControl()) return;
  /* Space key mana-skip removed to prevent accidental loss of mana placement */
  if (e.key.toLowerCase() === 'e') { endTurn(); }
});
</script>
</body>
</html>
'''

out_html = (
    html_template
    .replace("__CARDS_JSON__", cards_json)
    .replace("__STARTERS_JSON__", starters_json)
    .replace("__APP_VERSION__", APP_VERSION)
    .replace("__TOTAL_CARDS__", total_cards_str)
)
out_path = ROOT / "index.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(out_html)

print(f"Generated {out_path} ({len(out_html):,} bytes, illustration-free geometric tabletop UI)")
