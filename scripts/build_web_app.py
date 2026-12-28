import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

with open(DATA_DIR / "set1_cards.json", "r", encoding="utf-8") as f:
    cards_data = json.load(f)
with open(DATA_DIR / "set1_starter_decks.json", "r", encoding="utf-8") as f:
    starters_data = json.load(f)

cards_compact = [{
    "id": c["id"], "num": c["number"], "is_god": bool(c.get("is_god")),
    "name": c["full_name"], "cost": c["cost"], "atk": c["atk"],
    "type": c["card_type"], "kw": c.get("keywords") or [],
    "text": c.get("text") or "", "orig": c.get("original_text") or "",
    "note": c.get("v13_note") or c.get("rebalance_note") or "",
    "flavor": c.get("flavor") or "",
} for c in cards_data["cards"]]

starters_compact = [{
    "id": d["id"], "name": d["name"], "archetype": d["archetype"],
    "desc": d["description"], "god_id": d["god_card"]["card_id"],
    "cards": [[x["card_id"], x["count"]] for x in d["cards"]],
} for d in starters_data["decks"]]

cards_json = json.dumps(cards_compact, ensure_ascii=False)
starters_json = json.dumps(starters_compact, ensure_ascii=False)

html_template = r'''<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>クトゥルフTCG — 禁断の祭壇オンライン (Set1 v1.3)</title>
  <script src="https://cdn.tailwindcss.com/3.4.17"></script>
  <script src="https://unpkg.com/lucide@0.460.0/dist/umd/lucide.min.js"></script>
  <script src="https://unpkg.com/peerjs@1.5.4/dist/peerjs.min.js"></script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@600;700;800&family=Noto+Sans+JP:wght@400;500;700;800&family=Shippori+Mincho:wght@600;700;800&display=swap');
    :root {
      --bg-edge: #0f1115;
      --bg-mat: #14181f;
      --bg-bar: rgba(15, 17, 21, 0.96);
      --surface-panel: #181c22;
      --surface-inset: #12151a;
      --surface-card: #20252e;
      --surface-card-spell: #261e24;
      --surface-card-dim: #15181e;
      --surface-overlay: #181c22;
      --border-main: #3b4454;
      --border-subtle: rgba(255, 255, 255, 0.09);
      --text-primary: #f3f5f8;
      --text-secondary: #9aa3b2;
      --accent-action: #e2b14a;
      --accent-action-fg: #111317;
      --accent-target: #d9434e;
      --accent-mana: #2ea885;
      --accent-grave: #8b7ab8;
      --buff: #4cc29e;
      --debuff: #e86670;
    }
    * { box-sizing: border-box; }
    body {
      font-family: 'Noto Sans JP', system-ui, sans-serif;
      background-color: var(--bg-edge);
      color: var(--text-primary);
      min-height: 100vh;
    }
    .font-serif-jp, .disp { font-family: 'Shippori Mincho', Georgia, serif; }
    .num { font-family: 'JetBrains Mono', ui-monospace, monospace; font-variant-numeric: tabular-nums; }
    .surface-panel {
      background: var(--surface-panel);
      border: 1px solid rgba(255, 255, 255, 0.10);
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.32);
    }
    .surface-inset {
      background: var(--surface-inset);
      border: 1px solid var(--border-subtle);
    }
    .brass-panel {
      background: var(--surface-panel);
      border: 1px solid var(--border-main);
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.48);
    }
    .playmat {
      position: relative;
      background-color: var(--bg-mat);
      background-image:
        linear-gradient(180deg, rgba(255, 255, 255, 0.02) 0%, rgba(0, 0, 0, 0.16) 100%);
    }
    .playmat::before {
      content: "";
      position: absolute;
      inset: 10px;
      pointer-events: none;
      border: 1px solid rgba(255, 255, 255, 0.06);
      border-radius: 6px;
    }
    .tcg-card {
      position: relative;
      width: 112px;
      height: 140px;
      background: var(--surface-card);
      border: 1.5px solid var(--border-main);
      border-radius: 5px;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.65);
      transition: transform 0.14s cubic-bezier(.2,.8,.2,1), border-color 0.14s ease, opacity 0.14s ease, outline-color 0.14s ease;
      user-select: none;
      touch-action: manipulation;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 6px 7px;
      flex-shrink: 0;
      cursor: pointer;
    }
    .builder-card {
      position: relative;
      width: 100%;
      min-height: 176px;
      background: #1d2129;
      border: 1px solid rgba(255, 255, 255, 0.10);
      border-radius: 8px;
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.45);
      transition: border-color 0.15s ease, box-shadow 0.15s ease, transform 0.15s ease;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      overflow: hidden;
      cursor: pointer;
    }
    .builder-card:hover {
      border-color: rgba(207, 148, 78, 0.65);
      box-shadow: 0 6px 18px rgba(0, 0, 0, 0.62);
      transform: translateY(-2px);
    }
    .tcg-card.is-spell { background: var(--surface-card-spell); }
    .tcg-card.is-dim { opacity: 0.50; filter: saturate(0.55); background: var(--surface-card-dim); }
    .tcg-card:hover { transform: translateY(-7px); z-index: 28; }
    .hand-card { width: 114px; height: 132px; }
    .hand-card:hover { transform: translateY(-10px) scale(1.02); z-index: 40; }
    .card-playable, .card-attackable {
      border-color: var(--accent-action) !important;
      transform: translateY(-4px);
    }
    .card-selected {
      border-color: #e4ab63 !important;
      outline: 2px solid #e4ab63;
      outline-offset: 2px;
      transform: translateY(-10px) scale(1.02) !important;
      z-index: 45;
    }
    .card-target {
      border-color: var(--accent-target) !important;
      outline: 2px solid var(--accent-target);
      outline-offset: 2px;
      animation: pulseTarget 1.15s infinite;
    }
    @keyframes pulseTarget {
      0%, 100% { box-shadow: 0 0 0 1px rgba(196, 40, 54, 0.75), 0 0 16px rgba(196, 40, 54, 0.32); }
      50% { box-shadow: 0 0 0 3px rgba(196, 40, 54, 0.95), 0 0 26px rgba(196, 40, 54, 0.58); }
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
      background: linear-gradient(180deg, #deb070 0%, #a87236 100%);
      clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%);
      font-variant-numeric: tabular-nums;
    }
    .atk-plate {
      padding: 1px 7px;
      font-family: 'JetBrains Mono', monospace;
      font-size: 15px;
      font-weight: 800;
      line-height: 1.15;
      background: rgba(5, 3, 7, 0.72);
      border: 1px solid var(--border-main);
      border-radius: 3px;
      font-variant-numeric: tabular-nums;
    }
    .seal-diamond {
      width: 11px; height: 11px;
      transform: rotate(45deg);
      border-radius: 1.5px;
      transition: all 0.2s ease;
    }
    .seal-intact {
      background: linear-gradient(135deg, #d8a25e 0%, #8f5c2a 100%);
      border: 1px solid #ecc68c;
      box-shadow: 0 0 6px rgba(207, 148, 78, 0.35);
    }
    .seal-broken {
      background: transparent;
      border: 1px dashed rgba(196, 40, 54, 0.48);
    }
    .sleeve-back {
      width: 16px; height: 24px;
      border-radius: 2px;
      background: linear-gradient(150deg, #1b131f 0%, #0b070d 100%);
      border: 1px solid rgba(102, 73, 52, 0.72);
      display: inline-flex; align-items: center; justify-content: center;
      box-shadow: 0 2px 5px rgba(0,0,0,0.7);
    }
    .sleeve-back::after {
      content: "";
      width: 5px; height: 5px;
      transform: rotate(45deg);
      border: 1px solid rgba(207, 148, 78, 0.65);
    }
    .god-awakened {
      border-color: var(--accent-target) !important;
      box-shadow: 0 0 0 1px rgba(196, 40, 54, 0.6), 0 0 18px rgba(196, 40, 54, 0.35);
    }
    .card-guardian {
      border-color: rgba(56, 189, 248, 0.72);
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.65), inset 0 0 0 1px rgba(56, 189, 248, 0.22), 0 0 10px rgba(56, 189, 248, 0.16);
    }
    .card-ward {
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.65), inset 0 0 0 1px rgba(251, 191, 36, 0.28), 0 0 12px rgba(251, 191, 36, 0.22);
    }
    .card-stunned {
      border-color: rgba(244, 63, 94, 0.55);
      filter: saturate(0.65);
    }
    .card-pierce {
      border-color: rgba(251, 146, 60, 0.65);
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.65), inset 0 0 0 1px rgba(251, 146, 60, 0.18);
    }
    .card-deathlink {
      border-color: rgba(244, 63, 94, 0.62);
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.65), inset 0 0 0 1px rgba(244, 63, 94, 0.18);
    }
    .card-stealth {
      border-color: rgba(129, 140, 248, 0.62);
      border-style: dashed;
    }
    .card-kago {
      border-color: rgba(45, 212, 191, 0.65);
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.65), inset 0 0 0 1px rgba(45, 212, 191, 0.18);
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
      top: -7px;
      right: -6px;
      display: flex;
      align-items: center;
      gap: 2px;
      z-index: 7;
      pointer-events: none;
    }
    .mini-crest {
      width: 20px;
      height: 20px;
      border-radius: 9999px;
      border: 1.5px solid currentColor;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.65);
    }
    .atk-plate {
      display: inline-flex;
      align-items: center;
      gap: 3px;
    }
    .guardian-crest {
      position: absolute;
      top: -6px;
      right: -6px;
      width: 21px;
      height: 21px;
      border-radius: 9999px;
      background: linear-gradient(180deg, #0c4a6e 0%, #082f49 100%);
      border: 1.5px solid #7dd3fc;
      color: #e0f2fe;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 2px 8px rgba(14, 165, 233, 0.55);
      z-index: 6;
      pointer-events: none;
    }
    .ward-crest {
      position: absolute;
      top: -6px;
      left: 24px;
      width: 19px;
      height: 19px;
      border-radius: 9999px;
      background: linear-gradient(180deg, #78350f 0%, #451a03 100%);
      border: 1.5px solid #fcd34d;
      color: #fef3c7;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 2px 8px rgba(245, 158, 11, 0.5);
      z-index: 6;
      pointer-events: none;
    }
    .kw-pill {
      display: inline-flex;
      align-items: center;
      gap: 3px;
      padding: 1px 5px;
      border-radius: 3px;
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
    .scrollbar-thin::-webkit-scrollbar { height: 5px; width: 5px; }
    .scrollbar-thin::-webkit-scrollbar-track { background: transparent; }
    .scrollbar-thin::-webkit-scrollbar-thumb { background: rgba(180, 128, 72, 0.32); border-radius: 9999px; }
    .no-scrollbar::-webkit-scrollbar { display: none; }
    .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
    @media (max-width: 1023px) {
      input, select, textarea { font-size: 16px !important; }
      .tcg-card:hover, .hand-card:hover { transform: none; }
    }
  </style>
</head>
<body class="text-[#e2e6ec] antialiased">
  <div id="cutin-layer" class="fixed inset-0 z-50 pointer-events-none flex items-center justify-center hidden"></div>
  <div id="turn-banner-layer" class="fixed inset-0 z-50 pointer-events-none flex items-center justify-center hidden"></div>
  <div id="effect-banner-layer" class="fixed top-[56px] left-1/2 -translate-x-1/2 z-40 pointer-events-none w-[440px] max-w-[92vw] hidden"></div>

  <!-- Top Navigation -->
  <header id="main-header" class="sticky top-0 z-40 border-b border-[#3b4454]/45 bg-[#12151a]/95 backdrop-blur-md">
    <div class="max-w-[1440px] mx-auto px-2.5 sm:px-4 py-1.5 sm:py-2 flex flex-col md:flex-row md:items-center md:justify-between gap-1.5 md:gap-2">
      <div class="flex items-center justify-between gap-2">
        <div class="flex items-center gap-2">
          <div class="w-7 h-7 sm:w-8 sm:h-8 rounded-lg bg-[#0f141e] border border-[#d4b06a]/45 flex items-center justify-center shrink-0">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#d4b06a" stroke-width="1.6">
              <polygon points="12 2 21 7 21 17 12 22 3 17 3 7" />
              <circle cx="12" cy="12" r="3.2" />
              <line x1="12" y1="2" x2="12" y2="8.8" />
              <line x1="12" y1="15.2" x2="12" y2="22" />
            </svg>
          </div>
          <div class="flex items-baseline gap-1.5">
            <h1 class="font-serif-jp text-sm sm:text-base font-bold tracking-wider text-[#f5f7fa] leading-none">クトゥルフTCG</h1>
            <span class="text-[10px] font-mono font-semibold text-[#d4b06a] bg-[#d4b06a]/10 border border-[#d4b06a]/30 px-1.5 py-0.5 rounded">v1.3</span>
          </div>
        </div>

        <div class="flex items-center gap-1.5 md:hidden">
          <span id="online-status-pill-m" class="inline-flex items-center gap-1 px-2 py-1 rounded bg-[#0c1017] border border-white/[0.08] text-[10px] font-semibold text-[#c5ccd6]">
            <span id="online-dot-m" class="w-1.5 h-1.5 rounded-full bg-[#646d7d]"></span>
            <span id="online-status-text-m">オフライン</span>
          </span>
          <button id="btn-sound-m" title="効果音オン/オフ" class="p-1.5 rounded bg-[#0c1017] border border-white/[0.08] text-[#c5ccd6]">
            <i data-lucide="volume-2" class="w-4 h-4"></i>
          </button>
        </div>
      </div>

      <nav class="grid grid-cols-4 md:flex items-center gap-1 bg-[#0c1017] p-1 rounded-lg border border-white/[0.08]">
        <button id="tab-lobby" class="nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-bold transition bg-[#d4b06a] text-[#090c12] shadow-sm text-center whitespace-nowrap">ロビー</button>
        <button id="tab-duel" class="nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-semibold transition text-[#9aa3b2] hover:text-[#f5f7fa] hover:bg-white/[0.04] text-center whitespace-nowrap">祭壇盤面</button>
        <button id="tab-builder" class="nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-semibold transition text-[#9aa3b2] hover:text-[#f5f7fa] hover:bg-white/[0.04] text-center whitespace-nowrap">構築(97)</button>
        <button id="tab-rules" class="nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-semibold transition text-[#9aa3b2] hover:text-[#f5f7fa] hover:bg-white/[0.04] text-center whitespace-nowrap">ルール</button>
      </nav>

      <div class="hidden md:flex items-center gap-2">
        <span id="online-status-pill" class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-[#0c1017] border border-white/[0.08] text-[11px] font-semibold text-[#c5ccd6]">
          <span id="online-dot" class="w-1.5 h-1.5 rounded-full bg-[#646d7d]"></span>
          <span id="online-status-text">オフライン</span>
        </span>
        <button id="btn-sfx-config" title="効果音ラボ等のMP3を登録・差し替え" class="px-2 py-1 rounded-md bg-[#0c1017] border border-white/[0.08] text-[11px] font-semibold text-[#c5ccd6] hover:text-[#e2b14a] hover:border-[#e2b14a]/50 transition">SE設定</button>
        <button id="btn-sound" title="効果音オン/オフ" class="p-1.5 rounded-md bg-[#0c1017] border border-white/[0.08] text-[#c5ccd6] hover:text-[#d4b06a] hover:border-[#d4b06a]/40 transition">
          <i data-lucide="volume-2" class="w-4 h-4"></i>
        </button>
      </div>
    </div>
  </header>

  <div id="toast-box" class="fixed bottom-4 right-4 z-50 flex flex-col gap-2 pointer-events-none max-w-xs"></div>

  <!-- VIEW 0: LOBBY -->
  <main id="view-lobby" class="max-w-6xl mx-auto px-3 sm:px-4 py-5 space-y-5">
    <section class="surface-panel rounded-xl p-4 sm:p-5 space-y-3.5">
      <div class="flex flex-wrap items-end justify-between gap-2 border-b border-white/[0.07] pb-3">
        <div>
          <div class="text-[10px] font-mono uppercase tracking-[0.2em] text-[#d4b06a]">STARTER DECKS · SET 1</div>
          <h2 class="font-serif-jp text-lg font-bold text-white mt-0.5">第一弾 公式スターター3柱</h2>
        </div>
        <div class="text-[11px] text-[#9aa3b2]">
          <span class="px-2.5 py-1 rounded bg-white/[0.03] border border-white/[0.07]">3すくみ相性: <b class="text-[#7ae0c0]">クトゥルフ</b> › <b class="text-[#b8a8e0]">ツァトゥグア</b> › <b class="text-[#f0c869]">ハスター</b> › <b class="text-[#7ae0c0]">クトゥルフ</b></span>
        </div>
      </div>
      <div id="lobby-god-cards" class="grid grid-cols-1 md:grid-cols-3 gap-3"></div>
    </section>

    <section class="surface-panel rounded-xl p-5 space-y-4">
      <div class="flex flex-wrap items-end justify-between gap-2">
        <div>
          <div class="text-[10px] font-mono uppercase tracking-[0.18em] text-[#8ec0f0] flex items-center gap-1.5">
            <i data-lucide="globe" class="w-3 h-3"></i> ONLINE P2P DUEL
          </div>
          <h2 class="font-serif-jp text-base sm:text-lg font-bold text-white mt-0.5">オンラインルーム対戦</h2>
          <p class="text-xs text-[#9aa3b2] mt-1">ルームIDまたは招待URLを共有して、別々の端末から手札非公開で対戦します。</p>
        </div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
        <div>
          <label class="block text-[11px] text-[#9aa3b2] font-semibold mb-1">プレイヤー名</label>
          <input id="p2p-name" type="text" value="プレイヤー1" maxlength="16" class="w-full bg-[#070a10] border border-white/10 rounded-lg px-3 py-2 text-[#f5f7fa] font-medium focus:outline-none focus:border-[#d4b06a]" />
        </div>
        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="text-[11px] text-[#9aa3b2] font-semibold">使用デッキ</label>
            <span id="lobby-deck-tag" class="hidden text-[10px] font-bold text-[#e2b14a] px-1.5 py-0.5 rounded bg-[#e2b14a]/15 border border-[#e2b14a]/35">★ カスタム使用中</span>
          </div>
          <select id="p2p-deck" class="w-full bg-[#070a10] border border-white/10 rounded-lg px-2.5 py-2 text-[#f5f7fa] font-medium focus:outline-none focus:border-[#d4b06a]"></select>
        </div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div class="surface-inset rounded-lg p-4 space-y-2.5">
          <div class="text-[11px] font-bold text-[#c5ccd6] flex items-center gap-1.5">
            <span class="w-4 h-4 rounded bg-[#4a78a8]/22 text-[#8ec0f0] border border-indigo-400/30 text-[10px] inline-flex items-center justify-center font-mono">1</span>
            ルームを作る（ホスト）
          </div>
          <button id="btn-create-room" class="w-full py-2.5 rounded-lg bg-[#7a2433] hover:bg-[#932d3f] border border-[#b84456]/45 text-xs font-bold text-[#f3e6d6] flex items-center justify-center gap-1.5 transition">
            <i data-lucide="plus" class="w-3.5 h-3.5"></i> ルームを作成して待機
          </button>
          <div id="host-room-box" class="hidden space-y-2 pt-1">
            <div class="flex items-center justify-between bg-[#0c1017] border border-[#d4b06a]/40 rounded-md px-2.5 py-1.5">
              <span class="text-[10px] text-[#9aa3b2]">ROOM ID</span>
              <span id="host-room-id" class="font-mono text-sm font-bold text-[#e8cf95] tracking-wider">----</span>
            </div>
            <div class="flex gap-1.5">
              <button id="btn-copy-room-id" class="flex-1 py-1.5 rounded bg-white/[0.06] hover:bg-white/[0.12] text-[11px] font-semibold text-[#e2e6ec] transition">IDコピー</button>
              <button id="btn-copy-room-url" class="flex-1 py-1.5 rounded bg-[#238a6d]/80 hover:bg-[#2ba381] text-[11px] font-semibold text-white transition">招待URL</button>
            </div>
            <p id="host-wait-msg" class="text-[11px] text-[#8ec0f0] animate-pulse">相手の参加を待っています...</p>
          </div>
        </div>

        <div class="surface-inset rounded-lg p-4 space-y-2.5">
          <div class="text-[11px] font-bold text-[#c5ccd6] flex items-center gap-1.5">
            <span class="w-4 h-4 rounded bg-[#238a6d]/22 text-[#7ae0c0] border border-[#4cc29e]/30 text-[10px] inline-flex items-center justify-center font-mono">2</span>
            ルームに参加（ゲスト）
          </div>
          <input id="join-room-input" type="text" placeholder="ルームID (例: CTH-4829)" class="w-full bg-[#0c1017] border border-white/10 rounded-lg px-2.5 py-2 text-xs font-mono text-white uppercase focus:outline-none focus:border-[#4cc29e]" />
          <button id="btn-join-room" class="w-full py-2.5 rounded-lg bg-[#285947] hover:bg-[#326e58] border border-[#36b38f]/45 text-xs font-bold text-[#f3e6d6] flex items-center justify-center gap-1.5 transition">
            <i data-lucide="log-in" class="w-3.5 h-3.5"></i> ルームに参加する
          </button>
          <p id="join-status-msg" class="text-[11px] text-[#7b8494]">ホストのIDまたは招待URLで接続します。</p>
        </div>
      </div>

      <div id="p2p-connected-bar" class="hidden rounded-lg bg-[#132923]/90 border border-[#2ea885]/45 p-3 flex flex-wrap items-center justify-between gap-2">
        <div class="text-xs text-[#a8edd7] font-semibold" id="p2p-connected-text">接続完了</div>
        <button id="btn-p2p-start" class="px-4 py-1.5 rounded-md bg-[#d4b06a] hover:bg-[#e5c583] text-[#090c12] text-xs font-bold transition">対戦を開始</button>
      </div>

      <div class="surface-inset rounded-lg p-3.5 space-y-2.5">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="text-[11px] font-bold text-[#e2b14a] flex items-center gap-1.5">
            <span>ルール設定（公式v1.3：2ドロー・手札上限5→贄・マリガン・後攻神託マナ）</span>
          </div>
          <button id="btn-reset-rules" class="text-[10px] px-2 py-0.5 rounded bg-white/[0.05] hover:bg-white/[0.1] border border-white/10 text-[#c5ccd6] transition">公式v1.3に戻す</button>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2 text-[11px]">
          <label class="block">
            <span class="text-[10px] text-[#9aa3b2] block mb-1">通常ドロー枚数</span>
            <select id="rule-draw-count" class="w-full bg-[#070a10] border border-white/10 rounded px-2 py-1.5 text-[#f5f7fa]">
              <option value="2" selected>2枚（公式v1.3）</option>
              <option value="1">1枚（旧v1.2）</option>
            </select>
          </label>
          <label class="block">
            <span class="text-[10px] text-[#9aa3b2] block mb-1">初期手札</span>
            <select id="rule-init-hand" class="w-full bg-[#070a10] border border-white/10 rounded px-2 py-1.5 text-[#f5f7fa]">
              <option value="5" selected>5枚（公式v1.3・マリガンあり）</option>
              <option value="6">6枚（初期手札+1）</option>
            </select>
          </label>
          <label class="block">
            <span class="text-[10px] text-[#9aa3b2] block mb-1">先攻1ターン目ドロー</span>
            <select id="rule-t1-draw" class="w-full bg-[#070a10] border border-white/10 rounded px-2 py-1.5 text-[#f5f7fa]">
              <option value="0" selected>なし（公式v1.3）</option>
              <option value="1">あり（1枚ドロー）</option>
            </select>
          </label>
          <label class="block">
            <span class="text-[10px] text-[#9aa3b2] block mb-1">マナ増加方式</span>
            <select id="rule-auto-mana" class="w-full bg-[#070a10] border border-white/10 rounded px-2 py-1.5 text-[#f5f7fa]">
              <option value="0" selected>手札から配置（公式v1.3）</option>
              <option value="1">山札上から自動+1（テスト）</option>
            </select>
          </label>
        </div>
      </div>

      <div class="flex flex-wrap items-center justify-between gap-2.5 pt-3 border-t border-white/[0.08] text-xs">
        <div class="flex items-center flex-wrap gap-2">
          <span class="text-[11px] font-bold text-[#f3f5f8]">CPU練習戦</span>
          <span class="text-[11px] text-[#9aa3b2]">CPU使用デッキ：</span>
          <select id="cpu-opp-deck" class="bg-[#111419] border border-white/15 rounded-md px-2.5 py-1.5 text-[11px] text-[#f3f5f8] max-w-[230px]"></select>
          <button id="btn-import-cpu-deck" class="px-2.5 py-1.5 rounded-md bg-white/[0.05] hover:bg-white/[0.11] border border-white/10 text-[11px] font-semibold text-[#c5ccd6] transition whitespace-nowrap">CPU用にインポート</button>
        </div>
        <button id="btn-start-cpu-quick" class="px-3.5 py-1.5 rounded-md bg-[#e2b14a] hover:bg-[#edc266] text-xs font-bold text-[#111317] transition whitespace-nowrap">CPU練習戦へ</button>
      </div>
    </section>
  </main>

  <!-- VIEW 1: DUEL ARENA (100dvh PC-First Eldritch Archival Tabletop) -->
  <main id="view-duel" class="hidden h-dvh w-screen overflow-hidden flex flex-col playmat">

    <!-- OPPONENT STATUS STRIP (48px) -->
    <div class="relative z-20 h-[48px] shrink-0 px-3 sm:px-4 flex items-center justify-between gap-2 border-b border-[#3b4454]/45" style="background: var(--bg-bar);">
      <div class="flex items-center gap-2 sm:gap-3 min-w-0">
        <button id="btn-duel-lobby" class="px-2 py-1 rounded text-[11px] font-bold border border-[#3b4454]/50 bg-[#17111a] hover:border-[#e2b14a] text-[#f3f5f8] transition shrink-0" title="ロビーへ戻る">← ロビー</button>
        <button id="opp-god-card" class="group text-left pr-2.5 pl-1.5 py-1 rounded border border-[#3b4454]/60 bg-[#18121b] transition flex items-center gap-2 min-w-0">
          <div id="opp-god-sigil" class="w-7 h-7 rounded bg-[#12151a] border border-[#3b4454]/45 flex items-center justify-center shrink-0"></div>
          <div class="min-w-0 leading-tight">
            <div class="font-serif-jp text-xs font-bold text-[#f3f5f8] truncate" id="opp-god-name">G・ハスター</div>
            <div class="text-[10px] text-[#9aa3b2] truncate" id="opp-player-label">CPU</div>
          </div>
        </button>
        <div class="flex items-center gap-1.5 shrink-0">
          <div class="flex items-center gap-1.5" id="opp-seals-bar"></div>
          <span class="num text-[11px] font-bold text-[#e2b14a]" id="opp-seals-text">6/6</span>
        </div>
      </div>

      <div class="hidden xl:flex items-center gap-2" title="相手の手札">
        <div id="opp-hand-sleeves" class="flex items-center -space-x-1.5"></div>
        <span class="num text-[11px] text-[#9aa3b2]">手札 <b id="opp-hand-cnt" class="text-[#f3f5f8]">5</b></span>
      </div>

      <div class="flex items-center gap-2 sm:gap-3 text-[11px] num shrink-0">
        <span class="text-[#9aa3b2]">マナ <b id="opp-mat-cnt" class="text-[#36b38f]">0/0</b></span>
        <button id="btn-opp-grave" class="text-[#9aa3b2] hover:text-[#f3f5f8] transition">贄 <b id="opp-grave-cnt" class="text-[#c588cc]">0</b></button>
        <button id="btn-opp-exile" class="text-[#9aa3b2] hover:text-[#f3f5f8] transition">除外 <b id="opp-exile-cnt" class="text-[#e05561]">0</b></button>
        <span class="text-[#9aa3b2] hidden sm:inline">山札 <b id="opp-deck-cnt" class="text-[#f3f5f8]">39</b></span>
        <span class="h-3.5 w-px bg-[#3b4454]/40 hidden md:inline-block"></span>
        <label class="hidden md:flex items-center gap-1 text-[11px] text-[#9aa3b2] cursor-pointer" title="カードに0.26秒カーソルを合わせると詳細が浮かびます">
          <input id="chk-hover-inspect" type="checkbox" checked class="accent-[#e2b14a]" />
          <span>ホバー詳細</span>
        </label>
        <span id="test-rules-badge" class="hidden md:inline text-[10px] font-bold text-[#e2b14a] px-1.5 py-0.5 rounded border border-[#e2b14a]/45 bg-[#e2b14a]/10"></span>
        <span id="mode-badge" class="hidden sm:inline text-[10px] text-[#9aa3b2] px-1.5 py-0.5 rounded border border-[#3b4454]/40 bg-[#17111a]">CPU練習戦</span>
        <button id="btn-speed-duel" title="効果演出とCPUの進行速度を切替" class="px-2 py-0.5 rounded border border-[#3b4454]/45 bg-[#17111a] text-[10px] font-bold text-[#f3f5f8] hover:border-[#e2b14a] transition">演出:通常</button>
        <button id="btn-sfx-config-duel" title="効果音ラボ等のMP3を登録・差し替え" class="px-2 py-0.5 rounded border border-[#3b4454]/45 bg-[#17111a] text-[10px] font-bold text-[#f3f5f8] hover:border-[#e2b14a] transition">SE設定</button>
        <button id="btn-sound-duel" title="効果音オン/オフ" class="p-1 rounded border border-[#3b4454]/45 bg-[#17111a] text-[#f3f5f8] hover:border-[#e2b14a] transition">
          <i data-lucide="volume-2" class="w-3.5 h-3.5"></i>
        </button>
      </div>
    </div>

    <!-- OPPONENT ALTAR (Open Ritual Playmat - Zero Nested Boxes) -->
    <section class="relative z-10 flex-1 min-h-0 px-4 sm:px-8 py-2 flex items-center justify-center overflow-x-auto no-scrollbar">
      <span class="absolute left-4 top-2 text-[10px] tracking-[0.2em] text-[#9aa3b2]/50 pointer-events-none font-serif-jp">相手の祭壇</span>
      <div id="opp-extras" class="absolute right-4 top-2 flex items-center gap-1.5 text-[10px] z-10"></div>
      <div id="opp-altar" class="flex items-center justify-center gap-2.5 sm:gap-3"></div>
    </section>

    <!-- CENTER LEYLINE (32px Corroded Bronze Divider) -->
    <div class="relative z-20 h-[32px] shrink-0 px-4 flex items-center justify-between gap-2 border-y border-[#3b4454]/65 bg-[#0a070c]/80 text-[11px]">
      <div class="flex items-center gap-2 min-w-0">
        <span class="px-1.5 py-0.5 rounded text-[10px] font-bold bg-[#e2b14a]/15 text-[#e2b14a] border border-[#e2b14a]/35 shrink-0">エリア</span>
        <div id="shared-area-slot" class="text-xs text-[#9aa3b2] truncate">共有エリアなし</div>
      </div>
      <div class="flex items-center gap-2 min-w-0">
        <span id="turn-badge" class="num text-[10px] font-bold text-[#9aa3b2] shrink-0">TURN 1</span>
        <span id="center-prompt" class="text-[11px] font-bold text-[#e2b14a] truncate">左クリック：操作 ／ 右クリック・ホバー：カード詳細</span>
        <button id="btn-cancel-action" class="hidden px-2 py-0.5 rounded bg-[#d9434e]/20 hover:bg-[#d9434e]/35 border border-[#d9434e]/60 text-[10px] font-bold text-[#f5b4ba] shrink-0 transition">解除 [Esc]</button>
      </div>
    </div>

    <!-- PLAYER ALTAR (Open Ritual Playmat - Zero Nested Boxes) -->
    <section class="relative z-10 flex-1 min-h-0 px-4 sm:px-8 py-2 flex items-center justify-center overflow-x-auto no-scrollbar">
      <span class="absolute left-4 bottom-2 text-[10px] tracking-[0.2em] text-[#9aa3b2]/50 pointer-events-none font-serif-jp">自分の祭壇</span>
      <div id="my-extras" class="absolute right-4 bottom-2 flex items-center gap-1.5 text-[10px] z-10"></div>
      <div id="my-altar" class="flex items-center justify-center gap-2.5 sm:gap-3"></div>
    </section>

    <!-- PLAYER STATUS STRIP (54px — Center holds the Non-Overlapping Selected Hand Action Bar!) -->
    <div class="relative z-30 min-h-[54px] shrink-0 px-3 sm:px-4 py-1 flex flex-wrap lg:flex-nowrap items-center justify-between gap-2 border-t border-[#3b4454]/45" style="background: var(--bg-bar);">
      <div class="flex items-center gap-2 sm:gap-3 min-w-0 shrink-0">
        <button id="my-god-card" class="group text-left pr-2.5 pl-1.5 py-1 rounded border border-[#3b4454]/60 bg-[#18121b] transition flex items-center gap-2 min-w-0">
          <div id="my-god-sigil" class="w-7 h-7 rounded bg-[#12151a] border border-[#3b4454]/45 flex items-center justify-center shrink-0"></div>
          <div class="min-w-0 leading-tight">
            <div class="font-serif-jp text-xs font-bold text-[#f3f5f8] truncate" id="my-god-name">G・クトゥルフ</div>
            <div class="text-[10px] text-[#36b38f] truncate" id="my-player-label">あなた</div>
          </div>
        </button>
        <div class="flex items-center gap-1.5 shrink-0">
          <div class="flex items-center gap-1.5" id="my-seals-bar"></div>
          <span class="num text-[11px] font-bold text-[#e2b14a]" id="my-seals-text">6/6</span>
        </div>
      </div>

      <!-- Inline Selected-Hand Action Bar (Cleanly seated in the center of the status bar — NEVER overlaps hand cards!) -->
      <div id="hand-popover" class="hidden px-2.5 py-1 rounded border border-[#e2b14a] bg-[#18121b] shadow-lg flex items-center gap-1.5 flex-wrap justify-center">
        <span id="pop-card-title" class="font-serif-jp text-xs font-bold text-[#f3f5f8] pr-1 max-w-[140px] truncate"></span>
        <button id="pop-btn-mana" class="px-2.5 py-1 rounded text-[11px] font-bold border border-[#36b38f] text-[#36b38f] hover:bg-[#36b38f]/15 transition">マナに置く</button>
        <button id="pop-btn-play" class="px-3 py-1 rounded text-[11px] font-extrabold bg-[#e2b14a] hover:bg-[#edc266] text-[#120c08] transition">プレイ</button>
        <button id="pop-btn-sacfree" class="hidden px-3 py-1 rounded text-[11px] font-extrabold bg-[#6a5899] hover:bg-[#7c68b0] text-white transition">落とし子破壊で無コスト召喚</button>
        <button id="pop-btn-mixed" class="px-2 py-1 rounded text-[11px] font-bold border border-[#8b7ab8]/70 text-[#d7a4dd] hover:bg-[#8b7ab8]/20 transition">贄送り混在…</button>
        <button id="pop-btn-detail" class="px-2 py-1 rounded text-[11px] border border-[#3b4454]/60 text-[#f3f5f8] hover:border-[#e2b14a] transition">詳細</button>
      </div>

      <div class="flex items-center gap-2 sm:gap-3 text-[11px] num shrink-0">
        <button id="btn-my-mat" class="px-2.5 py-1 rounded border border-[#36b38f]/55 bg-[#0d1613] hover:bg-[#13221d] flex items-center gap-1.5 transition" title="マナゾーンの中身を確認">
          <span class="text-[10px] text-[#9aa3b2]">マナ</span>
          <b id="my-mat-cnt" class="text-sm font-extrabold text-[#36b38f]">0 / 0</b>
        </button>
        <button id="btn-my-grave" class="text-[#9aa3b2] hover:text-[#f3f5f8] transition">贄 <b id="my-grave-cnt" class="text-[#c588cc]">0</b></button>
        <button id="btn-my-exile" class="text-[#9aa3b2] hover:text-[#f3f5f8] transition">除外 <b id="my-exile-cnt" class="text-[#e05561]">0</b></button>
        <span class="text-[#9aa3b2] hidden sm:inline">山札 <b id="my-deck-cnt" class="text-[#f3f5f8]">39</b></span>
        <span class="text-[#9aa3b2] hidden xl:inline">手札 <b id="my-hand-cnt" class="text-[#f3f5f8]">5</b></span>
        <button id="btn-p2-coin" class="hidden px-2.5 py-1 rounded border border-[#e2b14a]/75 bg-[#2a1d10] hover:bg-[#3a2815] text-[#f3d19c] font-bold text-[11px] transition" title="後攻専用：1試合1回、このターンだけ使用可能マナ+1">神託マナ +1</button>
        <button id="btn-s070-revive" class="hidden px-2.5 py-1 rounded bg-[#7b3182] hover:bg-[#933b9c] text-[#f3f5f8] font-bold text-[11px] transition">贄の[不定形の存在]起動</button>
        <button id="btn-s009-revive" class="hidden px-2.5 py-1 rounded bg-cyan-900/80 hover:bg-cyan-800 border border-cyan-500/60 text-cyan-100 font-bold text-[11px] transition">イソグサ像：贄召喚</button>
        <button id="btn-end-turn" class="px-3.5 py-1.5 rounded bg-[#e2b14a] hover:bg-[#edc266] disabled:opacity-35 text-xs font-extrabold text-[#120c08] transition shadow">
          ターン終了 <span class="hidden sm:inline opacity-70 ml-0.5">[E]</span>
        </button>
      </div>
    </div>

    <!-- PLAYER HAND DOCK (158px, Recessed Dock with comfortable headroom above cards) -->
    <footer class="relative z-20 h-[158px] shrink-0 px-4 pb-2 pt-5 flex items-end justify-center" style="background: linear-gradient(180deg, rgba(8,5,10,0.18) 0%, rgba(5,3,7,0.88) 100%);">
      <!-- Bottom-Left 1-Line Log Ticker -->
      <button id="btn-open-log" class="absolute left-3 bottom-2.5 max-w-[230px] sm:max-w-[260px] px-2.5 py-1 rounded border border-[#3b4454]/45 bg-[#181c22]/90 hover:border-[#e2b14a] text-[11px] truncate text-left transition z-30">
        <span class="num font-bold text-[#e2b14a] mr-1">LOG</span>
        <span id="log-ticker-text" class="text-[#9aa3b2]">対局準備完了</span>
      </button>

      <div id="my-hand" class="flex items-end justify-center overflow-x-auto sm:overflow-visible no-scrollbar pb-0.5 pt-2 max-w-full"></div>
    </footer>

    <!-- FLOATING CARD INSPECTOR (Hover 0.26s / Right-Click / Double-Click; auto-flips left/right) -->
    <div id="floating-inspector" class="hidden fixed top-[58px] right-4 z-50 w-[300px] max-w-[92vw] rounded-lg border border-[#e2b14a]/70 bg-[#181c22]/96 shadow-2xl p-3 pointer-events-none">
      <div class="flex items-center justify-between mb-1.5 pb-1 border-b border-[#3b4454]/40">
        <span id="fi-pin-label" class="text-[10px] font-bold text-[#e2b14a]">カード詳細</span>
        <span id="insp-id" class="text-[10px] num text-[#9aa3b2]">S1-001</span>
      </div>
      <div id="inspector-body" class="space-y-2 text-xs"></div>
    </div>

    <!-- SLIDE-UP LOG & CHAT DRAWER -->
    <div id="log-drawer" class="hidden fixed left-3 bottom-12 z-50 w-[340px] max-w-[92vw] max-h-[340px] rounded-lg border border-[#3b4454]/80 bg-[#181c22]/96 shadow-2xl flex flex-col">
      <div class="px-3 py-2 flex items-center justify-between border-b border-[#3b4454]/40">
        <span class="font-serif-jp text-xs font-bold text-[#f3f5f8]">対戦ログ＆チャット</span>
        <div class="flex items-center gap-1.5">
          <button id="btn-share-state" class="text-[10px] px-2 py-0.5 rounded bg-white/[0.05] hover:bg-white/[0.1] text-[#f3f5f8] border border-[#3b4454]/50 transition">盤面コード</button>
          <button id="btn-close-log" class="text-xs px-1.5 text-[#9aa3b2] hover:text-white">✕</button>
        </div>
      </div>
      <div id="battle-log" class="flex-1 overflow-y-auto p-3 space-y-1 text-[11px] scrollbar-thin"></div>
      <form id="chat-form" class="flex gap-1.5 p-2 border-t border-[#3b4454]/40">
        <input id="chat-input" type="text" placeholder="チャット..." maxlength="80" class="flex-1 bg-[#12151a] border border-[#3b4454]/50 rounded px-2.5 py-1 text-xs text-[#f3f5f8] focus:outline-none focus:border-[#e2b14a]" />
        <button type="submit" class="px-2.5 py-1 rounded bg-[#e2b14a] hover:bg-[#edc266] text-xs font-bold text-[#120c08] transition">送信</button>
      </form>
    </div>
  </main>

  <!-- VIEW 2: DECK BUILDER -->
  <main id="view-builder" class="hidden max-w-7xl mx-auto px-2.5 sm:px-4 py-3 sm:py-4">
    <div class="grid grid-cols-2 gap-1.5 mb-3 lg:hidden bg-[#0c1017] p-1 rounded-lg border border-white/[0.08]">
      <button id="btn-bmobile-catalog" class="py-1.5 rounded-md text-xs font-bold bg-[#d4b06a] text-[#090c12]">カード一覧 (97)</button>
      <button id="btn-bmobile-deck" class="py-1.5 rounded-md text-xs font-semibold text-[#9aa3b2]">編成中デッキ</button>
    </div>
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-4">
      <section id="builder-catalog-pane" class="lg:col-span-8 space-y-3">
        <div class="surface-panel rounded-xl p-3 flex flex-wrap items-center gap-2">
          <input id="db-search" type="text" placeholder="カード名・効果・キーワードで検索..." class="flex-1 min-w-[180px] bg-[#070a10] border border-white/10 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-[#d4b06a]" />
          <select id="db-type" class="bg-[#070a10] border border-white/10 rounded-lg px-2.5 py-1.5 text-xs text-[#e2e6ec]">
            <option value="ALL">全種別 (97枚)</option>
            <option value="ゴッド">ゴッド</option>
            <option value="神話生物">神話生物</option>
            <option value="探索者">探索者</option>
            <option value="呪文">呪文</option>
            <option value="エリア">エリア</option>
            <option value="魔法陣">魔法陣</option>
            <option value="儀式">儀式</option>
            <option value="印">印</option>
          </select>
          <select id="db-cost" class="bg-[#070a10] border border-white/10 rounded-lg px-2.5 py-1.5 text-xs text-[#e2e6ec]">
            <option value="ALL">全コスト</option>
            <option value="0-2">0〜2</option>
            <option value="3-4">3〜4</option>
            <option value="5-6">5〜6</option>
            <option value="7+">7以上</option>
          </select>
          <span id="db-count" class="text-xs font-mono text-[#f0c869] font-bold">97件</span>
        </div>
        <div id="db-grid" class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-2.5 max-h-[72vh] overflow-y-auto pr-1 scrollbar-thin"></div>
      </section>

      <aside id="builder-deck-pane" class="hidden lg:flex lg:col-span-4 surface-panel rounded-xl p-3.5 flex-col gap-3">
        <div class="flex items-center justify-between">
          <h2 class="font-serif-jp text-sm font-bold text-white">カスタムデッキ編成</h2>
          <span id="deck-valid-badge" class="px-2 py-0.5 rounded text-[11px] font-mono font-bold bg-[#238a6d]/16 text-[#7ae0c0] border border-[#2ea885]/35">50 / 50 OK</span>
        </div>
        <div class="flex gap-1.5 items-center">
          <input id="builder-deck-name" type="text" maxlength="28" placeholder="デッキ名を入力..." value="カスタムデッキ" class="flex-1 min-w-0 bg-[#070a10] border border-white/15 rounded-lg px-2.5 py-1.5 text-xs text-white focus:outline-none focus:border-[#d4b06a]" />
          <button id="btn-save-deck" class="shrink-0 px-3 py-1.5 rounded-lg bg-[#d4b06a] hover:bg-[#e5c583] text-[11px] font-extrabold text-[#120c08] transition">保存</button>
        </div>
        <div id="saved-decks-panel" class="surface-inset rounded-lg p-2 space-y-1.5">
          <div class="flex items-center justify-between text-[10px] text-[#9aa3b2]">
            <span class="font-bold tracking-wide">保存済みデッキ</span>
            <span id="saved-decks-count" class="font-mono">0件</span>
          </div>
          <div id="saved-decks-list" class="space-y-1 max-h-28 overflow-y-auto pr-0.5 scrollbar-thin"></div>
        </div>
        <div class="flex flex-wrap gap-1.5">
          <button data-load-starter="0" class="btn-load-starter px-2.5 py-1 rounded bg-[#238a6d]/12 hover:bg-[#2ba381]/20 border border-[#2ea885]/35 text-[11px] text-[#7ae0c0] font-semibold transition">クトゥルフ</button>
          <button data-load-starter="1" class="btn-load-starter px-2.5 py-1 rounded bg-amber-500/10 hover:bg-[#e2b14a]/18 border border-amber-500/30 text-[11px] text-[#f0c869] font-semibold transition">ハスター</button>
          <button data-load-starter="2" class="btn-load-starter px-2.5 py-1 rounded bg-[#7c68b0]/10 hover:bg-[#6a5899]/24 border border-fuchsia-500/30 text-[11px] text-[#b8a8e0] font-semibold transition">ツァトゥグア</button>
          <button id="btn-clear-deck" class="px-2.5 py-1 rounded bg-white/[0.05] hover:bg-white/[0.1] text-[11px] text-[#9aa3b2] transition">クリア</button>
        </div>
        <div class="surface-inset rounded-lg p-2.5 flex items-center justify-between gap-2">
          <div class="flex items-center gap-2.5 min-w-0">
            <div id="builder-god-sigil" class="w-8 h-8 rounded bg-[#0c1017] border border-white/10 flex items-center justify-center shrink-0"></div>
            <div class="truncate">
              <div class="text-[10px] text-[#d4b06a] font-mono font-bold">GOD SLOT</div>
              <div id="builder-god-name" class="text-xs font-bold text-white truncate">G・[悪夢の呼び声]クトゥルフ</div>
            </div>
          </div>
          <select id="builder-god-select" class="bg-[#0c1017] border border-white/10 rounded px-2 py-1 text-xs text-[#f0c869] font-semibold shrink-0">
            <option value="S1-001">クトゥルフ</option>
            <option value="S1-002">ハスター</option>
            <option value="S1-003">ツァトゥグア</option>
          </select>
        </div>
        <div id="builder-list" class="flex-1 max-h-[38vh] overflow-y-auto space-y-1 pr-1 scrollbar-thin text-xs"></div>
        <div class="space-y-2 pt-2 border-t border-white/[0.07]">
          <div id="builder-deck-hint" class="text-[11px] text-[#7ae0c0] font-semibold text-center">50枚OK！下のボタンからすぐ対戦できます</div>
          <div class="flex items-center gap-1.5">
            <span class="text-[10px] text-[#9aa3b2] shrink-0">CPU相手:</span>
            <select id="builder-cpu-opp-deck" class="flex-1 min-w-0 bg-[#111419] border border-white/15 rounded-md px-2 py-1 text-[11px] text-[#f3f5f8]"></select>
          </div>
          <button id="btn-builder-play-cpu" class="w-full py-2.5 rounded-lg bg-[#e2b14a] hover:bg-[#edc266] disabled:opacity-40 text-xs font-black text-[#120c08] transition shadow">このデッキで今すぐCPU練習戦</button>
          <button id="btn-builder-play-online" class="w-full py-2 rounded-lg bg-[#7a2433] hover:bg-[#932d3f] disabled:opacity-40 border border-[#b84456]/45 text-xs font-bold text-[#f3e6d6] transition">このデッキをセットしてオンライン対戦へ</button>
          <div class="grid grid-cols-3 gap-1.5 pt-0.5">
            <button id="btn-export-deck" class="py-1.5 rounded-lg bg-white/[0.05] hover:bg-white/[0.1] text-[11px] font-semibold text-[#e2e6ec] border border-white/10 transition">コードコピー</button>
            <button id="btn-download-deck" class="py-1.5 rounded-lg bg-white/[0.05] hover:bg-white/[0.1] text-[11px] font-semibold text-[#e2e6ec] border border-white/10 transition">JSON保存</button>
            <button id="btn-import-deck" class="py-1.5 rounded-lg bg-white/[0.08] hover:bg-white/[0.14] text-[11px] font-bold text-[#f0c869] border border-[#e2b14a]/35 transition" title="デッキコード・JSON・テキストをインポート">コード読込</button>
          </div>
        </div>
      </aside>
    </div>
  </main>

  <!-- VIEW 3: RULES -->
  <main id="view-rules" class="hidden max-w-5xl mx-auto px-3 sm:px-4 py-5 space-y-4">
    <!-- HERO: 60-SECOND QUICK START -->
    <section class="surface-panel rounded-xl p-5 space-y-4">
      <div class="flex items-start justify-between flex-wrap gap-3">
        <div>
          <div class="text-[10px] font-mono tracking-widest text-[#e2b14a] uppercase mb-1">FIRST-TIME GUIDE · SET 1 v1.3</div>
          <h2 class="font-serif-jp text-lg sm:text-xl font-bold text-[#f3f5f8]">60秒でわかる クトゥルフTCG の遊び方</h2>
          <p class="text-xs text-[#9aa3b2] mt-1">ゴッド1柱と50枚のデッキで戦う1対1のカードゲームです。まずは「勝利条件」と「4ステップのターン進行」だけ覚えればすぐ遊べます。</p>
        </div>
        <div class="flex items-center gap-2">
          <button id="btn-rules-start-cpu" class="px-3.5 py-2 rounded-lg bg-[#e2b14a] hover:bg-[#edc266] text-[#111317] text-xs font-bold transition">CPU練習戦をすぐ始める</button>
          <button id="btn-rules-to-lobby" class="px-3 py-2 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] border border-white/10 text-[#e2e6ec] text-xs font-semibold transition">ロビーへ</button>
        </div>
      </div>

      <!-- GOAL & SETUP -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs leading-relaxed">
        <div class="surface-inset rounded-lg p-3.5 border border-[#e2b14a]/35 space-y-1">
          <div class="text-[11px] font-bold text-[#e2b14a]">勝利条件（ゴール）</div>
          <p class="text-[#e2e6ec]">相手の<strong class="text-white">封印（6枚）</strong>をすべて外したあと、相手<strong class="text-white">ゴッドへもう1回直接攻撃</strong>を通せば勝利！（相手が山札切れでドロー不能になっても勝利）</p>
        </div>
        <div class="surface-inset rounded-lg p-3.5 space-y-1">
          <div class="text-[11px] font-bold text-[#f3f5f8]">試合開始の準備</div>
          <p class="text-[#c5ccd6]">デッキ50枚から自動で<strong class="text-white">封印6枚</strong>を裏向きセットし、<strong class="text-white">初期手札5枚</strong>で開始。最初に1回だけ好きな枚数を引き直す<strong class="text-white">マリガン</strong>ができます。</p>
        </div>
        <div class="surface-inset rounded-lg p-3.5 space-y-1">
          <div class="text-[11px] font-bold text-[#f3f5f8]">先攻・後攻の違い</div>
          <p class="text-[#c5ccd6]"><strong class="text-white">先攻</strong>は1ターン目のドローなし。<strong class="text-white">後攻</strong>は1ターン目から2枚ドローでき、さらに1試合1回だけマナを+1できる<strong class="text-white">「神託マナ」</strong>ボタンが使えます。</p>
        </div>
      </div>
    </section>

    <!-- TURN FLOW: 4 STEPS -->
    <section class="surface-panel rounded-xl p-5 space-y-3">
      <div class="flex items-center justify-between flex-wrap gap-2">
        <h3 class="font-serif-jp text-base font-bold text-[#f3f5f8]">1. 1ターンの流れ（4ステップ）</h3>
        <span class="text-[11px] text-[#9aa3b2]">ポイント：毎ターン最初に「マナを置く」のがコツ</span>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs leading-relaxed">
        <div class="surface-inset rounded-lg p-3.5 space-y-1.5">
          <div class="flex items-center gap-2"><span class="px-1.5 py-0.5 rounded bg-white/[0.07] text-[#e2b14a] text-[10px] font-mono font-bold">STEP 1</span><span class="font-bold text-[#f3f5f8]">回復＆2ドロー</span></div>
          <p class="text-[#c5ccd6]">タップ済みマナがすべて回復し、山札から<strong class="text-white">2枚ドロー</strong>（エリア《カルコサ》展開中は3枚）。前のターンに出したユニットの召喚酔いが解けます。</p>
        </div>
        <div class="surface-inset rounded-lg p-3.5 space-y-1.5">
          <div class="flex items-center gap-2"><span class="px-1.5 py-0.5 rounded bg-white/[0.07] text-[#e2b14a] text-[10px] font-mono font-bold">STEP 2</span><span class="font-bold text-[#f3f5f8]">マナを1枚置く</span></div>
          <p class="text-[#c5ccd6]">手札を1枚選んで<strong class="text-white">「マナに置く」</strong>（1ターン1回・任意）。<strong class="text-[#f0c869]">プレイや攻撃の後だと置けなくなる</strong>ので先に置きましょう。</p>
        </div>
        <div class="surface-inset rounded-lg p-3.5 space-y-1.5">
          <div class="flex items-center gap-2"><span class="px-1.5 py-0.5 rounded bg-white/[0.07] text-[#e2b14a] text-[10px] font-mono font-bold">STEP 3</span><span class="font-bold text-[#f3f5f8]">プレイ＆攻撃</span></div>
          <p class="text-[#c5ccd6]">マナを払ってユニット召喚や呪文を使用し、攻撃可能なユニットで攻撃！プレイと攻撃は<strong class="text-white">順不同・何度でも</strong>行えます。</p>
        </div>
        <div class="surface-inset rounded-lg p-3.5 space-y-1.5">
          <div class="flex items-center gap-2"><span class="px-1.5 py-0.5 rounded bg-white/[0.07] text-[#e2b14a] text-[10px] font-mono font-bold">STEP 4</span><span class="font-bold text-[#f3f5f8]">終了＆手札調整</span></div>
          <p class="text-[#c5ccd6]"><strong class="text-white">「ターン終了」</strong>を押します。手札が<strong class="text-white">5枚</strong>（カルコサ時は7枚）を超えている場合、超過分を選んで<strong class="text-white">贄（墓地）</strong>へ送ります。</p>
        </div>
      </div>
    </section>

    <!-- CORE MECHANICS -->
    <section class="surface-panel rounded-xl p-5 space-y-3">
      <h3 class="font-serif-jp text-base font-bold text-[#f3f5f8]">2. これだけは押さえたい3つのしくみ</h3>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs text-[#c5ccd6] leading-relaxed">
        <div class="surface-inset rounded-lg p-3.5 space-y-2">
          <h4 class="font-bold text-[#f3f5f8] pb-1 border-b border-white/[0.08]">マナの払い方（タップ vs 贄送り）</h4>
          <ul class="space-y-1.5 list-disc pl-4">
            <li><strong class="text-white">タップ（通常）</strong>：マナを横向きにして支払います。次の自分ターンに自動で回復します。</li>
            <li><strong class="text-white">贄送り（混在可）</strong>：マナを<strong class="text-white">贄（墓地）</strong>に送って支払います。マナ総数は減りますが、贄を参照するコンボを加速できます（「贄送り混在…」から選択）。</li>
            <li><strong class="text-white">祭壇の上限</strong>：ユニット・魔法陣などを並べる祭壇は最大<strong class="text-white">6枠</strong>までです。</li>
          </ul>
        </div>
        <div class="surface-inset rounded-lg p-3.5 space-y-2">
          <h4 class="font-bold text-[#f3f5f8] pb-1 border-b border-white/[0.08]">バトル・召喚酔い・守護</h4>
          <ul class="space-y-1.5 list-disc pl-4">
            <li><strong class="text-white">召喚酔い</strong>：場に出たターンは攻撃できません（<strong class="text-white">恩恵</strong>持ちは即攻撃できます）。</li>
            <li><strong class="text-white">ユニット同士の戦闘</strong>：<strong class="text-white">ATKが高い方</strong>が勝ち、低い方を破壊します。同じATKなら相打ちで両方破壊されます。</li>
            <li><strong class="text-white">守護の壁</strong>：相手盤面に<strong class="text-white">守護</strong>（盾アイコン）がいる間は、相手ゴッドへ直接攻撃できません。</li>
          </ul>
        </div>
        <div class="surface-inset rounded-lg p-3.5 space-y-2">
          <h4 class="font-bold text-[#f3f5f8] pb-1 border-b border-white/[0.08]">封印・解放・ゴッド覚醒</h4>
          <ul class="space-y-1.5 list-disc pl-4">
            <li><strong class="text-white">封印ブレイク</strong>：ゴッドに攻撃が通ると封印が1枚めくれ、攻撃された側の手札に加わります。</li>
            <li><strong class="text-white">解放（トリガー）</strong>：めくれた封印に<strong class="text-white">解放</strong>があれば、コストを払わず即発動できます。</li>
            <li><strong class="text-white">ゴッド覚醒</strong>：自分の封印が残り<strong class="text-white">3枚以下</strong>になるとゴッドが<strong class="text-white">覚醒</strong>し、切り札の固有能力が解放されます。</li>
          </ul>
        </div>
      </div>
    </section>

    <!-- CONTROLS & CARD TYPES -->
    <section class="surface-panel rounded-xl p-5 space-y-4">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div class="space-y-2.5">
          <h3 class="font-serif-jp text-base font-bold text-[#f3f5f8]">3. 画面の操作方法</h3>
          <div class="surface-inset rounded-lg p-3.5 space-y-2.5 text-xs text-[#c5ccd6] leading-relaxed">
            <div class="flex items-start gap-2.5"><span class="shrink-0 px-2 py-0.5 rounded bg-white/[0.07] border border-white/10 text-[#f3f5f8] text-[10px] font-bold">手札を左クリック</span><span>画面下に操作メニューが出ます。<strong class="text-white">「マナに置く」「プレイ」「贄送り混在…」「無コスト召喚」</strong>を選んで実行します。</span></div>
            <div class="flex items-start gap-2.5"><span class="shrink-0 px-2 py-0.5 rounded bg-white/[0.07] border border-white/10 text-[#f3f5f8] text-[10px] font-bold">ユニットをクリック</span><span>攻撃可能なユニットを選ぶと、攻撃先が赤枠で光ります。狙いたい相手ユニットか相手ゴッドをクリックしてください。</span></div>
            <div class="flex items-start gap-2.5"><span class="shrink-0 px-2 py-0.5 rounded bg-white/[0.07] border border-white/10 text-[#f3f5f8] text-[10px] font-bold">ホバー / 右クリック</span><span>盤面・手札・構築画面のどのカードでも、カーソルを乗せるか右クリック（またはダブルクリック）で全文詳細が拡大表示されます。</span></div>
            <div class="flex items-start gap-2.5"><span class="shrink-0 px-2 py-0.5 rounded bg-white/[0.07] border border-white/10 text-[#f3f5f8] text-[10px] font-bold">構築・保存・SE設定</span><span>上部の<strong class="text-white">「構築(97)」</strong>タブで全97枚からデッキを組んで名前付き保存でき、<strong class="text-white">「SE設定」</strong>で効果音の差し替えも可能です。</span></div>
          </div>
        </div>

        <div class="space-y-2.5">
          <h3 class="font-serif-jp text-base font-bold text-[#f3f5f8]">4. 8種のカードタイプ</h3>
          <div id="rules-card-types" class="surface-inset rounded-lg p-3.5 grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs text-[#c5ccd6] leading-relaxed"></div>
        </div>
      </div>
    </section>

    <!-- STARTER GODS & RPS -->
    <section class="surface-panel rounded-xl p-5 space-y-3">
      <div class="flex items-center justify-between flex-wrap gap-2">
        <h3 class="font-serif-jp text-base font-bold text-[#f3f5f8]">5. スターター3柱と相性</h3>
        <span class="text-[11px] text-[#9aa3b2]">3すくみ相性：クトゥルフ ＞ ツァトゥグア ＞ ハスター ＞ クトゥルフ</span>
      </div>
      <div id="rules-starter-gods" class="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs leading-relaxed"></div>
    </section>

    <!-- STORY / LORE SECTION (DA CAPO) -->
    <section class="surface-panel rounded-xl p-5 space-y-3.5">
      <div class="flex items-center justify-between flex-wrap gap-2">
        <div>
          <div class="text-[10px] font-mono tracking-widest text-[#e2b14a] uppercase">WORLD &amp; STORY · SET 1</div>
          <h3 class="font-serif-jp text-base font-bold text-[#f3f5f8]">第一弾ストーリー『ダカーポ — 星辰の再演』</h3>
        </div>
        <span class="text-[11px] text-[#9aa3b2]">カード詳細パネルで主要カードのフレーバーテキストも読めます</span>
      </div>
      <div class="surface-inset rounded-lg p-4 space-y-2.5 text-xs text-[#c5ccd6] leading-relaxed font-serif-jp">
        <p>星辰は再び、太古の破滅と同じ配列へと巡りつつあった。楽譜の冒頭へ還れと告げる記号——<strong class="text-white">「ダカーポ（Da Capo）」</strong>。かつて旧支配者たちが海と空を裂いて争った神話の夜が、いま一度、最初から奏でられようとしている。</p>
        <p>海底の沈める都市ルルイエが微かに身じろぎした瞬間、異界都市カルコサから黄衣の風が吹き抜けた。深海と暴風、宿命の二柱が相まみえた余波は地底の暗闇ンカイにまで届き、永き眠りにあった古神の安眠をも引き裂く。召喚者たるプレイヤーは敵対ゴッドの<strong class="text-white">6枚の封印</strong>を砕き、覚醒の災厄を潜り抜けて、現世との楔を失った本体へ最後の一撃を叩き込む。</p>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs text-[#c5ccd6] leading-relaxed">
        <div class="surface-inset rounded-lg p-3 space-y-1">
          <div class="font-bold text-[#f3f5f8]">深海の呼び声（クトゥルフ陣営）</div>
          <p>インスマスとダゴン秘密教団の混血を足場に、四柱の子ら（ガタノソア／イソグサ／ゾス＝オムモグ／クティーラ）が集う「大団円」へ。『星辰の変化』が刻まれるたびルルイエ浮上が迫る。</p>
        </div>
        <div class="surface-inset rounded-lg p-3 space-y-1">
          <div class="font-bold text-[#f3f5f8]">黄衣の旋風（ハスター陣営）</div>
          <p>戯曲『黄衣の王』と黒きハリ湖からイタクァ、双子ロイガー＆ツァール、ビヤーキーが飛来。古い信仰を風化させた『無名都市』を越え、謎の『黄色フードの少年』が正体解放へと至る。</p>
        </div>
        <div class="surface-inset rounded-lg p-3 space-y-1">
          <div class="font-bold text-[#f3f5f8]">地底の増殖（ツァトゥグア陣営）</div>
          <p>クン＝ヤンと暗闇のンカイで惰眠を貪っていた温和なる古神が、二柱の衝突に安眠を破られ『逆鱗』に触れる。溶け合い肥大する『無形の落とし子』の群れで戦場を地底から飲み込む。</p>
        </div>
        <div class="surface-inset rounded-lg p-3 space-y-1">
          <div class="font-bold text-[#f3f5f8]">名もなき人類（中立・探索者）</div>
          <p>組織的反撃の前夜。いけにえや狂信者が翻弄される中、名もなき探索者たちは『エルダーサイン』と『儀式中断』、そして折れぬ『精神論』だけを頼りに終焉へ抗う。</p>
        </div>
      </div>
    </section>

    <!-- KEYWORD LEGEND -->
    <section class="surface-panel rounded-xl p-5 space-y-3">
      <div class="flex items-center justify-between flex-wrap gap-2">
        <h3 class="font-serif-jp text-base font-bold text-[#f3f5f8]">6. キーワード能力・アイコン凡例（全14種）</h3>
        <span class="text-[11px] text-[#9aa3b2]">カード右上のマークやテキスト内のバッジと対応しています</span>
      </div>
      <div id="rules-keyword-legend" class="surface-inset rounded-lg p-3.5 grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs text-[#c5ccd6] leading-relaxed"></div>
    </section>

    <!-- V1.3 ERRATA -->
    <details class="surface-panel rounded-xl p-5 group">
      <summary class="cursor-pointer list-none flex items-center justify-between flex-wrap gap-2 select-none">
        <div class="flex items-center gap-2">
          <h2 class="font-serif-jp text-sm sm:text-base font-bold text-[#f3f5f8]">v1.3 公式バランス改訂（第1弾抑制版・3すくみ検証済）</h2>
          <span class="text-[10px] px-2 py-0.5 rounded bg-white/[0.06] text-[#c5ccd6] group-open:hidden">クリックして詳細を開く</span>
          <span class="text-[10px] px-2 py-0.5 rounded bg-white/[0.06] text-[#c5ccd6] hidden group-open:inline">閉じる</span>
        </div>
        <span class="text-xs font-mono text-[#9aa3b2]">1,500戦検証: 先攻49.6% · C 50.6% / H 47.5% / T 51.9%</span>
      </summary>
      <div id="errata-table" class="space-y-2 text-xs mt-3 pt-3 border-t border-white/10"></div>
    </details>
  </main>

  <!-- MODAL: GENERIC -->
  <div id="modal-sfx-settings" class="hidden fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="w-full max-w-xl rounded-xl border border-[#3b4454]/80 bg-[#181c22] shadow-2xl overflow-hidden flex flex-col max-h-[86vh]">
      <div class="px-4 py-3 border-b border-[#3b4454]/45 flex items-center justify-between gap-2 bg-[#12151a]">
        <div>
          <h3 class="font-serif-jp text-sm font-bold text-[#f3f5f8]">効果音（SE）カスタム差し替え</h3>
          <p class="text-[11px] text-[#9aa3b2] mt-0.5">
            <a href="https://soundeffect-lab.info/" target="_blank" rel="noopener noreferrer" class="text-[#e2b14a] underline hover:text-[#e5b574]">効果音ラボ</a> 等からダウンロードしたMP3/WAVをドラッグ＆ドロップまたは選択するとブラウザに保存されます。
          </p>
        </div>
        <button id="btn-close-sfx-modal" class="px-2 py-1 rounded text-xs text-[#9aa3b2] hover:text-white">✕</button>
      </div>
      <div id="sfx-slot-list" class="p-3.5 space-y-2 overflow-y-auto scrollbar-thin text-xs"></div>
      <div class="px-4 py-2.5 border-t border-[#3b4454]/45 bg-[#12151a] flex items-center justify-between gap-2 text-[11px]">
        <span class="text-[#9aa3b2]">おすすめ例：カードをめくる／カードを台の上に出す／将棋の駒を打つ</span>
        <button id="btn-reset-all-sfx" class="px-2.5 py-1 rounded border border-[#d9434e]/55 bg-[#d9434e]/15 hover:bg-[#d9434e]/25 text-[#f7adb2] font-semibold shrink-0 transition">すべて初期音に戻す</button>
      </div>
    </div>
  </div>

  <div id="modal-generic" class="fixed inset-0 z-50 hidden bg-black/80 backdrop-blur-sm flex items-center justify-center p-3">
    <div class="w-full max-w-2xl brass-panel rounded-xl p-4 space-y-3 max-h-[85vh] flex flex-col">
      <div class="flex items-center justify-between pb-2 border-b border-white/[0.08]">
        <h3 id="modal-generic-title" class="font-serif-jp text-sm font-bold text-white">選択</h3>
        <button id="btn-close-generic" class="text-[#9aa3b2] hover:text-white transition"><i data-lucide="x" class="w-5 h-5"></i></button>
      </div>
      <div id="modal-generic-body" class="overflow-y-auto flex-1 pr-1 scrollbar-thin text-xs space-y-2"></div>
      <div id="modal-generic-footer" class="flex justify-end gap-2 pt-2 border-t border-white/[0.08]"></div>
    </div>
  </div>

  <!-- SHEET: CARD INSPECTOR (Mobile & Compact View) -->
  <div id="sheet-inspector" class="fixed inset-0 z-50 hidden bg-black/80 backdrop-blur-sm items-end sm:items-center justify-center p-2">
    <div class="mobile-sheet w-full max-w-md brass-panel rounded-2xl p-3.5 space-y-2.5 max-h-[84vh] flex flex-col">
      <div class="flex items-center justify-between pb-1.5 border-b border-white/[0.08]">
        <span class="text-[11px] font-mono font-bold tracking-wider text-[#d4b06a]">CARD INSPECTOR · <span id="insp-id-m">S1-001</span></span>
        <button id="btn-close-sheet-insp" class="px-2 py-1 rounded bg-white/[0.06] text-xs text-[#c5ccd6] hover:text-white flex items-center gap-1"><i data-lucide="x" class="w-4 h-4"></i>閉じる</button>
      </div>
      <div id="inspector-body-m" class="overflow-y-auto flex-1 scrollbar-thin text-xs"></div>
    </div>
  </div>

  <!-- SHEET: LOG & CHAT (Mobile & Compact View) -->
  <div id="sheet-log" class="fixed inset-0 z-50 hidden bg-black/80 backdrop-blur-sm items-end sm:items-center justify-center p-2">
    <div class="mobile-sheet w-full max-w-md brass-panel rounded-2xl p-3.5 space-y-2.5 h-[74vh] flex flex-col">
      <div class="flex items-center justify-between pb-1.5 border-b border-white/[0.08]">
        <span class="text-[11px] font-mono font-bold tracking-wider text-[#c5ccd6]">BATTLE LOG &amp; CHAT</span>
        <div class="flex items-center gap-2">
          <button id="btn-share-state-m" class="text-[10px] px-2 py-1 rounded bg-white/[0.06] text-[#e2e6ec] border border-white/10">盤面コード</button>
          <button id="btn-close-sheet-log" class="px-2 py-1 rounded bg-white/[0.06] text-xs text-[#c5ccd6] hover:text-white flex items-center gap-1"><i data-lucide="x" class="w-4 h-4"></i>閉じる</button>
        </div>
      </div>
      <div id="battle-log-m" class="flex-1 overflow-y-auto space-y-1.5 text-xs pr-1 scrollbar-thin"></div>
      <form id="chat-form-m" class="flex gap-1.5 pt-2 border-t border-white/[0.08]">
        <input id="chat-input-m" type="text" placeholder="チャットを送る..." maxlength="80" class="flex-1 bg-[#070a10] border border-white/10 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-[#d4b06a]" />
        <button type="submit" class="px-3.5 py-2 rounded-lg bg-[#d4b06a] text-xs font-black text-[#090c12]">送信</button>
      </form>
    </div>
  </div>

  <!-- MODAL: VICTORY -->
  <div id="modal-victory" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-md flex items-center justify-center p-3">
    <div class="w-full max-w-md brass-panel rounded-xl p-6 text-center space-y-4">
      <div id="victory-god-sigil" class="w-16 h-16 mx-auto rounded-xl bg-[#070a10] border border-[#d4b06a]/50 flex items-center justify-center"></div>
      <h2 id="victory-title" class="font-serif-jp text-2xl font-bold text-[#f0c869]">勝利</h2>
      <p id="victory-desc" class="text-xs text-[#c5ccd6]"></p>
      <div class="flex justify-center gap-2 pt-2">
        <button id="btn-rematch" class="px-5 py-2 rounded-lg bg-[#d4b06a] hover:bg-[#e5c583] text-xs font-black text-[#090c12] transition">もう一戦する</button>
        <button id="btn-victory-lobby" class="px-4 py-2 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] border border-white/10 text-xs font-semibold text-[#e2e6ec] transition">ロビーに戻る</button>
      </div>
    </div>
  </div>

<script>
const ALL_CARDS = __CARDS_JSON__;
const STARTER_DECKS = __STARTERS_JSON__;
const CARD_MAP = Object.fromEntries(ALL_CARDS.map(c => [c.id, c]));

// ---------------- Pure Vector Geometric Sigils ----------------
function godSigilSvg(godId, size = 32) {
  if (godId === 'S1-001') {
    return `<svg width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="#6ea088" stroke-width="1.5">
      <polygon points="20 3 34 11 34 29 20 37 6 29 6 11" stroke-opacity="0.7"/>
      <circle cx="20" cy="20" r="8" stroke-opacity="0.9"/>
      <path d="M12 20 Q20 12 28 20 Q20 28 12 20 Z" fill="rgba(52,211,153,0.14)"/>
      <circle cx="20" cy="20" r="2.2" fill="#6ea088"/>
    </svg>`;
  }
  if (godId === 'S1-002') {
    return `<svg width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="#e5c06b" stroke-width="1.5">
      <rect x="9" y="9" width="22" height="22" transform="rotate(45 20 20)" stroke-opacity="0.7"/>
      <path d="M20 7 V33 M11 16 C16 20 24 20 29 16 M11 24 C16 20 24 20 29 24" stroke-opacity="0.95"/>
      <circle cx="20" cy="20" r="2.5" fill="#e5c06b"/>
    </svg>`;
  }
  return `<svg width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="#bfa993" stroke-width="1.5">
    <polygon points="20 4 35 20 20 36 5 20" stroke-opacity="0.65"/>
    <circle cx="20" cy="20" r="10" stroke-dasharray="3 3" stroke-opacity="0.75"/>
    <polygon points="20 11 28 25 12 25" fill="rgba(192,132,252,0.14)"/>
    <circle cx="20" cy="20" r="2.2" fill="#bfa993"/>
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
  'クインテット': 'ゴッドへの攻撃で封印を5枚外す。'
};

const STANDALONE_KW_RE = /^(守護|貫通|道連れ|恩恵|解放|リベンジ|隠匿|ライド|デュオ|トリオ|カルテット|クインテット|免疫：[^\s　]+|かたき討ち：[^\s　]+)$/;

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
  shield: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="rgba(56,189,248,0.22)" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
  pierce: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 19L19 5"/><path d="M11 5h8v8"/><path d="M4 12l8 8"/></svg>',
  deathlink: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="10" r="6"/><path d="M9 16v3h6v-3"/><circle cx="9.5" cy="9.5" r="1" fill="currentColor"/><circle cx="14.5" cy="9.5" r="1" fill="currentColor"/></svg>',
  enkei: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="rgba(52,211,153,0.25)" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
  release: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="rgba(250,204,21,0.25)" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15 9 22 12 15 15 12 22 9 15 2 12 9 9 12 2"/></svg>',
  ward: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="rgba(251,191,36,0.22)" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>',
  seal: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="rgba(232,121,249,0.22)" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 20 12 12 22 4 12 12 2"/><circle cx="12" cy="12" r="2.2" fill="currentColor"/></svg>',
  revenge: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="rgba(251,113,133,0.22)" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2c2.5 4 6 6.5 6 11a6 6 0 1 1-12 0c0-2.5 1.2-4.7 3-6.5 0 2 1 3 2 3 0-3 1-5.5 1-7.5z"/></svg>',
  stealth: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6z"/><circle cx="12" cy="12" r="2.5"/><path d="M4 4l16 16"/></svg>',
  resonance: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9" stroke-opacity="0.55"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/></svg>',
  link: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>',
  stun: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="rgba(244,63,94,0.22)" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>',
  sick: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2h12"/><path d="M6 22h12"/><path d="M7 2v5l5 5-5 5v5"/><path d="M17 2v5l-5 5 5 5v5"/></svg>',
  done: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
  enter: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="6 4 20 12 6 20 6 4" fill="rgba(235,208,150,0.22)"/></svg>',
  death: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 6L6 18"/><path d="M6 6l12 12"/></svg>',
  aura: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18.178 8c5.096 0 5.096 8 0 8-5.095 0-7.133-8-12.739-8-4.585 0-4.585 8 0 8 5.606 0 7.644-8 12.74-8z"/></svg>',
  clock: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/></svg>',
  awaken: '<svg width="__SZ__" height="__SZ__" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6z"/><circle cx="12" cy="12" r="3" fill="currentColor"/></svg>'
};

function getAbilityStyle(rawKey) {
  const k = String(rawKey || '').trim();
  if (k === '守護') return { icon: 'shield', cls: 'bg-sky-500/20 border-sky-400/65 text-sky-200', tip: KEYWORD_GLOSSARY['守護'] };
  if (k === '貫通') return { icon: 'pierce', cls: 'bg-orange-500/20 border-orange-400/65 text-orange-200', tip: KEYWORD_GLOSSARY['貫通'] };
  if (k === '道連れ') return { icon: 'deathlink', cls: 'bg-rose-500/20 border-rose-400/65 text-[#f7adb2]', tip: KEYWORD_GLOSSARY['道連れ'] };
  if (k === '恩恵') return { icon: 'enkei', cls: 'bg-[#238a6d]/22 border-[#4cc29e]/65 text-[#a8edd7]', tip: KEYWORD_GLOSSARY['恩恵'] };
  if (k === '解放') return { icon: 'release', cls: 'bg-yellow-500/20 border-yellow-400/65 text-yellow-200', tip: KEYWORD_GLOSSARY['解放'] };
  if (k.startsWith('免疫') || k === '神免疫') return { icon: 'ward', cls: 'bg-[#e2b14a]/18 border-amber-400/65 text-[#f6d98c]', tip: KEYWORD_GLOSSARY[k] || KEYWORD_GLOSSARY['免疫：ゴッド効果'] };
  if (['デュオ','トリオ','カルテット','クインテット'].includes(k) || /^封印\d/.test(k)) return { icon: 'seal', cls: 'bg-[#6a5899]/24 border-[#9b87cc]/60 text-[#d2c7ed]', tip: KEYWORD_GLOSSARY[k] || 'ゴッド攻撃時に封印を複数枚外す。' };
  if (k === 'リベンジ' || k.startsWith('かたき討ち')) return { icon: 'revenge', cls: 'bg-red-500/20 border-red-400/60 text-red-200', tip: KEYWORD_GLOSSARY[k] || '破壊時に相手へ反撃効果を発動する。' };
  if (k === '隠匿') return { icon: 'stealth', cls: 'bg-[#4a78a8]/22 border-indigo-400/60 text-indigo-200', tip: KEYWORD_GLOSSARY['隠匿'] };
  if (k === '共鳴' || k.startsWith('共鳴：')) return { icon: 'resonance', cls: 'bg-purple-500/20 border-purple-400/60 text-[#d2c7ed]', tip: KEYWORD_GLOSSARY['共鳴'] };
  if (['ライド','スワップ','加護'].includes(k)) return { icon: 'link', cls: 'bg-teal-500/20 border-teal-400/60 text-teal-200', tip: '' };
  if (k === '硬直') return { icon: 'stun', cls: 'bg-rose-950/85 border-rose-500/65 text-[#f7adb2]', tip: 'このターン攻撃できない硬直状態。' };
  if (k === '酔い') return { icon: 'sick', cls: 'bg-[#222730]/85 border-slate-500/50 text-[#c5ccd6]', tip: '召喚酔い（このターンは攻撃不可）。' };
  if (k === '行動済') return { icon: 'done', cls: 'bg-[#181c22]/85 border-slate-600/45 text-[#9aa3b2]', tip: 'このターンすでに攻撃済み。' };
  if (k === '無コスト召喚') return { icon: 'release', cls: 'bg-[#6a5899]/24 border-[#9b87cc]/55 text-[#d2c7ed]', tip: '効果によってコスト0で召喚されたユニット。' };
  if (k === '登場時') return { icon: 'enter', cls: 'bg-[#261b10] border-[#e2b14a]/55 text-[#f0c869]', tip: '祭壇に出た時に発動する効果を持つ。' };
  if (k === '破壊時') return { icon: 'death', cls: 'bg-[#2b1719] border-rose-500/45 text-[#f7adb2]', tip: '破壊・贄送り時に発動する効果を持つ。' };
  if (k === '常時') return { icon: 'aura', cls: 'bg-cyan-950/70 border-cyan-500/45 text-cyan-200', tip: '場にある間ずっと有効な常時効果を持つ。' };
  if (k === '覚醒') return { icon: 'awaken', cls: 'bg-red-950/75 border-red-400/55 text-red-200', tip: '封印が全て外れた時に発動する効果を持つ。' };
  if (k === '終了時') return { icon: 'clock', cls: 'bg-[#292316] border-amber-500/45 text-[#f6d98c]', tip: 'ターン終了時に発動する効果を持つ。' };
  return { icon: 'release', cls: 'bg-[#1e1526] border-[#8b7ab8]/55 text-[#e4c6f0]', tip: KEYWORD_GLOSSARY[k] || '' };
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
  if (u && u.stunned) return { svg: abilityIconSvg('stun', 74), color: '#fb7185' };
  if (u && u.immuneGodEffect) return { svg: abilityIconSvg('ward', 76), color: '#fcd34d' };
  if ((u && isGuardian(u)) || kw.includes('守護')) return { svg: abilityIconSvg('shield', 78), color: '#7dd3fc' };
  if ((u && isDeathlink(u)) || kw.includes('道連れ')) return { svg: abilityIconSvg('deathlink', 74), color: '#fda4af' };
  if ((u && (kw.includes('貫通') || u.extraPierce)) || kw.includes('貫通')) return { svg: abilityIconSvg('pierce', 72), color: '#fdba74' };
  if ((u && hasEnkei(u)) || kw.includes('恩恵')) return { svg: abilityIconSvg('enkei', 74), color: '#6ee7b7' };
  if ((u && isStealthed(u)) || kw.includes('隠匿')) return { svg: abilityIconSvg('stealth', 74), color: '#a5b4fc' };
  if ((u && hasKago(u)) || kw.includes('加護')) return { svg: abilityIconSvg('link', 72), color: '#5eead4' };
  if (kw.includes('リベンジ')) return { svg: abilityIconSvg('revenge', 74), color: '#f87171' };
  if (kw.includes('解放')) return { svg: abilityIconSvg('release', 72), color: '#fde047' };
  if (kw.includes('ライド')) return { svg: abilityIconSvg('link', 72), color: '#5eead4' };
  if (kw.includes('共鳴')) return { svg: abilityIconSvg('resonance', 74), color: '#d8b4fe' };
  if (c?.type === '呪文') return { svg: typeIconSvg('呪文', 72), color: '#bfa993' };
  if (c?.type === 'エリア') return { svg: typeIconSvg('エリア', 76), color: '#d4b06a' };
  if (c?.type === '魔法陣') return { svg: typeIconSvg('魔法陣', 78), color: '#bfa993' };
  if (c?.type === '儀式') return { svg: typeIconSvg('儀式', 74), color: '#818cf8' };
  if (c?.type === '印') return { svg: typeIconSvg('印', 74), color: '#eab308' };
  if (c?.type === '探索者') return { svg: typeIconSvg('探索者', 72), color: '#93c5fd' };
  return { svg: typeIconSvg(c?.type || '神話生物', 74), color: '#d4b06a' };
}

function renderCardCrestRail(keys) {
  const palette = {
    '守護': { icon: 'shield', bg: '#0c4a6e', fg: '#7dd3fc', tip: '守護：ゴッドへの直接攻撃を防ぐ' },
    '神免疫': { icon: 'ward', bg: '#78350f', fg: '#fcd34d', tip: '免疫：ゴッド効果' },
    '貫通': { icon: 'pierce', bg: '#7c2d12', fg: '#fdba74', tip: '貫通：バトル破壊で相手封印-1' },
    '道連れ': { icon: 'deathlink', bg: '#881337', fg: '#fda4af', tip: '道連れ：交戦相手も破壊' },
    '恩恵': { icon: 'enkei', bg: '#064e3b', fg: '#6ee7b7', tip: '恩恵：召喚ターンから即攻撃可' },
    '隠匿': { icon: 'stealth', bg: '#312e81', fg: '#a5b4fc', tip: '隠匿：攻撃するまで対象外' },
    '加護': { icon: 'link', bg: '#134e4a', fg: '#5eead4', tip: '加護：味方への攻撃を身代わり' },
    'リベンジ': { icon: 'revenge', bg: '#7f1d1d', fg: '#fca5a5', tip: 'リベンジ：バトル破壊時に封印-1' },
    '解放': { icon: 'release', bg: '#713f12', fg: '#fde047', tip: '解放：封印からめくられた際無コスト発動' },
    '硬直': { icon: 'stun', bg: '#4c0519', fg: '#fda4af', tip: '硬直：攻撃不可' },
    'ライド': { icon: 'link', bg: '#115e59', fg: '#5eead4', tip: 'ライド：上に重ねて破壊を肩代わり' }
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
        ? 'text-[#e0a9ff] border-[#8b7ab8]/50 bg-[#1c1022]'
        : 'text-[#f0c869] border-[#3b4454]/55 bg-[#1a130e]';
      const icon = triggerIconForTitle(e.title, e.tone);
      return `<div class="space-y-1">
        <div class="inline-flex items-center gap-1 px-2 py-0.5 rounded-[3px] border text-[10px] font-bold tracking-wide ${headCls}">${icon}<span>${e.title}</span></div>
        <div class="pl-2.5 border-l-2 border-white/15 text-[11px] text-[#e2e6ec] leading-relaxed ${compact ? 'line-clamp-2' : ''}">${e.body}</div>
      </div>`;
    }
    return `<p class="text-[11px] text-[#e2e6ec] leading-relaxed ${compact ? 'line-clamp-2' : ''}">${e.body}</p>`;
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
  const presetBar = `<div class="rounded-lg border border-[#3b4454]/40 bg-[#12151a] px-3 py-2.5 mb-2 flex flex-wrap items-center justify-between gap-2">
    <span class="text-[11px] font-bold text-[#f3f5f8]">内蔵SEパック</span>
    <div class="flex flex-wrap items-center gap-1.5">
      ${presets.map(([id, lbl]) => `<button data-sfx-preset="${id}" class="px-2.5 py-1 rounded text-[11px] font-semibold transition ${sfxPreset === id ? 'bg-[#e2b14a] text-[#111317]' : 'bg-white/[0.05] hover:bg-white/[0.11] text-[#c5ccd6] border border-white/10'}">${lbl}</button>`).join('')}
    </div>
  </div>`;

  const batchBox = `<div id="sfx-batch-drop" class="rounded-lg border border-dashed border-[#5294d6]/55 bg-[#12151a] px-3 py-2.5 mb-2 flex flex-wrap items-center justify-between gap-2">
    <div class="text-[11px] text-[#c5ccd6]">
      <span class="font-bold text-[#f3f5f8]">効果音ラボMP3を一括登録（自動振り分け）</span>
      <div class="text-[10px] text-[#9aa3b2] mt-0.5">下の各「ラボで開く」からDLしたMP3をまとめてドロップまたは複数選択すると、ファイル名から自動で各スロットへ登録されます。</div>
    </div>
    <label class="px-2.5 py-1.5 rounded bg-[#5294d6] hover:bg-[#6fb0eb] text-[11px] font-bold text-[#111317] cursor-pointer shrink-0 transition">
      まとめて選択<input type="file" accept="audio/*" multiple id="sfx-batch-input" class="hidden" />
    </label>
  </div>`;

  list.innerHTML = batchBox + presetBar + SFX_SLOTS.map(s => {
    const cur = customSfxMap[s.key];
    return `<div data-sfx-drop="${s.key}" class="rounded-lg border border-[#3b4454]/55 bg-[#1e232b] px-3 py-2 flex flex-wrap sm:flex-nowrap items-center justify-between gap-2 transition hover:border-[#e2b14a]/65">
      <div class="min-w-0 flex-1">
        <div class="flex items-center flex-wrap gap-1.5">
          <span class="font-bold text-[#f3f5f8]">${s.label}</span>
          <span class="px-1.5 py-0.5 rounded bg-white/[0.06] text-[10px] text-[#f0c869] font-semibold">推奨: ${s.labName}</span>
          <a href="${s.labUrl}" target="_blank" rel="noopener noreferrer" class="text-[10px] text-[#6fb0eb] hover:underline">効果音ラボ(${s.labCat})↗</a>
        </div>
        <div class="text-[11px] mt-0.5 truncate ${cur ? 'text-[#5ad1ac] font-semibold' : 'text-[#9aa3b2]'}">
          ${cur ? '登録済：' + cur.name : '未差し替え（現在は内蔵SE再生中・MP3ドロップ可）'}
        </div>
      </div>
      <div class="flex items-center gap-1.5 shrink-0">
        <button data-sfx-test="${s.key}" class="px-2 py-1 rounded bg-white/[0.06] hover:bg-white/[0.12] border border-[#3b4454] text-[11px] text-[#f3f5f8] transition">試聴</button>
        <label class="px-2.5 py-1 rounded bg-[#e2b14a] hover:bg-[#edc266] text-[11px] font-bold text-[#111317] cursor-pointer transition">
          選択<input type="file" accept="audio/*" data-sfx-file="${s.key}" class="hidden" />
        </label>
        ${cur ? `<button data-sfx-reset="${s.key}" class="px-2 py-1 rounded bg-[#d9434e]/20 hover:bg-[#d9434e]/35 border border-[#d9434e]/50 text-[11px] text-[#f7adb2] transition">戻す</button>` : ''}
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
    batchDrop.addEventListener('dragover', (e) => { e.preventDefault(); batchDrop.classList.add('border-[#e2b14a]', 'bg-[#1e232b]'); });
    batchDrop.addEventListener('dragleave', () => { batchDrop.classList.remove('border-[#e2b14a]', 'bg-[#1e232b]'); });
    batchDrop.addEventListener('drop', (e) => { e.preventDefault(); batchDrop.classList.remove('border-[#e2b14a]', 'bg-[#1e232b]'); handleBatchSfxFiles(e.dataTransfer?.files); });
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
    row.addEventListener('dragover', (e) => { e.preventDefault(); row.classList.add('border-[#e2b14a]', 'bg-[#262c36]'); });
    row.addEventListener('dragleave', () => { row.classList.remove('border-[#e2b14a]', 'bg-[#262c36]'); });
    row.addEventListener('drop', (e) => {
      e.preventDefault();
      row.classList.remove('border-[#e2b14a]', 'bg-[#262c36]');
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
  layer.innerHTML = `<div class="cutin-banner px-7 py-3.5 rounded-lg border border-[#e2b14a]/65 bg-[#181c22]/96 shadow-2xl flex items-center gap-4 backdrop-blur-md">
    ${godId ? `<div class="w-11 h-11 rounded bg-[#12151a] border border-[#3b4454]/60 flex items-center justify-center shrink-0">${godSigilSvg(godId, 32)}</div>` : ''}
    <div>
      <div class="font-serif-jp text-lg sm:text-xl font-bold text-[#f3f5f8] tracking-widest">${title}</div>
      ${sub ? `<div class="text-xs text-[#e2b14a] mt-0.5">${sub}</div>` : ''}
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
  const accentCol = isMine ? '#e2b14a' : '#d9434e';
  const subText = isMine ? `あなたのターン${extraNote ? '　' + extraNote : ''}` : `${playerLabel} のターン${extraNote ? '　' + extraNote : ''}`;
  layer.innerHTML = `<div class="turn-banner-card px-10 py-5 rounded border bg-[#0e0a11]/94 shadow-2xl text-center backdrop-blur-md" style="border-color: ${accentCol}99; box-shadow: 0 24px 60px rgba(0,0,0,0.85), inset 0 0 40px ${accentCol}18;">
    <div class="flex items-center justify-center gap-3 mb-1.5">
      <span class="h-px w-10" style="background: linear-gradient(90deg, transparent, ${accentCol});"></span>
      ${godId ? `<span class="inline-flex items-center justify-center opacity-90">${godSigilSvg(godId, 20)}</span>` : '<span class="w-2 h-2 rotate-45 inline-block" style="background:' + accentCol + '"></span>'}
      <span class="h-px w-10" style="background: linear-gradient(90deg, ${accentCol}, transparent);"></span>
    </div>
    <div class="num text-3xl sm:text-4xl font-extrabold tracking-[0.22em]" style="color: #f3f5f8;">TURN ${turnNum}</div>
    <div class="font-serif-jp text-sm sm:text-base font-bold mt-1.5 tracking-[0.12em]" style="color: ${accentCol};">${subText}</div>
  </div>`;
  layer.classList.remove('hidden');
  turnBannerTimer = setTimeout(() => { layer.classList.add('hidden'); }, 1520);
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
    gold:    { bar: '#e2b14a', tagBg: 'rgba(207,148,78,0.16)', tagTx: '#e8b97a', border: 'rgba(207,148,78,0.65)' },
    crimson: { bar: '#d9434e', tagBg: 'rgba(196,40,54,0.2)',   tagTx: '#f29aa3', border: 'rgba(196,40,54,0.7)' },
    violet:  { bar: '#8b7ab8', tagBg: 'rgba(156,92,163,0.2)',  tagTx: '#dbb0e0', border: 'rgba(156,92,163,0.7)' },
    mana:    { bar: '#36b38f', tagBg: 'rgba(77,163,124,0.18)', tagTx: '#88d4b0', border: 'rgba(77,163,124,0.65)' }
  }[item.tone] || { bar: '#e2b14a', tagBg: 'rgba(207,148,78,0.16)', tagTx: '#e8b97a', border: 'rgba(207,148,78,0.65)' };

  layer.innerHTML = `<div class="fx-spotlight rounded border bg-[#181c22]/95 shadow-2xl overflow-hidden backdrop-blur-md flex" style="border-color: ${palette.border};">
    <div class="w-1.5 shrink-0" style="background: ${palette.bar};"></div>
    <div class="px-3.5 py-2.5 flex-1 min-w-0">
      <div class="flex items-center justify-between gap-2 mb-0.5">
        <span class="px-1.5 py-0.5 rounded text-[10px] font-bold tracking-wider" style="background: ${palette.tagBg}; color: ${palette.tagTx};">${item.tag}</span>
        ${item.actor ? `<span class="text-[10px] text-[#9aa3b2] font-semibold truncate">${item.actor}</span>` : ''}
      </div>
      ${item.title ? `<div class="font-serif-jp text-sm font-bold text-[#f3f5f8] leading-snug truncate">${item.title}</div>` : ''}
      ${item.desc ? `<div class="text-[11px] text-[#cfc3b2] leading-relaxed mt-0.5">${item.desc}</div>` : ''}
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
  const cls = tone === 'warn' ? 'bg-[#1a150b]/95 border-amber-400/60 text-amber-100'
    : tone === 'danger' ? 'bg-[#1c0d12]/95 border-rose-400/60 text-rose-100'
    : 'bg-[#0d141b]/95 border-[#4cc29e]/50 text-emerald-100';
  el.className = `px-3 py-2 rounded-lg border text-xs font-semibold shadow-xl ${cls}`;
  el.textContent = msg;
  box.appendChild(el);
  setTimeout(() => { el.remove(); }, 2800);
}

function godTheme(godId) {
  if (godId === 'S1-001') return { cls: 'border-[#2ea885]/45 bg-[#0c1415]', accent: 'text-[#7ae0c0]', bar: 'bg-emerald-400', tag: '対ツァトゥグア有利' };
  if (godId === 'S1-002') return { cls: 'border-amber-500/40 bg-[#15120c]', accent: 'text-[#f0c869]', bar: 'bg-[#e2b14a]', tag: '対クトゥルフ有利' };
  return { cls: 'border-fuchsia-500/40 bg-[#140e18]', accent: 'text-[#b8a8e0]', bar: 'bg-fuchsia-400', tag: '対ハスター有利' };
}

function typeVisual(t) {
  switch (t) {
    case '神話生物': return { bar: 'bg-[#2ea885]', badge: 'bg-[#2ea885]/12 text-[#7ae0c0] border-[#2ea885]/40' };
    case '探索者':   return { bar: 'bg-sky-400',     badge: 'bg-sky-500/12 text-[#6fb0eb] border-sky-500/35' };
    case '呪文':     return { bar: 'bg-[#e2b14a]',   badge: 'bg-amber-500/12 text-[#f0c869] border-amber-500/35' };
    case 'エリア':   return { bar: 'bg-indigo-400',  badge: 'bg-indigo-500/12 text-[#8ec0f0] border-indigo-500/35' };
    case '魔法陣':   return { bar: 'bg-fuchsia-400', badge: 'bg-[#7c68b0]/12 text-[#b8a8e0] border-fuchsia-500/35' };
    case '儀式':     return { bar: 'bg-rose-400',    badge: 'bg-rose-500/12 text-[#f28b92] border-rose-500/35' };
    case '印':       return { bar: 'bg-yellow-400',  badge: 'bg-yellow-500/12 text-yellow-200 border-yellow-500/35' };
    default:         return { bar: 'bg-[#d4b06a]',   badge: 'bg-[#d4b06a]/15 text-[#f0c869] border-[#d4b06a]/40' };
  }
}

// ---------------- Custom Deck Storage ----------------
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
function saveCurrentDeckToSlot() {
  const nameInput = document.getElementById('builder-deck-name');
  const deckName = (nameInput ? nameInput.value.trim() : '') || customDeck.name || '無題のデッキ';
  customDeck.name = deckName;
  const total = customDeck.cards.reduce((s, [, n]) => s + n, 0);
  const existingIdx = savedDecks.findIndex(d => d.name === deckName);
  const snapshot = {
    id: existingIdx !== -1 ? savedDecks[existingIdx].id : ('DK-' + Date.now().toString(36)),
    name: deckName,
    god_id: customDeck.god_id,
    cards: customDeck.cards.map(x => [...x]),
    updatedAt: Date.now()
  };
  if (existingIdx !== -1) {
    savedDecks[existingIdx] = snapshot;
    showToast(`「${deckName}」を上書き保存しました（${total}枚）`);
  } else {
    savedDecks.unshift(snapshot);
    showToast(`「${deckName}」を保存しました（${total}枚）`);
  }
  customDeck.id = snapshot.id;
  persistSavedDecks();
  saveCustomDeck();
  populateDeckSelects();
  renderSavedDecks();
}
function loadSavedDeckById(deckId) {
  const found = savedDecks.find(d => d.id === deckId);
  if (!found) return;
  customDeck = { id: found.id, name: found.name, god_id: found.god_id, cards: found.cards.map(x => [...x]) };
  saveCustomDeck();
  const nameInput = document.getElementById('builder-deck-name');
  if (nameInput) nameInput.value = found.name;
  renderBuilder();
  showToast(`「${found.name}」を読み込みました`);
}
function deleteSavedDeckById(deckId) {
  const found = savedDecks.find(d => d.id === deckId);
  if (!found) return;
  savedDecks = savedDecks.filter(d => d.id !== deckId);
  persistSavedDecks();
  populateDeckSelects();
  renderSavedDecks();
  showToast(`「${found.name}」を削除しました`, 'info');
}
function renderSavedDecks() {
  const listEl = document.getElementById('saved-decks-list');
  const cntEl = document.getElementById('saved-decks-count');
  if (cntEl) cntEl.textContent = `${savedDecks.length}件`;
  if (!listEl) return;
  if (!savedDecks.length) {
    listEl.innerHTML = '<div class="text-[10px] text-[#7b8494] text-center py-1.5">デッキ名を入力して「保存」するとここに追加されます</div>';
    return;
  }
  listEl.innerHTML = savedDecks.map(d => {
    const tot = d.cards.reduce((s, [, n]) => s + n, 0);
    const okCls = tot === 50 ? 'text-[#7ae0c0]' : 'text-[#f0c869]';
    return `<div class="flex items-center gap-1.5 px-2 py-1 rounded bg-[#080b11] border border-white/[0.08] text-[11px]">
      <span class="shrink-0 flex items-center">${godSigilSvg(d.god_id, 14)}</span>
      <span class="min-w-0 flex-1 truncate text-[#f5f7fa] font-semibold">${d.name}</span>
      <span class="shrink-0 font-mono text-[10px] ${okCls}">${tot}枚</span>
      <button data-sd-load="${d.id}" class="shrink-0 px-1.5 py-0.5 rounded bg-[#238a6d]/22 hover:bg-[#2ba381]/35 border border-[#4cc29e]/35 text-[10px] font-bold text-[#a8edd7] transition">読込</button>
      <button data-sd-del="${d.id}" class="shrink-0 px-1.5 py-0.5 rounded bg-rose-500/15 hover:bg-rose-500/30 border border-rose-400/30 text-[10px] font-bold text-[#f7adb2] transition">削除</button>
    </div>`;
  }).join('');
  listEl.querySelectorAll('[data-sd-load]').forEach(b => b.addEventListener('click', () => loadSavedDeckById(b.dataset.sdLoad)));
  listEl.querySelectorAll('[data-sd-del]').forEach(b => b.addEventListener('click', () => deleteSavedDeckById(b.dataset.sdDel)));
}

// ---------------- P2P Online Networking (PeerJS) ----------------
let peer = null, conn = null, netRole = null, remoteMeta = null, currentRoomId = '';

function setOnlineBadge(state, text) {
  ['online-status-text', 'online-status-text-m'].forEach(id => { const el = document.getElementById(id); if (el) el.textContent = text; });
  const cls = state === 'connected' ? 'w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse'
    : state === 'waiting' ? 'w-1.5 h-1.5 rounded-full bg-[#e2b14a] animate-pulse'
    : 'w-1.5 h-1.5 rounded-full bg-[#646d7d]';
  ['online-dot', 'online-dot-m'].forEach(id => { const el = document.getElementById(id); if (el) el.className = cls; });
}
function destroyPeer() {
  try { if (conn) conn.close(); } catch (e) {}
  try { if (peer) peer.destroy(); } catch (e) {}
  peer = null; conn = null; netRole = null; remoteMeta = null; currentRoomId = '';
  setOnlineBadge('off', 'オフライン');
}
function sendNet(payload) { if (conn && conn.open) { try { conn.send(payload); } catch (e) {} } }
function syncGameStateToPeer() {
  if (G && G.mode === 'online' && conn && conn.open) sendNet({ type: 'STATE_SYNC', state: G, uidSeq });
}

function bindPeerConn(c) {
  conn = c;
  conn.on('open', () => {
    setOnlineBadge('connected', `接続済 (${currentRoomId})`);
    const myName = document.getElementById('p2p-name').value.trim() || (netRole === 'host' ? 'ホスト' : 'ゲスト');
    sendNet({ type: 'HELLO', name: myName, deck: resolveDeckSpec(document.getElementById('p2p-deck').value) });
    showToast('対戦相手と接続しました！');
  });
  conn.on('data', (msg) => {
    if (!msg || typeof msg !== 'object') return;
    if (msg.type === 'HELLO') {
      remoteMeta = { name: msg.name, deck: msg.deck };
      document.getElementById('p2p-connected-bar').classList.remove('hidden');
      document.getElementById('p2p-connected-text').textContent = `${msg.name}（${msg.deck.name}）と接続完了！` + (netRole === 'guest' ? ' ホストの開始を待っています...' : '');
      document.getElementById('btn-p2p-start').classList.toggle('hidden', netRole !== 'host');
    } else if (msg.type === 'STATE_SYNC') {
      const prevTurn = G ? G.turn : 0;
      G = msg.state; uidSeq = msg.uidSeq || uidSeq;
      G.perspective = (netRole === 'host') ? 0 : 1;
      selectedAttackerUid = null; selectedHandIdx = null;
      switchTab('duel'); renderAll();
      if (G.turn !== prevTurn && G.winner === null) {
        const ap = G.players[G.active];
        showTurnBanner(G.turn, ap.label, G.active === G.perspective, ap.godId, G.turn === 1 ? '（先攻・ドローなし）' : '');
      }
      if (G.winner !== null) showVictoryModal();
      processModalQueue();
    } else if (msg.type === 'CHAT') {
      addLog(`💬 ${msg.sender}: ${msg.text}`, 'accent'); renderAll();
    } else if (msg.type === 'REMATCH_REQ') {
      showToast('相手が再戦をリクエストしました！');
      if (netRole === 'host') startOnlineMatch();
    }
  });
  conn.on('close', () => { setOnlineBadge('off', '切断'); showToast('相手との接続が切れました', 'danger'); });
  conn.on('error', () => showToast('通信エラーが発生しました', 'danger'));
}

function createOnlineRoom() {
  if (typeof Peer === 'undefined') { showToast('P2P接続が利用できない環境です。CPU練習戦をお試しください', 'warn'); return; }
  destroyPeer();
  netRole = 'host';
  currentRoomId = `CTH-${Math.floor(1000 + Math.random() * 9000)}`;
  setOnlineBadge('waiting', `待機中 (${currentRoomId})`);
  document.getElementById('host-room-box').classList.remove('hidden');
  document.getElementById('host-room-id').textContent = currentRoomId;
  document.getElementById('host-wait-msg').textContent = 'シグナリングサーバーへ接続中...';
  try {
    peer = new Peer(currentRoomId, { debug: 0 });
    peer.on('open', (id) => {
      document.getElementById('host-wait-msg').textContent = 'ルーム開設完了！IDまたはURLを共有してください。';
      showToast(`ルーム ${id} を作成しました！`);
    });
    peer.on('connection', bindPeerConn);
    peer.on('error', () => {
      document.getElementById('host-wait-msg').textContent = 'この環境ではP2P接続が制限されています。HTMLをPCやスマホのブラウザで直接開いて接続してください。';
      setOnlineBadge('off', 'P2P制限環境');
    });
  } catch (e) { showToast('P2P接続が利用できない環境です。CPU練習戦をお試しください', 'warn'); }
}

function joinOnlineRoom(roomIdRaw) {
  const rid = (roomIdRaw || '').trim().toUpperCase();
  if (!rid) { showToast('ルームIDを入力してください', 'warn'); return; }
  if (typeof Peer === 'undefined') { showToast('P2P接続が利用できない環境です。CPU練習戦をお試しください', 'warn'); return; }
  destroyPeer();
  netRole = 'guest'; currentRoomId = rid;
  setOnlineBadge('waiting', `接続中 (${rid})`);
  document.getElementById('join-status-msg').textContent = `${rid} へ接続しています...`;
  try {
    peer = new Peer(undefined, { debug: 0 });
    peer.on('open', () => bindPeerConn(peer.connect(rid, { reliable: true })));
    peer.on('error', () => {
      document.getElementById('join-status-msg').textContent = '接続できませんでした。PCブラウザから直接開いてお試しください。';
      setOnlineBadge('off', '接続失敗');
    });
  } catch (e) { showToast('接続に失敗しました', 'warn'); }
}

function startOnlineMatch() {
  if (netRole !== 'host' || !remoteMeta) return;
  initGame('online', resolveDeckSpec(document.getElementById('p2p-deck').value), remoteMeta.deck, document.getElementById('p2p-name').value.trim() || 'ホスト', remoteMeta.name, false);
  G.perspective = 0; switchTab('duel'); syncGameStateToPeer(); renderAll();
}

// ---------------- Game Engine ----------------
let uidSeq = 1, G = null, lastMatchConfig = null, selectedAttackerUid = null, selectedHandIdx = null, pendingModalQueue = [], cpuBusy = false, cpuTurnCtx = null, activeBoardTarget = null, hoverInspTimer = null, pinnedInspect = false;

function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
function getSelectedRules() {
  return {
    drawPerTurn: Number(document.getElementById('rule-draw-count')?.value || 2),
    initHand: Number(document.getElementById('rule-init-hand')?.value || 5),
    firstTurnDraw: document.getElementById('rule-t1-draw')?.value === '1',
    autoMana: document.getElementById('rule-auto-mana')?.value === '1',
    handCap: 5,
    p2Coin: true,
    mulligan: true,
    freeSummonEnkei: false
  };
}
function formatRulesSummary(r) {
  if (!r) return 'v1.3';
  const tags = [];
  tags.push(`v1.3(${r.drawPerTurn}ドロー/上限${r.handCap || 5})`);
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
  return { pid, label, deckName: deckSpec.name, godId: deckSpec.god_id, deck, seals, hand, matReady: [], matTapped: [], altar: [], magicCircles: [], rituals: [], signs: [], grave: [], exile: [], hasturTriggered: false, tsathUpgraded: false, coinAvail: pid === 1, honeyMeadFetched: false, noLoseUntilTurn: 0, pendingLoseReason: '', s009UsedTurn: 0, s079Toggle: false };
}
function makeUnit(cid, owner, freeSummon = false) {
  const c = CARD_MAP[cid];
  const freeEnkei = freeSummon && (!G || !G.rules || G.rules.freeSummonEnkei !== false);
  return { uid: uidSeq++, cid, owner, freeSummon, summonedThisTurn: true, attacked: false, stunned: false, atkMod: 0, immuneAtkDown: c.text.includes('免疫：ATKダウン'), immuneStun: c.text.includes('免疫：硬直'), immuneGodEffect: false, extraGuardian: false, extraDuo: false, extraEnkei: freeEnkei, extraPierce: false, indestructibleUntilTurn: 0, ridingUnder: null, revealed: false };
}

function initGame(mode, p1Spec, p2Spec, p1Name = 'プレイヤー1', p2Name = 'プレイヤー2', privacyCurtain = true, silent = false, rulesOverride = null) {
  uidSeq = 1; selectedAttackerUid = null; selectedHandIdx = null; pendingModalQueue = []; cpuBusy = false; cpuTurnCtx = null; activeBoardTarget = null;
  const rules = rulesOverride || getSelectedRules();
  lastMatchConfig = { mode, p1Spec, p2Spec, p1Name, p2Name, privacyCurtain, rules };
  G = {
    mode, privacyCurtain, rules, turn: 1, active: 0, perspective: 0, matPlaced: false, actedMain: false, area: null, winner: null, winReason: '', logs: [],
    players: [makePlayer(0, p1Name, p1Spec, rules.initHand), makePlayer(1, p2Name, p2Spec, rules.initHand)]
  };
  document.getElementById('modal-victory').classList.add('hidden');
  addLog(`対戦開始！ ${p1Name}（${p1Spec.name}） vs ${p2Name}（${p2Spec.name}）`, 'system');
  const rSum = formatRulesSummary(rules);
  if (rSum) addLog(`適用ルール：${rSum}`, 'accent');
  if (rules.firstTurnDraw) {
    drawCards(G.players[0], 1);
    addLog(`ターン1：${p1Name}の先攻（テストルール：先攻1Tドローあり）`, 'system');
  } else {
    addLog(`ターン1：${p1Name}の先攻（1ターン目はドローなし）`, 'system');
  }
  applyAutoMana(G.players[0]);
  inspectCard(G.players[0].godId);
  clearEffectBanners();
  renderAll();
  if (!silent) {
    showTurnBanner(1, p1Name, G.perspective === 0, p1Spec.god_id, rules.firstTurnDraw ? '（先攻）' : '（先攻・ドローなし）');
    if (rules.mulligan && (mode === 'cpu' || mode === 'online')) {
      pendingModalQueue.push({ type: 'mulligan_prompt', pid: G.perspective });
      setTimeout(() => processModalQueue(), 650);
    }
  }
}

function addLog(msg, kind = 'info') { if (!G) return; G.logs.unshift({ turn: G.turn, msg, kind }); if (G.logs.length > 120) G.logs.pop(); }
function virtualGrave(p) {
  let bonus = 0;
  for (const pl of G.players) if (pl.godId === 'S1-002' && pl.seals.length === 0) bonus += 15;
  return p.grave.length + bonus;
}
function effAtk(u) {
  const p = G.players[u.owner], opp = G.players[1 - u.owner], c = CARD_MAP[u.cid];
  let atk = (c.atk || 0) + u.atkMod;
  const areaCid = G.area ? G.area.cid : null;
  if (areaCid === 'S1-005' && c.name.includes('深き者ども')) atk += 100;
  if (areaCid === 'S1-029' && c.name === '[クトゥルフ信仰]深き者ども') atk += 300;
  if (areaCid === 'S1-065' && u.freeSummon) atk += 100;
  if (p.magicCircles.includes('S1-031')) atk += 100;
  if (u.cid === 'S1-047' && p.seals.length === 0) atk += 100;
  if (areaCid === 'S1-057' && (c.name.includes('ツァール') || c.name.includes('ロイガー'))) atk += 100;
  if (u.cid === 'S1-011') atk += 100 * p.altar.filter(x => x.cid === 'S1-097').length;
  if (u.cid === 'S1-010') atk += 100 * opp.altar.filter(x => x.stunned).length;
  if (u.cid === 'S1-008' && p.magicCircles.includes('S1-009') && opp.altar.length === 0) atk += 100;
  if (opp.magicCircles.includes('S1-009') && opp.altar.some(x => x.cid === 'S1-008') && !u.immuneAtkDown) {
    const topTarget = [...p.altar].sort((a, b) => (CARD_MAP[b.cid].atk || 0) - (CARD_MAP[a.cid].atk || 0))[0];
    if (topTarget && topTarget.uid === u.uid) atk -= 200;
  }
  if (G.area && G.area.owner === opp.pid && areaCid === 'S1-030' && !u.immuneAtkDown) atk -= 100 * opp.altar.filter(x => CARD_MAP[x.cid].name.includes('深き者ども')).length;
  if (opp.godId === 'S1-001' && opp.seals.length > 0 && !u.immuneAtkDown && !u.immuneGodEffect) {
    if (opp.altar.some(x => x.cid === 'S1-018') && areaCid === 'S1-005') atk -= 400;
    else if (atk > 50) atk = Math.max(50, atk - 100);
  }
  return atk;
}
function isGuardian(u) {
  if (u.stunned) return false;
  const c = CARD_MAP[u.cid], p = G.players[u.owner];
  if (u.extraGuardian || c.kw.includes('守護')) { if ((u.cid === 'S1-047' || u.cid === 'S1-073') && p.seals.length > 0) return false; return true; }
  if (c.name.includes('深き者ども') && p.altar.some(x => x.cid === 'S1-017' && !x.stunned)) return true;
  if (u.cid === 'S1-021' && G.area && G.area.cid === 'S1-029') return true;
  if (G.area && G.area.cid === 'S1-057' && (c.name.includes('ツァール') || c.name.includes('ロイガー'))) return true;
  return false;
}
function isDeathlink(u) {
  if (u.stunned) return false;
  const c = CARD_MAP[u.cid];
  return c.kw.includes('道連れ') || (u.freeSummon && G.area && G.area.cid === 'S1-066' && c.type === '神話生物');
}
function hasEnkei(u) {
  const c = CARD_MAP[u.cid], p = G.players[u.owner];
  return u.extraEnkei || c.kw.includes('恩恵') || (c.name.includes('深き者ども') && p.altar.some(x => x.cid === 'S1-018' && !x.stunned));
}
function isStealthed(u) {
  return !!(u && !u.revealed && !u.stunned && (CARD_MAP[u.cid].kw || []).includes('隠匿'));
}
function hasKago(u) {
  return !!(u && !u.stunned && (CARD_MAP[u.cid].kw || []).includes('加護'));
}
function isRideHost(u) {
  return !!(u && !u.stunned && !u.ridingUnder && (CARD_MAP[u.cid].kw || []).includes('ライド'));
}
function sealPower(u) {
  if (['S1-049', 'S1-050', 'S1-094'].includes(u.cid)) return 0;
  const kw = CARD_MAP[u.cid].kw;
  if (kw.includes('クインテット')) return 5;
  if (kw.includes('カルテット')) return 4;
  if (kw.includes('トリオ')) return 3;
  if (kw.includes('デュオ') || u.extraDuo) return 2;
  return 1;
}
function effectiveCost(p, cid) {
  const c = CARD_MAP[cid];
  let cost = c.cost || 0;
  if (c.name.includes('深き者ども') && p.altar.some(x => x.cid === 'S1-016' && !x.stunned)) cost = Math.max(0, cost - 1);
  if (cid === 'S1-016' && G.area && G.area.cid === 'S1-030') cost = Math.max(0, cost - 1);
  if (cid === 'S1-053') { const tot = p.matReady.length + p.matTapped.length; if (tot >= 5) cost = Math.max(0, tot - 2); }
  if (cid === 'S1-018' || cid === 'S1-015') cost = Math.max(0, cost - p.grave.filter(g => CARD_MAP[g].name.includes('深き者ども')).length);
  if (cid === 'S1-052') cost = Math.max(0, cost - p.grave.filter(g => (CARD_MAP[g].kw || []).includes('守護')).length);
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
function canPlayCard(p, cid) {
  const opp = G.players[1 - p.pid], cost = effectiveCost(p, cid);
  const sacReq = getFormlessSacReq(cid);
  const sacCount = sacReq ? p.altar.filter(isFormlessSpawn).length : 0;
  const canSacFree = sacReq > 0 && sacCount >= sacReq;
  const availMana = p.matReady.length + ((G.area && G.area.cid === 'S1-055') ? p.grave.length : 0);
  const canNormal = cost <= availMana;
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
  if (cid === 'S1-049' && p.altar.length > 0) return { ok: false, reason: '祭壇に他の味方がいると自壊' };
  if (cid === 'S1-041' && p.grave.length < 4) return { ok: false, reason: '贄が4枚必要' };
  if (cid === 'S1-040' && p.grave.length < 3) return { ok: false, reason: '贄が3枚必要' };
  if (cid === 'S1-042' && p.grave.length < 5) return { ok: false, reason: '贄が5枚必要' };
  if (cid === 'S1-039' && p.grave.length < 5) return { ok: false, reason: '贄が5枚必要' };
  return { ok: true, cost, canNormal, canSacFree, sacReq };
}
function drawCards(p, n = 1) {
  for (let i = 0; i < n; i++) {
    if (p.deck.length === 0) { declareWinner(1 - p.pid, `${p.label}の山札が尽きたため勝利！`); return false; }
    p.hand.push(p.deck.pop());
  }
  SFX.draw(); return true;
}
function payCost(p, cost, mode = 'tap') {
  for (let i = 0; i < cost; i++) {
    if (p.matReady.length) {
      const m = p.matReady.pop();
      if (m === '__COIN__') continue;
      if (mode === 'grave') p.grave.push(m); else p.matTapped.push(m);
    } else if (G.area && G.area.cid === 'S1-055' && p.grave.length) {
      p.exile.push(p.grave.pop());
    } else break;
  }
}
function payCostMixed(p, tapCount, graveIndices) {
  const sortedIdx = [...graveIndices].sort((a, b) => b - a);
  const sentNames = [];
  for (const gi of sortedIdx) {
    if (gi >= 0 && gi < p.matReady.length) {
      const [m] = p.matReady.splice(gi, 1);
      if (m === '__COIN__') continue;
      p.grave.push(m);
      sentNames.push(CARD_MAP[m].name);
    }
  }
  for (let i = 0; i < tapCount; i++) {
    if (p.matReady.length) {
      const m = p.matReady.pop();
      if (m !== '__COIN__') p.matTapped.push(m);
    } else if (G.area && G.area.cid === 'S1-055' && p.grave.length) {
      p.exile.push(p.grave.pop());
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
    for (const p of G.players) {
      for (const u of p.altar.filter(x => effAtk(x) <= 0)) {
        if (p.altar.includes(u)) { addLog(`${CARD_MAP[u.cid].name} はATK0以下で破壊された`, 'danger'); destroyUnit(p, u, 'atk0'); changed = true; }
      }
    }
  }
}
function destroyUnit(p, u, reason = '') {
  const idx = p.altar.indexOf(u); if (idx === -1) return;
  if (u.indestructibleUntilTurn && u.indestructibleUntilTurn >= G.turn && reason !== 'atk0') {
    addLog(`【黄金の蜂蜜酒】${CARD_MAP[u.cid].name} は破壊を耐えた！`, 'accent');
    return;
  }
  if (u.ridingUnder && reason !== 'atk0') {
    const underCid = u.ridingUnder;
    u.ridingUnder = null;
    p.grave.push(underCid);
    addLog(`【ライド身代わり】下の ${CARD_MAP[underCid].name} が代わりに破壊され、${CARD_MAP[u.cid].name} は祭壇に残った！`, 'accent');
    queueEffectBanner({ tag: 'ライド身代わり', title: CARD_MAP[u.cid].name, desc: `${CARD_MAP[underCid].name}が破壊を肩代わりした！`, tone: 'gold', actor: p.label, duration: 1650 });
    return;
  }
  const opp = G.players[1 - p.pid];
  if (u.cid === 'S1-034' && p.grave.length > 0) {
    p.altar.splice(idx, 1); p.exile.push(u.cid, p.grave.pop());
    addLog(`[寒波巻き起こす風]イタクァの効果で相手の封印を1つ外した！`, 'accent');
    breakSeals(opp, 1, null); return;
  }
  if (u.cid === 'S1-074') {
    const fsIdx = [];
    p.grave.forEach((g, i) => { if (isFormlessSpawn(g)) fsIdx.push(i); });
    if (fsIdx.length >= 5) {
      fsIdx.slice(-5).reverse().forEach(gi => p.exile.push(p.grave.splice(gi, 1)[0]));
      addLog(`[底知れぬ増幅]無形の落とし子：贄の無形の落とし子5体を除外して祭壇に残った！`, 'accent');
      queueEffectBanner({ tag: '破壊耐性', title: CARD_MAP[u.cid].name, desc: '贄の無形の落とし子5体を除外して祭壇に残った！', tone: 'violet', actor: p.label, duration: 1700 });
      return;
    }
  }
  p.altar.splice(idx, 1); p.grave.push(u.cid);
  if ((u.cid === 'S1-064' || u.cid === 'S1-068') && p.deck.length > 0) p.grave.push(p.deck.pop());
  if (u.cid === 'S1-087') { drawCards(p, 1); addLog(`いけにえの破壊時効果で1ドロー！`, 'info'); }
  if (u.cid === 'S1-088') {
    const si = p.deck.findIndex(x => x === 'S1-087' || x === 'S1-088' || x === 'S1-089');
    if (si !== -1) { const [got] = p.deck.splice(si, 1); p.hand.push(got); addLog(`[犠牲の経験]いけにえの効果で ${CARD_MAP[got].name} を手札に加えた！`, 'accent'); }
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
function executeOppUnitEffect(actorP, oppP, u, effect, sourceName) {
  if (!oppP.altar.includes(u)) return;
  const cname = CARD_MAP[u.cid].name;
  if (effect === 'destroy') {
    SFX.destroy();
    addLog(`${sourceName}で ${cname} を破壊！`, 'accent');
    queueEffectBanner({ tag: '効果破壊', title: sourceName, desc: `${oppP.label}の「${cname}」を破壊した`, tone: 'crimson', actor: actorP.label, duration: 1800 });
    destroyUnit(oppP, u);
  } else if (effect === 'stun') {
    SFX.spell();
    u.stunned = true;
    addLog(`${sourceName}で ${cname} が硬直！`, 'accent');
    queueEffectBanner({ tag: '硬直付与', title: sourceName, desc: `${oppP.label}の「${cname}」を硬直させた`, tone: 'violet', actor: actorP.label, duration: 1700 });
  } else if (effect === 'exile') {
    SFX.destroy();
    oppP.altar.splice(oppP.altar.indexOf(u), 1);
    oppP.exile.push(u.cid);
    addLog(`${sourceName}で ${cname} を除外！`, 'accent');
    queueEffectBanner({ tag: '効果除外', title: sourceName, desc: `${oppP.label}の「${cname}」をゲームから除外した`, tone: 'violet', actor: actorP.label, duration: 1800 });
  }
  checkStateDeaths();
}

function queueOppUnitPick(actorP, oppP, { title, effect, filterFn, count = 1, sourceName, front = false }) {
  const cands = oppP.altar.filter(x => !isStealthed(x) && filterFn(x));
  if (!cands.length) return;
  const isAuto = (G.mode === 'cpu' && actorP.pid === 1) || (G.mode === 'online' && actorP.pid !== G.perspective);
  if (isAuto) {
    const picks = [...cands].sort((a, b) => effAtk(b) - effAtk(a)).slice(0, count);
    picks.forEach(pk => executeOppUnitEffect(actorP, oppP, pk, effect, sourceName));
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
    sourceName
  };
  if (front) pendingModalQueue.unshift(task);
  else pendingModalQueue.push(task);
}

function summonUnit(p, cid, freeSummon = false, opts = {}) {
  const opp = G.players[1 - p.pid], c = CARD_MAP[cid];
  if (opp.signs.includes('S1-083') && ['神話生物', '探索者'].includes(c.type)) {
    opp.signs.splice(opp.signs.indexOf('S1-083'), 1); opp.grave.push('S1-083');
    p.exile.push(cid); SFX.destroy();
    addLog(`【印発動】[見開く目]エルダーサイン！ ${c.name} の召喚を無効化しゲームから除外！`, 'danger');
    showCutin('印発動', `[見開く目]エルダーサイン：${c.name} を除外！`, 'S1-083');
    return null;
  }
  if (opp.signs.includes('S1-081')) {
    opp.signs.splice(opp.signs.indexOf('S1-081'), 1); opp.grave.push('S1-081');
    const origin = opts.source || 'hand';
    if (origin === 'grave') p.grave.push(cid);
    else if (origin === 'deck') p.deck.push(cid);
    else p.hand.push(cid);
    SFX.spell();
    addLog(`【印発動】暗黒の呪文！ ${c.name} を元の場所（${origin === 'grave' ? '贄' : origin === 'deck' ? '山札' : '手札'}）へ戻した！`, 'danger');
    showCutin('印発動', `暗黒の呪文：${c.name} を差し戻し！`, 'S1-081');
    return null;
  }
  for (const x of [...p.altar]) if (x.cid === 'S1-049') destroyUnit(p, x);
  const u = makeUnit(cid, p.pid, freeSummon);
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

  if (cid === 'S1-006') {
    queueOppUnitPick(p, opp, { title: 'クトゥルフの落とし子：破壊する相手ユニットを選択', effect: 'destroy', filterFn: x => effAtk(x) !== (CARD_MAP[x.cid].atk || 0), sourceName: 'クトゥルフの落とし子' });
  } else if (cid === 'S1-007') {
    queueOppUnitPick(p, opp, { title: 'ガタノソア：硬直させる相手ユニットを選択', effect: 'stun', filterFn: x => !x.stunned && !x.immuneStun && effAtk(x) < effAtk(u), sourceName: 'ガタノソアの効果' });
  } else if (cid === 'S1-008') {
    const imgI = p.hand.indexOf('S1-009');
    if (imgI !== -1) { p.hand.splice(imgI, 1); playMagicCircle(p, 'S1-009'); }
    if (p.altar.some(x => CARD_MAP[x.cid].name.includes('ガタノソア'))) {
      const di = p.deck.indexOf('S1-010');
      if (di !== -1) {
        p.hand.push(p.deck.splice(di, 1)[0]); p.deck = shuffle(p.deck);
        addLog(`イソグサ共鳴『ガタノソア』！ 山札から[忌々しき石眼]ガタノソア&イソグサを手札に加えた！`, 'accent');
      }
    }
  } else if (cid === 'S1-015') {
    opp.altar.forEach(ou => { if (!ou.immuneStun) ou.stunned = true; });
    addLog(`[大団円]ガタノソア&イソグサ&ゾス&クティーラ：相手盤面すべてを硬直させた！`, 'accent');
    ['ダゴン', 'ハイドラ'].forEach(kw => {
      const hi = p.hand.findIndex(hc => CARD_MAP[hc].name.includes(kw) && CARD_MAP[hc].type === '神話生物');
      if (hi !== -1) { const [got] = p.hand.splice(hi, 1); summonUnit(p, got, true, { source: 'hand' }); }
    });
  } else if (cid === 'S1-061' && p.grave.length > 0) {
    const isAuto = (G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective);
    if (isAuto) {
      const best = [...p.grave].sort((a, b) => (CARD_MAP[b].cost || 0) - (CARD_MAP[a].cost || 0))[0];
      p.grave.splice(p.grave.indexOf(best), 1); p.hand.push(best);
      addLog(`[星間宇宙飛行]ビヤーキー：贄から ${CARD_MAP[best].name} を手札に回収！`, 'accent');
    } else {
      pendingModalQueue.push({ type: 's061_grave_to_hand', pid: p.pid });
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
    for (let i = 0; i < 2; i++) { const yi = p.grave.indexOf('S1-097'); if (yi !== -1) { p.grave.splice(yi, 1); summonUnit(p, 'S1-097', true); } }
  } else if (cid === 'S1-012') drawCards(p, 1);
  else if (cid === 'S1-016' && p.altar.some(x => CARD_MAP[x.cid].name.includes('ハイドラ'))) {
    for (let i = 0; i < 2; i++) if (p.deck.length) p.grave.push(p.deck.pop());
    queueOppUnitPick(p, opp, { title: 'ダゴン共鳴『ハイドラ』：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: 'ダゴン共鳴『ハイドラ』' });
  } else if (cid === 'S1-033') {
    for (let i = 0; i < 3; i++) if (opp.deck.length) opp.grave.push(opp.deck.pop());
    if (p.deck.length) p.matReady.push(p.deck.pop()); if (p.deck.length) p.grave.push(p.deck.pop());
  } else if (cid === 'S1-034') { for (let i = 0; i < 3; i++) if (p.deck.length) p.grave.push(p.deck.pop()); }
  else if (cid === 'S1-036' && p.altar.some(x => CARD_MAP[x.cid].name.includes('ツァール')) && p.grave.length >= 5) {
    for (let i = 0; i < 5; i++) p.exile.push(p.grave.pop()); addLog(`ロイガー共鳴『ツァール』で相手封印を2つ外す！`, 'accent'); breakSeals(opp, 2, null);
  } else if (cid === 'S1-037' && p.altar.some(x => CARD_MAP[x.cid].name.includes('ロイガー')) && p.grave.length >= 3) {
    for (let i = 0; i < 3; i++) p.exile.push(p.grave.pop()); u.extraDuo = true; addLog(`ツァール共鳴『ロイガー』でデュオ獲得！`, 'accent');
  } else if (cid === 'S1-051') { for (let i = 0; i < 4; i++) if (p.deck.length) p.exile.push(p.deck.pop()); }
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
    breakSeals(opp, 2, null);
  }   else if (cid === 'S1-075' && freeSummon && opp.altar.length) {
    queueOppUnitPick(p, opp, { title: 'ツァトゥグァの末裔：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: 'ツァトゥグァの末裔' });
  } else if (cid === 'S1-076' && freeSummon) { drawCards(p, 1); addLog(`ヴーアミ族で1枚ドロー！`, 'info'); }
  else if (cid === 'S1-077') {
    for (let i = 0; i < 3; i++) if (p.deck.length) p.exile.push(p.deck.pop());
    const cands = p.grave.filter(g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && (g !== 'S1-063' && g !== 'S1-052'));
    if (cands.length) { const pk = cands.sort((a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0))[0]; p.grave.splice(p.grave.indexOf(pk), 1); summonUnit(p, pk, true); }
    if (freeSummon) { breakSeals(p, 1, null); breakSeals(opp, 1, null); }
  } else if (cid === 'S1-078' && p.deck.length) p.matReady.push(p.deck.pop());
  else if (cid === 'S1-047' && p.deck.length) { p.grave.push(p.deck.pop()); addLog(`黄色の印の兄弟団の効果で山札上1枚を贄に置いた`, 'info'); }
  else if (cid === 'S1-089') {
    const sac = p.altar.find(x => x !== u && CARD_MAP[x.cid].name.includes('いけにえ'));
    if (sac) { destroyUnit(p, sac); u.atkMod += 200; u.extraPierce = true; addLog(`狂信者共鳴『いけにえ』！ ATK+200＆貫通獲得！`, 'accent'); }
  }
  const rideHost = p.altar.find(x => x !== u && isRideHost(x));
  if (rideHost && !c.kw.includes('ライド') && p.altar.includes(u)) {
    const isAuto = (G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective);
    if (isAuto) {
      if (effAtk(u) >= effAtk(rideHost)) {
        p.altar.splice(p.altar.indexOf(rideHost), 1);
        u.ridingUnder = rideHost.cid;
        addLog(`【ライド】${c.name} が ${CARD_MAP[rideHost.cid].name} の上にライドした！`, 'accent');
      }
    } else {
      pendingModalQueue.push({ type: 'ride_prompt', pid: p.pid, unitUid: u.uid, hostUid: rideHost.uid });
    }
  }
  checkStateDeaths(); return u;
}
function playArea(p, cid) {
  if (G.area) G.players[G.area.owner].grave.push(G.area.cid);
  G.area = { owner: p.pid, cid };
  SFX.spell();
  const ac = CARD_MAP[cid];
  addLog(`${p.label}がエリア ${ac.name} を展開！`, 'accent');
  queueEffectBanner({ tag: 'エリア展開', title: ac.name, desc: (ac.text || '').split('\n')[0].slice(0, 68), tone: 'gold', actor: p.label, duration: 1950 });
  if (cid === 'S1-065' && p.deck.length) {
    p.grave.push(p.deck.pop()); addLog(`[暗き地下世界]クン=ヤンの効果で山札上1枚を贄に置いた！`, 'info');
  } else if (cid === 'S1-029' || cid === 'S1-030') {
    for (let i = 0; i < 2; i++) {
      const di = p.hand.findIndex(x => CARD_MAP[x].name.includes('深き者ども') && CARD_MAP[x].type === '神話生物');
      if (di !== -1) { const [got] = p.hand.splice(di, 1); summonUnit(p, got, true); }
    }
  }
  checkStateDeaths();
}
function playMagicCircle(p, cid) {
  const opp = G.players[1 - p.pid], c = CARD_MAP[cid];
  p.magicCircles.push(cid); SFX.spell();
  addLog(`${p.label}が魔法陣 ${c.name} を配置！`, 'accent');
  queueEffectBanner({ tag: '魔法陣配置', title: c.name, desc: (c.text || '').replace(/\n/g, ' ').slice(0, 72), tone: 'violet', actor: p.label, duration: 1700 });
  if (cid === 'S1-025') {
    drawCards(p, 1);
    if (p.deck.length) { const m = p.deck.pop(); p.grave.push(m); addLog(`[揃いし破滅の時]星辰の変化：1枚引き1枚を贄に置いた`, 'info'); }
    const copies = p.magicCircles.filter(x => x === 'S1-025').length;
    if (copies >= 2) {
      addLog(`【星辰の揃い】2枚の[揃いし破滅の時]が共鳴！ 自身の封印を1つ外し相手盤面をすべて破壊！`, 'danger');
      showCutin('揃いし破滅の時', '相手祭壇のユニットをすべて破壊！', 'S1-025');
      for (let k = 0; k < 2; k++) { const mi = p.magicCircles.indexOf('S1-025'); if (mi !== -1) p.grave.push(p.magicCircles.splice(mi, 1)[0]); }
      breakSeals(p, 1, null);
      [...opp.altar].forEach(ou => destroyUnit(opp, ou));
    }
  }
  checkStateDeaths();
}

function playRitual(p, cid) {
  const opp = G.players[1 - p.pid], c = CARD_MAP[cid];
  p.rituals.push({ cid, turns: 0 }); SFX.spell();
  addLog(`${p.label}が儀式 ${c.name} を開始！`, 'accent');
  queueEffectBanner({ tag: '儀式開始', title: c.name, desc: (c.text || '').replace(/\n/g, ' ').slice(0, 72), tone: 'violet', actor: p.label, duration: 1850 });
  if (cid === 'S1-027') {
    drawCards(opp, 1);
    if (opp.hand.length > 1) {
      const keep = opp.hand.shift();
      while (opp.hand.length) opp.exile.push(opp.hand.pop());
      opp.hand.push(keep);
      addLog(`[終幕の星]星辰の変化：${opp.label}は1枚引き、手札1枚を残して全て除外！`, 'danger');
    }
  } else if (cid === 'S1-048') {
    if (p.altar.length) { const mine = [...p.altar].sort((a, b) => effAtk(a) - effAtk(b))[0]; destroyUnit(p, mine); }
    queueOppUnitPick(p, opp, { title: '[集会開く]黄色の印の兄弟団：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '黄色の印の兄弟団' });
  } else if (cid === 'S1-059') {
    if (p.deck.length) { p.exile.push(p.deck.pop()); addLog(`黄金の蜂蜜酒の製法：山札上1枚を除外（2ターン後に黄金の蜂蜜酒をサーチ）`, 'info'); }
  }
  checkStateDeaths();
}

function executeS062Option(p, u, opt) {
  const opp = G.players[1 - p.pid];
  if (opt === 1) {
    for (let i = 0; i < 10; i++) if (p.deck.length) p.exile.push(p.deck.pop());
    addLog(`[加速する蜂蜜酒]ビヤーキー（選択肢①）：山札上10枚を除外！`, 'accent');
    const unitCands = p.grave.filter(g => ['神話生物','探索者'].includes(CARD_MAP[g].type) && (g !== 'S1-063' && g !== 'S1-052') && g !== 'S1-052');
    if (unitCands.length) {
      const pk = unitCands.sort((a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0))[0];
      p.grave.splice(p.grave.indexOf(pk), 1); summonUnit(p, pk, true, { source: 'grave' });
    }
    if (p.grave.length) p.matReady.push(p.grave.pop());
    if (p.grave.length) p.hand.push(p.grave.pop());
  } else {
    while (p.grave.length) p.exile.push(p.grave.pop());
    [...p.altar].filter(x => x !== u).forEach(x => { p.altar.splice(p.altar.indexOf(x), 1); p.exile.push(x.cid); });
    [...opp.altar].forEach(x => { opp.altar.splice(opp.altar.indexOf(x), 1); opp.exile.push(x.cid); });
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
  if (cid === 'S1-053') { if (p.deck.length) p.matReady.push(p.deck.pop()); p.exile.push(cid); return; }
  else if (cid === 'S1-041') { for (let i = 0; i < 4; i++) if (p.grave.length) p.exile.push(p.grave.pop()); if (p.deck.length) p.matReady.push(p.deck.pop()); }
  else if (cid === 'S1-040') { for (let i = 0; i < 3; i++) if (p.grave.length) p.exile.push(p.grave.pop()); if (p.grave.length) p.matTapped.push(p.grave.pop()); }
  else if (cid === 'S1-042') {
    for (let i = 0; i < 5; i++) if (p.grave.length) p.exile.push(p.grave.pop());
    const isAuto = (G.mode === 'cpu' && p.pid === 1) || (G.mode === 'online' && p.pid !== G.perspective);
    if (virtualGrave(p) >= 7 && opp.altar.length) {
      if (isAuto) queueOppUnitPick(p, opp, { title: '寒風：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '寒風' });
      else pendingModalQueue.push({ type: 's042_choice', pid: p.pid, oppPid: opp.pid });
    } else {
      drawCards(p, 1); for (let i = 0; i < 2; i++) if (p.deck.length) p.grave.push(p.deck.pop());
    }
  }
  else if (cid === 'S1-043') {
    for (let i = 0; i < 2; i++) if (p.deck.length) p.grave.push(p.deck.pop());
  }
  else if (cid === 'S1-039') { for (let i = 0; i < 5; i++) if (p.grave.length) p.exile.push(p.grave.pop()); breakSeals(opp, 1, null); }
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
      p.exile.push(exiled);
      addLog(`${p.label}が手札から ${CARD_MAP[exiled].name} を除外した`, 'info');
      drawCards(p, 2);
    } else {
      pendingModalQueue.push({ type: 's085_exile', pid: p.pid });
    }
  }
  else if (cid === 'S1-090') {
    if (opp.magicCircles.length) { const rm = opp.magicCircles.pop(); opp.grave.push(rm); addLog(`相手の魔法陣 ${CARD_MAP[rm].name} を破壊！`, 'accent'); }
    else if (G.area && G.area.owner === opp.pid) { opp.grave.push(G.area.cid); addLog(`相手のエリア ${CARD_MAP[G.area.cid].name} を破壊！`, 'accent'); G.area = null; }
    else if (opp.signs.length) { const rm = opp.signs.pop(); opp.grave.push(rm); addLog(`相手の印を1つ破壊！`, 'accent'); }
    else { drawCards(p, 1); addLog(`対象がないため1ドロー！`, 'info'); }
  }
  else if (cid === 'S1-091') {
    for (let i = 0; i < 2; i++) if (opp.deck.length) opp.grave.push(opp.deck.pop());
    drawCards(p, 1);
  }
  else if (cid === 'S1-092') {
    p.altar.forEach(u => { u.stunned = false; u.immuneStun = true; });
    drawCards(p, 1); addLog(`自軍全体の硬直を解除し硬直免疫を付与＋1ドロー！`, 'accent');
  }
  else if (cid === 'S1-093') {
    if (p.altar.length) { const best = [...p.altar].sort((a, b) => effAtk(b) - effAtk(a))[0]; best.immuneAtkDown = true; best.atkMod += 100; addLog(`${CARD_MAP[best.cid].name} にATKダウン免疫＆ATK+100を付与！`, 'accent'); }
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
  else if (cid === 'S1-032') {
    queueOppUnitPick(p, opp, { title: `${c.name}：除外する相手ユニットを選択`, effect: 'exile', filterFn: () => true, count: 2, sourceName: c.name });
  }
  else if (cid === 'S1-054') opp.altar.filter(x => effAtk(x) !== (CARD_MAP[x.cid].atk || 0)).forEach(x => destroyUnit(opp, x));
  else if (cid === 'S1-056') {
    drawCards(p, 1); if (opp.hand.length) opp.grave.push(opp.hand.shift());
    if (virtualGrave(opp) >= 10) { if (opp.matTapped.length) opp.grave.push(opp.matTapped.pop()); else if (opp.matReady.length) opp.grave.push(opp.matReady.pop()); }
  }
  else if (cid === 'S1-067') { p.tsathUpgraded = true; showCutin('逆鱗発動', 'G・ツァトゥグアが0封印覚醒モードへ！', 'S1-003'); }
  else if (cid === 'S1-004') {
    drawCards(p, 1); if (p.deck.length) p.grave.push(p.deck.pop());
    const ri = p.hand.indexOf('S1-005'); if (ri !== -1) { p.hand.splice(ri, 1); playArea(p, 'S1-005'); }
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
    const modCnt = [...p.altar, ...opp.altar].filter(u => effAtk(u) !== (CARD_MAP[u.cid].atk || 0)).length;
    addLog(`[絶望の刻]星辰の変化：ATK変動ユニット${modCnt}体分、相手封印を外し自身の贄・手札を除外！`, 'danger');
    if (modCnt > 0) {
      breakSeals(opp, modCnt, null);
      for (let k = 0; k < modCnt; k++) {
        if (p.grave.length) p.exile.push(p.grave.pop());
        if (p.hand.length) p.exile.push(p.hand.pop());
      }
    }
  } else if (cid === 'S1-058') {
    if (p.altar.length) {
      const ace = [...p.altar].sort((a, b) => effAtk(b) - effAtk(a))[0];
      ace.indestructibleUntilTurn = G.turn + 2;
      addLog(`黄金の蜂蜜酒：${CARD_MAP[ace.cid].name} は次の自ターンまで破壊されない！`, 'accent');
    }
    const bi = p.grave.findIndex(g => CARD_MAP[g].name.includes('ビヤーキー') && CARD_MAP[g].type === '神話生物');
    if (bi !== -1) {
      const [bc] = p.grave.splice(bi, 1);
      summonUnit(p, bc, true, { source: 'grave', fromHoneyMead: true });
    }
  } else if (cid === 'S1-060') {
    p.noLoseUntilTurn = G.turn + 2;
    addLog(`[夜空に輝く]黄金の蜂蜜酒：次の自分のターン終了時まで敗北しない！`, 'accent');
    if (p.honeyMeadFetched) {
      const bi = p.grave.findIndex(g => CARD_MAP[g].name.includes('ビヤーキー') && CARD_MAP[g].type === '神話生物');
      if (bi !== -1) {
        const [bc] = p.grave.splice(bi, 1);
        summonUnit(p, bc, true, { source: 'grave', fromHoneyMead: true });
      }
    }
  } else if (cid === 'S1-079') {
    const cands = p.grave.filter(g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && (g !== 'S1-063' && g !== 'S1-052') && g !== 'S1-052');
    if (cands.length) {
      const pk = cands.sort((a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0))[0];
      p.grave.splice(p.grave.indexOf(pk), 1);
      const su = summonUnit(p, pk, true, { source: 'grave' });
      if (su) { su.extraGuardian = true; addLog(`[ツァトゥグアの記述]エイボンの書：${CARD_MAP[pk].name} を無コスト召喚し守護を付与！`, 'accent'); }
    }
    const eibon = p.altar.find(u => CARD_MAP[u.cid].name.includes('エイボン'));
    if (eibon) {
      p.altar.splice(p.altar.indexOf(eibon), 1); p.exile.push(eibon.cid);
      p.magicCircles.push('S1-079');
      addLog(`エイボンを除外し、[ツァトゥグアの記述]エイボンの書が魔法陣へ変化した！`, 'accent');
      checkStateDeaths();
      return;
    }
  }
  p.grave.push(cid); checkStateDeaths();
}

function breakSeals(targetP, count, attacker) {
  const opp = G.players[1 - targetP.pid];
  for (let i = 0; i < count; i++) {
    if (!targetP.seals.length) break;
    if (attacker && opp.altar.includes(attacker) && targetP.signs.includes('S1-046') && targetP.matReady.length >= 3) {
      targetP.signs.splice(targetP.signs.indexOf('S1-046'), 1); payCost(targetP, 3, 'tap'); targetP.grave.push('S1-046');
      addLog(`${targetP.label}の黄の印が発動！ 攻撃者を破壊！`, 'danger'); destroyUnit(opp, attacker);
    }
    if (!targetP.seals.length) break;
    if (targetP.seals.length === 1 && attacker && targetP.signs.includes('S1-028')) {
      targetP.signs.splice(targetP.signs.indexOf('S1-028'), 1); targetP.grave.push('S1-028');
      addLog(`【印発動】[祈りの刻み]星辰の変化！ 全ユニット破壊＆自身の贄全除外＆互いの封印を3枚へリセット！`, 'danger');
      showCutin('祈りの刻み', '全ユニット破壊＆互いの封印を3枚へ再構築！', 'S1-028');
      [...targetP.altar].forEach(u => destroyUnit(targetP, u));
      [...opp.altar].forEach(u => destroyUnit(opp, u));
      while (targetP.grave.length) targetP.exile.push(targetP.grave.pop());
      [targetP, opp].forEach(pl => {
        while (pl.seals.length > 3) pl.hand.push(pl.seals.pop());
        while (pl.seals.length < 3 && pl.deck.length) pl.seals.push(pl.deck.pop());
      });
      return;
    }
    const sealCid = targetP.seals.pop(), sc = CARD_MAP[sealCid];
    SFX.seal();
    addLog(`${targetP.label}の封印が外れた（残り${targetP.seals.length}枚）`, 'accent');

    if (sc.kw.includes('解放')) {
      const isAuto = (G.mode === 'cpu' && targetP.pid === 1) || (G.mode === 'online' && targetP.pid !== G.perspective);
      if (!isAuto && ['S1-082', 'S1-042', 'S1-056'].includes(sealCid)) {
        addLog(`${targetP.label}の封印から【解放】${sc.name} がめくられた！`, 'accent');
        pendingModalQueue.push({ type: 'kaihou_prompt', pid: targetP.pid, oppPid: opp.pid, cid: sealCid });
      } else if (sealCid === 'S1-082' && opp.altar.some(u => (CARD_MAP[u.cid].cost || 0) <= 5)) {
        addLog(`【解放】${targetP.label}の ${sc.name} が発動！`, 'accent');
        showCutin('解放発動', `${targetP.label}：${sc.name}`, sealCid);
        queueOppUnitPick(targetP, opp, { title: `【解放】${sc.name}：破壊するコスト5以下の相手ユニットを選択`, effect: 'destroy', filterFn: u => (CARD_MAP[u.cid].cost || 0) <= 5, sourceName: `【解放】${sc.name}` });
        targetP.grave.push(sealCid);
      } else if (sealCid === 'S1-042') {
        addLog(`【解放】${targetP.label}の ${sc.name} が発動！`, 'accent');
        showCutin('解放発動', `${targetP.label}：${sc.name}`, sealCid);
        if (virtualGrave(targetP) >= 7 && opp.altar.length) queueOppUnitPick(targetP, opp, { title: '【解放】寒風：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '【解放】寒風' });
        else { drawCards(targetP, 1); for (let k = 0; k < 2; k++) if (targetP.deck.length) targetP.grave.push(targetP.deck.pop()); }
        targetP.exile.push(sealCid);
      } else if (sealCid === 'S1-056') {
        addLog(`【解放】${targetP.label}の ${sc.name} が発動！`, 'accent');
        showCutin('解放発動', `${targetP.label}：${sc.name}`, sealCid);
        drawCards(targetP, 1); if (opp.hand.length) opp.grave.push(opp.hand.shift());
        if (virtualGrave(opp) >= 10) { if (opp.matTapped.length) opp.grave.push(opp.matTapped.pop()); else if (opp.matReady.length) opp.grave.push(opp.matReady.pop()); }
        targetP.exile.push(sealCid);
      } else targetP.hand.push(sealCid);
    } else targetP.hand.push(sealCid);

    if (targetP.godId === 'S1-003' && !targetP.tsathUpgraded) {
      const rem = targetP.seals.length, allowSpells = targetP.magicCircles.includes('S1-080'), maxC = allowSpells ? (rem >= 4 ? 4 : (rem >= 2 ? 6 : 8)) : (rem >= 4 ? 5 : (rem >= 2 ? 7 : 9));
      const cands = targetP.grave.filter(cid => {
        const cd = CARD_MAP[cid];
        if ((cd.cost || 0) > maxC || (cid === 'S1-063' || cid === 'S1-052')) return false;
        return ['神話生物', '探索者'].includes(cd.type) || (allowSpells && ['呪文', 'エリア', '魔法陣', '儀式'].includes(cd.type));
      });
      if (cands.length) {
        if ((G.mode === 'cpu' && targetP.pid === 1) || (G.mode === 'online' && targetP.pid !== G.perspective)) {
          const pk = cands.sort((a, b) => ((CARD_MAP[b].atk || 0) + (['S1-075','S1-076','S1-077'].includes(b) ? 200 : 0)) - ((CARD_MAP[a].atk || 0) + (['S1-075','S1-076','S1-077'].includes(a) ? 200 : 0)))[0];
          executeTsathogguaRevive(targetP, pk);
        } else pendingModalQueue.push({ type: 'tsathoggua', pid: targetP.pid, maxC, allowSpells });
      }
    }

    if (targetP.seals.length === 0) {
      if (targetP.godId === 'S1-002' && !targetP.hasturTriggered) {
        targetP.hasturTriggered = true; SFX.god();
        if (opp.signs.includes('S1-084') && opp.altar.length) {
          opp.signs.splice(opp.signs.indexOf('S1-084'), 1); opp.grave.push('S1-084');
          const ace = [...opp.altar].sort((a, b) => effAtk(b) - effAtk(a))[0];
          ace.immuneGodEffect = true; drawCards(opp, 1);
          addLog(`【印発動】[岩石に描かれた不可解]エルダーサイン！ ${CARD_MAP[ace.cid].name} に『免疫：ゴッド効果』付与＋1ドロー！`, 'accent');
        }
        showCutin('黄衣の王 覚醒', '相手祭壇最大4体贄送り＋贄2・マナ1・手札2除外！', 'S1-002');
        addLog(`【G・ハスター覚醒】相手祭壇最大4体を贄送り＋贄2・マナ1・手札2除外＋互いの贄+15扱い！`, 'danger');
        [...opp.altar].filter(v => !v.immuneGodEffect).sort((a, b) => effAtk(b) - effAtk(a)).slice(0, 4).forEach(v => { opp.altar.splice(opp.altar.indexOf(v), 1); opp.grave.push(v.cid); });
        for (let k = 0; k < 2; k++) if (opp.grave.length) opp.exile.push(opp.grave.pop());
        if (opp.matTapped.length) opp.exile.push(opp.matTapped.pop()); else if (opp.matReady.length) opp.exile.push(opp.matReady.pop());
        for (let k = 0; k < 2; k++) if (opp.hand.length) opp.exile.push(opp.hand.pop());
      } else if (targetP.godId === 'S1-003' && targetP.tsathUpgraded) {
        SFX.god();
        showCutin('逆鱗・ツァトゥグア覚醒', '相手盤面を全て贄送り＆贄から2体無コスト召喚！', 'S1-003');
        opp.altar.forEach(u => opp.grave.push(u.cid)); opp.altar = [];
        for (let k = 0; k < 2; k++) {
          const cands = targetP.grave.filter(g => ['神話生物', '探索者'].includes(CARD_MAP[g].type) && (g !== 'S1-063' && g !== 'S1-052'));
          if (cands.length) { const pk = cands.sort((a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0))[0]; targetP.grave.splice(targetP.grave.indexOf(pk), 1); summonUnit(targetP, pk, true); }
        }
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
  attU.attacked = true; attU.revealed = true;
  if (attU.cid === 'S1-051') attU.atkMod -= 300;
  SFX.attack();
  if (defP.seals.length === 0) {
    const ktIdx = defP.altar.findIndex(x => x.cid === 'S1-013');
    if (defP.godId === 'S1-001' && ktIdx !== -1) {
      const [kt] = defP.altar.splice(ktIdx, 1); defP.exile.push(kt.cid);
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
  attU.attacked = true; attU.revealed = true;
  if (!hasKago(defU)) {
    const kagoU = defP.altar.find(x => x !== defU && hasKago(x));
    if (kagoU) {
      addLog(`【加護】${CARD_MAP[kagoU.cid].name} が ${CARD_MAP[defU.cid].name} の身代わりとなって攻撃を受けた！`, 'accent');
      queueEffectBanner({ tag: '加護発動', title: CARD_MAP[kagoU.cid].name, desc: `${CARD_MAP[defU.cid].name}の身代わりとなって交戦！`, tone: 'gold', actor: defP.label, duration: 1550 });
      defU = kagoU;
    }
  }
  let aAtk = effAtk(attU);
  const dAtk = effAtk(defU);
  if (attU.cid === 'S1-073' && attU.freeSummon) {
    aAtk += 200;
    addLog(`[肥大する形なき者]無形の落とし子（無コスト召喚）：攻撃時ATK+200（ATK ${aAtk}）`, 'accent');
  }
  if (attU.cid === 'S1-015') { aAtk += 200; addLog(`[大団円]攻撃時ATK+200（ATK ${aAtk}）`, 'accent'); }
  if (attU.cid === 'S1-051') attU.atkMod -= 300;
  if (defU.cid === 'S1-051') defU.atkMod -= 200;
  SFX.attack();
  addLog(`戦闘：${CARD_MAP[attU.cid].name}(ATK ${aAtk}) → ${CARD_MAP[defU.cid].name}(ATK ${dAtk})`, 'info');
  const attDies = (aAtk <= dAtk) || isDeathlink(defU), defDies = (aAtk >= dAtk) || isDeathlink(attU);
  const outcome = (defDies && attDies) ? '相打ち破壊' : defDies ? `${CARD_MAP[defU.cid].name} を破壊` : attDies ? `${CARD_MAP[attU.cid].name} が返り討ち` : '双方生存';
  queueEffectBanner({ tag: 'ユニット戦闘', title: `${CARD_MAP[attU.cid].name} (${aAtk}) → ${CARD_MAP[defU.cid].name} (${dAtk})`, desc: outcome, tone: 'crimson', actor: attP.label, duration: 1750 });
  if (defDies) { SFX.destroy(); destroyUnit(defP, defU); }
  if (attDies) { SFX.destroy(); destroyUnit(attP, attU); }
  if (defDies && (CARD_MAP[attU.cid].kw.includes('貫通') || attU.extraPierce)) {
    addLog(`【貫通】相手の封印を1枚外した！`, 'accent');
    breakSeals(defP, 1, attP.altar.includes(attU) ? attU : null);
  }
  if (defDies && (CARD_MAP[defU.cid].kw || []).includes('リベンジ')) {
    addLog(`【リベンジ】${CARD_MAP[defU.cid].name} がバトル破壊されたため、${attP.label}の封印を1枚外す！`, 'accent');
    queueEffectBanner({ tag: 'リベンジ発動', title: CARD_MAP[defU.cid].name, desc: `${attP.label}の封印を1枚破壊！`, tone: 'crimson', actor: defP.label, duration: 1650 });
    breakSeals(attP, 1, null);
  }
  if (attDies && (CARD_MAP[attU.cid].kw || []).includes('リベンジ')) {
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
  if (G.mode === 'online') return G.active === G.perspective;
  if (G.mode === 'cpu') return G.active === 0;
  return true;
}

function getHandCap(p) {
  const base = (G && G.rules && G.rules.handCap) ? G.rules.handCap : 0;
  if (!base) return 0;
  if (G.area && G.area.owner === p.pid && G.area.cid === 'S1-045') return 7;
  return base;
}
function cleanupTurnEndState(p) {
  p.matReady = p.matReady.filter(x => x !== '__COIN__');
  p.matTapped = p.matTapped.filter(x => x !== '__COIN__');
  p.altar.forEach(u => { u.immuneGodEffect = false; u.extraPierce = false; });
  [...p.altar].filter(u => u.cid === 'S1-089').forEach(u => { addLog(`狂信者はターン終了時に自壊した`, 'info'); destroyUnit(p, u); });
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
          while (opp.grave.length) opp.exile.push(opp.grave.pop());
          addLog(`儀式[集会開く]黄色の印の兄弟団（5T経過）：相手の贄をすべてゲームから除外！`, 'danger');
          p.grave.push(r.cid); p.rituals.splice(i, 1);
        }
      } else if (r.cid === 'S1-059' && r.turns >= 2) {
        const hi = p.deck.findIndex(x => x === 'S1-058' || x === 'S1-060');
        if (hi !== -1) {
          const [got] = p.deck.splice(hi, 1); p.hand.push(got); p.deck = shuffle(p.deck);
          p.honeyMeadFetched = true;
          addLog(`儀式・黄金の蜂蜜酒の製法（2T経過）：山札から ${CARD_MAP[got].name} を手札に加えた！`, 'accent');
        }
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
  cleanupTurnEndState(cur);
  selectedAttackerUid = null; selectedHandIdx = null;
  G.turn += 1; G.active = 1 - G.active; G.matPlaced = false; G.actedMain = false;
  const p = G.players[G.active];
  p.matReady.push(...p.matTapped); p.matTapped = [];
  p.altar.forEach(u => { u.summonedThisTurn = false; u.attacked = false; });
  addLog(`--- ターン${G.turn}：${p.label}のターン ---`, 'system');
  if (!drawCards(p, turnDrawAmount(p))) return;
  applyStartOfTurnAreaTriggers(p);
  applyAutoMana(p);

  showTurnBanner(G.turn, p.label, G.active === G.perspective, p.godId);
  if (G.mode === 'online') {
    syncGameStateToPeer(); renderAll();
  } else if (G.mode === 'cpu' && G.active === 1) {
    renderAll(); runCpuTurn();
  }
}
function endTurn() {
  if (!isMyControl()) return;
  if (pendingModalQueue.length > 0) { showToast('効果の選択を完了してください', 'warn'); processModalQueue(); return; }
  const cur = G.players[G.active];
  const cap = getHandCap(cur);
  if (cap > 0 && cur.hand.length > cap) {
    pendingModalQueue.push({ type: 'hand_cap_discard', pid: cur.pid, cap });
    processModalQueue();
    return;
  }
  finishEndTurnAfterCap();
}

function runCpuTurn() {
  cpuBusy = true;
  cpuTurnCtx = { phase: 'mana', playSteps: 0, attackQueue: [] };
  setTimeout(stepCpuTurn, paceMs(1150));
}

function stepCpuTurn() {
  if (!G || G.winner !== null || !cpuTurnCtx) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
  if (pendingModalQueue.length > 0) { renderAll(); processModalQueue(); return; }
  const p = G.players[1], opp = G.players[0];

  // Phase 1: Mana placement (1 readable step)
  if (cpuTurnCtx.phase === 'mana') {
    cpuTurnCtx.phase = 'play';
    if (!G.matPlaced && p.hand.length && (p.matReady.length < 9 || p.hand.length > 5)) {
      let pickIdx = 0, bestVal = -999;
      p.hand.forEach((cid, idx) => { const c = CARD_MAP[cid].cost || 0; const val = c > p.matReady.length + 2 ? c : -c * 0.1; if (val > bestVal) { bestVal = val; pickIdx = idx; } });
      p.matReady.push(p.hand.splice(pickIdx, 1)[0]); G.matPlaced = true;
      SFX.mana();
      addLog(`${p.label}がマナゾーンに1枚配置（マナ ${p.matReady.length}）`, 'info');
      queueEffectBanner({ tag: 'マナ配置', title: `${p.label}がマナを1枚追加`, desc: `使用可能マナ：${p.matReady.length}`, tone: 'mana', actor: p.label, duration: 1100 });
      renderAll();
      setTimeout(stepCpuTurn, paceMs(900));
      return;
    }
  }

  // Phase 2: Play 1 card per tick so the player can read every play & effect
  if (cpuTurnCtx.phase === 'play') {
    if (p.coinAvail && G.rules && G.rules.p2Coin && p.hand.some(cid => effectiveCost(p, cid) === p.matReady.length + 1)) {
      p.coinAvail = false; p.matReady.push('__COIN__'); SFX.mana();
      addLog(`【神託マナ】${p.label}が後攻専用ボーナスを使用（このターン使用可能マナ+1）`, 'accent');
      queueEffectBanner({ tag: '神託マナ', title: `${p.label}：神託マナ +1`, desc: 'このターンだけ使用可能マナが+1された', tone: 'mana', actor: p.label, duration: 1200 });
    }
    const payMode = (p.godId !== 'S1-001' && p.matReady.length >= 6 && p.grave.length < 10) ? 'grave' : 'tap';
    if (cpuTurnCtx.playSteps < 5 && G.winner === null) {
      let bestIdx = -1, bestScore = -1;
      p.hand.forEach((cid, idx) => {
        const chk = canPlayCard(p, cid); if (!chk.ok) return;
        const c = CARD_MAP[cid]; let sc = -1;
        if (['神話生物', '探索者'].includes(c.type)) sc = 50 + (c.cost || 0) * 10 + (c.atk || 0) * 0.05;
        else if (c.type === 'エリア' && (!G.area || G.area.owner !== 1)) sc = 78;
        else if (c.type === '呪文') sc = ['S1-053','S1-041','S1-032','S1-082'].includes(cid) ? 90 : 72;
        if (sc > bestScore) { bestScore = sc; bestIdx = idx; }
      });
      if (bestIdx !== -1) {
        cpuTurnCtx.playSteps += 1;
        const [cid] = p.hand.splice(bestIdx, 1), c = CARD_MAP[cid];
        if (c.type === '印') {
          p.signs.push(cid); SFX.mana();
          addLog(`${p.label}が裏向きの「印」をセットした`, 'info');
          queueEffectBanner({ tag: '印セット', title: '裏向きの「印」を配置', desc: '発動条件を満たすと自動発動する', tone: 'gold', actor: p.label, duration: 1350 });
        } else {
          const chkNow = canPlayCard(p, cid);
          const useSacFree = chkNow.canSacFree && (!chkNow.canNormal || (c.cost || 0) >= 4);
          if (useSacFree) {
            const fsList = p.altar.filter(isFormlessSpawn).sort((a, b) => effAtk(a) - effAtk(b)).slice(0, chkNow.sacReq);
            fsList.forEach(fu => destroyUnit(p, fu));
            addLog(`${p.label}が祭壇の無形の落とし子${fsList.length}体を破壊して ${c.name} を無コスト召喚！`, 'accent');
            summonUnit(p, cid, true);
          } else {
            payCost(p, effectiveCost(p, cid), payMode);
            if (['神話生物', '探索者'].includes(c.type)) summonUnit(p, cid, false);
            else if (c.type === 'エリア') playArea(p, cid);
            else if (c.type === '魔法陣') playMagicCircle(p, cid);
            else if (c.type === '儀式') playRitual(p, cid);
            else if (c.type === '呪文') resolveSpell(p, cid);
          }
        }
        renderAll();
        if (pendingModalQueue.length > 0) { processModalQueue(); return; }
        if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
        const wait = (c.type === '呪文' || c.type === 'エリア') ? 1550 : 1200;
        setTimeout(stepCpuTurn, paceMs(wait));
        return;
      }
    }
    if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
    cpuTurnCtx.attackQueue = p.altar.map(u => u.uid);
    cpuTurnCtx.phase = 'attack';
  }

  // Phase 3: Execute 1 attack per tick so battles & seal breaks are clear
  if (cpuTurnCtx.phase === 'attack') {
    while (cpuTurnCtx.attackQueue.length > 0 && G.winner === null) {
      const uid = cpuTurnCtx.attackQueue.shift();
      const u = p.altar.find(x => x.uid === uid);
      if (!u || u.stunned || u.attacked || (u.summonedThisTurn && !hasEnkei(u)) || ['S1-049', 'S1-050'].includes(u.cid) || effAtk(u) <= 0) continue;
      const g = opp.altar.filter(x => isGuardian(x));
      if (g.length) {
        const gt = g.sort((a, b) => effAtk(a) - effAtk(b))[0];
        if (effAtk(u) >= effAtk(gt) || isDeathlink(u)) resolveBattle(p, u, opp, gt);
        else continue;
      } else if (u.cid !== 'S1-094') {
        resolveAttackGod(p, u, opp);
      } else {
        continue;
      }
      renderAll();
      if (pendingModalQueue.length > 0) { processModalQueue(); return; }
      if (G.winner !== null) { cpuBusy = false; cpuTurnCtx = null; renderAll(); return; }
      setTimeout(stepCpuTurn, paceMs(1350));
      return;
    }
    cpuTurnCtx.phase = 'end';
    setTimeout(stepCpuTurn, paceMs(650));
    return;
  }

  // Phase 4: CPU hand cap & Pass turn back to Player with Turn Start Banner
  cpuBusy = false;
  cpuTurnCtx = null;
  if (G.winner === null) {
    const cpuCap = getHandCap(p);
    while (cpuCap > 0 && p.hand.length > cpuCap) {
      let hi = 0; p.hand.forEach((cid, i) => { if ((CARD_MAP[cid].cost || 0) > (CARD_MAP[p.hand[hi]].cost || 0)) hi = i; });
      const [disc] = p.hand.splice(hi, 1); p.grave.push(disc);
      addLog(`【手札上限】${p.label}が ${CARD_MAP[disc].name} を贄に送った`, 'info');
    }
    cleanupTurnEndState(p);
    G.turn += 1; G.active = 0; G.matPlaced = false; G.actedMain = false;
    const me = G.players[0]; me.matReady.push(...me.matTapped); me.matTapped = [];
    me.altar.forEach(u => { u.summonedThisTurn = false; u.attacked = false; });
    addLog(`--- ターン${G.turn}：${me.label}のターン ---`, 'system');
    if (drawCards(me, turnDrawAmount(me))) {
      applyStartOfTurnAreaTriggers(me);
      applyAutoMana(me);
      showTurnBanner(G.turn, me.label, true, me.godId);
    }
  }
  renderAll();
  processModalQueue();
}

function commitPlayHandCard(p, idx, cid, cost, tapCount, graveIndices) {
  const c = CARD_MAP[cid];
  G.actedMain = true;
  p.hand.splice(idx, 1);
  selectedHandIdx = null;
  if (cid === 'S1-018') {
    for (let k = 0; k < (c.cost || 0) - cost; k++) {
      const gi = p.grave.findIndex(g => CARD_MAP[g].name.includes('深き者ども'));
      if (gi !== -1) p.exile.push(p.grave.splice(gi, 1)[0]);
    }
  }
  if (c.type === '印') {
    p.signs.push(cid);
    addLog(`${p.label}が裏向きの「印」をセットした`, 'info');
  } else {
    if (cost > 0) payCostMixed(p, tapCount, graveIndices);
    if (['神話生物', '探索者'].includes(c.type)) summonUnit(p, cid, false);
    else if (c.type === 'エリア') playArea(p, cid);
    else if (c.type === '魔法陣') playMagicCircle(p, cid);
    else if (c.type === '儀式') playRitual(p, cid);
    else if (c.type === '呪文') resolveSpell(p, cid);
  }
  syncGameStateToPeer(); renderAll(); processModalQueue();
}

function openCostPayModal(p, idx, cid, cost) {
  const c = CARD_MAP[cid];
  let graveCount = 0;
  let pickedGraveIdx = [];

  const syncPickedIndices = () => {
    pickedGraveIdx = pickedGraveIdx.filter(i => i >= 0 && i < p.matReady.length).slice(0, graveCount);
    for (let i = 0; i < p.matReady.length && pickedGraveIdx.length < graveCount; i++) {
      if (!pickedGraveIdx.includes(i)) pickedGraveIdx.push(i);
    }
  };

  const renderPayModal = () => {
    const tapCount = cost - graveCount;
    syncPickedIndices();
    const presets = `
      <div class="flex flex-wrap gap-1.5">
        <button data-pay-preset="0" class="px-2.5 py-1 rounded-md text-[11px] font-bold border transition ${graveCount === 0 ? 'bg-[#238a6d]/22 border-[#4cc29e] text-[#a8edd7]' : 'bg-white/[0.04] border-white/10 text-[#c5ccd6]'}">すべてタップ (${cost} / 0)</button>
        ${cost >= 2 ? `<button data-pay-preset="1" class="px-2.5 py-1 rounded-md text-[11px] font-bold border transition ${graveCount === 1 ? 'bg-[#e2b14a]/18 border-amber-400 text-[#f6d98c]' : 'bg-white/[0.04] border-white/10 text-[#c5ccd6]'}">タップ${cost - 1} ＋ 贄送り1</button>` : ''}
        <button data-pay-preset="${cost}" class="px-2.5 py-1 rounded-md text-[11px] font-bold border transition ${graveCount === cost ? 'bg-purple-500/20 border-purple-400 text-[#d2c7ed]' : 'bg-white/[0.04] border-white/10 text-[#c5ccd6]'}">すべて贄送り (0 / ${cost})</button>
      </div>`;

    const stepper = `
      <div class="grid grid-cols-2 gap-2.5">
        <div class="rounded-lg bg-[#080b11] border border-[#2ea885]/35 p-3 text-center space-y-2">
          <div class="text-[11px] font-bold text-[#7ae0c0]">タップ（次ターン回復）</div>
          <div class="flex items-center justify-center gap-3">
            <button id="btn-tap-dec" class="w-8 h-8 rounded-md bg-white/[0.07] hover:bg-white/[0.14] text-sm font-black text-white disabled:opacity-30" ${tapCount <= 0 ? 'disabled' : ''}>-</button>
            <span class="font-mono text-2xl font-black text-[#7ae0c0] w-8">${tapCount}</span>
            <button id="btn-tap-inc" class="w-8 h-8 rounded-md bg-white/[0.07] hover:bg-white/[0.14] text-sm font-black text-white disabled:opacity-30" ${tapCount >= cost ? 'disabled' : ''}>+</button>
          </div>
        </div>
        <div class="rounded-lg bg-[#080b11] border border-purple-500/30 p-3 text-center space-y-2">
          <div class="text-[11px] font-bold text-[#b8a8e0]">贄送り（墓地へ送る）</div>
          <div class="flex items-center justify-center gap-3">
            <button id="btn-grv-dec" class="w-8 h-8 rounded-md bg-white/[0.07] hover:bg-white/[0.14] text-sm font-black text-white disabled:opacity-30" ${graveCount <= 0 ? 'disabled' : ''}>-</button>
            <span class="font-mono text-2xl font-black text-[#b8a8e0] w-8">${graveCount}</span>
            <button id="btn-grv-inc" class="w-8 h-8 rounded-md bg-white/[0.07] hover:bg-white/[0.14] text-sm font-black text-white disabled:opacity-30" ${graveCount >= cost ? 'disabled' : ''}>+</button>
          </div>
        </div>
      </div>`;

    const manaPicker = graveCount > 0 ? `
      <div class="space-y-1.5 pt-1">
        <div class="flex items-center justify-between text-[11px]">
          <span class="font-bold text-[#d2c7ed]">贄に送るマナカードを選択 (${pickedGraveIdx.length} / ${graveCount}枚)</span>
          <span class="text-[10px] text-[#9aa3b2]">タップで変更可</span>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 max-h-44 overflow-y-auto pr-0.5 scrollbar-thin">
          ${p.matReady.map((mcid, mi) => {
            const mc = CARD_MAP[mcid], isPicked = pickedGraveIdx.includes(mi);
            return `<button data-mana-pick="${mi}" class="text-left px-2.5 py-2 rounded-lg border transition flex items-center justify-between gap-2 ${isPicked ? 'bg-purple-950/60 border-purple-400 text-white' : 'bg-[#080b11] border-white/10 text-[#c5ccd6] hover:border-white/25'}">
              <div class="min-w-0">
                <div class="text-xs font-bold truncate">${mc.name}</div>
                <div class="text-[10px] text-[#9aa3b2]">[${mc.type}${mc.atk !== null ? ` · ATK ${mc.atk}` : ''}]</div>
              </div>
              <span class="shrink-0 text-[10px] font-bold px-1.5 py-0.5 rounded ${isPicked ? 'bg-purple-500 text-white' : 'bg-white/[0.06] text-[#9aa3b2]'}">${isPicked ? '贄送り' : 'タップ'}</span>
            </button>`;
          }).join('')}
        </div>
      </div>` : `<div class="rounded-lg bg-white/[0.02] border border-white/[0.06] px-3 py-2 text-[11px] text-[#9aa3b2]">贄送りを1以上にすると、どのマナカードを贄へ送るか選べます。</div>`;

    openGenericModal(
      `コスト支払い：${c.name}（必要マナ ${cost}）`,
      `<div class="space-y-3">${presets}${stepper}${manaPicker}</div>`,
      `<button id="btn-pay-cancel" class="px-3.5 py-2 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] text-xs font-bold text-[#c5ccd6]">キャンセル</button>
       <button id="btn-pay-confirm" class="px-4 py-2 rounded-lg bg-[#d4b06a] hover:bg-[#e5c583] text-xs font-black text-[#090c12]">タップ${tapCount}・贄送り${graveCount} でプレイ</button>`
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
    syncGameStateToPeer(); renderAll(); return;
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
  const graveIdx = forcePayMode === 'grave' ? Array.from({ length: chk.cost }, (_, i) => p.matReady.length - 1 - i) : [];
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
  summonUnit(p, cid, true);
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
        <p class="text-[11px] text-[#c5ccd6]">破壊する「無形の落とし子」を <b>${sacReq}体</b> 選んでください（選択中: <b class="text-[#b8a8e0]">${picked.length}/${sacReq}</b>）</p>
        <div class="space-y-1.5">
          ${cands.map(u => {
            const uc = CARD_MAP[u.cid], isSel = picked.includes(u.uid);
            return `<button data-sac-uid="${u.uid}" class="w-full text-left p-2.5 rounded-lg border transition flex items-center justify-between gap-2 ${isSel ? 'bg-[#221e2b] border-[#9b87cc] text-white' : 'bg-[#080b11] border-white/10 text-[#c5ccd6] hover:border-white/25'}">
              <div class="min-w-0">
                <div class="font-bold text-xs truncate">${uc.name}</div>
                <div class="text-[10px] text-[#9aa3b2]">Cost ${uc.cost ?? '-'} · ATK ${effAtk(u)}</div>
              </div>
              <span class="shrink-0 text-[10px] font-bold px-2 py-0.5 rounded ${isSel ? 'bg-[#7c68b0] text-white' : 'bg-white/[0.06] text-[#9aa3b2]'}">${isSel ? '破壊する' : '残す'}</span>
            </button>`;
          }).join('')}
        </div>
      </div>`;
    openGenericModal(
      `無コスト召喚：${c.name}`,
      body,
      `<button id="btn-sac-cancel" class="px-3 py-1.5 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] text-xs font-bold text-[#c5ccd6]">キャンセル</button>
       <button id="btn-sac-confirm" class="px-4 py-1.5 rounded-lg bg-[#6a5899] hover:bg-[#7c68b0] disabled:opacity-40 text-xs font-extrabold text-white" ${picked.length !== sacReq ? 'disabled' : ''}>${sacReq}体を破壊して無コスト召喚</button>`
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
  if (G.winner !== null) { pendingModalQueue = []; cpuBusy = false; cpuTurnCtx = null; return; }
  if (!pendingModalQueue.length) {
    if (cpuTurnCtx) setTimeout(stepCpuTurn, paceMs(650));
    return;
  }
  const task = pendingModalQueue.shift();
  if (task.type === 'kaihou_prompt') {
    const p = G.players[task.pid], opp = G.players[task.oppPid], c = CARD_MAP[task.cid];
    const hasCost4Target = opp.altar.some(u => (CARD_MAP[u.cid].cost || 0) <= 5);
    const canKanpuDestroy = virtualGrave(p) >= 7 && opp.altar.length > 0;
    const oppGrave10 = virtualGrave(opp) >= 10;
    let btnsHtml = '';
    if (task.cid === 'S1-082') {
      btnsHtml = `
        ${hasCost4Target
          ? `<button id="btn-kaihou-run" class="w-full py-2.5 px-3 rounded-lg bg-[#d4b06a] hover:bg-[#e5c583] text-[#090c12] text-xs font-extrabold transition text-left">⚡ 解放を発動する（相手のコスト5以下を1体選んで破壊 → 使用後は贄へ）</button>`
          : `<div class="p-2.5 rounded-lg bg-white/[0.03] border border-white/10 text-[11px] text-[#9aa3b2]">現在、相手の祭壇にコスト5以下の対象がいません。</div>`}
        <button id="btn-kaihou-hand" class="w-full py-2 px-3 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] border border-white/10 text-[#e2e6ec] text-xs font-bold transition text-left">✋ 発動せず手札に加える</button>`;
    } else if (task.cid === 'S1-042') {
      btnsHtml = `
        <button id="btn-kaihou-kanpu-draw" class="w-full py-2.5 px-3 rounded-lg bg-[#d4b06a] hover:bg-[#e5c583] text-[#090c12] text-xs font-extrabold transition text-left">⚡ 解放①：山札から1枚手札に加え、2枚を贄に置く（使用後は除外）</button>
        ${canKanpuDestroy
          ? `<button id="btn-kaihou-kanpu-destroy" class="w-full py-2.5 px-3 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-xs font-extrabold transition text-left">⚡ 解放②：相手のユニット1体を選んで破壊（贄7枚以上・使用後は除外）</button>`
          : `<div class="p-2 rounded-lg bg-white/[0.03] border border-white/10 text-[11px] text-[#9aa3b2]">解放②（相手1体破壊）は自分の贄7枚以上＆相手盤面ありで選択可能（現在 贄${virtualGrave(p)}枚）</div>`}
        <button id="btn-kaihou-hand" class="w-full py-2 px-3 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] border border-white/10 text-[#e2e6ec] text-xs font-bold transition text-left">✋ 発動せず手札に加える</button>`;
    } else if (task.cid === 'S1-056') {
      btnsHtml = `
        <button id="btn-kaihou-run" class="w-full py-2.5 px-3 rounded-lg bg-[#d4b06a] hover:bg-[#e5c583] text-[#090c12] text-xs font-extrabold transition text-left">⚡ 解放を発動する（1ドロー＆相手手札1枚贄${oppGrave10 ? '＆相手マナ1枚贄' : ''} → 使用後は除外）</button>
        <button id="btn-kaihou-hand" class="w-full py-2 px-3 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] border border-white/10 text-[#e2e6ec] text-xs font-bold transition text-left">✋ 発動せず手札に加える</button>`;
    }
    const bodyHtml = `
      <div class="space-y-3">
        <div class="p-3 rounded-lg bg-[#080b11] border border-[#d4b06a]/40 space-y-1.5">
          <div class="flex items-center justify-between gap-2">
            <span class="font-bold text-[#f0c869] text-sm">${c.name}</span>
            <span class="text-[10px] px-2 py-0.5 rounded bg-[#e2b14a]/18 text-[#f0c869] font-bold">解放（無コスト任意発動）</span>
          </div>
          <div class="text-[11px] text-[#c5ccd6] leading-relaxed whitespace-pre-line">${(c.text || '').replace(/ \/ /g, '\n')}</div>
        </div>
        <div class="space-y-2">${btnsHtml}</div>
      </div>`;
    openGenericModal(`⚡【解放】${p.label}の封印から「${c.name}」がめくられました`, bodyHtml);
    document.getElementById('btn-kaihou-hand')?.addEventListener('click', () => {
      closeGenericModal();
      p.hand.push(task.cid);
      addLog(`${p.label}は【解放】${c.name}を発動せず手札に加えた`, 'info');
      syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-kaihou-run')?.addEventListener('click', () => {
      closeGenericModal();
      addLog(`【解放】${p.label}の ${c.name} が発動！`, 'accent');
      showCutin('解放発動', `${p.label}：${c.name}`, task.cid);
      if (task.cid === 'S1-082') {
        p.grave.push(task.cid);
        queueOppUnitPick(p, opp, { title: `【解放】${c.name}：破壊するコスト5以下の相手ユニットを選択`, effect: 'destroy', filterFn: u => (CARD_MAP[u.cid].cost || 0) <= 5, sourceName: `【解放】${c.name}`, front: true });
      } else if (task.cid === 'S1-056') {
        drawCards(p, 1); if (opp.hand.length) opp.grave.push(opp.hand.shift());
        if (virtualGrave(opp) >= 10) { if (opp.matTapped.length) opp.grave.push(opp.matTapped.pop()); else if (opp.matReady.length) opp.grave.push(opp.matReady.pop()); }
        p.exile.push(task.cid);
      }
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-kaihou-kanpu-draw')?.addEventListener('click', () => {
      closeGenericModal();
      addLog(`【解放】${p.label}の寒風（1ドロー＆2枚贄）が発動！`, 'accent');
      showCutin('解放発動', `${p.label}：寒風`, task.cid);
      drawCards(p, 1); for (let k = 0; k < 2; k++) if (p.deck.length) p.grave.push(p.deck.pop());
      p.exile.push(task.cid);
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-kaihou-kanpu-destroy')?.addEventListener('click', () => {
      closeGenericModal();
      addLog(`【解放】${p.label}の寒風（相手1体破壊）が発動！`, 'accent');
      showCutin('解放発動', `${p.label}：寒風`, task.cid);
      p.exile.push(task.cid);
      queueOppUnitPick(p, opp, { title: '【解放】寒風：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '【解放】寒風', front: true });
      syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    return;
  } else if (task.type === 's042_choice') {
    const p = G.players[task.pid], opp = G.players[task.oppPid];
    openGenericModal('寒風：発動する効果を選択', `
      <div class="space-y-2">
        <button id="btn-s042-draw" class="w-full py-2.5 px-3 rounded-lg bg-[#d4b06a] hover:bg-[#e5c583] text-[#090c12] text-xs font-extrabold transition text-left">▶ 山札から1枚手札に加え、2枚を贄に置く</button>
        <button id="btn-s042-destroy" class="w-full py-2.5 px-3 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-xs font-extrabold transition text-left">▶ 相手のユニット1体を選んで破壊する（贄7枚以上）</button>
      </div>`);
    document.getElementById('btn-s042-draw')?.addEventListener('click', () => {
      closeGenericModal();
      drawCards(p, 1); for (let k = 0; k < 2; k++) if (p.deck.length) p.grave.push(p.deck.pop());
      checkStateDeaths(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-s042-destroy')?.addEventListener('click', () => {
      closeGenericModal();
      queueOppUnitPick(p, opp, { title: '寒風：破壊する相手ユニットを選択', effect: 'destroy', filterFn: () => true, sourceName: '寒風', front: true });
      syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    return;
  }
  if (task.type === 'tsathoggua') {
    const p = G.players[task.pid];
    const cands = [...new Set(p.grave.filter(cid => {
      const cd = CARD_MAP[cid];
      if ((cd.cost || 0) > task.maxC || (cid === 'S1-063' || cid === 'S1-052')) return false;
      return ['神話生物', '探索者'].includes(cd.type) || (task.allowSpells && ['呪文', 'エリア', '魔法陣', '儀式'].includes(cd.type));
    }))];
    if (!cands.length) { processModalQueue(); return; }
    openGenericModal(
      `G・ツァトゥグア効果：贄からコスト${task.maxC}以下を無コスト発動`,
      cands.map(cid => {
        const c = CARD_MAP[cid];
        return `<button data-tsath-cid="${cid}" class="w-full text-left p-2.5 rounded-lg bg-[#111419] hover:bg-[#221e2b] border border-[#3b4352] hover:border-[#9b87cc] flex items-center justify-between gap-2 transition">
          <div><div class="font-bold text-white">${c.name} <span class="text-[10px] text-[#b8a8e0]">[${c.type}]</span></div><div class="text-[10px] text-[#9aa3b2] line-clamp-1">${c.text || 'バニラ'}</div></div>
          <div class="text-right shrink-0"><div class="text-[#f0c869] font-bold">Cost ${c.cost ?? '-'}</div><div class="text-[#7ae0c0] font-bold">${c.atk !== null ? 'ATK ' + c.atk : ''}</div></div>
        </button>`;
      }).join(''),
      `<button id="btn-skip-tsath" class="px-3 py-1.5 rounded-lg bg-[#222730] hover:bg-[#2d3440] text-xs font-bold text-[#c5ccd6]">発動しない</button>`
    );
    document.querySelectorAll('[data-tsath-cid]').forEach(btn => btn.addEventListener('click', () => {
      closeGenericModal(); executeTsathogguaRevive(p, btn.dataset.tsathCid); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
    document.getElementById('btn-skip-tsath')?.addEventListener('click', () => { closeGenericModal(); processModalQueue(); });
  } else if (task.type === 's096_sacrifice') {
    const p = G.players[task.pid];
    if (!p.hand.length && !p.deck.length) { processModalQueue(); return; }
    const deckBtnHtml = p.deck.length
      ? `<button id="btn-s096-deck-top" class="w-full py-2.5 px-3 rounded-lg bg-[#d4b06a] hover:bg-[#e5c583] text-[#090c12] text-xs font-extrabold transition flex items-center justify-between gap-2">
          <span>🎴 山札の上から1枚を贄に置く（ランダム）</span>
          <span class="font-mono text-[11px] opacity-80">残り${p.deck.length}枚</span>
        </button>`
      : `<div class="p-2 rounded-lg bg-white/[0.03] border border-white/10 text-[11px] text-[#9aa3b2] text-center">山札にカードがありません</div>`;
    const handListHtml = p.hand.length
      ? `<div class="text-[11px] font-bold text-[#c5ccd6] pt-2 border-t border-white/[0.08]">または手札から1枚選んで贄に置く（${p.hand.length}枚）</div>
         <div class="space-y-1.5">${p.hand.map((cid, idx) => {
          const c = CARD_MAP[cid];
          return `<button data-s096-hand-idx="${idx}" class="w-full text-left p-2.5 rounded-lg bg-[#080b11] hover:bg-[#1e1b26] border border-white/10 hover:border-purple-400/60 flex items-center justify-between gap-2 transition">
            <div class="min-w-0"><div class="font-bold text-white truncate">${c.name} <span class="text-[10px] text-[#9aa3b2]">[${c.type}]</span></div><div class="text-[10px] text-[#9aa3b2] line-clamp-1">${c.text || '（能力なし）'}</div></div>
            <div class="text-right shrink-0 font-mono text-[11px]"><span class="text-[#f0c869] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="text-[#7ae0c0] font-bold ml-2">ATK ${c.atk}</span>` : ''}</div>
          </button>`;
        }).join('')}</div>`
      : '<p class="text-[#9aa3b2] py-2 text-center text-[11px]">手札にカードがありません。</p>';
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
    document.querySelectorAll('[data-s096-hand-idx]').forEach(btn => btn.addEventListener('click', () => {
      const hIdx = Number(btn.dataset.s096HandIdx);
      if (hIdx >= 0 && hIdx < p.hand.length) {
        const [movedCid] = p.hand.splice(hIdx, 1);
        p.grave.push(movedCid);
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
    const handListHtml = `<p class="text-[11px] text-[#c5ccd6] leading-relaxed">ゲームから除外する手札を1枚選んでください。除外した後、山札から2枚引きます。</p>
      <div class="space-y-1.5">${p.hand.map((cid, idx) => {
        const c = CARD_MAP[cid];
        return `<button data-s085-hand-idx="${idx}" class="w-full text-left p-2.5 rounded-lg bg-[#080b11] hover:bg-[#1e1b26] border border-white/10 hover:border-[#e2b14a]/70 flex items-center justify-between gap-2 transition">
          <div class="min-w-0"><div class="font-bold text-white truncate">${c.name} <span class="text-[10px] text-[#9aa3b2]">[${c.type}]</span></div><div class="text-[10px] text-[#9aa3b2] line-clamp-1">${c.text || '（能力なし）'}</div></div>
          <div class="text-right shrink-0 font-mono text-[11px]"><span class="text-[#f0c869] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="text-[#7ae0c0] font-bold ml-2">ATK ${c.atk}</span>` : ''}</div>
        </button>`;
      }).join('')}</div>`;
    openGenericModal('信仰のファンファーレ：除外する手札を1枚選択', `<div class="space-y-2.5">${handListHtml}</div>`);
    document.querySelectorAll('[data-s085-hand-idx]').forEach(btn => btn.addEventListener('click', () => {
      const hIdx = Number(btn.dataset.s085HandIdx);
      if (hIdx >= 0 && hIdx < p.hand.length) {
        const [exiledCid] = p.hand.splice(hIdx, 1);
        p.exile.push(exiledCid);
        addLog(`${p.label}が手札から ${CARD_MAP[exiledCid].name} を除外した`, 'info');
        drawCards(p, 2);
        showToast(`「${CARD_MAP[exiledCid].name}」を除外して2枚ドローしました`, 'info');
      }
      checkStateDeaths(); closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue();
    }));
  } else if (task.type === 'ride_prompt') {
    const p = G.players[task.pid];
    const u = p.altar.find(x => x.uid === task.unitUid);
    const host = p.altar.find(x => x.uid === task.hostUid);
    if (!u || !host) { processModalQueue(); return; }
    openGenericModal(
      `ライド確認：${CARD_MAP[u.cid].name}`,
      `<p class="text-xs text-[#e2e6ec] leading-relaxed">祭壇の <b class="text-teal-300">${CARD_MAP[host.cid].name}</b> の上に重ねて【ライド】しますか？<br><span class="text-[11px] text-[#9aa3b2]">ライド中は破壊される際に下のカードが身代わりとなって破壊されます。</span></p>`,
      `<button id="btn-ride-no" class="px-3 py-1.5 rounded-lg bg-white/[0.06] text-xs font-bold text-[#c5ccd6]">そのまま並べる</button>
       <button id="btn-ride-yes" class="px-4 py-1.5 rounded-lg bg-teal-600 hover:bg-teal-500 text-xs font-extrabold text-white">上にライドする</button>`
    );
    document.getElementById('btn-ride-yes')?.addEventListener('click', () => {
      const hi = p.altar.indexOf(host);
      if (hi !== -1) {
        p.altar.splice(hi, 1);
        u.ridingUnder = host.cid;
        addLog(`【ライド】${CARD_MAP[u.cid].name} が ${CARD_MAP[host.cid].name} の上にライドした！`, 'accent');
      }
      closeGenericModal(); syncGameStateToPeer(); renderAll(); processModalQueue();
    });
    document.getElementById('btn-ride-no')?.addEventListener('click', () => { closeGenericModal(); processModalQueue(); });
    } else if (task.type === 's061_grave_to_hand') {
    const p = G.players[task.pid];
    if (!p.grave.length) { processModalQueue(); return; }
    const uniq = [...new Set(p.grave)];
    openGenericModal(
      '[星間宇宙飛行]ビヤーキー：贄から1枚を手札に加える（任意）',
      `<div class="space-y-1.5">${uniq.map(cid => {
        const c = CARD_MAP[cid];
        return `<button data-s061-cid="${cid}" class="w-full text-left p-2 rounded-lg bg-[#080b11] hover:bg-amber-950/40 border border-white/10 hover:border-amber-400/60 flex items-center justify-between gap-2 transition"><span class="font-bold text-white text-xs truncate">${c.name}</span><span class="text-[11px] font-mono text-[#f0c869]">Cost ${c.cost ?? '-'}</span></button>`;
      }).join('')}</div>`,
      `<button id="btn-s061-skip" class="px-3 py-1.5 rounded-lg bg-white/[0.06] text-xs font-bold text-[#c5ccd6]">回収しない</button>`
    );
    document.querySelectorAll('[data-s061-cid]').forEach(btn => btn.addEventListener('click', () => {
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
        <button id="btn-s062-opt1" class="w-full text-left p-3 rounded-lg bg-[#080b11] hover:bg-amber-950/40 border border-amber-400/50 text-xs text-[#e2e6ec] space-y-1"><div class="font-bold text-[#f0c869]">▶ 選択肢①：山札上10枚除外</div><div>贄から1枚を無コスト召喚、1枚をマナへ、1枚を手札へ加える。</div></button>
        <button id="btn-s062-opt2" class="w-full text-left p-3 rounded-lg bg-[#080b11] hover:bg-rose-950/40 border border-rose-400/50 text-xs text-[#e2e6ec] space-y-1"><div class="font-bold text-[#f28b92]">▶ 選択肢②：自身の贄を全除外</div><div>このカード以外の全ユニットを除外し、相手の封印を2つ外す。</div></button>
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
          <div class="text-[11px] text-[#c5ccd6]">破壊する祭壇の落とし子を選択（合計コスト: <b class="text-[#b8a8e0]">${totCost}</b>）</div>
          <div class="space-y-1">${altarFs.map(u => {
            const on = pickedUids.includes(u.uid), uc = CARD_MAP[u.cid];
            return `<button data-s069-uid="${u.uid}" class="w-full text-left px-2.5 py-1.5 rounded border text-xs flex justify-between ${on ? 'bg-[#221e2b] border-[#9b87cc] text-white' : 'bg-[#080b11] border-white/10 text-[#9aa3b2]'}"><span>${uc.name} (Cost ${uc.cost ?? 0})</span><span>${on ? '破壊する' : '残す'}</span></button>`;
          }).join('')}</div>
          <div class="text-[11px] font-bold text-[#7ae0c0] pt-1 border-t border-white/10">無コスト召喚できる落とし子（コスト${totCost}以下）</div>
          <div class="space-y-1">${summonPool.length ? summonPool.map(cid => {
            const c = CARD_MAP[cid];
            const srcTag = p.hand.includes(cid) ? '手札' : '贄';
            return `<button data-s069-sum="${cid}" class="w-full text-left px-2.5 py-2 rounded bg-emerald-950/50 hover:bg-emerald-900/60 border border-[#4cc29e]/50 text-xs flex justify-between text-white"><span>${c.name} <span class="text-[10px] text-[#7ae0c0]">[${srcTag}]</span></span><span class="font-mono">C${c.cost ?? 0} / A${c.atk ?? 0}</span></button>`;
          }).join('') : '<div class="text-[11px] text-[#7b8494]">条件を満たす落とし子が手札・贄にありません</div>'}</div>
        </div>`,
        `<button id="btn-s069-skip" class="px-3 py-1.5 rounded-lg bg-white/[0.06] text-xs font-bold text-[#c5ccd6]">発動しない</button>`
      );
      document.querySelectorAll('[data-s069-uid]').forEach(b => b.addEventListener('click', () => {
        const uid = Number(b.dataset.s069Uid);
        pickedUids = pickedUids.includes(uid) ? pickedUids.filter(x => x !== uid) : [...pickedUids, uid];
        renderS069();
      }));
      document.querySelectorAll('[data-s069-sum]').forEach(b => b.addEventListener('click', () => {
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
      return `<button data-s072-mana-idx="${idx}" class="w-full text-left p-2.5 rounded-lg bg-[#080b11] hover:bg-emerald-950/45 border border-white/10 hover:border-[#4cc29e]/60 flex items-center justify-between gap-2 transition">
        <div class="min-w-0"><div class="font-bold text-white text-xs truncate">${c.name} <span class="text-[10px] text-[#9aa3b2]">[${c.type}]</span></div><div class="text-[10px] text-[#9aa3b2] line-clamp-1">${c.text || '（能力なし）'}</div></div>
        <div class="text-right shrink-0 font-mono text-[11px]"><span class="text-[#f0c869] font-bold">Cost ${c.cost ?? '-'}</span>${c.atk !== null ? `<span class="text-[#7ae0c0] font-bold ml-2">ATK ${c.atk}</span>` : ''}</div>
      </button>`;
    }).join('');
    openGenericModal(
      '[不定形なる塊]無形の落とし子：手札から1枚をマナゾーンに置く（任意）',
      `<div class="space-y-1.5">${rows}</div>`,
      `<button id="btn-s072-skip" class="px-3.5 py-1.5 rounded-lg bg-white/[0.06] hover:bg-white/[0.12] text-xs font-bold text-[#c5ccd6]">置かない</button>`
    );
    document.querySelectorAll('[data-s072-mana-idx]').forEach(btn => btn.addEventListener('click', () => {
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
    const selected = new Set();
    const bodyHtml = `<div class="space-y-2.5">
      <div class="text-[11px] text-[#c5ccd6]">初期手札から山札に戻して引き直したいカードを選択してください（0枚のまま確定も可）。</div>
      <div id="mulligan-list" class="space-y-1.5">${p.hand.map((cid, idx) => {
        const c = CARD_MAP[cid];
        return `<button data-mul-idx="${idx}" class="w-full text-left p-2 rounded-lg bg-[#080b11] hover:bg-[#1a1320] border border-white/10 flex items-center justify-between gap-2 transition">
          <div class="min-w-0"><span class="mul-chk inline-block w-4 text-center mr-1 text-[#7b8494]">☐</span><span class="font-bold text-white">${c.name}</span> <span class="text-[10px] text-[#9aa3b2]">[${c.type}]</span></div>
          <span class="font-mono text-[11px] text-[#f0c869] shrink-0">Cost ${c.cost ?? '-'}${c.atk !== null ? ' / ATK ' + c.atk : ''}</span>
        </button>`;
      }).join('')}</div>
    </div>`;
    openGenericModal('初期マリガン（手札引き直し）', bodyHtml, `<button id="btn-mul-keep" class="px-3 py-1.5 rounded bg-white/[0.06] hover:bg-white/[0.12] border border-white/10 text-xs font-bold text-[#e2e6ec]">そのまま開始</button><button id="btn-mul-confirm" class="px-4 py-1.5 rounded bg-[#e2b14a] hover:bg-[#edc266] text-xs font-extrabold text-[#120c08]">選択した枚数を引き直す</button>`);
    document.querySelectorAll('[data-mul-idx]').forEach(btn => btn.addEventListener('click', () => {
      const idx = Number(btn.dataset.mulIdx);
      if (selected.has(idx)) { selected.delete(idx); btn.classList.remove('border-[#e2b14a]', 'bg-[#211810]'); btn.querySelector('.mul-chk').textContent = '☐'; }
      else { selected.add(idx); btn.classList.add('border-[#e2b14a]', 'bg-[#211810]'); btn.querySelector('.mul-chk').textContent = '☑'; }
    }));
    document.getElementById('btn-mul-keep')?.addEventListener('click', () => { closeGenericModal(); processModalQueue(); });
    document.getElementById('btn-mul-confirm')?.addEventListener('click', () => {
      closeGenericModal();
      const idxs = [...selected].sort((a, b) => b - a);
      if (idxs.length > 0) {
        idxs.forEach(i => p.deck.push(p.hand.splice(i, 1)[0]));
        p.deck = shuffle(p.deck);
        drawCards(p, idxs.length);
        addLog(`${p.label}が初期マリガンで${idxs.length}枚引き直した`, 'info');
        syncGameStateToPeer(); renderAll();
      }
      processModalQueue();
    });
  } else if (task.type === 'hand_cap_discard') {
    const p = G.players[task.pid];
    const cap = task.cap;
    const need = p.hand.length - cap;
    if (need <= 0) { finishEndTurnAfterCap(); return; }
    const selected = new Set();
    const bodyHtml = `<div class="space-y-2.5">
      <div class="text-[11px] text-[#c5ccd6]">ターン終了時の手札上限は <b class="text-[#e2b14a]">${cap}枚</b> です。贄（墓地）へ送るカードを <b id="hcap-rem" class="text-[#c588cc]">${need}枚</b> 選んでください。</div>
      <div class="space-y-1.5">${p.hand.map((cid, idx) => {
        const c = CARD_MAP[cid];
        return `<button data-hcap-idx="${idx}" class="w-full text-left p-2 rounded-lg bg-[#080b11] hover:bg-purple-950/30 border border-white/10 flex items-center justify-between gap-2 transition">
          <div class="min-w-0"><span class="hcap-chk inline-block w-4 text-center mr-1 text-[#7b8494]">☐</span><span class="font-bold text-white">${c.name}</span> <span class="text-[10px] text-[#9aa3b2]">[${c.type}]</span></div>
          <span class="font-mono text-[11px] text-[#f0c869] shrink-0">Cost ${c.cost ?? '-'}</span>
        </button>`;
      }).join('')}</div>
    </div>`;
    openGenericModal(`手札上限調整（${need}枚を贄へ）`, bodyHtml, `<button id="btn-hcap-confirm" disabled class="px-4 py-1.5 rounded bg-[#8b7ab8] hover:bg-[#b06cb8] disabled:opacity-35 text-xs font-extrabold text-white">選択したカードを贄へ送ってターン終了</button>`);
    document.querySelectorAll('[data-hcap-idx]').forEach(btn => btn.addEventListener('click', () => {
      const idx = Number(btn.dataset.hcapIdx);
      if (selected.has(idx)) { selected.delete(idx); btn.classList.remove('border-[#c588cc]', 'bg-[#1e1b26]'); btn.querySelector('.hcap-chk').textContent = '☐'; }
      else if (selected.size < need) { selected.add(idx); btn.classList.add('border-[#c588cc]', 'bg-[#1e1b26]'); btn.querySelector('.hcap-chk').textContent = '☑'; }
      document.getElementById('hcap-rem').textContent = `${need - selected.size}枚`;
      document.getElementById('btn-hcap-confirm').disabled = selected.size !== need;
    }));
    document.getElementById('btn-hcap-confirm')?.addEventListener('click', () => {
      if (selected.size !== need) return;
      closeGenericModal();
      const idxs = [...selected].sort((a, b) => b - a);
      const names = [];
      idxs.forEach(i => { const [cid] = p.hand.splice(i, 1); p.grave.push(cid); names.push(CARD_MAP[cid].name); });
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
    return `<button data-pick-god="${i}" class="group text-left rounded-lg border ${isSel ? 'border-[#d4b06a] bg-[#121824] ring-1 ring-[#d4b06a]/40' : 'border-white/[0.08] bg-[#090d14] hover:border-white/20'} overflow-hidden transition flex flex-col">
      <div class="h-[3px] w-full ${th.bar}"></div>
      <div class="p-3.5 flex gap-3 items-start flex-1">
        <div class="w-11 h-11 rounded-lg bg-[#06080c] border border-white/10 flex items-center justify-center shrink-0">${godSigilSvg(d.god_id, 30)}</div>
        <div class="min-w-0 flex-1 space-y-1">
          <div class="flex items-center justify-between gap-1">
            <span class="text-[10px] font-bold ${th.accent}">${th.tag}</span>
            <span class="text-[10px] font-mono text-[#7b8494]">${isSel ? '選択中' : '50枚'}</span>
          </div>
          <div class="font-serif-jp text-sm font-bold text-white leading-snug truncate">${d.name}</div>
          <p class="text-[11px] text-[#9aa3b2] line-clamp-2 leading-relaxed">${god.text.replace(/\n/g, ' ')}</p>
        </div>
      </div>
    </button>`;
  }).join('');
  el.querySelectorAll('[data-pick-god]').forEach(btn => btn.addEventListener('click', () => {
    const idx = Number(btn.dataset.pickGod);
    selectedLobbyStarterIdx = idx;
    document.getElementById('p2p-deck').value = `starter:${idx}`;
    renderLobbyGodCards();
    showToast(`${STARTER_DECKS[idx].name} を使用デッキにセットしました`);
  }));
}

let _lastTapKey = '', _lastTapTime = 0;
function isDoubleTap(key) {
  const now = Date.now();
  const hit = (_lastTapKey === key) && (now - _lastTapTime <= 360);
  if (hit) { _lastTapKey = ''; _lastTapTime = 0; }
  else { _lastTapKey = key; _lastTapTime = now; }
  return hit;
}

function openSheet(id) {
  const el = document.getElementById(id);
  if (!el) return;
  el.classList.remove('hidden');
  el.classList.add('flex');
}
function closeSheet(id) {
  const el = document.getElementById(id);
  if (!el) return;
  el.classList.add('hidden');
  el.classList.remove('flex');
}

function inspectCard(cid, unitInst = null) {
  const c = CARD_MAP[cid]; if (!c) return;
  const vis = typeVisual(c.type);
  document.getElementById('insp-id').textContent = c.id;
  const inspIdM = document.getElementById('insp-id-m'); if (inspIdM) inspIdM.textContent = c.id;
  const eff = unitInst ? effAtk(unitInst) : null;
  const atkHtml = c.atk !== null
    ? (unitInst && eff !== c.atk
      ? `<span class="line-through text-[#7b8494] text-xs mr-1">${c.atk}</span><span class="${eff < c.atk ? 'text-rose-400' : 'text-[#7ae0c0]'} font-black text-base">${eff}</span>`
      : `<span class="text-[#f5f7fa] font-black text-base">${c.atk}</span>`)
    : '<span class="text-[#7b8494]">—</span>';

  const parsed = parseCardAbilities(c.text, c.kw || []);
  const tags = parsed.standaloneKws.map(k => abilityBadgeHtml(k, { size: 'md' }));
  if (unitInst && unitInst.stunned) tags.push(abilityBadgeHtml('硬直', { size: 'md' }));
  if (unitInst && unitInst.immuneGodEffect) tags.push(abilityBadgeHtml('免疫：ゴッド効果', { size: 'md' }));
  if (unitInst && unitInst.freeSummon) tags.push(abilityBadgeHtml('無コスト召喚', { size: 'md' }));

  const glossaryKeys = [...new Set([...parsed.standaloneKws, ...(c.kw || []), ...(unitInst && unitInst.immuneGodEffect ? ['免疫：ゴッド効果'] : [])])].filter(k => KEYWORD_GLOSSARY[k]);
  const glossaryHtml = glossaryKeys.map(k => `
    <div class="flex items-start gap-2 pt-1.5 first:pt-0">
      <span class="shrink-0 mt-0.5">${abilityBadgeHtml(k, { size: 'sm' })}</span>
      <span class="text-[10px] text-[#c5ccd6] leading-snug">${KEYWORD_GLOSSARY[k]}</span>
    </div>`).join('');

  const bodyEntriesHtml = renderAbilityEntriesHtml(parsed.entries, false);
  const inspHtml = `
    <div class="rounded-lg border border-white/10 bg-[#080b11] overflow-hidden">
      <div class="h-[3px] w-full ${vis.bar}"></div>
      <div class="p-3 space-y-2.5">
        <div class="flex items-start gap-2.5">
          ${c.is_god ? `<div class="w-10 h-10 rounded-lg bg-[#0d121b] border border-white/10 flex items-center justify-center shrink-0">${godSigilSvg(c.id, 28)}</div>`
            : `<span class="cost-crest shrink-0 mt-0.5">${c.cost ?? '-'}</span>`}
          <div class="min-w-0 flex-1">
            <div class="font-serif-jp font-bold text-sm text-white leading-snug">${c.name}</div>
            <div class="mt-1"><span class="px-1.5 py-0.5 rounded border text-[10px] font-bold ${vis.badge}">${c.type}</span></div>
          </div>
        </div>
        <div class="grid grid-cols-2 gap-1.5 text-[11px]">
          <div class="rounded bg-[#0d121b] border border-white/[0.06] px-2.5 py-1.5 flex items-center justify-between">
            <span class="text-[#9aa3b2]">コスト</span>
            <b class="text-[#f0c869] text-sm font-mono">${c.cost ?? '—'}</b>
          </div>
          <div class="rounded bg-[#0d121b] border border-white/[0.06] px-2.5 py-1.5 flex items-center justify-between">
            <span class="text-[#9aa3b2]">ATK</span>
            <span class="font-mono">${atkHtml}</span>
          </div>
        </div>
        ${tags.length ? `<div class="space-y-1">
          <div class="text-[9px] font-bold tracking-wider text-[#9aa3b2] uppercase">キーワード能力</div>
          <div class="flex flex-wrap gap-1">${tags.join('')}</div>
        </div>` : ''}
        ${bodyEntriesHtml ? `<div class="space-y-1">
          <div class="text-[9px] font-bold tracking-wider text-[#9aa3b2] uppercase">効果テキスト</div>
          <div class="rounded bg-[#0c1017] border border-white/[0.08] p-2.5 space-y-2">${bodyEntriesHtml}</div>
        </div>` : (!tags.length ? `<div class="rounded bg-[#0c1017] border border-white/[0.06] p-2 text-[11px] text-[#9aa3b2]">（能力なし）</div>` : '')}
        ${glossaryHtml ? `<div class="pt-2 border-t border-white/[0.08] space-y-1.5">
          <div class="text-[9px] font-bold tracking-wider text-[#9aa3b2] uppercase">キーワード解説</div>
          <div class="space-y-1.5 divide-y divide-white/[0.05]">${glossaryHtml}</div>
        </div>` : ''}
        ${c.flavor ? `<div class="rounded bg-[#111419] border-l-2 border-[#e2b14a]/60 px-2.5 py-2 text-[11px] font-serif-jp italic text-[#c5ccd6] leading-relaxed">「${c.flavor.replace(/^「|」$/g, '')}」</div>` : ''}
        ${c.note ? `<div class="rounded bg-[#238a6d]/12 border border-[#2ea885]/35 p-2 text-[10px] text-[#a8edd7]"><b class="text-[#7ae0c0]">v1.3調整</b><div class="mt-0.5 text-[#d9f5eb]">${c.note.replace(/^v1\.3調整:\s*/, '')}</div></div>` : ''}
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
  document.getElementById('fi-pin-label').textContent = pin ? 'カード詳細（固定中・外クリック/Escで閉じる）' : 'カード詳細（右クリックで固定）';
  if (anchorX > window.innerWidth * 0.5) {
    box.style.left = '16px'; box.style.right = 'auto';
  } else {
    box.style.right = '16px'; box.style.left = 'auto';
  }
  box.classList.remove('hidden');
}
function hideFloatingInspector(force = false) {
  clearTimeout(hoverInspTimer);
  if (pinnedInspect && !force) return;
  pinnedInspect = false;
  document.getElementById('floating-inspector')?.classList.add('hidden');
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
  const canAtk = isMine && isMyControl() && !activeBoardTarget && !u.stunned && !u.attacked && (!u.summonedThisTurn || hasEnkei(u)) && !['S1-049','S1-050'].includes(u.cid) && atk > 0;
  const isSel = selectedAttackerUid === u.uid;
  const opp = G.players[1 - G.perspective], oppG = opp.altar.filter(x => isGuardian(x));
  const isAtkTarget = !isMine && selectedAttackerUid !== null && !isStealthed(u) && (oppG.length === 0 || isGuardian(u));
  const isEffTarget = !isMine && activeBoardTarget !== null && activeBoardTarget.oppPid === opp.pid && activeBoardTarget.uids.includes(u.uid);
  const isValidTarget = isAtkTarget || isEffTarget;
  const isDim = isMine && !canAtk && !isSel;
  const guardOn = isGuardian(u);
  const auraCls = [
    guardOn ? 'card-guardian' : '',
    u.immuneGodEffect ? 'card-ward' : '',
    u.stunned ? 'card-stunned' : '',
    isDeathlink(u) ? 'card-deathlink' : '',
    (c.kw.includes('貫通') || u.extraPierce) ? 'card-pierce' : '',
    isStealthed(u) ? 'card-stealth' : '',
    hasKago(u) ? 'card-kago' : ''
  ].filter(Boolean).join(' ');
  const stateCls = isSel ? 'card-selected' : isValidTarget ? 'card-target' : canAtk ? 'card-attackable' : isDim ? 'is-dim' : '';

  const kws = [];
  if (guardOn) kws.push('守護');
  if (hasEnkei(u) && u.summonedThisTurn) kws.push('恩恵');
  if (isDeathlink(u)) kws.push('道連れ');
  if (c.kw.includes('貫通') || u.extraPierce) kws.push('貫通');
  if (u.immuneGodEffect) kws.push('神免疫');
  if ((c.kw || []).includes('リベンジ')) kws.push('リベンジ');
  if (isStealthed(u)) kws.push('隠匿');
  if (hasKago(u)) kws.push('加護');
  if (u.ridingUnder || isRideHost(u)) kws.push('ライド');
  if (sealPower(u) >= 2) kws.push(`封印${sealPower(u)}`);
  if (u.stunned) kws.push('硬直');
  else if (u.summonedThisTurn && !hasEnkei(u)) kws.push('酔い');
  else if (u.attacked) kws.push('行動済');
  if (kws.length < 2) {
    for (const tr of extractCardTriggerTags(c)) {
      if (tr !== '登場時' && !kws.includes(tr)) { kws.push(tr); if (kws.length >= 2) break; }
    }
  }

  const wm = primaryCardWatermark(c, u);
  const crestRail = renderCardCrestRail(kws);
  const kwHtml = kws.slice(0, 3).map(k => abilityBadgeHtml(k, { size: 'sm' })).join('');
  const atkColor = atk < (c.atk || 0) ? 'text-[#e05561]' : (atk > (c.atk || 0) ? 'text-[#66c294]' : 'text-[#f3f5f8]');

  return `<div data-unit-uid="${u.uid}" data-unit-mine="${isMine ? '1' : '0'}" class="tcg-card ${auraCls} ${stateCls}">
    <div class="card-wm" style="color:${wm.color};">${wm.svg}</div>
    ${crestRail}
    <div class="card-content flex items-start justify-between gap-1">
      <span class="cost-crest shrink-0">${c.cost ?? '-'}</span>
      <span class="inline-flex items-center gap-0.5 text-[9px] font-bold text-[#c7b8c0] truncate">${typeIconSvg(c.type, 10)}<span>${c.type}</span></span>
    </div>
    <div class="card-content my-auto py-0.5">
      <div class="font-serif-jp text-[11px] font-bold text-[#f3f5f8] leading-snug line-clamp-2 drop-shadow-[0_1px_2px_rgba(0,0,0,0.85)]">${c.name}</div>
      ${kwHtml ? `<div class="flex flex-wrap gap-1 mt-1">${kwHtml}</div>` : ''}
    </div>
    <div class="card-content flex items-end justify-between gap-1">
      <span class="text-[9px] num text-[#9aa3b2]">${u.cid}</span>
      <span class="atk-plate ${atkColor}">${swordIconSvg(11)}<span>${atk}</span></span>
    </div>
  </div>`;
}

function emptyAltarHtml(label) {
  return `<div class="px-6 py-4 rounded border border-dashed border-[#3b4454]/30 text-[11px] text-[#9aa3b2]/60 font-serif-jp">${label}</div>`;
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
  if (coinBtn) coinBtn.classList.toggle('hidden', !(me.pid === 1 && me.coinAvail && G.rules && G.rules.p2Coin && myTurn && !activeBoardTarget && G.winner === null));

  const promptEl = document.getElementById('center-prompt');
  const cancelBtn = document.getElementById('btn-cancel-action');
  if (G.winner !== null) {
    promptEl.textContent = `決着：${G.players[G.winner].label}の勝利`;
    promptEl.className = 'text-[11px] font-bold text-[#e2b14a] truncate';
    cancelBtn.classList.add('hidden');
  } else if (activeBoardTarget) {
    const remNote = activeBoardTarget.remaining > 1 ? `（あと${activeBoardTarget.remaining}体）` : '';
    promptEl.textContent = `${activeBoardTarget.title}${remNote} — 赤枠の相手ユニットをクリック`;
    promptEl.className = 'text-[11px] font-extrabold text-[#e85d6b] truncate';
    cancelBtn.classList.add('hidden');
  } else if (!myTurn) {
    promptEl.textContent = `${G.players[G.active].label}のターン待機中…`;
    promptEl.className = 'text-[11px] font-semibold text-[#9aa3b2] truncate';
    cancelBtn.classList.add('hidden');
  } else if (selectedAttackerUid !== null) {
    const au = me.altar.find(x => x.uid === selectedAttackerUid);
    const hasG = opp.altar.some(x => isGuardian(x));
    promptEl.textContent = hasG
      ? `${au ? CARD_MAP[au.cid].name : ''}で攻撃：赤枠の「守護」をクリック`
      : `${au ? CARD_MAP[au.cid].name : ''}で攻撃：赤枠の相手ユニット または 相手ゴッドをクリック`;
    promptEl.className = 'text-[11px] font-extrabold text-[#e85d6b] truncate';
    cancelBtn.classList.remove('hidden');
  } else if (!G.matPlaced && !G.actedMain) {
    promptEl.textContent = '手札クリックで「マナに置く」または「プレイ」 ／ 右クリック・ホバーで詳細';
    promptEl.className = 'text-[11px] font-bold text-[#36b38f] truncate';
    cancelBtn.classList.add('hidden');
  } else {
    promptEl.textContent = '左クリック：プレイ・攻撃 ／ 右クリック・ホバー：カード詳細';
    promptEl.className = 'text-[11px] font-bold text-[#e2b14a] truncate';
    cancelBtn.classList.add('hidden');
  }

  const renderGod = (pl, prefix) => {
    const btn = document.getElementById(`${prefix}-god-card`);
    const oppG = opp.altar.filter(x => isGuardian(x));
    const canHitOppGod = prefix === 'opp' && selectedAttackerUid !== null && !activeBoardTarget && oppG.length === 0;
    btn.className = `group text-left pr-2.5 pl-1.5 py-1 rounded border border-[#3b4454]/65 bg-[#18121b] transition flex items-center gap-2 min-w-0 ${pl.seals.length === 0 ? 'god-awakened' : ''} ${canHitOppGod ? 'card-target cursor-pointer' : ''}`;
    document.getElementById(`${prefix}-god-sigil`).innerHTML = godSigilSvg(pl.godId, 22);
    document.getElementById(`${prefix}-god-name`).textContent = CARD_MAP[pl.godId].name;
    document.getElementById(`${prefix}-player-label`).textContent = pl.label;
    document.getElementById(`${prefix}-seals-bar`).innerHTML = Array.from({ length: 6 }, (_, i) =>
      `<span class="seal-diamond ${i < pl.seals.length ? 'seal-intact' : 'seal-broken'}" title="封印 ${i + 1}"></span>`
    ).join('');
    document.getElementById(`${prefix}-seals-text`).textContent = pl.seals.length === 0 ? '0/6 覚醒' : `${pl.seals.length}/6`;
  };
  renderGod(me, 'my'); renderGod(opp, 'opp');

  const oppShow = Math.min(7, opp.hand.length);
  const oppSleeves = document.getElementById('opp-hand-sleeves');
  if (oppSleeves) {
    oppSleeves.innerHTML = Array.from({ length: oppShow }, (_, idx) => {
      const rot = (idx - (oppShow - 1) / 2) * 2.5;
      return `<span class="sleeve-back" style="transform: rotate(${rot}deg)"></span>`;
    }).join('');
  }

  const vgMe = virtualGrave(me), vgOpp = virtualGrave(opp);
  document.getElementById('opp-hand-cnt').textContent = opp.hand.length;
  document.getElementById('opp-deck-cnt').textContent = opp.deck.length;
  document.getElementById('opp-mat-cnt').textContent = `${opp.matReady.length}/${opp.matReady.length + opp.matTapped.length}`;
  document.getElementById('opp-grave-cnt').textContent = vgOpp > opp.grave.length ? `${opp.grave.length}(+${vgOpp - opp.grave.length})` : opp.grave.length;
  document.getElementById('opp-exile-cnt').textContent = opp.exile.length;

  document.getElementById('my-deck-cnt').textContent = me.deck.length;
  document.getElementById('my-mat-cnt').textContent = `${me.matReady.length} / ${me.matReady.length + me.matTapped.length}`;
  document.getElementById('my-grave-cnt').textContent = vgMe > me.grave.length ? `${me.grave.length}(+${vgMe - me.grave.length})` : me.grave.length;
  document.getElementById('my-exile-cnt').textContent = me.exile.length;
  document.getElementById('my-hand-cnt').textContent = me.hand.length;

  document.getElementById('btn-s070-revive').classList.toggle('hidden', !(myTurn && !activeBoardTarget && me.grave.includes('S1-070') && me.grave.filter(g => CARD_MAP[g].name.includes('無形の落とし子')).length >= 3));
  const canS009 = myTurn && !activeBoardTarget && me.magicCircles.includes('S1-009') && me.s009UsedTurn !== G.turn && me.grave.some(g => ['神話生物','探索者'].includes(CARD_MAP[g].type) && g !== 'S1-052' && effectiveCost(me, g) <= me.matReady.length);
  document.getElementById('btn-s009-revive')?.classList.toggle('hidden', !canS009);

  const renderExtras = (pl, elId) => {
    const parts = [];
    if (pl.magicCircles.length) parts.push(`<span class="px-1.5 py-0.5 rounded bg-[#8b7ab8]/20 border border-[#8b7ab8]/45 text-[#d7a4dd]">魔法陣: ${pl.magicCircles.map(c => CARD_MAP[c].name).join(', ')}</span>`);
    if (pl.signs.length) parts.push(`<span class="px-1.5 py-0.5 rounded bg-[#e2b14a]/15 border border-[#e2b14a]/45 text-[#ecc68c]">伏せ印 ×${pl.signs.length}</span>`);
    if (pl.rituals && pl.rituals.length) parts.push(`<span class="px-1.5 py-0.5 rounded bg-[#4a78a8]/22 border border-indigo-400/45 text-indigo-200">儀式: ${pl.rituals.map(r => `${CARD_MAP[r.cid].name}(${r.turns}T)`).join(', ')}</span>`);
    document.getElementById(elId).innerHTML = parts.join('');
  };
  renderExtras(opp, 'opp-extras'); renderExtras(me, 'my-extras');

  const areaSlot = document.getElementById('shared-area-slot');
  if (G.area) {
    const ac = CARD_MAP[G.area.cid];
    areaSlot.innerHTML = `<button id="btn-inspect-area" class="font-serif-jp font-bold text-[#f3f5f8] hover:text-[#e2b14a] transition">${ac.name} <span class="text-[10px] text-[#9aa3b2] font-sans">(${G.players[G.area.owner].label})</span></button>`;
    const ab = document.getElementById('btn-inspect-area');
    bindDetailEvents(ab, G.area.cid);
    ab.addEventListener('click', (e) => { e.stopPropagation(); showFloatingInspector(G.area.cid, null, e.clientX, true); });
  } else areaSlot.textContent = '共有エリアなし';

  document.getElementById('opp-altar').innerHTML = opp.altar.length ? opp.altar.map(u => renderUnitCard(u, false)).join('') : emptyAltarHtml('相手の祭壇にユニットはいません');
  document.getElementById('my-altar').innerHTML = me.altar.length ? me.altar.map(u => renderUnitCard(u, true)).join('') : emptyAltarHtml('手札から神話生物・探索者を召喚するとここに並びます');

  document.querySelectorAll('[data-unit-uid]').forEach(el => {
    const uid = Number(el.dataset.unitUid), isMine = el.dataset.unitMine === '1';
    const u = (isMine ? me : opp).altar.find(x => x.uid === uid);
    if (!u) return;
    bindDetailEvents(el, u.cid, u);
    el.addEventListener('click', (e) => {
      e.stopPropagation();
      // 1. Board-direct effect target pick (destroy / stun / exile, including mid-CPU 解放!)
      if (!isMine && activeBoardTarget && activeBoardTarget.oppPid === opp.pid && activeBoardTarget.uids.includes(uid)) {
        const task = activeBoardTarget;
        const actorP = G.players[task.pid], oppP = G.players[task.oppPid];
        activeBoardTarget = null;
        executeOppUnitEffect(actorP, oppP, u, task.effect, task.sourceName);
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
        showFloatingInspector(u.cid, u, e.clientX, true);
        return;
      }
      if (isMine) {
        const canAtk = !u.stunned && !u.attacked && (!u.summonedThisTurn || hasEnkei(u)) && !['S1-049','S1-050'].includes(u.cid) && effAtk(u) > 0;
        if (!canAtk) { showToast('このユニットはこのターン攻撃できません', 'warn'); return; }
        selectedHandIdx = null;
        selectedAttackerUid = (selectedAttackerUid === uid) ? null : uid;
        renderAll();
      } else if (selectedAttackerUid !== null) {
        const au = me.altar.find(x => x.uid === selectedAttackerUid), oppG = opp.altar.filter(x => isGuardian(x));
        if (isStealthed(u)) { showToast('「隠匿」を持つユニットは攻撃されるまで対象に選べません', 'warn'); return; }
        if (oppG.length && !isGuardian(u)) { showToast('守護を持つユニットを先に攻撃してください', 'warn'); return; }
        selectedAttackerUid = null;
        if (!G.matPlaced && !G.actedMain) G.actedMain = true;
        resolveBattle(me, au, opp, u);
        syncGameStateToPeer(); renderAll(); processModalQueue();
      } else {
        showFloatingInspector(u.cid, u, e.clientX, true);
      }
    });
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
    return `<div style="${marginStyle} z-index: ${sel ? 45 : idx + 1};">
      <div data-hand-idx="${idx}" class="tcg-card hand-card ${handAura} ${['呪文','エリア','印','魔法陣','儀式'].includes(c.type) ? 'is-spell' : ''} ${stateCls}">
        <div class="card-wm" style="color:${wm.color};">${wm.svg}</div>
        ${crestRail}
        <div class="card-content flex items-start justify-between gap-1">
          <span class="cost-crest shrink-0">${chk.cost ?? c.cost ?? '-'}</span>
          <span class="inline-flex items-center gap-0.5 text-[9px] font-bold text-[#c7b8c0] truncate">${typeIconSvg(c.type, 10)}<span>${c.type}</span></span>
        </div>
        <div class="card-content my-auto py-0.5">
          <div class="font-serif-jp text-[11px] font-bold text-[#f3f5f8] leading-snug line-clamp-2 drop-shadow-[0_1px_2px_rgba(0,0,0,0.85)]">${c.name}</div>
          ${kwHtml ? `<div class="flex flex-wrap gap-1 mt-1">${kwHtml}</div>` : ''}
        </div>
        <div class="card-content flex items-end justify-between gap-1">
          <span class="text-[9px] num text-[#9aa3b2]">${cid}</span>
          ${c.atk !== null ? `<span class="atk-plate text-[#f3f5f8]">${swordIconSvg(11)}<span>${c.atk}</span></span>` : `<span class="inline-flex items-center gap-0.5 text-[10px] font-bold text-[#e2b14a]">${typeIconSvg(c.type, 10)}<span>${c.type === '印' ? '伏せ' : '詠唱'}</span></span>`}
        </div>
      </div>
    </div>`;
  }).join('');

  handEl.querySelectorAll('[data-hand-idx]').forEach(el => {
    const idx = Number(el.dataset.handIdx), cid = me.hand[idx];
    if (!cid) return;
    bindDetailEvents(el, cid);
    el.addEventListener('click', (e) => {
      e.stopPropagation();
      if (!myTurn || activeBoardTarget) { showFloatingInspector(cid, null, e.clientX, true); return; }
      selectedAttackerUid = null;
      selectedHandIdx = (selectedHandIdx === idx) ? null : idx;
      renderAll();
    });
  });

  // Inline Hand Action Popover
  const pop = document.getElementById('hand-popover');
  if (myTurn && !activeBoardTarget && selectedHandIdx !== null && me.hand[selectedHandIdx]) {
    const cid = me.hand[selectedHandIdx], c = CARD_MAP[cid], chk = canPlayCard(me, cid);
    const canMana = !G.matPlaced && !G.actedMain;
    document.getElementById('pop-card-title').textContent = c.name;
    document.getElementById('pop-btn-mana').classList.toggle('hidden', !canMana);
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
    document.getElementById('pop-btn-mixed').classList.toggle('hidden', !(normalOk && c.type !== '印' && chk.cost > 0));
    pop.classList.remove('hidden');
  } else {
    pop.classList.add('hidden');
  }

  const logEl = document.getElementById('battle-log');
  const logHtml = G.logs.map(l => `<div class="${l.type === 'system' ? 'text-[#e2b14a] font-bold pt-1.5 border-t border-[#3b4454]/30' : l.type === 'danger' ? 'text-[#e85d6b] font-semibold' : l.type === 'accent' ? 'text-[#ecc68c]' : 'text-[#9aa3b2]'}">${l.text}</div>`).join('');
  if (logEl) logEl.innerHTML = logHtml;
}

function openGenericModal(title, bodyHtml, footerHtml = '') {
  document.getElementById('modal-generic-title').textContent = title;
  document.getElementById('modal-generic-body').innerHTML = bodyHtml;
  document.getElementById('modal-generic-footer').innerHTML = footerHtml;
  document.getElementById('modal-generic').classList.remove('hidden');
}
function closeGenericModal() { document.getElementById('modal-generic').classList.add('hidden'); }

function showZoneModal(title, cidList) {
  const counts = {}; cidList.forEach(c => counts[c] = (counts[c] || 0) + 1);
  const rows = Object.entries(counts).map(([cid, cnt]) => {
    const c = CARD_MAP[cid];
    return `<div class="p-2 rounded-lg bg-[#111419] border border-[#2c323d] flex items-center justify-between gap-2"><div><b class="text-white">${c.name}</b> <span class="text-[10px] text-[#9aa3b2]">[${c.type} / Cost ${c.cost ?? '-'}${c.atk !== null ? ' / ATK ' + c.atk : ''}]</span></div><span class="px-2 py-0.5 rounded bg-[#222730] text-[#f0c869] font-bold">×${cnt}</span></div>`;
  }).join('') || '<p class="text-[#9aa3b2]">カードはありません。</p>';
  openGenericModal(`${title}（計${cidList.length}枚）`, rows);
}

function renderBuilder() {
  const q = document.getElementById('db-search').value.trim().toLowerCase(), tp = document.getElementById('db-type').value, cf = document.getElementById('db-cost').value;
  const filtered = ALL_CARDS.filter(c => {
    if (tp !== 'ALL' && c.type !== tp) return false;
    if (cf === '0-2' && (c.cost === null || c.cost > 2)) return false;
    if (cf === '3-4' && (c.cost === null || c.cost < 3 || c.cost > 4)) return false;
    if (cf === '5-6' && (c.cost === null || c.cost < 5 || c.cost > 6)) return false;
    if (cf === '7+' && (c.cost === null || c.cost < 7)) return false;
    if (q && !(c.name.toLowerCase().includes(q) || c.text.toLowerCase().includes(q) || c.kw.join(' ').toLowerCase().includes(q))) return false;
    return true;
  });
  document.getElementById('db-count').textContent = `${filtered.length}件`;
  const counts = Object.fromEntries(customDeck.cards);
  document.getElementById('db-grid').innerHTML = filtered.map(c => {
    const cnt = counts[c.id] || 0, vis = typeVisual(c.type);
    const parsed = parseCardAbilities(c.text, c.kw || []);
    const kwRow = parsed.standaloneKws.length
      ? `<div class="flex flex-wrap gap-1">${parsed.standaloneKws.map(k => abilityBadgeHtml(k, { size: 'sm' })).join('')}</div>`
      : '';
    const bodyHtml = parsed.entries.length
      ? `<div class="bg-[#080b11] border border-white/[0.06] rounded px-2 py-1.5 flex-1 space-y-1.5">${renderAbilityEntriesHtml(parsed.entries, true)}</div>`
      : `<div class="flex-1 flex items-center text-[10px] text-[#7b8494] px-1">${parsed.standaloneKws.length ? 'キーワード能力のみ' : '（能力なし）'}</div>`;
    const wm = primaryCardWatermark(c, null);
    return `<div data-builder-cid="${c.id}" class="builder-card">
      <div class="card-wm card-wm-builder" style="color:${wm.color};">${wm.svg}</div>
      <div class="h-[3px] w-full ${vis.bar} relative z-[2]"></div>
      <div class="card-content p-2.5 flex-1 flex flex-col gap-2">
        <div class="flex items-start gap-2">
          <span class="cost-crest shrink-0">${c.cost ?? 'G'}</span>
          <div class="min-w-0 flex-1">
            <div class="font-bold text-xs text-[#f5f7fa] leading-snug line-clamp-2">${c.name}</div>
            <div class="flex items-center gap-1.5 mt-1 flex-wrap">
              <span class="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[9px] font-bold border ${vis.badge}">${typeIconSvg(c.type, 10)}<span>${c.type}</span></span>
              ${c.atk !== null ? `<span class="inline-flex items-center gap-0.5 text-[10px] font-mono text-[#c5ccd6]">${swordIconSvg(10)}<b class="text-[#f5f7fa] font-bold">${c.atk}</b></span>` : ''}
              ${c.note ? '<span class="px-1 py-0.5 rounded bg-[#238a6d]/16 text-[#7ae0c0] border border-[#2ea885]/35 text-[9px] font-bold">v1.3</span>' : ''}
            </div>
          </div>
        </div>
        ${kwRow}
        ${bodyHtml}
        <div class="flex items-center justify-between pt-1.5 border-t border-white/[0.07]">
          ${c.is_god ? `<button data-set-god="${c.id}" class="w-full py-1 rounded bg-[#d4b06a]/15 hover:bg-[#d4b06a]/25 border border-[#d4b06a]/40 text-[11px] font-bold text-[#e8cf95] transition">ゴッドに設定</button>`
          : `<span class="text-[11px] text-[#9aa3b2] tabular-nums">投入 <b class="text-[#f5f7fa]">${cnt}/4</b></span><div class="flex gap-1"><button data-dec="${c.id}" class="w-6 h-6 rounded bg-white/[0.06] hover:bg-white/[0.12] border border-white/10 text-xs font-bold text-[#e2e6ec] transition">-</button><button data-inc="${c.id}" class="w-6 h-6 rounded bg-[#238a6d]/22 hover:bg-[#2ba381]/35 border border-[#4cc29e]/40 text-xs font-bold text-[#a8edd7] transition">+</button></div>`}
        </div>
      </div>
    </div>`;
  }).join('');

  document.querySelectorAll('[data-builder-cid]').forEach(cardEl => {
    const cid = cardEl.dataset.builderCid;
    bindDetailEvents(cardEl, cid);
    cardEl.addEventListener('click', (e) => {
      if (e.target.closest('button')) return;
      showFloatingInspector(cid, null, e.clientX, true);
    });
  });
  document.querySelectorAll('[data-inc]').forEach(b => b.addEventListener('click', () => changeDeckCard(b.dataset.inc, 1)));
  document.querySelectorAll('[data-dec]').forEach(b => b.addEventListener('click', () => changeDeckCard(b.dataset.dec, -1)));
  document.querySelectorAll('[data-set-god]').forEach(b => b.addEventListener('click', () => { customDeck.god_id = b.dataset.setGod; saveCustomDeck(); renderBuilder(); }));

  const dnEl = document.getElementById('builder-deck-name');
  if (dnEl && document.activeElement !== dnEl) dnEl.value = customDeck.name || 'カスタムデッキ';
  renderSavedDecks();
  document.getElementById('builder-god-select').value = customDeck.god_id;
  document.getElementById('builder-god-name').textContent = CARD_MAP[customDeck.god_id].name;
  document.getElementById('builder-god-sigil').innerHTML = godSigilSvg(customDeck.god_id, 24);
  const total = customDeck.cards.reduce((s, [, n]) => s + n, 0), badge = document.getElementById('deck-valid-badge');
  badge.textContent = `${total} / 50 ${total === 50 ? 'OK' : ''}`;
  badge.className = total === 50 ? 'px-2 py-0.5 rounded text-[11px] font-bold bg-emerald-900/70 text-[#7ae0c0] border border-[#2ea885]/45' : 'px-2 py-0.5 rounded text-[11px] font-bold bg-amber-900/70 text-[#f0c869] border border-amber-500/40';
  const hint = document.getElementById('builder-deck-hint');
  const bCpu = document.getElementById('btn-builder-play-cpu');
  const bOnl = document.getElementById('btn-builder-play-online');
  if (hint) {
    if (total === 50) { hint.textContent = '50枚OK！下のボタンからすぐ対戦できます'; hint.className = 'text-[11px] text-[#7ae0c0] font-semibold text-center'; }
    else if (total < 50) { hint.textContent = `あと ${50 - total} 枚追加すると対戦できます（現在 ${total} / 50）`; hint.className = 'text-[11px] text-[#f0c869] font-semibold text-center'; }
    else { hint.textContent = `${total - 50} 枚多すぎます（ちょうど50枚にしてください）`; hint.className = 'text-[11px] text-[#f28b92] font-semibold text-center'; }
  }
  if (bCpu) bCpu.disabled = (total !== 50);
  if (bOnl) bOnl.disabled = (total !== 50);

  const sorted = [...customDeck.cards].sort((a, b) => (CARD_MAP[a[0]].cost || 0) - (CARD_MAP[b[0]].cost || 0));
  document.getElementById('builder-list').innerHTML = sorted.map(([cid, cnt]) => {
    const c = CARD_MAP[cid];
    return `<div class="flex items-center justify-between gap-1.5 px-2 py-1 rounded bg-[#111419] border border-[#2c323d]"><div class="truncate"><span class="text-[#f0c869] font-bold mr-1">[${c.cost ?? '-'}]</span>${c.name}</div><div class="flex items-center gap-1 shrink-0"><button data-ldec="${cid}" class="w-5 h-5 rounded bg-[#222730] hover:bg-[#2d3440]">-</button><span class="w-4 text-center font-bold">${cnt}</span><button data-linc="${cid}" class="w-5 h-5 rounded bg-[#222730] hover:bg-[#2d3440]">+</button></div></div>`;
  }).join('') || '<p class="text-[#7b8494] text-center py-4">カードを追加してください</p>';
  document.querySelectorAll('[data-linc]').forEach(b => b.addEventListener('click', () => changeDeckCard(b.dataset.linc, 1)));
  document.querySelectorAll('[data-ldec]').forEach(b => b.addEventListener('click', () => changeDeckCard(b.dataset.ldec, -1)));
}

function changeDeckCard(cid, delta) {
  const map = new Map(customDeck.cards);
  const next = Math.max(0, Math.min(4, (map.get(cid) || 0) + delta));
  if (next === 0) map.delete(cid); else map.set(cid, next);
  customDeck.cards = Array.from(map.entries()); saveCustomDeck(); renderBuilder();
}
function updateLobbyDeckTag() {
  const sel = document.getElementById('p2p-deck');
  const tag = document.getElementById('lobby-deck-tag');
  if (sel && tag) tag.classList.toggle('hidden', sel.value !== 'custom');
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
  if (p2pEl) { p2pEl.innerHTML = opts; p2pEl.value = [...p2pEl.options].some(o => o.value === prevP2p) ? prevP2p : 'starter:0'; }
  if (cpuEl) { cpuEl.innerHTML = opts; cpuEl.value = [...cpuEl.options].some(o => o.value === prevCpu) ? prevCpu : 'starter:1'; }
  if (bCpuEl) { bCpuEl.innerHTML = opts; bCpuEl.value = cpuEl ? cpuEl.value : ([...bCpuEl.options].some(o => o.value === prevCpu) ? prevCpu : 'starter:1'); }
  updateLobbyDeckTag();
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
      if (cid && CARD_MAP[cid] && !CARD_MAP[cid].is_god && cnt > 0) {
        counts.set(cid, Math.min(4, (counts.get(cid) || 0) + cnt));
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
    const idMatch = line.match(/\b(S1-\d{3})\b/i);
    let card = idMatch ? CARD_MAP[idMatch[1].toUpperCase()] : null;
    let cnt = 1;
    const cntSuffix = line.match(/[x×\*]\s*(\d+)\s*$/i) || line.match(/(\d+)\s*枚?\s*$/);
    const cntPrefix = line.match(/^(\d+)\s*[x×\*]?\s+/i);
    if (cntSuffix && (!idMatch || cntSuffix[1] !== idMatch[1].slice(3))) cnt = Number(cntSuffix[1]);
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
    counts.set(card.id, Math.min(4, (counts.get(card.id) || 0) + Math.max(1, Math.min(4, cnt))));
  }
  if (counts.size === 0) throw new Error('デッキコードまたはカードリストを認識できませんでした');
  return { name, god_id: godId || 'S1-001', cards: [...counts.entries()] };
}

function openDeckImportModal(target = 'builder') {
  const isCpu = target === 'cpu';
  const title = isCpu ? 'CPU用カスタムデッキをインポート' : 'カスタムデッキのインポート';
  const body = `
    <div class="space-y-2.5 text-xs">
      <p class="text-[11px] text-[#9aa3b2] leading-relaxed">
        <strong class="text-[#f3f5f8]">デッキコード（Base64）</strong>・<strong class="text-[#f3f5f8]">JSON</strong>・<strong class="text-[#f3f5f8]">テキストリスト</strong>（例：<code class="text-[#f0c869]">S1-001</code> / <code class="text-[#f0c869]">S1-020 x4</code>）のすべてに対応しています。
      </p>
      <div class="flex items-center gap-2">
        <label class="px-3 py-1.5 rounded-lg bg-white/[0.07] hover:bg-white/[0.13] border border-white/15 text-[11px] font-semibold text-[#f3f5f8] cursor-pointer transition">
          .json / .txt ファイルを選択
          <input type="file" id="import-deck-file" accept=".json,.txt,application/json,text/plain" class="hidden" />
        </label>
        <span id="import-file-name" class="text-[11px] text-[#9aa3b2] truncate">ファイル未選択（下の枠へ直接貼り付けも可）</span>
      </div>
      <textarea id="import-deck-ta" rows="6" placeholder="ここにデッキコード、JSON、またはカードリストを貼り付け..." class="w-full bg-[#111419] border border-[#3b4352] rounded-lg p-2.5 font-mono text-[11px] text-white focus:outline-none focus:border-[#e2b14a]"></textarea>
      <label class="flex items-center gap-2 text-[11px] text-[#c5ccd6] select-none cursor-pointer">
        <input type="checkbox" id="import-deck-autosave" checked class="accent-[#e2b14a]" />
        <span>50枚揃っていれば「保存済みデッキ」へ自動登録する（自分・CPUの両方で選択可能）</span>
      </label>
    </div>`;
  const footer = `<button id="btn-do-import-deck" class="px-4 py-1.5 rounded-lg bg-[#e2b14a] hover:bg-[#edc266] text-xs font-bold text-[#111317] transition">${isCpu ? '読み込んでCPUにセット' : 'インポートする'}</button>`;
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
      const parsed = parseDeckImportPayload(document.getElementById('import-deck-ta')?.value || '');
      const total = parsed.cards.reduce((s, [, n]) => s + n, 0);
      const autoSave = document.getElementById('import-deck-autosave')?.checked;
      let savedId = null;

      if (autoSave && total === 50) {
        const existingIdx = savedDecks.findIndex(d => d.name === parsed.name);
        const snap = {
          id: existingIdx !== -1 ? savedDecks[existingIdx].id : ('DK-' + Date.now().toString(36)),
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
          saveCustomDeck();
          populateDeckSelects(null, 'custom');
        }
        renderSavedDecksList();
        closeGenericModal();
        showToast(`CPUデッキに「${parsed.name}」をセットしました！`);
      } else {
        customDeck = parsed;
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
  if (val && val.startsWith('saved:')) {
    const found = savedDecks.find(d => d.id === val.slice(6));
    if (found) return found;
  }
  return val === 'custom' ? customDeck : STARTER_DECKS[Number((val || 'starter:0').split(':')[1] || 0)];
}
function renderErrataTable() {
  document.getElementById('errata-table').innerHTML = ALL_CARDS.filter(c => c.note).map(c => `
    <div class="rounded-xl bg-[#111419] border border-[#2c323d] p-3 space-y-1">
      <div class="flex items-center justify-between gap-2"><span class="font-extrabold text-[#7ae0c0]">${c.id} ${c.name}</span><span class="text-[10px] px-2 py-0.5 rounded bg-emerald-950 text-[#7ae0c0] border border-emerald-700/50">v1.3改訂</span></div>
      <div class="text-[#e2e6ec] whitespace-pre-wrap">${c.text}</div>
      <div class="text-[11px] text-[#edc266]">${c.note}</div>
    </div>`).join('');
}
function copyText(str) {
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(str).then(() => showToast('クリップボードにコピーしました！')).catch(() => fallbackCopy(str));
  else fallbackCopy(str);
}
function fallbackCopy(str) {
  const ta = document.createElement('textarea'); ta.value = str; document.body.appendChild(ta); ta.select();
  try { document.execCommand('copy'); showToast('コピーしました！'); } catch (e) {} ta.remove();
}
function switchTab(name) {
  ['lobby', 'duel', 'builder', 'rules'].forEach(t => {
    document.getElementById(`view-${t}`).classList.toggle('hidden', t !== name);
    document.getElementById(`tab-${t}`).className = t === name
      ? 'nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-bold transition bg-[#e2b14a] text-[#120c08] shadow-sm text-center whitespace-nowrap'
      : 'nav-tab px-2 sm:px-3 py-1.5 rounded-md text-[11px] sm:text-xs font-semibold transition text-[#9aa3b2] hover:text-[#f3f5f8] hover:bg-white/[0.04] text-center whitespace-nowrap';
  });
  document.getElementById('main-header')?.classList.toggle('hidden', name === 'duel');
  document.body.classList.toggle('overflow-hidden', name === 'duel');
  if (name === 'builder') renderBuilder();
  if (name === 'lobby') populateDeckSelects();
  if (name === 'duel') renderAll();
}

window.addEventListener('DOMContentLoaded', () => {
  lucide.createIcons();
  renderLobbyGodCards();
  populateDeckSelects();
  renderErrataTable();
(function renderRulesGuideWidgets() {
  const kwEl = document.getElementById('rules-keyword-legend');
  if (kwEl) {
    const items = [
      ['守護', '場にいる間、相手はゴッドへ直接攻撃不可（カード右上に盾マーク）。'],
      ['恩恵', '召喚酔いを無視して、場に出たターンからすぐ攻撃可能。'],
      ['貫通', '攻撃で相手ユニットをバトル破壊すると、相手の封印も1枚外す。'],
      ['道連れ', 'バトルで破壊された時、ATKに関わらず交戦した相手も破壊。'],
      ['解放', '自分の封印からめくられた時、マナを払わずその場で発動可能。'],
      ['リベンジ', '相手ターン中に破壊された時、追加の反撃効果が発動する。'],
      ['隠匿', '効果の対象や一部の干渉から身を守る潜伏能力。'],
      ['加護', '味方ユニットを守り、破壊や不利な効果から庇う能力。'],
      ['ライド', '指定ユニットに騎乗し、破壊時に身代わり（肩代わり）が可能。'],
      ['デュオ', 'ゴッド攻撃時に封印を複数枚まとめて外せる強力ブレイク。'],
      ['免疫：○○', '指定された○○（ゴッド効果・ATKダウン・硬直など）による効果を受けない耐性。'],
      ['共鳴', '指定名称のカードが場にあると追加効果や強化が発動する。'],
      ['硬直', '石化や拘束などでそのターン攻撃できなくなっている状態。'],
      ['無コスト召喚', '祭壇の《無形の落とし子》を所定数破壊してコスト0で召喚。']
    ];
    kwEl.innerHTML = items.map(([k, desc]) =>
      `<div class="flex items-start gap-2"><span class="shrink-0 mt-0.5">${abilityBadgeHtml(k, { size: 'md' })}</span><span>${desc}</span></div>`
    ).join('');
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
      `<div class="flex items-start gap-2"><span class="shrink-0 inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-white/[0.06] border border-white/10 text-[#f5f7fa] text-[10px] font-bold mt-0.5">${typeIconSvg(t, 11)}<span>${t}</span></span><span>${desc}</span></div>`
    ).join('');
  }

  const godEl = document.getElementById('rules-starter-gods');
  if (godEl) {
    const gods = [
      {
        id: 'S1-001',
        name: 'クトゥルフ（深海の呼び声）',
        tag: 'バランス・盤面制圧',
        color: 'border-white/10',
        tagColor: 'text-[#9aa3b2]',
        desc: '相手ユニットのATKを下げてバトルで有利を取り、《深き者ども》で手堅く押し切る王道デッキ。初めての方に一番おすすめです。'
      },
      {
        id: 'S1-002',
        name: 'ハスター（黄衣の旋風）',
        tag: 'コンボ・一掃逆転',
        color: 'border-white/10',
        tagColor: 'text-[#9aa3b2]',
        desc: '贄（墓地）を肥やして《カルコサ》や除外コンボを展開。覚醒時の最大4体一掃で一気に盤面をひっくり返します。'
      },
      {
        id: 'S1-003',
        name: 'ツァトゥグア（地底の増殖）',
        tag: '蘇生・物量展開',
        color: 'border-white/10',
        tagColor: 'text-[#9aa3b2]',
        desc: '封印が外れるたびに贄から即蘇生！《無形の落とし子》を並べて無コスト召喚へつなぐ粘り強い展開力が持ち味です。'
      }
    ];
    godEl.innerHTML = gods.map(g => `
      <div class="surface-inset rounded-lg p-3.5 border ${g.color} space-y-2">
        <div class="flex items-center gap-2.5">
          <div class="shrink-0 w-9 h-9 rounded-lg bg-black/35 border border-white/10 flex items-center justify-center">${godSigilSvg(g.id, 26)}</div>
          <div>
            <div class="font-bold text-white">${g.name}</div>
            <div class="text-[10px] font-semibold ${g.tagColor}">${g.tag}</div>
          </div>
        </div>
        <p class="text-[#c5ccd6]">${g.desc}</p>
      </div>
    `).join('');
  }

  document.getElementById('btn-rules-start-cpu')?.addEventListener('click', () => {
    document.getElementById('btn-start-cpu-quick')?.click();
  });
  document.getElementById('btn-rules-to-lobby')?.addEventListener('click', () => {
    switchTab('lobby');
  });
})();
  renderBuilder();
  loadCustomSfxFromDb();
  initGame('cpu', STARTER_DECKS[0], STARTER_DECKS[1], 'あなた', 'CPU', false, true);

  try {
    const roomParam = new URLSearchParams(window.location.search).get('room');
    if (roomParam) { document.getElementById('join-room-input').value = roomParam; showToast(`招待ルーム ${roomParam} を検出しました！`); }
  } catch (e) {}

  document.getElementById('tab-lobby').addEventListener('click', () => switchTab('lobby'));
  document.getElementById('tab-duel').addEventListener('click', () => switchTab('duel'));
  document.getElementById('tab-builder').addEventListener('click', () => switchTab('builder'));
  document.getElementById('tab-rules').addEventListener('click', () => switchTab('rules'));

  const toggleSound = () => {
    soundEnabled = !soundEnabled;
    const ic = `<i data-lucide="${soundEnabled ? 'volume-2' : 'volume-x'}" class="w-4 h-4"></i>`;
    const icSm = `<i data-lucide="${soundEnabled ? 'volume-2' : 'volume-x'}" class="w-3.5 h-3.5"></i>`;
    ['btn-sound', 'btn-sound-m'].forEach(id => { const el = document.getElementById(id); if (el) el.innerHTML = ic; });
    const sd = document.getElementById('btn-sound-duel'); if (sd) sd.innerHTML = icSm;
    lucide.createIcons(); showToast(soundEnabled ? '効果音：オン' : '効果音：オフ');
  };
  document.getElementById('btn-sound').addEventListener('click', toggleSound);
  document.getElementById('btn-sound-m')?.addEventListener('click', toggleSound);

  document.getElementById('btn-close-sheet-insp')?.addEventListener('click', () => closeSheet('sheet-inspector'));
  document.getElementById('sheet-inspector')?.addEventListener('click', (e) => { if (e.target.id === 'sheet-inspector') closeSheet('sheet-inspector'); });

  document.getElementById('btn-close-sheet-log')?.addEventListener('click', () => closeSheet('sheet-log'));
  document.getElementById('sheet-log')?.addEventListener('click', (e) => { if (e.target.id === 'sheet-log') closeSheet('sheet-log'); });
  document.getElementById('btn-share-state-m')?.addEventListener('click', () => { closeSheet('sheet-log'); document.getElementById('btn-share-state').click(); });

  document.getElementById('chat-form-m')?.addEventListener('submit', (e) => {
    e.preventDefault(); const inp = document.getElementById('chat-input-m'), txt = inp.value.trim(); if (!txt || !G) return;
    const sender = G.players[G.perspective].label; addLog(`💬 ${sender}: ${txt}`, 'accent');
    if (G.mode === 'online') sendNet({ type: 'CHAT', sender, text: txt }); inp.value = ''; renderAll();
  });

  const setBuilderMobilePane = (pane) => {
    const cat = document.getElementById('builder-catalog-pane'), deck = document.getElementById('builder-deck-pane');
    const bCat = document.getElementById('btn-bmobile-catalog'), bDeck = document.getElementById('btn-bmobile-deck');
    if (pane === 'catalog') {
      cat.classList.remove('hidden'); deck.classList.add('hidden'); deck.classList.remove('flex');
      bCat.className = 'py-1.5 rounded-md text-xs font-bold bg-[#d4b06a] text-[#090c12]';
      bDeck.className = 'py-1.5 rounded-md text-xs font-semibold text-[#9aa3b2]';
    } else {
      cat.classList.add('hidden'); deck.classList.remove('hidden'); deck.classList.add('flex');
      bDeck.className = 'py-1.5 rounded-md text-xs font-bold bg-[#d4b06a] text-[#090c12]';
      bCat.className = 'py-1.5 rounded-md text-xs font-semibold text-[#9aa3b2]';
    }
  };
  document.getElementById('btn-bmobile-catalog')?.addEventListener('click', () => setBuilderMobilePane('catalog'));
  document.getElementById('btn-bmobile-deck')?.addEventListener('click', () => setBuilderMobilePane('deck'));

  document.getElementById('btn-create-room').addEventListener('click', createOnlineRoom);
  document.getElementById('btn-copy-room-id').addEventListener('click', () => copyText(currentRoomId));
  document.getElementById('btn-copy-room-url').addEventListener('click', () => copyText(`${window.location.href.split('?')[0].split('#')[0]}?room=${encodeURIComponent(currentRoomId)}`));
  document.getElementById('btn-join-room').addEventListener('click', () => joinOnlineRoom(document.getElementById('join-room-input').value));
  document.getElementById('btn-p2p-start').addEventListener('click', startOnlineMatch);

  document.getElementById('btn-start-cpu-quick').addEventListener('click', () => {
    const myDeck = resolveDeckSpec(document.getElementById('p2p-deck').value);
    const oppDeck = resolveDeckSpec(document.getElementById('cpu-opp-deck').value);
    const myCnt = myDeck.cards.reduce((s, [, n]) => s + n, 0);
    const oppCnt = oppDeck.cards.reduce((s, [, n]) => s + n, 0);
    if (myCnt !== 50) { showToast(`使用デッキはちょうど50枚にしてください（現在${myCnt}枚）`, 'warn'); return; }
    if (oppCnt !== 50) { showToast(`CPU使用デッキはちょうど50枚にしてください（現在${oppCnt}枚）`, 'warn'); return; }
    const myName = document.getElementById('p2p-name').value.trim() || 'あなた';
    initGame('cpu', myDeck, oppDeck, myName, `CPU（${oppDeck.name || 'カスタム'}）`, false);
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
    if (G.mode === 'online') { if (netRole === 'host') startOnlineMatch(); else { sendNet({ type: 'REMATCH_REQ' }); showToast('再戦リクエストを送りました'); } }
    else if (lastMatchConfig) initGame(lastMatchConfig.mode, lastMatchConfig.p1Spec, lastMatchConfig.p2Spec, lastMatchConfig.p1Name, lastMatchConfig.p2Name, lastMatchConfig.privacyCurtain, false, getSelectedRules());
  });
  document.getElementById('btn-victory-lobby').addEventListener('click', () => { document.getElementById('modal-victory').classList.add('hidden'); switchTab('lobby'); });

  document.getElementById('btn-duel-lobby').addEventListener('click', () => { hideFloatingInspector(true); switchTab('lobby'); });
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
    if (isMyControl() && !activeBoardTarget && selectedAttackerUid !== null && opp.altar.every(x => !isGuardian(x))) {
      const au = me.altar.find(x => x.uid === selectedAttackerUid); selectedAttackerUid = null;
      if (au) { if (!G.matPlaced && !G.actedMain) G.actedMain = true; resolveAttackGod(me, au, opp); syncGameStateToPeer(); renderAll(); processModalQueue(); return; }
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
  document.getElementById('btn-close-generic').addEventListener('click', closeGenericModal);

  document.getElementById('btn-s009-revive')?.addEventListener('click', () => {
    if (!isMyControl() || activeBoardTarget) return;
    const me = G.players[G.perspective];
    if (!me.magicCircles.includes('S1-009') || me.s009UsedTurn === G.turn) return;
    const cands = [...new Set(me.grave.filter(g => ['神話生物','探索者'].includes(CARD_MAP[g].type) && g !== 'S1-052' && effectiveCost(me, g) <= me.matReady.length))];
    if (!cands.length) { showToast('コストを支払って贄から出せるユニットがいません', 'warn'); return; }
    openGenericModal(
      '[テレパシー媒体]イソグサ像：コストを支払って贄から召喚（1ターンに1度）',
      `<div class="space-y-1.5">${cands.map(cid => {
        const c = CARD_MAP[cid], cst = effectiveCost(me, cid);
        return `<button data-s009-cid="${cid}" class="w-full text-left p-2.5 rounded-lg bg-[#080b11] hover:bg-cyan-950/45 border border-white/10 hover:border-cyan-400/60 flex justify-between text-xs text-white"><span>${c.name}</span><span class="font-mono text-cyan-300">Cost ${cst} / ATK ${c.atk ?? 0}</span></button>`;
      }).join('')}</div>`,
      `<button id="btn-s009-cancel" class="px-3 py-1.5 rounded-lg bg-white/[0.06] text-xs font-bold text-[#c5ccd6]">キャンセル</button>`
    );
    document.querySelectorAll('[data-s009-cid]').forEach(btn => btn.addEventListener('click', () => {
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
  document.getElementById('btn-s070-revive').addEventListener('click', () => {
    if (!isMyControl()) return;
    const me = G.players[G.perspective]; if (!me.grave.includes('S1-070')) return;
    me.grave.splice(me.grave.indexOf('S1-070'), 1); me.exile.push('S1-070');
    const other = me.grave.filter(g => CARD_MAP[g].name.includes('無形の落とし子')); if (other.length < 2) return;
    const weak = [...other].sort((a, b) => (CARD_MAP[a].atk || 0) - (CARD_MAP[b].atk || 0))[0];
    me.grave.splice(me.grave.indexOf(weak), 1); me.exile.push(weak);
    const strong = [...me.grave.filter(g => CARD_MAP[g].name.includes('無形の落とし子'))].sort((a, b) => (CARD_MAP[b].atk || 0) - (CARD_MAP[a].atk || 0))[0];
    me.grave.splice(me.grave.indexOf(strong), 1); summonUnit(me, strong, true); syncGameStateToPeer(); renderAll();
  });

  document.getElementById('chat-form').addEventListener('submit', (e) => {
    e.preventDefault(); const inp = document.getElementById('chat-input'), txt = inp.value.trim(); if (!txt || !G) return;
    const sender = G.players[G.perspective].label; addLog(`💬 ${sender}: ${txt}`, 'accent');
    if (G.mode === 'online') sendNet({ type: 'CHAT', sender, text: txt }); inp.value = ''; renderAll();
  });

  document.getElementById('btn-share-state').addEventListener('click', () => {
    const code = btoa(unescape(encodeURIComponent(JSON.stringify(G))));
    openGenericModal('盤面スナップショット共有', `<p class="text-[#c5ccd6]">コードをコピーして友人に送るか、貼り付けて盤面を復元できます。</p><textarea id="share-state-ta" rows="5" class="w-full bg-[#111419] border border-[#3b4352] rounded-lg p-2 font-mono text-[10px] text-[#6fb0eb]">${code}</textarea>`,
      `<button id="btn-copy-state" class="px-3 py-1.5 rounded-lg bg-[#7a2433] hover:bg-[#932d3f] border border-[#b84456]/45 text-xs font-bold text-[#f3e6d6]">コピー</button><button id="btn-load-state" class="px-3 py-1.5 rounded-lg bg-[#285947] hover:bg-[#326e58] border border-[#36b38f]/45 text-xs font-bold text-[#f3e6d6]">復元</button>`);
    document.getElementById('btn-copy-state').addEventListener('click', () => copyText(document.getElementById('share-state-ta').value));
    document.getElementById('btn-load-state').addEventListener('click', () => { try { G = JSON.parse(decodeURIComponent(escape(atob(document.getElementById('share-state-ta').value.trim())))); closeGenericModal(); renderAll(); showToast('盤面を復元しました！'); } catch (e) { showToast('コードが不正です', 'danger'); } });
  });

  ['db-search', 'db-type', 'db-cost'].forEach(id => document.getElementById(id).addEventListener('input', renderBuilder));
  document.getElementById('builder-god-select').addEventListener('change', (e) => { customDeck.god_id = e.target.value; saveCustomDeck(); renderBuilder(); });
  document.querySelectorAll('.btn-load-starter').forEach(b => b.addEventListener('click', () => {
    const st = STARTER_DECKS[Number(b.dataset.loadStarter)]; customDeck.god_id = st.god_id; customDeck.cards = st.cards.map(x => [...x]); saveCustomDeck(); renderBuilder(); showToast(`${st.name} を読み込みました`);
  }));
  document.getElementById('btn-save-deck')?.addEventListener('click', saveCurrentDeckToSlot);
  document.getElementById('builder-deck-name')?.addEventListener('input', (e) => { customDeck.name = e.target.value; saveCustomDeck(); });
  document.getElementById('btn-clear-deck').addEventListener('click', () => { customDeck.cards = []; saveCustomDeck(); renderBuilder(); });
  document.getElementById('btn-export-deck').addEventListener('click', () => copyText(btoa(unescape(encodeURIComponent(JSON.stringify(customDeck))))));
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
  document.getElementById('btn-reset-all-sfx').addEventListener('click', clearAllCustomSfx);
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
  document.getElementById('btn-reset-rules').addEventListener('click', () => {
    document.getElementById('rule-draw-count').value = '2';
    document.getElementById('rule-init-hand').value = '5';
    document.getElementById('rule-t1-draw').value = '0';
    document.getElementById('rule-auto-mana').value = '0';
    showToast('ルール設定を公式v1.3に戻しました');
  });

  document.getElementById('btn-builder-play-cpu').addEventListener('click', () => {
    const total = customDeck.cards.reduce((s, [, n]) => s + n, 0);
    if (total !== 50) { showToast(`デッキはちょうど50枚にしてください（現在${total}枚）`, 'warn'); return; }
    const oppVal = document.getElementById('builder-cpu-opp-deck')?.value || document.getElementById('cpu-opp-deck').value;
    const oppDeck = resolveDeckSpec(oppVal);
    const oppCnt = oppDeck.cards.reduce((s, [, n]) => s + n, 0);
    if (oppCnt !== 50) { showToast(`CPU使用デッキはちょうど50枚にしてください（現在${oppCnt}枚）`, 'warn'); return; }
    saveCustomDeck();
    populateDeckSelects('custom', oppVal);
    const myName = document.getElementById('p2p-name').value.trim() || 'あなた';
    initGame('cpu', customDeck, oppDeck, myName, `CPU（${oppDeck.name || 'カスタム'}）`, false);
    switchTab('duel');
    showToast(`カスタムデッキ vs ${oppDeck.name || 'CPU'} で練習戦を開始しました！`);
  });
  document.getElementById('btn-builder-play-online').addEventListener('click', () => {
    const total = customDeck.cards.reduce((s, [, n]) => s + n, 0);
    if (total !== 50) { showToast(`デッキはちょうど50枚にしてください（現在${total}枚）`, 'warn'); return; }
    saveCustomDeck();
    populateDeckSelects('custom');
    switchTab('lobby');
    showToast('カスタムデッキを使用デッキにセットしました！そのままルーム作成・参加できます');
  });
});

document.addEventListener('keydown', (e) => {
  if (document.getElementById('view-duel').classList.contains('hidden')) return;
  if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) return;
  if (!G || !isMyControl()) return;
  if (e.key === 'Escape') { selectedHandIdx = null; selectedAttackerUid = null; hideFloatingInspector(true); renderAll(); }
  else if (e.key === ' ' && !G.matPlaced && !G.actedMain) { e.preventDefault(); G.matPlaced = true; syncGameStateToPeer(); renderAll(); }
  else if (e.key.toLowerCase() === 'e') { endTurn(); }
});
</script>
</body>
</html>
'''

out_html = html_template.replace("__CARDS_JSON__", cards_json).replace("__STARTERS_JSON__", starters_json)
out_path = ROOT / "index.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(out_html)

print(f"Generated {out_path} ({len(out_html):,} bytes, illustration-free geometric tabletop UI)")
