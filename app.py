import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Mundo Aberto de Blocos 3D",
    page_icon="🧱",
    layout="wide",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 0.5rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧱 Mundo Aberto de Blocos 3D")
st.caption(
    "Clique para travar o mouse (ou mova sobre a tela) | WASD/Setas: andar/nadar | Espaço: pular/subir | "
    "1-9/Scroll: trocar item | 0 ou X: desequipar | E: inventário/craft | Botão direito na Bancada: 3x3"
)

GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
    body {
      background: #0f172a;
      color: #f8fafc;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      overflow: hidden;
    }
    #game-container {
      position: relative;
      width: 100%;
      height: 650px;
      border-radius: 12px;
      overflow: hidden;
      border: 2px solid #1e293b;
    }
    #underwater-tint {
      position: absolute;
      inset: 0;
      background: rgba(2, 132, 199, 0.28);
      box-shadow: inset 0 0 80px rgba(3, 105, 161, 0.65);
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.18s ease;
      z-index: 6;
    }
    #underwater-tint.active { opacity: 1; }
    #crosshair {
      position: absolute;
      top: 50%;
      left: 50%;
      width: 18px;
      height: 18px;
      transform: translate(-50%, -50%);
      pointer-events: none;
      z-index: 10;
    }
    #crosshair::before, #crosshair::after {
      content: "";
      position: absolute;
      background: rgba(255, 255, 255, 0.95);
      box-shadow: 0 0 3px rgba(0, 0, 0, 0.9);
    }
    #crosshair::before { top: 8px; left: 0; width: 18px; height: 2px; }
    #crosshair::after { left: 8px; top: 0; width: 2px; height: 18px; }
    #hud {
      position: absolute;
      top: 14px;
      left: 14px;
      background: rgba(15, 23, 42, 0.82);
      border: 1px solid rgba(148, 163, 184, 0.25);
      padding: 10px 14px;
      border-radius: 10px;
      font-size: 13px;
      line-height: 1.55;
      z-index: 10;
      pointer-events: none;
    }
    #open-settings-btn {
      position: absolute;
      top: 14px;
      right: 14px;
      background: rgba(15, 23, 42, 0.88);
      border: 1px solid rgba(148, 163, 184, 0.35);
      color: #f8fafc;
      padding: 8px 13px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
      z-index: 20;
      transition: border-color 0.12s ease, background 0.12s ease, transform 0.1s ease;
    }
    #open-settings-btn:hover {
      border-color: #4ade80;
      background: rgba(30, 41, 59, 0.95);
      transform: translateY(-1px);
    }
    #status-banner {
      position: absolute;
      bottom: 148px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(15, 23, 42, 0.9);
      border: 1px solid rgba(250, 204, 21, 0.5);
      color: #fde047;
      padding: 7px 16px;
      border-radius: 999px;
      font-size: 13px;
      z-index: 10;
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.2s ease;
      white-space: nowrap;
    }
    #status-banner.show { opacity: 1; }
    #break-bar-wrap {
      position: absolute;
      top: calc(50% + 20px);
      left: 50%;
      transform: translateX(-50%);
      width: 74px;
      height: 6px;
      background: rgba(0, 0, 0, 0.6);
      border-radius: 4px;
      overflow: hidden;
      display: none;
      z-index: 10;
      pointer-events: none;
    }
    #break-bar {
      width: 0%;
      height: 100%;
      background: #4ade80;
    }
    #bottom-ui {
      position: absolute;
      bottom: 14px;
      left: 50%;
      transform: translateX(-50%);
      display: flex;
      flex-direction: column;
      align-items: stretch;
      gap: 4px;
      z-index: 15;
    }
    #oxygen-wrap {
      display: none;
      align-items: center;
      gap: 8px;
      background: rgba(15, 23, 42, 0.88);
      border: 1px solid rgba(56, 189, 248, 0.55);
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 700;
      color: #7dd3fc;
      margin-bottom: 2px;
    }
    #oxygen-wrap.active { display: flex; }
    #oxygen-track {
      flex: 1;
      height: 7px;
      background: rgba(15, 23, 42, 0.95);
      border-radius: 4px;
      overflow: hidden;
      border: 1px solid rgba(148, 163, 184, 0.25);
    }
    #oxygen-fill {
      width: 100%;
      height: 100%;
      background: linear-gradient(90deg, #0284c7, #38bdf8);
      transition: width 0.1s linear;
    }
    #vitals-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 0 2px;
      pointer-events: none;
    }
    .vital-bar {
      display: flex;
      align-items: center;
      gap: 2px;
    }
    .pixel-icon {
      width: 18px;
      height: 18px;
      image-rendering: pixelated;
      display: block;
    }
    #xp-bar-outer {
      width: 100%;
      height: 10px;
      background: #1b2418;
      border: 2px solid #090d0a;
      box-shadow: inset 0 0 0 1px #3a4a33;
      position: relative;
      overflow: hidden;
    }
    #xp-bar-inner {
      width: 28%;
      height: 100%;
      background: repeating-linear-gradient(
        90deg,
        #65c41a 0px,
        #65c41a 10px,
        #52a812 10px,
        #52a812 12px
      );
      border-top: 2px solid #9be845;
      transition: width 0.2s ease;
    }
    #hotbar-wrap {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    #hotbar {
      display: flex;
      gap: 0;
      background: #7c7c7c;
      border: 3px solid #141414;
      box-shadow: inset 2px 2px 0 #a8a8a8, inset -2px -2px 0 #4d4d4d, 0 8px 24px rgba(0, 0, 0, 0.55);
    }
    #open-inv-btn {
      height: 58px;
      padding: 0 12px;
      border-radius: 6px;
      border: 2px solid #475569;
      background: rgba(15, 23, 42, 0.92);
      color: #f8fafc;
      font-size: 11px;
      font-weight: 700;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 2px;
      cursor: pointer;
      box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
      transition: transform 0.1s ease, border-color 0.12s ease, background 0.12s ease;
    }
    #open-inv-btn:hover {
      border-color: #4ade80;
      background: rgba(30, 41, 59, 0.96);
      transform: translateY(-2px);
    }
    .slot {
      position: relative;
      width: 52px;
      height: 52px;
      background: #8b8b8b;
      border-top: 3px solid #373737;
      border-left: 3px solid #373737;
      border-right: 3px solid #c6c6c6;
      border-bottom: 3px solid #c6c6c6;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: transform 0.08s ease;
    }
    .slot:hover { filter: brightness(1.06); }
    .slot.active {
      z-index: 2;
      transform: scale(1.05);
      background: #9e9e9e;
      border: 3px solid #ffffff;
      box-shadow: inset 0 0 0 2px #d4d4d4, 0 0 10px rgba(255, 255, 255, 0.45);
    }
    .slot-key {
      position: absolute;
      top: 2px;
      left: 4px;
      font-size: 9px;
      font-weight: 800;
      color: #e2e8f0;
      text-shadow: 1px 1px 0 #1e1e1e;
    }
    .slot-count {
      position: absolute;
      bottom: 2px;
      right: 4px;
      font-size: 10px;
      font-weight: 900;
      color: #ffffff;
      text-shadow: 1px 1px 0 #111827;
    }
    .slot-swatch {
      width: 22px;
      height: 22px;
      border-radius: 2px;
      border: 1px solid rgba(15, 23, 42, 0.65);
      box-shadow: inset 1px 1px 0 rgba(255, 255, 255, 0.4);
      margin-top: 2px;
    }
    .slot-name {
      font-size: 8px;
      color: #ffffff;
      text-shadow: 1px 1px 0 #1e293b;
      margin-top: 1px;
      font-weight: 700;
      text-align: center;
      max-width: 48px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    #inventory-overlay, #settings-overlay {
      position: absolute;
      inset: 0;
      background: rgba(9, 13, 22, 0.76);
      backdrop-filter: blur(3px);
      display: none;
      align-items: center;
      justify-content: center;
      z-index: 30;
    }
    #inventory-overlay.open, #settings-overlay.open { display: flex; }
    #death-overlay {
      position: absolute;
      inset: 0;
      background: rgba(127, 29, 29, 0.68);
      backdrop-filter: blur(4px);
      display: none;
      align-items: center;
      justify-content: center;
      z-index: 40;
    }
    #death-overlay.open { display: flex; }
    #death-panel {
      background: rgba(15, 23, 42, 0.94);
      border: 2px solid #ef4444;
      border-radius: 16px;
      padding: 28px 34px;
      text-align: center;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.75);
      max-width: 92%;
    }
    #death-panel h2 {
      font-size: 32px;
      color: #f87171;
      margin-bottom: 8px;
    }
    #death-panel p {
      font-size: 14px;
      color: #cbd5e1;
      margin-bottom: 22px;
    }
    #revive-btn {
      background: #22c55e;
      color: #052e16;
      border: none;
      border-radius: 10px;
      padding: 12px 26px;
      font-size: 16px;
      font-weight: 800;
      cursor: pointer;
      transition: transform 0.12s ease, background 0.12s ease;
    }
    #revive-btn:hover {
      background: #4ade80;
      transform: translateY(-2px);
    }
    #inventory-panel {
      background: #1e293b;
      border: 2px solid #64748b;
      border-radius: 14px;
      padding: 16px 18px;
      width: 630px;
      max-width: 96%;
      max-height: 93%;
      overflow-y: auto;
      box-shadow: 0 16px 40px rgba(0, 0, 0, 0.6);
    }
    #settings-panel {
      background: #1e293b;
      border: 2px solid #64748b;
      border-radius: 14px;
      padding: 18px 20px;
      width: 450px;
      max-width: 94%;
      max-height: 92%;
      overflow-y: auto;
      box-shadow: 0 16px 40px rgba(0, 0, 0, 0.6);
    }
    .modal-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
    }
    .modal-header h3 { font-size: 16px; color: #f8fafc; }
    .close-modal-btn {
      background: #334155;
      color: #f8fafc;
      border: none;
      border-radius: 6px;
      padding: 5px 10px;
      cursor: pointer;
      font-weight: 700;
    }
    .setting-row {
      background: #0f172a;
      border: 1px solid #334155;
      border-radius: 10px;
      padding: 10px 13px;
      margin-bottom: 9px;
    }
    .setting-label-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 12px;
      font-weight: 700;
      margin-bottom: 6px;
      color: #e2e8f0;
    }
    .setting-value {
      color: #4ade80;
      font-weight: 800;
    }
    .btn-group-3 {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 7px;
    }
    .opt-btn {
      padding: 6px 8px;
      border-radius: 7px;
      border: 1px solid #475569;
      background: #1e293b;
      color: #e2e8f0;
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
    }
    .opt-btn.active {
      border-color: #4ade80;
      background: rgba(34, 197, 94, 0.22);
      color: #4ade80;
    }
    input[type="range"] {
      width: 100%;
      accent-color: #4ade80;
      cursor: pointer;
    }
    .settings-footer-btns {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-top: 8px;
    }
    #craft-top-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: #0f172a;
      border: 1px solid #334155;
      border-radius: 10px;
      padding: 12px;
      margin-bottom: 10px;
    }
    .craft-section-title {
      font-size: 11px;
      font-weight: 700;
      color: #cbd5e1;
      margin-bottom: 6px;
    }
    #craft-grid {
      display: grid;
      grid-template-columns: repeat(2, 44px);
      gap: 5px;
    }
    #craft-grid.grid-3x3 {
      grid-template-columns: repeat(3, 42px);
      gap: 4px;
    }
    .craft-cell {
      width: 44px;
      height: 44px;
      border-radius: 6px;
      background: #1e293b;
      border: 2px solid #475569;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-size: 9px;
      color: #e2e8f0;
    }
    #craft-grid.grid-3x3 .craft-cell {
      width: 42px;
      height: 42px;
    }
    .craft-cell:hover { border-color: #facc15; }
    .craft-arrow {
      font-size: 20px;
      color: #94a3b8;
      font-weight: 800;
    }
    #craft-result-slot {
      width: 68px;
      height: 68px;
      border-radius: 8px;
      background: #1e293b;
      border: 2px solid #4ade80;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 2px;
      cursor: pointer;
      font-size: 10px;
      font-weight: 700;
      text-align: center;
      padding: 4px;
    }
    #craft-result-slot.disabled {
      border-color: #334155;
      opacity: 0.55;
      cursor: not-allowed;
    }
    #craft-actions {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .mini-action-btn {
      background: #334155;
      color: #f8fafc;
      border: 1px solid #475569;
      border-radius: 6px;
      padding: 6px 9px;
      font-size: 11px;
      font-weight: 700;
      cursor: pointer;
    }
    .mini-action-btn:hover { border-color: #4ade80; }
    #quick-recipes {
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
      margin-bottom: 10px;
    }
    .recipe-chip {
      background: #0f172a;
      border: 1px solid #475569;
      color: #e2e8f0;
      border-radius: 999px;
      padding: 4px 9px;
      font-size: 10px;
      font-weight: 700;
      cursor: pointer;
    }
    .recipe-chip:hover { border-color: #4ade80; color: #4ade80; }
    #unequip-btn {
      width: 100%;
      margin-bottom: 10px;
      padding: 7px 10px;
      border-radius: 8px;
      border: 1px solid #64748b;
      background: #0f172a;
      color: #f8fafc;
      font-weight: 700;
      font-size: 12px;
      cursor: pointer;
    }
    #unequip-btn:hover {
      border-color: #facc15;
      color: #fde047;
    }
    #inventory-grid {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 8px;
    }
    .inv-item {
      background: #0f172a;
      border: 2px solid #334155;
      border-radius: 8px;
      padding: 8px 4px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 3px;
      cursor: pointer;
    }
    .inv-item:hover { border-color: #4ade80; }
    .inv-item.active { border-color: #4ade80; background: rgba(34, 197, 94, 0.16); }
    .inv-hint {
      margin-top: 10px;
      font-size: 11px;
      color: #94a3b8;
      text-align: center;
    }
  </style>
</head>
<body>
  <div id="game-container">
    <div id="underwater-tint"></div>
    <div id="crosshair"></div>
    <div id="break-bar-wrap"><div id="break-bar"></div></div>
    <div id="hud">
      <div><strong>Alvo:</strong> <span id="target-label">Nenhum</span></div>
      <div><strong>Na mão:</strong> <span id="active-item-label">Terra</span></div>
      <div><strong>Estado:</strong> <span id="swim-state-label">Em terra</span></div>
      <div><strong>Horário:</strong> <span id="time-of-day-label">☀️ Dia</span></div>
      <div><strong>Bancada/Inv:</strong> botão <strong>🎒</strong> ou tecla <strong>E</strong></div>
    </div>
    <button id="open-settings-btn" type="button">⚙️ Config</button>
    <div id="status-banner"></div>

    <div id="bottom-ui">
      <div id="oxygen-wrap">
        <span>💧 Oxigênio</span>
        <div id="oxygen-track"><div id="oxygen-fill"></div></div>
        <span id="oxygen-pct">100%</span>
      </div>
      <div id="vitals-row">
        <div id="hearts-bar" class="vital-bar" title="Vida (10 corações)"></div>
        <div id="hunger-bar" class="vital-bar" title="Fome"></div>
      </div>
      <div id="xp-bar-outer" title="Barra de progresso">
        <div id="xp-bar-inner"></div>
      </div>
      <div id="hotbar-wrap">
        <div id="hotbar"></div>
        <button id="open-inv-btn" type="button" title="Abrir Inventário e Craft (E)">
          <span style="font-size:18px;">🎒</span>
          <span>Inv</span>
        </button>
      </div>
    </div>

    <div id="death-overlay">
      <div id="death-panel">
        <h2>💀 Você morreu!</h2>
        <p>Seus corações zeraram. Ao reviver, você voltará ao início sem os itens do inventário.</p>
        <button id="revive-btn" type="button">Reviver</button>
      </div>
    </div>

    <div id="settings-overlay">
      <div id="settings-panel">
        <div class="modal-header">
          <h3>⚙️ Configurações do Jogo</h3>
          <button id="close-settings-btn" class="close-modal-btn" type="button">Fechar</button>
        </div>

        <div class="setting-row">
          <div class="setting-label-row">
            <span>Ciclo de Dia e Noite</span>
            <span id="daymode-label" class="setting-value">Ciclo</span>
          </div>
          <div class="btn-group-3">
            <button class="opt-btn active" type="button" data-daymode="cycle">Ciclo</button>
            <button class="opt-btn" type="button" data-daymode="day">Dia</button>
            <button class="opt-btn" type="button" data-daymode="night">Noite</button>
          </div>
        </div>

        <div class="setting-row">
          <div class="setting-label-row">
            <span>Velocidade do Ciclo</span>
            <span id="cyclespeed-label" class="setting-value">1.0x</span>
          </div>
          <input id="cyclespeed-slider" type="range" min="0.2" max="4.0" step="0.1" value="1.0" />
        </div>

        <div class="setting-row">
          <div class="setting-label-row">
            <span>Qualidade Gráfica</span>
            <span id="quality-label" class="setting-value">Média</span>
          </div>
          <div class="btn-group-3">
            <button class="opt-btn" type="button" data-q="low">Baixa</button>
            <button class="opt-btn active" type="button" data-q="medium">Média</button>
            <button class="opt-btn" type="button" data-q="high">Alta</button>
          </div>
        </div>

        <div class="setting-row">
          <div class="setting-label-row">
            <span>Sensibilidade do Mouse</span>
            <span id="sens-label" class="setting-value">1.0x</span>
          </div>
          <input id="sens-slider" type="range" min="0.3" max="3.0" step="0.1" value="1.0" />
        </div>

        <div class="setting-row">
          <div class="setting-label-row">
            <span>Campo de Visão (FOV)</span>
            <span id="fov-label" class="setting-value">75°</span>
          </div>
          <input id="fov-slider" type="range" min="60" max="100" step="1" value="75" />
        </div>

        <div class="settings-footer-btns">
          <button id="respawn-btn" class="mini-action-btn" type="button">📍 Voltar ao Spawn</button>
          <button id="reset-settings-btn" class="mini-action-btn" type="button">↺ Restaurar Padrão</button>
        </div>
      </div>
    </div>

    <div id="inventory-overlay">
      <div id="inventory-panel">
        <div class="modal-header">
          <h3 id="craft-modal-title">🎒 Inventário & Construção (2x2)</h3>
          <button id="close-inv-btn" class="close-modal-btn" type="button">Fechar (E)</button>
        </div>

        <div id="craft-top-row">
          <div>
            <div id="craft-grid-title" class="craft-section-title">Grade 2x2 (clique para colocar/tirar)</div>
            <div id="craft-grid"></div>
          </div>
          <div class="craft-arrow">➔</div>
          <div>
            <div class="craft-section-title">Resultado</div>
            <div id="craft-result-slot" class="disabled">
              <span id="craft-result-icon" style="font-size:20px;">—</span>
              <span id="craft-result-label">Vazio</span>
            </div>
          </div>
          <div id="craft-actions">
            <button id="toggle-table-grid-btn" class="mini-action-btn" type="button">Alternar 2x2 / 3x3</button>
            <button id="clear-craft-btn" class="mini-action-btn" type="button">Limpar Grade</button>
          </div>
        </div>

        <div id="quick-recipes">
          <button class="recipe-chip" type="button" data-recipe="planks">+ Tábuas (1 Madeira)</button>
          <button class="recipe-chip" type="button" data-recipe="stick">+ Gravetos (2 Tábuas)</button>
          <button class="recipe-chip" type="button" data-recipe="crafting_table">+ Bancada (4 Tábuas)</button>
          <button class="recipe-chip" type="button" data-recipe="wood_pickaxe">+ Picareta Madeira</button>
          <button class="recipe-chip" type="button" data-recipe="stone_pickaxe">+ Picareta Pedra</button>
          <button class="recipe-chip" type="button" data-recipe="iron_pickaxe">+ Picareta Ferro</button>
          <button class="recipe-chip" type="button" data-recipe="wood_axe">+ Machado Madeira</button>
          <button class="recipe-chip" type="button" data-recipe="stone_axe">+ Machado Pedra</button>
          <button class="recipe-chip" type="button" data-recipe="iron_axe">+ Machado Ferro</button>
          <button class="recipe-chip" type="button" data-recipe="wood_shovel">+ Pá Madeira</button>
          <button class="recipe-chip" type="button" data-recipe="stone_shovel">+ Pá Pedra</button>
          <button class="recipe-chip" type="button" data-recipe="iron_shovel">+ Pá Ferro</button>
        </div>

        <button id="unequip-btn" type="button">✋ Mão Vazia (Desequipar item — tecla 0 / X)</button>
        <div id="inventory-grid"></div>
        <div class="inv-hint">Coloque a Bancada no mundo e clique com o botão direito nela para abrir a grade 3x3!</div>
      </div>
    </div>
  </div>

  <script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
  <script>
    const container = document.getElementById("game-container");
    const underwaterTint = document.getElementById("underwater-tint");
    const targetLabel = document.getElementById("target-label");
    const activeItemLabel = document.getElementById("active-item-label");
    const swimStateLabel = document.getElementById("swim-state-label");
    const timeOfDayLabel = document.getElementById("time-of-day-label");
    const statusBanner = document.getElementById("status-banner");
    const breakBarWrap = document.getElementById("break-bar-wrap");
    const breakBar = document.getElementById("break-bar");
    const oxygenWrap = document.getElementById("oxygen-wrap");
    const oxygenFill = document.getElementById("oxygen-fill");
    const oxygenPct = document.getElementById("oxygen-pct");
    const hotbarEl = document.getElementById("hotbar");
    const heartsBar = document.getElementById("hearts-bar");
    const hungerBar = document.getElementById("hunger-bar");
    const xpBarInner = document.getElementById("xp-bar-inner");
    const openInvBtn = document.getElementById("open-inv-btn");
    const openSettingsBtn = document.getElementById("open-settings-btn");
    const settingsOverlay = document.getElementById("settings-overlay");
    const closeSettingsBtn = document.getElementById("close-settings-btn");
    const daymodeLabel = document.getElementById("daymode-label");
    const cyclespeedSlider = document.getElementById("cyclespeed-slider");
    const cyclespeedLabel = document.getElementById("cyclespeed-label");
    const qualityLabel = document.getElementById("quality-label");
    const sensSlider = document.getElementById("sens-slider");
    const sensLabel = document.getElementById("sens-label");
    const fovSlider = document.getElementById("fov-slider");
    const fovLabel = document.getElementById("fov-label");
    const respawnBtn = document.getElementById("respawn-btn");
    const resetSettingsBtn = document.getElementById("reset-settings-btn");
    const unequipBtn = document.getElementById("unequip-btn");
    const toggleTableGridBtn = document.getElementById("toggle-table-grid-btn");
    const clearCraftBtn = document.getElementById("clear-craft-btn");
    const craftModalTitle = document.getElementById("craft-modal-title");
    const craftGridTitle = document.getElementById("craft-grid-title");
    const craftGridEl = document.getElementById("craft-grid");
    const craftResultSlot = document.getElementById("craft-result-slot");
    const craftResultIcon = document.getElementById("craft-result-icon");
    const craftResultLabel = document.getElementById("craft-result-label");
    const inventoryOverlay = document.getElementById("inventory-overlay");
    const inventoryGrid = document.getElementById("inventory-grid");
    const closeInvBtn = document.getElementById("close-inv-btn");
    const deathOverlay = document.getElementById("death-overlay");
    const reviveBtn = document.getElementById("revive-btn");

    let health = 20;
    let hunger = 20;
    let hungerDrainAccum = 0;
    let xpProgress = 0.28;
    let isDead = false;

    const MAX_OXYGEN = 100;
    let oxygen = MAX_OXYGEN;
    let drownDamageAccum = 0;

    function makeHeartCanvas(state) {
      const c = document.createElement("canvas");
      c.width = 9;
      c.height = 9;
      c.className = "pixel-icon";
      const ctx = c.getContext("2d");

      const shape = [
        "011001100",
        "111111110",
        "111111110",
        "111111110",
        "011111100",
        "001111000",
        "000110000",
        "000000000"
      ];

      ctx.fillStyle = "#111827";
      for (let y = 0; y < shape.length; y++) {
        for (let x = 0; x < 8; x++) {
          if (shape[y][x] === "1") ctx.fillRect(x, y, 1, 1);
        }
      }

      for (let y = 1; y < 6; y++) {
        for (let x = 1; x < 7; x++) {
          if (shape[y][x] !== "1") continue;
          const isInner = (
            shape[y - 1]?.[x] === "1" &&
            shape[y + 1]?.[x] === "1" &&
            shape[y][x - 1] === "1" &&
            shape[y][x + 1] === "1"
          );
          if (!isInner) continue;
          if (state === "full" || (state === "half" && x <= 3)) {
            ctx.fillStyle = (x === 2 && y === 2) ? "#fca5a5" : "#ef4444";
          } else {
            ctx.fillStyle = "#334155";
          }
          ctx.fillRect(x, y, 1, 1);
        }
      }
      return c;
    }

    function makeHungerCanvas(state) {
      const c = document.createElement("canvas");
      c.width = 9;
      c.height = 9;
      c.className = "pixel-icon";
      const ctx = c.getContext("2d");

      const map = [
        "000011100",
        "000122210",
        "001223210",
        "001222100",
        "014111000",
        "154100000",
        "111000000",
        "000000000"
      ];

      for (let y = 0; y < map.length; y++) {
        for (let x = 0; x < 8; x++) {
          const v = map[y][x];
          if (v === "0") continue;
          if (v === "1") {
            ctx.fillStyle = "#111827";
          } else if (v === "2" || v === "3") {
            if (state === "full" || (state === "half" && y >= 2 && x <= 5)) {
              ctx.fillStyle = v === "3" ? "#fbbf24" : "#b45309";
            } else {
              ctx.fillStyle = "#334155";
            }
          } else {
            ctx.fillStyle = (state === "empty") ? "#475569" : (v === "5" ? "#f8fafc" : "#cbd5e1");
          }
          ctx.fillRect(x, y, 1, 1);
        }
      }
      return c;
    }

    function renderVitals() {
      heartsBar.innerHTML = "";
      for (let i = 0; i < 10; i++) {
        const val = health - i * 2;
        const st = val >= 2 ? "full" : val === 1 ? "half" : "empty";
        heartsBar.appendChild(makeHeartCanvas(st));
      }
      hungerBar.innerHTML = "";
      for (let i = 0; i < 10; i++) {
        const val = hunger - i * 2;
        const st = val >= 2 ? "full" : val === 1 ? "half" : "empty";
        hungerBar.appendChild(makeHungerCanvas(st));
      }
      xpBarInner.style.width = `${Math.max(0, Math.min(100, xpProgress * 100))}%`;
    }

    function updateOxygenUI(submerged) {
      const pct = Math.max(0, Math.min(100, Math.round((oxygen / MAX_OXYGEN) * 100)));
      oxygenFill.style.width = `${pct}%`;
      oxygenPct.textContent = `${pct}%`;
      const showOxy = submerged || oxygen < MAX_OXYGEN;
      oxygenWrap.classList.toggle("active", showOxy);
      underwaterTint.classList.toggle("active", submerged);
    }

    function clearBreakingState() {
      leftMouseDown = false;
      breakingBlock = null;
      breakingGrassKey = null;
      breakProgress = 0;
      breakBarWrap.style.display = "none";
    }

    function triggerDeath() {
      if (isDead) return;
      isDead = true;
      health = 0;
      renderVitals();
      clearBreakingState();
      if (inventoryOpen) toggleInventory(false);
      if (settingsOpen) toggleSettings(false);
      if (document.pointerLockElement) document.exitPointerLock?.();
      deathOverlay.classList.add("open");
    }

    function clearInventoryCompletely() {
      for (const key of Object.keys(inventory)) {
        inventory[key] = 0;
      }
      craftGrid = new Array(use3x3Grid ? 9 : 4).fill(null);
      hotbarIds = [null, null, null, null, null, null, null, null, null];
      selectedSlot = -1;
    }

    function revivePlayer() {
      isDead = false;
      deathOverlay.classList.remove("open");
      clearInventoryCompletely();
      health = 20;
      hunger = 20;
      hungerDrainAccum = 0;
      xpProgress = 0.0;
      oxygen = MAX_OXYGEN;
      drownDamageAccum = 0;
      velY = 0;
      grounded = false;
      camera.position.set(startX, terrainHeight(startX, startZ) + 0.5 + EYE_OFFSET, startZ);
      yaw = 0;
      pitch = -0.04;
      applyCameraRotation();
      renderVitals();
      updateOxygenUI(false);
      renderCraftGrid();
      renderHotbar();
      renderInventory();
      showStatus("Você reviveu no início sem itens!");
    }

    reviveBtn.addEventListener("click", revivePlayer);

    renderVitals();
    updateOxygenUI(false);

    const ITEM_CATALOG = [
      { id: "dirt", label: "Terra", color: "#7c4e2d", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "wood", label: "Madeira", color: "#92400e", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "leaves", label: "Folhas", color: "#15803d", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "tall_grass", label: "Grama Alta", color: "#65c43a", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "stone", label: "Pedra", color: "#64748b", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "grass", label: "Grama", color: "#62bd35", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "coal_ore", label: "Min. Carvão", color: "#334155", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "iron_ore", label: "Min. Ferro", color: "#d6b49c", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "crafting_table", label: "Bancada", color: "#c26d1f", placeable: true, interactiveKind: "crafting_table", toolType: null, miningMult: 1 },
      { id: "chest", label: "Baú", color: "#d97706", placeable: true, interactiveKind: "chest", toolType: null, miningMult: 1 },
      { id: "lever", label: "Alavanca", color: "#ef4444", placeable: true, interactiveKind: "lever", toolType: null, miningMult: 1 },
      { id: "planks", label: "Tábuas", color: "#b45309", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "stick", label: "Graveto", color: "#a16207", placeable: false, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "wood_pickaxe", label: "Pic. Madeira", color: "#92400e", placeable: false, interactiveKind: null, toolType: "pickaxe", miningMult: 2.2 },
      { id: "stone_pickaxe", label: "Pic. Pedra", color: "#94a3b8", placeable: false, interactiveKind: null, toolType: "pickaxe", miningMult: 3.4 },
      { id: "iron_pickaxe", label: "Pic. Ferro", color: "#e2e8f0", placeable: false, interactiveKind: null, toolType: "pickaxe", miningMult: 4.8 },
      { id: "wood_axe", label: "Mach. Madeira", color: "#78350f", placeable: false, interactiveKind: null, toolType: "axe", miningMult: 2.3 },
      { id: "stone_axe", label: "Mach. Pedra", color: "#64748b", placeable: false, interactiveKind: null, toolType: "axe", miningMult: 3.5 },
      { id: "iron_axe", label: "Mach. Ferro", color: "#cbd5e1", placeable: false, interactiveKind: null, toolType: "axe", miningMult: 5.0 },
      { id: "wood_shovel", label: "Pá Madeira", color: "#a16207", placeable: false, interactiveKind: null, toolType: "shovel", miningMult: 2.4 },
      { id: "stone_shovel", label: "Pá Pedra", color: "#94a3b8", placeable: false, interactiveKind: null, toolType: "shovel", miningMult: 3.6 },
      { id: "iron_shovel", label: "Pá Ferro", color: "#f1f5f9", placeable: false, interactiveKind: null, toolType: "shovel", miningMult: 5.0 }
    ];

    const inventory = {
      dirt: 24,
      wood: 12,
      leaves: 16,
      tall_grass: 8,
      stone: 12,
      grass: 16,
      coal_ore: 0,
      iron_ore: 0,
      crafting_table: 2,
      chest: 2,
      lever: 2,
      planks: 0,
      stick: 0,
      wood_pickaxe: 0,
      stone_pickaxe: 0,
      iron_pickaxe: 0,
      wood_axe: 0,
      stone_axe: 0,
      iron_axe: 0,
      wood_shovel: 0,
      stone_shovel: 0,
      iron_shovel: 0
    };

    let hotbarIds = ["dirt", "wood", "stone", "crafting_table", "chest", "lever", null, null, null];
    let selectedSlot = 0;
    let inventoryOpen = false;
    let settingsOpen = false;
    let use3x3Grid = false;
    let craftGrid = [null, null, null, null];

    const settings = {
      dayMode: "cycle",
      cycleSpeed: 1.0,
      quality: "medium",
      sensitivityMult: 1.0,
      fov: 75
    };

    const DAY_DURATION_SEC = 60;
    const NIGHT_DURATION_SEC = 50;
    const TOTAL_CYCLE_SEC = DAY_DURATION_SEC + NIGHT_DURATION_SEC;
    let cycleElapsedSec = 0.25 * TOTAL_CYCLE_SEC;

    function isMenuOpen() {
      return isDead || inventoryOpen || settingsOpen;
    }

    function getItemMeta(id) {
      return ITEM_CATALOG.find((item) => item.id === id) || ITEM_CATALOG[0];
    }

    const scene = new THREE.Scene();
    const daySkyColor = new THREE.Color(0x7dd3fc);
    const sunsetSkyColor = new THREE.Color(0xf97316);
    const nightSkyColor = new THREE.Color(0x090d1e);
    const tempSkyColor = new THREE.Color();

    scene.background = daySkyColor.clone();
    scene.fog = new THREE.FogExp2(0x7dd3fc, 0.011);

    const camera = new THREE.PerspectiveCamera(
      settings.fov,
      container.clientWidth / container.clientHeight,
      0.1,
      200
    );
    scene.add(camera);

    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.BasicShadowMap;
    container.appendChild(renderer.domElement);

    const hemiLight = new THREE.HemisphereLight(0xffffff, 0x4d7c0f, 0.95);
    scene.add(hemiLight);

    const dirLight = new THREE.DirectionalLight(0xfffbeb, 1.15);
    dirLight.position.set(24, 38, 18);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.width = 1024;
    dirLight.shadow.mapSize.height = 1024;
    dirLight.shadow.camera.near = 2;
    dirLight.shadow.camera.far = 110;
    const sc = 36;
    dirLight.shadow.camera.left = -sc;
    dirLight.shadow.camera.right = sc;
    dirLight.shadow.camera.top = sc;
    dirLight.shadow.camera.bottom = -sc;
    scene.add(dirLight);

    function computeSunHeightFromElapsed(elapsedSec) {
      const t = ((elapsedSec % TOTAL_CYCLE_SEC) + TOTAL_CYCLE_SEC) % TOTAL_CYCLE_SEC;
      if (t < DAY_DURATION_SEC) {
        const dayProgress = t / DAY_DURATION_SEC;
        return Math.sin(dayProgress * Math.PI);
      } else {
        const nightProgress = (t - DAY_DURATION_SEC) / NIGHT_DURATION_SEC;
        return -Math.sin(nightProgress * Math.PI);
      }
    }

    function updateDayNightCycle(dt) {
      if (settings.dayMode === "cycle") {
        cycleElapsedSec = (cycleElapsedSec + dt * settings.cycleSpeed) % TOTAL_CYCLE_SEC;
      } else if (settings.dayMode === "day") {
        cycleElapsedSec = DAY_DURATION_SEC * 0.5;
      } else if (settings.dayMode === "night") {
        cycleElapsedSec = DAY_DURATION_SEC + NIGHT_DURATION_SEC * 0.5;
      }

      const sunHeight = computeSunHeightFromElapsed(cycleElapsedSec);
      const sunAngle = (cycleElapsedSec / TOTAL_CYCLE_SEC) * Math.PI * 2;
      const sunHorizontal = Math.cos(sunAngle);

      dirLight.position.set(sunHorizontal * 42, Math.max(-12, sunHeight * 48), 22);

      const daylightFactor = Math.max(0, Math.min(1, (sunHeight + 0.22) / 0.65));
      const twilightFactor = Math.max(0, 1 - Math.abs(sunHeight) / 0.28);

      if (daylightFactor > 0.45) {
        tempSkyColor.lerpColors(sunsetSkyColor, daySkyColor, (daylightFactor - 0.45) / 0.55);
      } else {
        tempSkyColor.lerpColors(nightSkyColor, sunsetSkyColor, Math.min(1, twilightFactor * 0.85 + daylightFactor));
      }

      scene.background.copy(tempSkyColor);
      scene.fog.color.copy(tempSkyColor);

      dirLight.intensity = 0.18 + daylightFactor * 1.05;
      hemiLight.intensity = 0.25 + daylightFactor * 0.75;

      if (daylightFactor > 0.6) {
        timeOfDayLabel.textContent = "☀️ Dia";
      } else if (daylightFactor > 0.22) {
        timeOfDayLabel.textContent = "🌅 Crepúsculo";
      } else {
        timeOfDayLabel.textContent = "🌙 Noite";
      }
    }

    function applySettingsUIAndEngine() {
      const dmNames = { cycle: "Ciclo", day: "Dia", night: "Noite" };
      daymodeLabel.textContent = dmNames[settings.dayMode] || "Ciclo";
      document.querySelectorAll("[data-daymode]").forEach((b) => {
        b.classList.toggle("active", b.dataset.daymode === settings.dayMode);
      });

      cyclespeedSlider.value = settings.cycleSpeed.toFixed(1);
      cyclespeedLabel.textContent = `${settings.cycleSpeed.toFixed(1)}x`;

      const qNames = { low: "Baixa", medium: "Média", high: "Alta" };
      qualityLabel.textContent = qNames[settings.quality] || "Média";
      document.querySelectorAll("[data-q]").forEach((b) => {
        b.classList.toggle("active", b.dataset.q === settings.quality);
      });

      if (settings.quality === "low") {
        renderer.setPixelRatio(0.75);
        renderer.shadowMap.enabled = false;
        scene.fog.density = 0.017;
      } else if (settings.quality === "high") {
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
        renderer.shadowMap.enabled = true;
        scene.fog.density = 0.0085;
      } else {
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.25));
        renderer.shadowMap.enabled = true;
        scene.fog.density = 0.011;
      }

      sensSlider.value = settings.sensitivityMult.toFixed(1);
      sensLabel.textContent = `${settings.sensitivityMult.toFixed(1)}x`;

      fovSlider.value = String(settings.fov);
      fovLabel.textContent = `${settings.fov}°`;
      camera.fov = settings.fov;
      camera.updateProjectionMatrix();

      updateDayNightCycle(0);
    }

    function toggleSettings(forceState = null) {
      if (isDead) return;
      settingsOpen = forceState !== null ? forceState : !settingsOpen;
      settingsOverlay.classList.toggle("open", settingsOpen);
      if (settingsOpen) {
        if (inventoryOpen) toggleInventory(false);
        if (document.pointerLockElement) document.exitPointerLock?.();
      }
    }

    openSettingsBtn.addEventListener("mousedown", (e) => {
      e.stopPropagation();
      toggleSettings();
    });
    closeSettingsBtn.addEventListener("click", () => toggleSettings(false));

    document.querySelectorAll("[data-daymode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        settings.dayMode = btn.dataset.daymode;
        applySettingsUIAndEngine();
        showStatus(`Modo de tempo: ${daymodeLabel.textContent}`);
      });
    });

    cyclespeedSlider.addEventListener("input", () => {
      settings.cycleSpeed = parseFloat(cyclespeedSlider.value);
      cyclespeedLabel.textContent = `${settings.cycleSpeed.toFixed(1)}x`;
    });

    document.querySelectorAll("[data-q]").forEach((btn) => {
      btn.addEventListener("click", () => {
        settings.quality = btn.dataset.q;
        applySettingsUIAndEngine();
        showStatus(`Qualidade: ${qualityLabel.textContent}`);
      });
    });

    sensSlider.addEventListener("input", () => {
      settings.sensitivityMult = parseFloat(sensSlider.value);
      sensLabel.textContent = `${settings.sensitivityMult.toFixed(1)}x`;
    });

    fovSlider.addEventListener("input", () => {
      settings.fov = parseInt(fovSlider.value, 10);
      fovLabel.textContent = `${settings.fov}°`;
      camera.fov = settings.fov;
      camera.updateProjectionMatrix();
    });

    resetSettingsBtn.addEventListener("click", () => {
      settings.dayMode = "cycle";
      settings.cycleSpeed = 1.0;
      settings.quality = "medium";
      settings.sensitivityMult = 1.0;
      settings.fov = 75;
      cycleElapsedSec = DAY_DURATION_SEC * 0.5;
      applySettingsUIAndEngine();
      showStatus("Configurações restauradas!");
    });

    function makePixelTexture(drawFn) {
      const c = document.createElement("canvas");
      c.width = 16;
      c.height = 16;
      const ctx = c.getContext("2d");
      drawFn(ctx);
      const tex = new THREE.CanvasTexture(c);
      tex.magFilter = THREE.NearestFilter;
      tex.minFilter = THREE.NearestFilter;
      tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }

    const grassTopTex = makePixelTexture((ctx) => {
      const palette = ["#5cb632", "#68c73a", "#52a32b", "#77d446", "#4a9425"];
      for (let y = 0; y < 16; y++) {
        for (let x = 0; x < 16; x++) {
          const hash = ((x * 13 + y * 29 + (x * y) * 7) % 17 + 17) % 17;
          let idx = 0;
          if (hash < 4) idx = 0;
          else if (hash < 8) idx = 1;
          else if (hash < 12) idx = 2;
          else if (hash < 15) idx = 3;
          else idx = 4;
          ctx.fillStyle = palette[idx];
          ctx.fillRect(x, y, 1, 1);
        }
      }
    });

    const dirtTex = makePixelTexture((ctx) => {
      const palette = ["#7c4e2d", "#6d4325", "#8a5834", "#5d381e", "#4d4c4a"];
      for (let y = 0; y < 16; y++) {
        for (let x = 0; x < 16; x++) {
          const h = ((x * 11 + y * 19 + (x ^ y) * 5) % 23 + 23) % 23;
          if (h === 21) {
            ctx.fillStyle = palette[4];
          } else if (h < 7) {
            ctx.fillStyle = palette[0];
          } else if (h < 13) {
            ctx.fillStyle = palette[1];
          } else if (h < 18) {
            ctx.fillStyle = palette[2];
          } else {
            ctx.fillStyle = palette[3];
          }
          ctx.fillRect(x, y, 1, 1);
        }
      }
    });

    const grassSideTex = makePixelTexture((ctx) => {
      const dirtPalette = ["#7c4e2d", "#6d4325", "#8a5834", "#5d381e", "#4d4c4a"];
      for (let y = 0; y < 16; y++) {
        for (let x = 0; x < 16; x++) {
          const h = ((x * 11 + y * 19 + (x ^ y) * 5) % 23 + 23) % 23;
          if (h === 22) {
            ctx.fillStyle = dirtPalette[4];
          } else if (h < 7) {
            ctx.fillStyle = dirtPalette[0];
          } else if (h < 13) {
            ctx.fillStyle = dirtPalette[1];
          } else if (h < 18) {
            ctx.fillStyle = dirtPalette[2];
          } else {
            ctx.fillStyle = dirtPalette[3];
          }
          ctx.fillRect(x, y, 1, 1);
        }
      }

      const lipHeights = [5, 4, 4, 5, 6, 4, 4, 5, 6, 5, 4, 4, 5, 4, 6, 5];
      const topPalette = ["#5cb632", "#68c73a", "#52a32b", "#77d446"];
      for (let x = 0; x < 16; x++) {
        const lipY = lipHeights[x];
        for (let y = 0; y < lipY; y++) {
          ctx.fillStyle = topPalette[(x + y * 3) % topPalette.length];
          ctx.fillRect(x, y, 1, 1);
        }
      }
    });

    const woodTex = makePixelTexture((ctx) => {
      ctx.fillStyle = "#784421";
      ctx.fillRect(0, 0, 16, 16);
      for (let x = 0; x < 16; x++) {
        if (x % 3 === 0) {
          ctx.fillStyle = "#562f14";
          ctx.fillRect(x, 0, 1, 16);
        } else if (x % 5 === 0) {
          ctx.fillStyle = "#925930";
          ctx.fillRect(x, 0, 1, 16);
        }
      }
    });

    const planksTex = makePixelTexture((ctx) => {
      ctx.fillStyle = "#b45309";
      ctx.fillRect(0, 0, 16, 16);
      ctx.fillStyle = "#78350f";
      ctx.fillRect(0, 3, 16, 1);
      ctx.fillRect(0, 7, 16, 1);
      ctx.fillRect(0, 11, 16, 1);
      ctx.fillRect(0, 15, 16, 1);
      ctx.fillRect(7, 0, 1, 3);
      ctx.fillRect(3, 4, 1, 3);
      ctx.fillRect(11, 8, 1, 3);
      ctx.fillRect(5, 12, 1, 3);
    });

    const craftingTableTopTex = makePixelTexture((ctx) => {
      ctx.fillStyle = "#b45309";
      ctx.fillRect(0, 0, 16, 16);
      ctx.fillStyle = "#78350f";
      ctx.fillRect(0, 0, 16, 2);
      ctx.fillRect(0, 14, 16, 2);
      ctx.fillRect(0, 0, 2, 16);
      ctx.fillRect(14, 0, 2, 16);
      ctx.fillRect(7, 2, 2, 12);
      ctx.fillRect(2, 7, 12, 2);
    });

    const leavesTex = makePixelTexture((ctx) => {
      ctx.fillStyle = "#166534";
      ctx.fillRect(0, 0, 16, 16);
      const shades = ["#15803d", "#22c55e", "#14532d", "#4ade80"];
      for (let y = 0; y < 16; y++) {
        for (let x = 0; x < 16; x++) {
          if ((x * 7 + y * 13) % 3 === 0) {
            ctx.fillStyle = shades[(x + y) % shades.length];
            ctx.fillRect(x, y, 1, 1);
          }
        }
      }
    });

    const stoneTex = makePixelTexture((ctx) => {
      ctx.fillStyle = "#64748b";
      ctx.fillRect(0, 0, 16, 16);
      for (let i = 0; i < 40; i++) {
        ctx.fillStyle = i % 2 === 0 ? "#475569" : "#94a3b8";
        ctx.fillRect((i * 7) % 16, (i * 5) % 16, 2, 2);
      }
    });

    function makeOreTex(speckColor) {
      return makePixelTexture((ctx) => {
        ctx.fillStyle = "#64748b";
        ctx.fillRect(0, 0, 16, 16);
        for (let i = 0; i < 32; i++) {
          ctx.fillStyle = i % 2 === 0 ? "#475569" : "#94a3b8";
          ctx.fillRect((i * 7) % 16, (i * 5) % 16, 2, 2);
        }
        const spots = [[3, 3], [4, 4], [10, 4], [11, 5], [5, 10], [6, 11], [11, 11], [12, 10]];
        ctx.fillStyle = speckColor;
        for (const [sx, sy] of spots) {
          ctx.fillRect(sx, sy, 2, 2);
        }
      });
    }

    const coalOreTex = makeOreTex("#1e293b");
    const ironOreTex = makeOreTex("#e7c6a8");

    const BLOCK_SIZE = 1;
    const blockGeo = new THREE.BoxGeometry(BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE);
    const dropGeo = new THREE.BoxGeometry(0.3, 0.3, 0.3);
    const waterGeo = new THREE.BoxGeometry(BLOCK_SIZE, 0.82, BLOCK_SIZE);
    const grassBladeGeo = new THREE.BoxGeometry(0.11, 0.52, 0.11);

    const grassMaterials = [
      new THREE.MeshLambertMaterial({ map: grassSideTex }),
      new THREE.MeshLambertMaterial({ map: grassSideTex }),
      new THREE.MeshLambertMaterial({ map: grassTopTex }),
      new THREE.MeshLambertMaterial({ map: dirtTex }),
      new THREE.MeshLambertMaterial({ map: grassSideTex }),
      new THREE.MeshLambertMaterial({ map: grassSideTex })
    ];

    const craftingTableMaterials = [
      new THREE.MeshLambertMaterial({ map: planksTex }),
      new THREE.MeshLambertMaterial({ map: planksTex }),
      new THREE.MeshLambertMaterial({ map: craftingTableTopTex }),
      new THREE.MeshLambertMaterial({ map: planksTex }),
      new THREE.MeshLambertMaterial({ map: planksTex }),
      new THREE.MeshLambertMaterial({ map: planksTex })
    ];

    const waterMat = new THREE.MeshLambertMaterial({
      color: 0x0284c7,
      transparent: true,
      opacity: 0.68
    });

    const tallGrassMat = new THREE.MeshLambertMaterial({
      color: 0x62bd35,
      side: THREE.DoubleSide
    });

    const materials = {
      grass: grassMaterials,
      dirt: new THREE.MeshLambertMaterial({ map: dirtTex }),
      stone: new THREE.MeshLambertMaterial({ map: stoneTex }),
      coal_ore: new THREE.MeshLambertMaterial({ map: coalOreTex }),
      iron_ore: new THREE.MeshLambertMaterial({ map: ironOreTex }),
      wood: new THREE.MeshLambertMaterial({ map: woodTex }),
      planks: new THREE.MeshLambertMaterial({ map: planksTex }),
      crafting_table: craftingTableMaterials,
      leaves: new THREE.MeshLambertMaterial({ map: leavesTex }),
      tall_grass: tallGrassMat,
      chest: new THREE.MeshLambertMaterial({ color: 0xd97706 }),
      lever: new THREE.MeshLambertMaterial({ color: 0xef4444 }),
      stick: new THREE.MeshLambertMaterial({ color: 0xa16207 }),
      wood_pickaxe: new THREE.MeshLambertMaterial({ color: 0x92400e }),
      stone_pickaxe: new THREE.MeshLambertMaterial({ color: 0x94a3b8 }),
      iron_pickaxe: new THREE.MeshLambertMaterial({ color: 0xe2e8f0 }),
      wood_axe: new THREE.MeshLambertMaterial({ color: 0x78350f }),
      stone_axe: new THREE.MeshLambertMaterial({ color: 0x64748b }),
      iron_axe: new THREE.MeshLambertMaterial({ color: 0xcbd5e1 }),
      wood_shovel: new THREE.MeshLambertMaterial({ color: 0xa16207 }),
      stone_shovel: new THREE.MeshLambertMaterial({ color: 0x94a3b8 }),
      iron_shovel: new THREE.MeshLambertMaterial({ color: 0xf1f5f9 })
    };

    const armPivot = new THREE.Group();
    armPivot.position.set(0.46, -0.36, -0.58);

    const skinMat = new THREE.MeshLambertMaterial({ color: 0xe0a980 });
    const sleeveMat = new THREE.MeshLambertMaterial({ color: 0x0284c7 });

    const foreArm = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.18, 0.42), skinMat);
    foreArm.position.set(0, 0, -0.14);
    armPivot.add(foreArm);

    const sleeve = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.2, 0.2), sleeveMat);
    sleeve.position.set(0, 0, 0.12);
    armPivot.add(sleeve);

    const heldBlockMesh = new THREE.Mesh(
      new THREE.BoxGeometry(0.24, 0.24, 0.24),
      materials.dirt
    );
    heldBlockMesh.position.set(-0.06, 0.08, -0.38);
    heldBlockMesh.rotation.set(0.18, 0.65, -0.08);
    armPivot.add(heldBlockMesh);

    armPivot.rotation.set(0.15, -0.25, 0.08);
    camera.add(armPivot);

    function updateHeldBlock() {
      if (selectedSlot === -1 || !hotbarIds[selectedSlot]) {
        heldBlockMesh.visible = false;
        return;
      }
      const itemId = hotbarIds[selectedSlot];
      const count = inventory[itemId] ?? 0;
      if (count <= 0) {
        heldBlockMesh.visible = false;
        return;
      }
      heldBlockMesh.visible = true;
      heldBlockMesh.material = materials[itemId] || materials.dirt;
    }

    let armSwingTimer = 0;
    const ARM_SWING_DURATION = 0.22;
    let walkBobTime = 0;

    function triggerArmSwing() {
      armSwingTimer = ARM_SWING_DURATION;
    }

    function unequipItem() {
      selectedSlot = -1;
      renderHotbar();
      if (inventoryOpen) renderInventory();
      showStatus("Mão vazia (item desequipado)");
    }

    function renderHotbar() {
      hotbarEl.innerHTML = "";
      hotbarIds.forEach((id, idx) => {
        const slot = document.createElement("div");
        slot.className = "slot" + (idx === selectedSlot ? " active" : "");
        if (id) {
          const item = getItemMeta(id);
          const count = inventory[id] ?? 0;
          slot.innerHTML = `
            <span class="slot-key">${idx + 1}</span>
            <div class="slot-swatch" style="background:${item.color};"></div>
            <span class="slot-name">${item.label}</span>
            <span class="slot-count">${count}</span>
          `;
        } else {
          slot.innerHTML = `
            <span class="slot-key">${idx + 1}</span>
          `;
        }
        slot.addEventListener("mousedown", (e) => {
          e.stopPropagation();
          if (!hotbarIds[idx]) return;
          if (idx === selectedSlot) {
            unequipItem();
          } else {
            selectSlot(idx);
          }
        });
        hotbarEl.appendChild(slot);
      });
      const currentId = selectedSlot !== -1 ? hotbarIds[selectedSlot] : null;
      activeItemLabel.textContent = currentId ? getItemMeta(currentId).label : "Mão vazia";
      updateHeldBlock();
    }

    const RECIPES_2X2 = [
      { id: "planks", label: "Tábuas", qty: 4, icon: "🪵", pattern: ["wood", null, null, null] },
      { id: "stick", label: "Gravetos", qty: 4, icon: "🥢", pattern: ["planks", null, "planks", null] },
      { id: "crafting_table", label: "Bancada", qty: 1, icon: "🛠️", pattern: ["planks", "planks", "planks", "planks"] },
      { id: "wood_pickaxe", label: "Pic. Madeira", qty: 1, icon: "⛏️", pattern: ["planks", "planks", null, "stick"] },
      { id: "stone_pickaxe", label: "Pic. Pedra", qty: 1, icon: "⛏️", pattern: ["stone", "stone", null, "stick"] },
      { id: "iron_pickaxe", label: "Pic. Ferro", qty: 1, icon: "⛏️", pattern: ["iron_ore", "iron_ore", null, "stick"] },
      { id: "wood_axe", label: "Mach. Madeira", qty: 1, icon: "🪓", pattern: ["planks", "planks", "stick", null] },
      { id: "stone_axe", label: "Mach. Pedra", qty: 1, icon: "🪓", pattern: ["stone", "stone", "stick", null] },
      { id: "iron_axe", label: "Mach. Ferro", qty: 1, icon: "🪓", pattern: ["iron_ore", "iron_ore", "stick", null] },
      { id: "wood_shovel", label: "Pá Madeira", qty: 1, icon: "🥄", pattern: ["planks", null, "stick", null] },
      { id: "stone_shovel", label: "Pá Pedra", qty: 1, icon: "🥄", pattern: ["stone", null, "stick", null] },
      { id: "iron_shovel", label: "Pá Ferro", qty: 1, icon: "🥄", pattern: ["iron_ore", null, "stick", null] }
    ];

    const RECIPES_3X3 = [
      { id: "wood_pickaxe", label: "Pic. Madeira", qty: 1, icon: "⛏️", pattern: ["planks", "planks", "planks", null, "stick", null, null, "stick", null] },
      { id: "stone_pickaxe", label: "Pic. Pedra", qty: 1, icon: "⛏️", pattern: ["stone", "stone", "stone", null, "stick", null, null, "stick", null] },
      { id: "iron_pickaxe", label: "Pic. Ferro", qty: 1, icon: "⛏️", pattern: ["iron_ore", "iron_ore", "iron_ore", null, "stick", null, null, "stick", null] },
      { id: "wood_axe", label: "Mach. Madeira", qty: 1, icon: "🪓", pattern: ["planks", "planks", null, "planks", "stick", null, null, "stick", null] },
      { id: "stone_axe", label: "Mach. Pedra", qty: 1, icon: "🪓", pattern: ["stone", "stone", null, "stone", "stick", null, null, "stick", null] },
      { id: "iron_axe", label: "Mach. Ferro", qty: 1, icon: "🪓", pattern: ["iron_ore", "iron_ore", null, "iron_ore", "stick", null, null, "stick", null] },
      { id: "wood_shovel", label: "Pá Madeira", qty: 1, icon: "🥄", pattern: [null, "planks", null, null, "stick", null, null, "stick", null] },
      { id: "stone_shovel", label: "Pá Pedra", qty: 1, icon: "🥄", pattern: [null, "stone", null, null, "stick", null, null, "stick", null] },
      { id: "iron_shovel", label: "Pá Ferro", qty: 1, icon: "🥄", pattern: [null, "iron_ore", null, null, "stick", null, null, "stick", null] },
      ...RECIPES_2X2.map((r) => {
        const p = new Array(9).fill(null);
        p[0] = r.pattern[0]; p[1] = r.pattern[1];
        p[3] = r.pattern[2]; p[4] = r.pattern[3];
        return { ...r, pattern: p };
      })
    ];

    function setGridMode(force3x3) {
      returnCraftGridToInventory();
      use3x3Grid = Boolean(force3x3);
      craftGrid = new Array(use3x3Grid ? 9 : 4).fill(null);
      craftGridEl.classList.toggle("grid-3x3", use3x3Grid);
      craftModalTitle.textContent = use3x3Grid
        ? "🛠️ Bancada de Trabalho (3x3)"
        : "🎒 Inventário & Construção (2x2)";
      craftGridTitle.textContent = use3x3Grid
        ? "Grade 3x3 (clique para colocar/tirar)"
        : "Grade 2x2 (clique para colocar/tirar)";
      renderCraftGrid();
      renderHotbar();
      renderInventory();
    }

    toggleTableGridBtn.addEventListener("click", () => {
      setGridMode(!use3x3Grid);
    });

    function findMatchingRecipe() {
      const list = use3x3Grid ? RECIPES_3X3 : RECIPES_2X2;
      return list.find((r) =>
        r.pattern.every((req, i) => craftGrid[i] === req)
      ) || null;
    }

    function returnCraftGridToInventory() {
      for (let i = 0; i < craftGrid.length; i++) {
        if (craftGrid[i]) {
          inventory[craftGrid[i]] = (inventory[craftGrid[i]] ?? 0) + 1;
          craftGrid[i] = null;
        }
      }
    }

    function renderCraftGrid() {
      craftGridEl.innerHTML = "";
      craftGrid.forEach((itemId, idx) => {
        const cell = document.createElement("div");
        cell.className = "craft-cell";
        if (itemId) {
          const meta = getItemMeta(itemId);
          cell.innerHTML = `
            <div style="width:16px;height:16px;border-radius:3px;background:${meta.color};border:1px solid rgba(255,255,255,0.35);"></div>
            <span style="font-size:7px;margin-top:2px;">${meta.label.slice(0, 6)}</span>
          `;
        } else {
          cell.textContent = "+";
        }
        cell.addEventListener("click", () => {
          if (craftGrid[idx]) {
            const retId = craftGrid[idx];
            craftGrid[idx] = null;
            inventory[retId] = (inventory[retId] ?? 0) + 1;
            renderCraftGrid();
            renderHotbar();
            renderInventory();
          } else {
            const equipId = selectedSlot !== -1 ? hotbarIds[selectedSlot] : "planks";
            if (equipId && (inventory[equipId] ?? 0) > 0) {
              inventory[equipId] -= 1;
              craftGrid[idx] = equipId;
              renderCraftGrid();
              renderHotbar();
              renderInventory();
            } else {
              showStatus(`Sem ${getItemMeta(equipId).label} para colocar na grade`);
            }
          }
        });
        craftGridEl.appendChild(cell);
      });

      const match = findMatchingRecipe();
      if (match) {
        craftResultSlot.classList.remove("disabled");
        craftResultIcon.textContent = match.icon;
        craftResultLabel.textContent = `${match.label} x${match.qty}`;
      } else {
        craftResultSlot.classList.add("disabled");
        craftResultIcon.textContent = "—";
        craftResultLabel.textContent = "Vazio";
      }
    }

    craftResultSlot.addEventListener("click", () => {
      const match = findMatchingRecipe();
      if (!match) return;
      craftGrid = new Array(use3x3Grid ? 9 : 4).fill(null);
      inventory[match.id] = (inventory[match.id] ?? 0) + match.qty;
      xpProgress = Math.min(1, xpProgress + 0.14);
      renderVitals();
      if (!hotbarIds.includes(match.id)) {
        const targetIdx = selectedSlot === -1 ? 0 : selectedSlot;
        hotbarIds[targetIdx] = match.id;
        selectedSlot = targetIdx;
      }
      renderCraftGrid();
      renderHotbar();
      renderInventory();
      showStatus(`Construiu ${match.label} x${match.qty}!`);
    });

    clearCraftBtn.addEventListener("click", () => {
      returnCraftGridToInventory();
      renderCraftGrid();
      renderHotbar();
      renderInventory();
    });

    document.querySelectorAll(".recipe-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        const recId = btn.dataset.recipe;
        const pool = use3x3Grid ? RECIPES_3X3 : RECIPES_2X2;
        const rec = pool.find((r) => r.id === recId) || RECIPES_2X2.find((r) => r.id === recId);
        if (!rec) return;

        if (!use3x3Grid && rec.pattern.length === 9) {
          const hasOutside3x3 = rec.pattern.some((val, idx) => val !== null && ![0, 1, 3, 4].includes(idx));
          if (hasOutside3x3) {
            setGridMode(true);
          }
        }

        returnCraftGridToInventory();

        const needed = {};
        for (const req of rec.pattern) {
          if (req) needed[req] = (needed[req] ?? 0) + 1;
        }
        for (const [k, q] of Object.entries(needed)) {
          if ((inventory[k] ?? 0) < q) {
            showStatus(`Falta ${getItemMeta(k).label} para montar ${rec.label}`);
            renderCraftGrid();
            renderHotbar();
            renderInventory();
            return;
          }
        }
        for (const [k, q] of Object.entries(needed)) {
          inventory[k] -= q;
        }
        craftGrid = [...rec.pattern];
        renderCraftGrid();
        renderHotbar();
        renderInventory();
      });
    });

    function renderInventory() {
      inventoryGrid.innerHTML = "";
      const activeId = selectedSlot === -1 ? null : hotbarIds[selectedSlot];
      ITEM_CATALOG.forEach((item) => {
        const count = inventory[item.id] ?? 0;
        const card = document.createElement("div");
        card.className = "inv-item" + (item.id === activeId ? " active" : "");
        card.innerHTML = `
          <div class="slot-swatch" style="background:${item.color}; width:24px; height:24px;"></div>
          <div style="font-size:10px; font-weight:700; text-align:center;">${item.label}</div>
          <div style="font-size:10px; color:#cbd5e1;">Qtd: ${count}</div>
        `;
        card.addEventListener("click", () => {
          const existingIdx = hotbarIds.indexOf(item.id);
          if (existingIdx !== -1) {
            selectedSlot = existingIdx;
          } else {
            const targetIdx = selectedSlot === -1 ? 0 : selectedSlot;
            hotbarIds[targetIdx] = item.id;
            selectedSlot = targetIdx;
          }
          renderHotbar();
          renderInventory();
          showStatus(`Equipado: ${item.label}`);
        });
        inventoryGrid.appendChild(card);
      });
    }

    function toggleInventory(forceState = null, openAs3x3 = false) {
      if (isDead) return;
      inventoryOpen = forceState !== null ? forceState : !inventoryOpen;
      inventoryOverlay.classList.toggle("open", inventoryOpen);
      if (inventoryOpen) {
        if (settingsOpen) toggleSettings(false);
        if (document.pointerLockElement) document.exitPointerLock?.();
        if (openAs3x3 && !use3x3Grid) {
          setGridMode(true);
        } else {
          renderCraftGrid();
          renderInventory();
        }
      } else if (use3x3Grid) {
        setGridMode(false);
      }
    }

    openInvBtn.addEventListener("mousedown", (e) => {
      e.stopPropagation();
      toggleInventory();
    });

    unequipBtn.addEventListener("click", unequipItem);
    closeInvBtn.addEventListener("click", () => toggleInventory(false));

    function selectSlot(idx) {
      selectedSlot = ((idx % hotbarIds.length) + hotbarIds.length) % hotbarIds.length;
      renderHotbar();
      if (inventoryOpen) renderInventory();
    }

    renderHotbar();

    const blockDataMap = new Map();
    const waterCoords = [];
    const tallGrassMap = new Map();
    const droppedItems = [];

    const MAX_INSTANCES = 45000;
    const dummy = new THREE.Object3D();

    const INSTANCED_TYPES = [
      "grass", "dirt", "stone", "coal_ore", "iron_ore",
      "wood", "planks", "leaves", "crafting_table", "chest", "lever"
    ];
    const instancedMeshes = {};
    const instancedEntries = {};

    for (const t of INSTANCED_TYPES) {
      const im = new THREE.InstancedMesh(blockGeo, materials[t], MAX_INSTANCES);
      im.count = 0;
      im.castShadow = true;
      im.receiveShadow = true;
      im.frustumCulled = false;
      im.userData = { isInstancedBlocks: true, blockType: t };
      scene.add(im);
      instancedMeshes[t] = im;
      instancedEntries[t] = [];
    }

    let waterInstancedMesh = null;
    let grassBladeInstancedMesh = null;
    let grassBladeMeta = [];

    function blockKey(x, y, z) {
      return `${Math.round(x)},${Math.round(y)},${Math.round(z)}`;
    }

    function isLakeCell(x, z) {
      const d1 = Math.hypot(x - 10, z - 4);
      const d2 = Math.hypot(x + 16, z + 11);
      const d3 = Math.hypot(x + 6, z - 20);
      return d1 < 5.6 || d2 < 6.4 || d3 < 5.2;
    }

    function terrainHeight(x, z) {
      const base = Math.round(
        Math.sin(x * 0.11) * Math.cos(z * 0.11) * 2.4 +
        Math.sin(x * 0.05 + z * 0.05) * 1.5
      );
      if (isLakeCell(x, z)) {
        return base - 2;
      }
      return base;
    }

    function waterLevelForCell(x, z) {
      if (!isLakeCell(x, z)) return null;
      return Math.round(
        Math.sin(x * 0.11) * Math.cos(z * 0.11) * 2.4 +
        Math.sin(x * 0.05 + z * 0.05) * 1.5
      );
    }

    function undergroundOreType(x, y, z) {
      const n = Math.sin(x * 12.9898 + y * 78.233 + z * 37.719) * 43758.5453;
      const frac = n - Math.floor(n);
      if (frac > 0.91) return "iron_ore";
      if (frac > 0.78) return "coal_ore";
      return "stone";
    }

    function getSurfaceYAt(x, z) {
      const rx = Math.round(x);
      const rz = Math.round(z);
      const baseH = terrainHeight(rx, rz);
      let topY = baseH + 0.5;
      for (let y = baseH + 12; y >= baseH - 7; y--) {
        if (blockDataMap.has(blockKey(rx, y, rz))) {
          topY = Math.max(topY, y + 0.5);
          break;
        }
      }
      return topY;
    }

    function rebuildBlockTypeInstance(type) {
      const im = instancedMeshes[type];
      const list = instancedEntries[type];
      if (!im || !list) return;
      im.count = list.length;
      for (let i = 0; i < list.length; i++) {
        const b = list[i];
        b.instanceId = i;
        dummy.position.set(b.x, b.y, b.z);
        dummy.scale.set(1, b.toggled && b.interactiveKind === "chest" ? 0.82 : 1, 1);
        dummy.rotation.set(0, 0, 0);
        dummy.updateMatrix();
        im.setMatrixAt(i, dummy.matrix);
      }
      im.instanceMatrix.needsUpdate = true;
      im.computeBoundingSphere();
    }

    function rebuildAllBlockInstances() {
      for (const t of INSTANCED_TYPES) {
        rebuildBlockTypeInstance(t);
      }
    }

    function rebuildWaterInstance() {
      if (waterInstancedMesh) {
        scene.remove(waterInstancedMesh);
        waterInstancedMesh = null;
      }
      if (waterCoords.length === 0) return;
      const wm = new THREE.InstancedMesh(waterGeo, waterMat, waterCoords.length);
      wm.frustumCulled = false;
      for (let i = 0; i < waterCoords.length; i++) {
        const w = waterCoords[i];
        dummy.position.set(w.x, w.y, w.z);
        dummy.scale.set(1, 1, 1);
        dummy.rotation.set(0, 0, 0);
        dummy.updateMatrix();
        wm.setMatrixAt(i, dummy.matrix);
      }
      wm.instanceMatrix.needsUpdate = true;
      scene.add(wm);
      waterInstancedMesh = wm;
    }

    function rebuildTallGrassInstance() {
      if (grassBladeInstancedMesh) {
        scene.remove(grassBladeInstancedMesh);
        grassBladeInstancedMesh = null;
      }
      grassBladeMeta = [];
      const bladeOffsets = [
        [-0.14, 0.26, -0.1, 0.12, 0.08, 0.9],
        [0.12, 0.26, 0.12, -0.1, -0.12, 0.9],
        [-0.1, 0.26, 0.14, -0.08, 0.14, 0.9],
        [0.14, 0.26, -0.12, 0.14, -0.08, 0.9],
        [0.0, 0.3, 0.0, 0.04, -0.05, 1.15]
      ];

      const entries = Array.from(tallGrassMap.values());
      if (entries.length === 0) return;

      const totalBlades = entries.length * bladeOffsets.length;
      const gm = new THREE.InstancedMesh(grassBladeGeo, tallGrassMat, totalBlades);
      gm.frustumCulled = false;
      gm.userData = { isInstancedTallGrass: true };

      let idx = 0;
      for (const tg of entries) {
        for (let b = 0; b < bladeOffsets.length; b++) {
          const [bx, by, bz, rxRot, rzRot, sy] = bladeOffsets[b];
          dummy.position.set(tg.x + bx, tg.y - 0.5 + by, tg.z + bz);
          dummy.scale.set(1, sy, 1);
          dummy.rotation.set(rxRot, b * 0.7, rzRot);
          dummy.updateMatrix();
          gm.setMatrixAt(idx, dummy.matrix);
          grassBladeMeta.push({ key: tg.key, x: tg.x, y: tg.y, z: tg.z });
          idx++;
        }
      }
      gm.instanceMatrix.needsUpdate = true;
      scene.add(gm);
      grassBladeInstancedMesh = gm;
    }

    function addTallGrass(x, y, z, deferRebuild = false) {
      const rx = Math.round(x);
      const ry = Math.round(y);
      const rz = Math.round(z);
      const key = blockKey(rx, ry, rz);
      if (tallGrassMap.has(key) || blockDataMap.has(key)) return;
      tallGrassMap.set(key, { key, x: rx, y: ry, z: rz });
      if (!deferRebuild) rebuildTallGrassInstance();
    }

    function removeTallGrassByKey(key, deferRebuild = false) {
      if (!tallGrassMap.has(key)) return;
      tallGrassMap.delete(key);
      if (!deferRebuild) rebuildTallGrassInstance();
    }

    function addBlock(x, y, z, type, interactiveKind = null, deferRebuild = false) {
      const rx = Math.round(x);
      const ry = Math.round(y);
      const rz = Math.round(z);
      const key = blockKey(rx, ry, rz);
      if (blockDataMap.has(key)) return blockDataMap.get(key);

      if (type === "tall_grass") {
        addTallGrass(rx, ry, rz, deferRebuild);
        return null;
      }

      if (tallGrassMap.has(key)) {
        tallGrassMap.delete(key);
        if (!deferRebuild) rebuildTallGrassInstance();
      }

      const instType = INSTANCED_TYPES.includes(type) ? type : "dirt";
      const isStoneLike = type === "stone" || type === "coal_ore" || type === "iron_ore";
      const isWoodLike = type === "wood" || type === "planks" || type === "leaves" || type === "crafting_table";
      const isDirtLike = type === "dirt" || type === "grass";

      const entry = {
        key,
        x: rx,
        y: ry,
        z: rz,
        type,
        instType,
        favoredTool: isStoneLike ? "pickaxe" : (isWoodLike ? "axe" : (isDirtLike ? "shovel" : null)),
        hp: isStoneLike ? 2.4 : (isWoodLike ? 1.3 : 0.75),
        interactiveKind,
        toggled: false,
        instanceId: -1
      };

      blockDataMap.set(key, entry);
      instancedEntries[instType].push(entry);

      if (!deferRebuild) {
        rebuildBlockTypeInstance(instType);
      }
      return entry;
    }

    function removeBlock(entry, deferRebuild = false) {
      if (!entry) return;
      blockDataMap.delete(entry.key);
      const list = instancedEntries[entry.instType];
      if (list) {
        const idx = list.indexOf(entry);
        if (idx !== -1) list.splice(idx, 1);
        if (!deferRebuild) rebuildBlockTypeInstance(entry.instType);
      }

      const aboveKey = blockKey(entry.x, entry.y + 1, entry.z);
      if (tallGrassMap.has(aboveKey)) {
        tallGrassMap.delete(aboveKey);
        if (!deferRebuild) rebuildTallGrassInstance();
      }
    }

    function addWaterBlock(x, y, z) {
      const key = blockKey(x, y, z);
      if (blockDataMap.has(key)) return;
      waterCoords.push({ x, y: y - 0.08, z });
    }

    function addTree(tx, tz) {
      if (isLakeCell(tx, tz)) return;
      const baseY = terrainHeight(tx, tz);
      const trunkHeight = 4;

      for (let y = 1; y <= trunkHeight; y++) {
        addBlock(tx, baseY + y, tz, "wood", null, true);
      }

      const canopyStartY = baseY + trunkHeight - 1;
      for (let dy = 0; dy <= 2; dy++) {
        const radius = dy === 2 ? 1 : 2;
        for (let dx = -radius; dx <= radius; dx++) {
          for (let dz = -radius; dz <= radius; dz++) {
            if (dy === 2 && Math.abs(dx) === 1 && Math.abs(dz) === 1) continue;
            if (dx === 0 && dz === 0 && dy < 2) continue;
            addBlock(tx + dx, canopyStartY + dy, tz + dz, "leaves", null, true);
          }
        }
      }
    }

    const WORLD_RADIUS = 42;
    for (let x = -WORLD_RADIUS; x <= WORLD_RADIUS; x++) {
      for (let z = -WORLD_RADIUS; z <= WORLD_RADIUS; z++) {
        const h = terrainHeight(x, z);
        const wLevel = waterLevelForCell(x, z);

        if (wLevel !== null) {
          addBlock(x, h, z, "dirt", null, true);
          for (let y = h - 1; y >= h - 5; y--) {
            addBlock(x, y, z, undergroundOreType(x, y, z), null, true);
          }
          for (let wy = h + 1; wy <= wLevel; wy++) {
            addWaterBlock(x, wy, z);
          }
        } else {
          addBlock(x, h, z, "grass", null, true);
          addBlock(x, h - 1, z, "dirt", null, true);
          for (let y = h - 2; y >= h - 6; y--) {
            addBlock(x, y, z, undergroundOreType(x, y, z), null, true);
          }

          const grassSeed = Math.abs(Math.sin(x * 19.31 + z * 43.17));
          if (grassSeed > 0.67 && Math.hypot(x, z - 8) > 2.2) {
            addTallGrass(x, h + 1, z, true);
          }
        }
      }
    }

    const treeCoords = [
      [8, 6], [-9, 5], [11, -7], [-10, -8], [15, 2], [-15, -1],
      [5, -14], [-6, 13], [18, 12], [-17, 14], [14, -18], [-14, -16],
      [21, -4], [-21, 4], [0, -20], [2, 20],
      [26, 18], [-25, 21], [28, -22], [-29, -19], [33, 6], [-34, -8],
      [-4, 30], [7, -32], [19, 29], [-22, -30], [36, -14], [-36, 12]
    ];
    for (const [tx, tz] of treeCoords) {
      addTree(tx, tz);
    }

    addBlock(4, terrainHeight(4, 2) + 1, 2, "wood", null, true);
    addBlock(6, terrainHeight(6, 1) + 1, 1, "stone", null, true);
    addBlock(2, terrainHeight(2, -3) + 1, -3, "crafting_table", "crafting_table", true);
    addBlock(4, terrainHeight(4, -3) + 1, -3, "chest", "chest", true);
    addBlock(-3, terrainHeight(-3, -4) + 1, -4, "lever", "lever", true);

    rebuildAllBlockInstances();
    rebuildWaterInstance();
    rebuildTallGrassInstance();

    function spawnDroppedItem(x, y, z, itemType) {
      const mat = materials[itemType] || materials.dirt;
      const mesh = new THREE.Mesh(dropGeo, mat);
      mesh.position.set(x, y, z);
      scene.add(mesh);

      droppedItems.push({
        mesh,
        type: itemType,
        velY: 3.2,
        phase: Math.random() * Math.PI * 2
      });
    }

    function updateDroppedItems(dt) {
      if (isDead) return;
      const feetY = camera.position.y - 1.65;
      for (let i = droppedItems.length - 1; i >= 0; i--) {
        const drop = droppedItems[i];
        drop.phase += dt * 3.5;
        drop.velY = Math.max(-18, drop.velY - 14 * dt);
        drop.mesh.position.y += drop.velY * dt;

        const floorY = getSurfaceYAt(drop.mesh.position.x, drop.mesh.position.z) + 0.24;
        if (drop.mesh.position.y <= floorY) {
          drop.mesh.position.y = floorY;
          drop.velY = 0;
        }

        const bob = drop.velY === 0 ? Math.sin(drop.phase) * 0.05 : 0;
        drop.mesh.rotation.y += dt * 2.2;
        const basePosY = drop.mesh.position.y;
        drop.mesh.position.y = basePosY + bob;

        const dx = camera.position.x - drop.mesh.position.x;
        const dz = camera.position.z - drop.mesh.position.z;
        const dy = (feetY + 0.7) - drop.mesh.position.y;
        const dist = Math.hypot(dx, dy, dz);

        if (dist < 1.65) {
          inventory[drop.type] = (inventory[drop.type] ?? 0) + 1;
          xpProgress = Math.min(1, xpProgress + 0.05);
          renderVitals();
          if (selectedSlot === -1) {
            const emptySlot = hotbarIds.findIndex((id) => !id);
            const targetSlot = emptySlot !== -1 ? emptySlot : 0;
            hotbarIds[targetSlot] = drop.type;
            selectedSlot = targetSlot;
          }
          renderHotbar();
          if (inventoryOpen) renderInventory();
          showStatus(`+1 ${getItemMeta(drop.type).label} coletado!`);
          scene.remove(drop.mesh);
          droppedItems.splice(i, 1);
          continue;
        }

        drop.mesh.position.y = basePosY;
      }
    }

    const startX = 0;
    const startZ = 8;
    const EYE_OFFSET = 1.65;
    const PLAYER_RADIUS = 0.34;
    const PLAYER_HEIGHT = 1.75;

    let velY = 0;
    let grounded = false;

    function teleportToSpawn() {
      camera.position.set(startX, terrainHeight(startX, startZ) + 0.5 + EYE_OFFSET, startZ);
      velY = 0;
      grounded = false;
      oxygen = MAX_OXYGEN;
      health = 20;
      renderVitals();
      updateOxygenUI(false);
      showStatus("Voltou ao spawn!");
    }

    respawnBtn.addEventListener("click", () => {
      teleportToSpawn();
      toggleSettings(false);
    });

    camera.position.set(startX, terrainHeight(startX, startZ) + 0.5 + EYE_OFFSET, startZ);

    const mobs = [];

    function createMob(kind, customPos = null) {
      const group = new THREE.Group();

      let bodyColor = 0xf472b6;
      let faceColor = 0xf9a8d4;
      let w = 0.85, h = 0.65, d = 1.1;

      if (kind === "porco") {
        bodyColor = 0xf472b6;
        faceColor = 0xfbcfe8;
        w = 0.82; h = 0.62; d = 1.08;
      } else if (kind === "galinha") {
        bodyColor = 0xf8fafc;
        faceColor = 0xffffff;
        w = 0.46; h = 0.52; d = 0.56;
      } else if (kind === "vaca") {
        bodyColor = 0x78350f;
        faceColor = 0x92400e;
        w = 0.96; h = 0.9; d = 1.32;
      }

      const bodyMat = new THREE.MeshLambertMaterial({ color: bodyColor });
      const headMat = new THREE.MeshLambertMaterial({ color: faceColor });
      const eyeMat = new THREE.MeshLambertMaterial({ color: 0x090d16 });
      const whiteMat = new THREE.MeshLambertMaterial({ color: 0xf8fafc });
      const snoutMat = new THREE.MeshLambertMaterial({ color: 0xf43f5e });
      const beakMat = new THREE.MeshLambertMaterial({ color: 0xfacc15 });
      const combMat = new THREE.MeshLambertMaterial({ color: 0xef4444 });
      const hornMat = new THREE.MeshLambertMaterial({ color: 0xe2e8f0 });

      const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), bodyMat);
      body.position.y = h * 0.72;
      group.add(body);

      if (kind === "vaca") {
        const spot1 = new THREE.Mesh(new THREE.BoxGeometry(w * 0.35, h * 0.45, d * 0.35), whiteMat);
        spot1.position.set(w * 0.34, h * 0.82, -d * 0.1);
        group.add(spot1);

        const spot2 = new THREE.Mesh(new THREE.BoxGeometry(w * 0.35, h * 0.4, d * 0.3), whiteMat);
        spot2.position.set(-w * 0.34, h * 0.68, d * 0.15);
        group.add(spot2);
      }

      const headSize = kind === "galinha" ? 0.36 : w * 0.68;
      const headY = h * 1.18;
      const headZ = d * 0.5 + headSize * 0.35;

      const head = new THREE.Mesh(new THREE.BoxGeometry(headSize, headSize, headSize), headMat);
      head.position.set(0, headY, headZ);
      group.add(head);

      const eyeSize = Math.max(0.06, headSize * 0.18);
      const pupilSize = eyeSize * 0.65;
      const eyeX = headSize * 0.28;
      const eyeY = headY + headSize * 0.12;
      const eyeZ = headZ + headSize * 0.5 + 0.01;

      for (const side of [-1, 1]) {
        const sclera = new THREE.Mesh(new THREE.BoxGeometry(eyeSize, eyeSize, 0.02), whiteMat);
        sclera.position.set(side * eyeX, eyeY, eyeZ);
        group.add(sclera);

        const pupil = new THREE.Mesh(new THREE.BoxGeometry(pupilSize, pupilSize, 0.03), eyeMat);
        pupil.position.set(side * eyeX, eyeY, eyeZ + 0.01);
        group.add(pupil);
      }

      if (kind === "porco") {
        const snout = new THREE.Mesh(new THREE.BoxGeometry(headSize * 0.55, headSize * 0.38, 0.14), snoutMat);
        snout.position.set(0, headY - headSize * 0.14, headZ + headSize * 0.5 + 0.05);
        group.add(snout);

        for (const side of [-1, 1]) {
          const nostril = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.06, 0.03), eyeMat);
          nostril.position.set(side * headSize * 0.12, headY - headSize * 0.14, headZ + headSize * 0.5 + 0.12);
          group.add(nostril);
        }

        for (const side of [-1, 1]) {
          const ear = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.18, 0.12), bodyMat);
          ear.position.set(side * headSize * 0.42, headY + headSize * 0.52, headZ - 0.02);
          group.add(ear);
        }
      } else if (kind === "galinha") {
        const beak = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.1, 0.14), beakMat);
        beak.position.set(0, headY - 0.04, headZ + headSize * 0.5 + 0.06);
        group.add(beak);

        const comb = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.14, 0.18), combMat);
        comb.position.set(0, headY + headSize * 0.54, headZ);
        group.add(comb);
      } else if (kind === "vaca") {
        const muzzle = new THREE.Mesh(new THREE.BoxGeometry(headSize * 0.72, headSize * 0.34, 0.12), whiteMat);
        muzzle.position.set(0, headY - headSize * 0.22, headZ + headSize * 0.5 + 0.05);
        group.add(muzzle);

        for (const side of [-1, 1]) {
          const horn = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.18, 0.1), hornMat);
          horn.position.set(side * headSize * 0.45, headY + headSize * 0.52, headZ);
          group.add(horn);
        }
      }

      const legGeo = new THREE.BoxGeometry(
        kind === "galinha" ? 0.08 : w * 0.2,
        h * 0.46,
        kind === "galinha" ? 0.08 : w * 0.2
      );
      const legMat = kind === "galinha" ? beakMat : bodyMat;
      const legOffsets = kind === "galinha"
        ? [
            [-w * 0.22, h * 0.23, 0],
            [w * 0.22, h * 0.23, 0]
          ]
        : [
            [-w * 0.3, h * 0.23, d * 0.32],
            [w * 0.3, h * 0.23, d * 0.32],
            [-w * 0.3, h * 0.23, -d * 0.32],
            [w * 0.3, h * 0.23, -d * 0.32]
          ];

      const legs = [];
      legOffsets.forEach(([lx, ly, lz], idx) => {
        const leg = new THREE.Mesh(legGeo, legMat);
        leg.position.set(lx, ly, lz);
        group.add(leg);
        legs.push({ mesh: leg, phase: idx % 2 === 0 ? 0 : Math.PI });
      });

      let spawnX = customPos ? customPos.x : (Math.random() - 0.5) * 44;
      let spawnZ = customPos ? customPos.z : (Math.random() - 0.5) * 44;
      if (!customPos && isLakeCell(Math.round(spawnX), Math.round(spawnZ))) {
        spawnX = 0;
        spawnZ = 10;
      }
      const baseY = terrainHeight(Math.round(spawnX), Math.round(spawnZ)) + 0.5;

      group.position.set(spawnX, baseY, spawnZ);
      group.rotation.y = Math.random() * Math.PI * 2;

      group.userData = {
        isMob: true,
        kind,
        hp: kind === "galinha" ? 2 : kind === "porco" ? 4 : 6,
        moveTimer: Math.random() * 2 + 0.8,
        walking: false,
        speed: kind === "galinha" ? 1.9 : 1.15,
        legs,
        walkCycle: 0
      };

      group.traverse((child) => {
        child.userData.mobRoot = group;
      });

      scene.add(group);
      mobs.push(group);
    }

    createMob("porco", { x: 2.5, z: 2.5 });
    createMob("galinha", { x: -2.2, z: 3.0 });
    createMob("vaca", { x: 0.2, z: 1.2 });

    for (let i = 0; i < 4; i++) createMob("porco");
    for (let i = 0; i < 4; i++) createMob("galinha");
    for (let i = 0; i < 4; i++) createMob("vaca");

    let yaw = 0;
    let pitch = -0.04;
    const euler = new THREE.Euler(0, 0, 0, "YXZ");

    function applyCameraRotation() {
      const maxPitch = Math.PI / 2 - 0.04;
      pitch = Math.max(-maxPitch, Math.min(maxPitch, pitch));
      euler.set(pitch, yaw, 0, "YXZ");
      camera.quaternion.setFromEuler(euler);
    }
    applyCameraRotation();
    applySettingsUIAndEngine();

    let lastClientX = null;
    let lastClientY = null;

    function rotateCameraByDelta(dx, dy) {
      const sensitivity = 0.0024 * settings.sensitivityMult;
      yaw -= dx * sensitivity;
      pitch -= dy * sensitivity;
      applyCameraRotation();
    }

    document.addEventListener("mousemove", (e) => {
      if (isMenuOpen()) return;
      if (document.pointerLockElement === renderer.domElement) {
        rotateCameraByDelta(e.movementX, e.movementY);
        return;
      }
      if (lastClientX !== null && lastClientY !== null) {
        const dx = e.clientX - lastClientX;
        const dy = e.clientY - lastClientY;
        rotateCameraByDelta(dx, dy);
      }
      lastClientX = e.clientX;
      lastClientY = e.clientY;
    });

    const keys = {};
    const GRAVITY = 16.5;
    const JUMP_VELOCITY = 6.8;
    const TERMINAL_VELOCITY = -24.0;

    window.addEventListener("keydown", (e) => {
      if (isDead) return;
      if (e.code === "KeyE" || e.code === "KeyI") {
        e.preventDefault();
        toggleInventory();
        return;
      }
      if (e.code === "Digit0" || e.code === "KeyX") {
        unequipItem();
        return;
      }
      if (e.code === "Escape") {
        if (inventoryOpen) toggleInventory(false);
        if (settingsOpen) toggleSettings(false);
        return;
      }
      keys[e.code] = true;
      if (e.code.startsWith("Digit")) {
        const num = parseInt(e.code.replace("Digit", ""), 10);
        if (num >= 1 && num <= hotbarIds.length) {
          selectSlot(num - 1);
        }
      }
    });
    window.addEventListener("keyup", (e) => { keys[e.code] = false; });

    renderer.domElement.addEventListener("wheel", (e) => {
      if (isMenuOpen()) return;
      e.preventDefault();
      if (selectedSlot === -1) {
        selectSlot(0);
      } else {
        selectSlot(selectedSlot + (e.deltaY > 0 ? 1 : -1));
      }
    }, { passive: false });

    const raycaster = new THREE.Raycaster();
    const centerNDC = new THREE.Vector2(0, 0);
    const REACH = 6.5;

    function getAimTarget() {
      raycaster.setFromCamera(centerNDC, camera);
      const targets = [
        ...Object.values(instancedMeshes),
        ...(grassBladeInstancedMesh ? [grassBladeInstancedMesh] : []),
        ...mobs.flatMap((m) => m.children)
      ];
      const hits = raycaster.intersectObjects(targets, false);
      if (hits.length === 0 || hits[0].distance > REACH) return null;

      const hit = hits[0];
      if (hit.object.userData.mobRoot) {
        return { kind: "mob", mob: hit.object.userData.mobRoot, point: hit.point, normal: hit.face?.normal };
      }
      if (hit.object.userData.isInstancedTallGrass && typeof hit.instanceId === "number") {
        const meta = grassBladeMeta[hit.instanceId];
        if (meta) {
          return {
            kind: "tall_grass",
            key: meta.key,
            x: meta.x,
            y: meta.y,
            z: meta.z,
            point: hit.point,
            normal: hit.face?.normal
          };
        }
      }
      if (hit.object.userData.isInstancedBlocks && typeof hit.instanceId === "number") {
        const bType = hit.object.userData.blockType;
        const entry = instancedEntries[bType]?.[hit.instanceId];
        if (entry) {
          return { kind: "block", block: entry, point: hit.point, normal: hit.face?.normal };
        }
      }
      return null;
    }

    let bannerTimeout = null;
    function showStatus(msg) {
      statusBanner.textContent = msg;
      statusBanner.classList.add("show");
      clearTimeout(bannerTimeout);
      bannerTimeout = setTimeout(() => statusBanner.classList.remove("show"), 1800);
    }

    let leftMouseDown = false;
    let breakingBlock = null;
    let breakingGrassKey = null;
    let breakProgress = 0;

    function getMiningSpeedMultiplier(blk) {
      const favored = blk.favoredTool;
      if (selectedSlot === -1 || !hotbarIds[selectedSlot]) {
        return favored === "pickaxe" ? 0.35 : 1.0;
      }
      const itemId = hotbarIds[selectedSlot];
      if ((inventory[itemId] ?? 0) <= 0) {
        return favored === "pickaxe" ? 0.35 : 1.0;
      }
      const meta = getItemMeta(itemId);
      if (!meta.toolType) {
        return favored === "pickaxe" ? 0.35 : 1.0;
      }
      if (favored === meta.toolType) {
        return meta.miningMult;
      }
      return favored === "pickaxe" ? 0.45 : 0.75;
    }

    function swingHit() {
      triggerArmSwing();
      const target = getAimTarget();
      if (!target) return;

      if (target.kind === "mob") {
        const mob = target.mob;
        const eqId = selectedSlot !== -1 ? hotbarIds[selectedSlot] : null;
        const dmg = (eqId && getItemMeta(eqId).toolType === "axe") ? 2 : 1;
        mob.userData.hp -= dmg;

        const forward = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
        mob.position.x += forward.x * 0.55;
        mob.position.z += forward.z * 0.55;

        if (mob.userData.hp <= 0) {
          xpProgress = Math.min(1, xpProgress + 0.22);
          renderVitals();
          showStatus(`Você derrotou um(a) ${mob.userData.kind}!`);
          scene.remove(mob);
          const idx = mobs.indexOf(mob);
          if (idx !== -1) mobs.splice(idx, 1);
          setTimeout(() => createMob(mob.userData.kind), 3500);
        } else {
          showStatus(`Acertou ${mob.userData.kind} (HP: ${mob.userData.hp})`);
        }
      }
    }

    function playerIntersectsPoint(px, py, pz) {
      const feetY = camera.position.y - EYE_OFFSET;
      const headY = feetY + PLAYER_HEIGHT;
      const bMinX = px - 0.5, bMaxX = px + 0.5;
      const bMinY = py - 0.5, bMaxY = py + 0.5;
      const bMinZ = pz - 0.5, bMaxZ = pz + 0.5;

      const overlapX = (camera.position.x + PLAYER_RADIUS > bMinX) && (camera.position.x - PLAYER_RADIUS < bMaxX);
      const overlapY = (headY > bMinY) && (feetY < bMaxY);
      const overlapZ = (camera.position.z + PLAYER_RADIUS > bMinZ) && (camera.position.z - PLAYER_RADIUS < bMaxZ);
      return overlapX && overlapY && overlapZ;
    }

    function interactRightClick() {
      triggerArmSwing();
      const target = getAimTarget();
      if (!target) return;

      if (target.kind === "mob") {
        const kind = target.mob.userData.kind;
        const falas = {
          porco: "Porco olha para você: Oinc! Oinc!",
          galinha: "Galinha olha para você: Có-có-ricó!",
          vaca: "Vaca olha para você: Muuu!"
        };
        showStatus(falas[kind] || "Interagiu com o animal!");
        return;
      }

      if (target.kind === "tall_grass") {
        if (selectedSlot !== -1 && hotbarIds[selectedSlot]) {
          const itemId = hotbarIds[selectedSlot];
          const item = getItemMeta(itemId);
          if (item.placeable && (inventory[itemId] ?? 0) > 0 && !playerIntersectsPoint(target.x, target.y, target.z)) {
            addBlock(target.x, target.y, target.z, item.id, item.interactiveKind);
            inventory[itemId] -= 1;
            renderHotbar();
            showStatus(`Colocou ${item.label}!`);
          }
        }
        return;
      }

      if (target.kind === "block") {
        const blk = target.block;
        if (blk.interactiveKind === "crafting_table") {
          toggleInventory(true, true);
          return;
        }
        if (blk.interactiveKind === "chest") {
          blk.toggled = !blk.toggled;
          rebuildBlockTypeInstance(blk.instType);
          showStatus(blk.toggled ? "Abriu o baú!" : "Fechou o baú!");
          return;
        }
        if (blk.interactiveKind === "lever") {
          blk.toggled = !blk.toggled;
          showStatus(blk.toggled ? "Alavanca LIGADA!" : "Alavanca DESLIGADA!");
          return;
        }

        if (selectedSlot === -1 || !hotbarIds[selectedSlot]) {
          showStatus("Mão vazia — selecione um bloco na barra para colocar");
          return;
        }

        const itemId = hotbarIds[selectedSlot];
        const item = getItemMeta(itemId);
        if (!item.placeable) {
          showStatus(`${item.label} não é um bloco para colocar`);
          return;
        }

        if (target.normal) {
          if ((inventory[itemId] ?? 0) <= 0) {
            showStatus(`Sem ${item.label} no inventário!`);
            return;
          }
          const px = Math.round(blk.x + target.normal.x);
          const py = Math.round(blk.y + target.normal.y);
          const pz = Math.round(blk.z + target.normal.z);
          if (!playerIntersectsPoint(px, py, pz)) {
            addBlock(px, py, pz, item.id, item.interactiveKind);
            inventory[itemId] -= 1;
            renderHotbar();
            showStatus(`Colocou ${item.label}!`);
          }
        }
      }
    }

    renderer.domElement.addEventListener("mousedown", (e) => {
      if (isMenuOpen()) return;
      if (document.pointerLockElement !== renderer.domElement) {
        try {
          renderer.domElement.requestPointerLock?.();
        } catch (_) {}
      }
      lastClientX = e.clientX;
      lastClientY = e.clientY;

      if (e.button === 0) {
        leftMouseDown = true;
        swingHit();
      } else if (e.button === 2) {
        interactRightClick();
      }
    });

    window.addEventListener("mouseup", (e) => {
      if (e.button === 0) {
        clearBreakingState();
      }
    });

    renderer.domElement.addEventListener("contextmenu", (e) => e.preventDefault());

    function resolveHorizontalCollisions(axis) {
      const feetY = camera.position.y - EYE_OFFSET;
      const headY = feetY + PLAYER_HEIGHT;

      const minBx = Math.floor(camera.position.x - PLAYER_RADIUS - 1);
      const maxBx = Math.ceil(camera.position.x + PLAYER_RADIUS + 1);
      const minBy = Math.floor(feetY - 1);
      const maxBy = Math.ceil(headY + 1);
      const minBz = Math.floor(camera.position.z - PLAYER_RADIUS - 1);
      const maxBz = Math.ceil(camera.position.z + PLAYER_RADIUS + 1);

      for (let bx = minBx; bx <= maxBx; bx++) {
        for (let by = minBy; by <= maxBy; by++) {
          for (let bz = minBz; bz <= maxBz; bz++) {
            if (!blockDataMap.has(blockKey(bx, by, bz))) continue;

            const bMinX = bx - 0.5, bMaxX = bx + 0.5;
            const bMinY = by - 0.5, bMaxY = by + 0.5;
            const bMinZ = bz - 0.5, bMaxZ = bz + 0.5;

            const overlapY = (headY > bMinY + 0.03) && (feetY < bMaxY - 0.03);
            if (!overlapY) continue;

            if (axis === "x") {
              const overlapZ = (camera.position.z + PLAYER_RADIUS > bMinZ + 0.03) && (camera.position.z - PLAYER_RADIUS < bMaxZ - 0.03);
              if (!overlapZ) continue;

              if (camera.position.x + PLAYER_RADIUS > bMinX && camera.position.x < bx) {
                camera.position.x = bMinX - PLAYER_RADIUS;
              } else if (camera.position.x - PLAYER_RADIUS < bMaxX && camera.position.x > bx) {
                camera.position.x = bMaxX + PLAYER_RADIUS;
              }
            } else if (axis === "z") {
              const overlapX = (camera.position.x + PLAYER_RADIUS > bMinX + 0.03) && (camera.position.x - PLAYER_RADIUS < bMaxX - 0.03);
              if (!overlapX) continue;

              if (camera.position.z + PLAYER_RADIUS > bMinZ && camera.position.z < bz) {
                camera.position.z = bMinZ - PLAYER_RADIUS;
              } else if (camera.position.z - PLAYER_RADIUS < bMaxZ && camera.position.z > bz) {
                camera.position.z = bMaxZ + PLAYER_RADIUS;
              }
            }
          }
        }
      }
    }

    function resolveVerticalCollisions(dt, inWater) {
      const effGravity = inWater ? GRAVITY * 0.25 : GRAVITY;
      const maxFall = inWater ? -3.4 : TERMINAL_VELOCITY;
      velY = Math.max(maxFall, velY - effGravity * dt);
      if (inWater) {
        velY *= Math.pow(0.18, dt);
      }
      camera.position.y += velY * dt;
      grounded = false;

      let feetY = camera.position.y - EYE_OFFSET;
      let headY = feetY + PLAYER_HEIGHT;

      const minBx = Math.floor(camera.position.x - PLAYER_RADIUS);
      const maxBx = Math.floor(camera.position.x + PLAYER_RADIUS);
      const minBy = Math.floor(feetY - 1);
      const maxBy = Math.ceil(headY + 1);
      const minBz = Math.floor(camera.position.z - PLAYER_RADIUS);
      const maxBz = Math.floor(camera.position.z + PLAYER_RADIUS);

      for (let bx = minBx; bx <= maxBx; bx++) {
        for (let bz = minBz; bz <= maxBz; bz++) {
          for (let by = minBy; by <= maxBy; by++) {
            if (!blockDataMap.has(blockKey(bx, by, bz))) continue;

            const bMinX = bx - 0.5, bMaxX = bx + 0.5;
            const bMinY = by - 0.5, bMaxY = by + 0.5;
            const bMinZ = bz - 0.5, bMaxZ = bz + 0.5;

            const overlapX = (camera.position.x + PLAYER_RADIUS > bMinX + 0.03) && (camera.position.x - PLAYER_RADIUS < bMaxX - 0.03);
            const overlapZ = (camera.position.z + PLAYER_RADIUS > bMinZ + 0.03) && (camera.position.z - PLAYER_RADIUS < bMaxZ - 0.03);
            if (!overlapX || !overlapZ) continue;

            if (velY <= 0 && feetY <= bMaxY && headY > bMaxY) {
              camera.position.y = bMaxY + EYE_OFFSET;
              velY = 0;
              grounded = true;
              feetY = camera.position.y - EYE_OFFSET;
              headY = feetY + PLAYER_HEIGHT;
            } else if (velY > 0 && headY >= bMinY && feetY < bMinY) {
              camera.position.y = bMinY - PLAYER_HEIGHT + EYE_OFFSET;
              velY = 0;
              feetY = camera.position.y - EYE_OFFSET;
              headY = feetY + PLAYER_HEIGHT;
            }
          }
        }
      }

      const fallbackFloor = terrainHeight(Math.round(camera.position.x), Math.round(camera.position.z)) - 6;
      if (camera.position.y < fallbackFloor) {
        camera.position.y = terrainHeight(Math.round(camera.position.x), Math.round(camera.position.z)) + 0.5 + EYE_OFFSET;
        velY = 0;
        grounded = true;
      }
    }

    function updateOxygenAndWaterState(dt) {
      if (isDead) return { inWater: false, submerged: false };
      const rx = Math.round(camera.position.x);
      const rz = Math.round(camera.position.z);
      const wLevel = waterLevelForCell(rx, rz);
      const feetY = camera.position.y - EYE_OFFSET;

      const inWater = wLevel !== null && feetY <= wLevel + 0.35;
      const submerged = wLevel !== null && camera.position.y < wLevel + 0.32;

      if (submerged) {
        swimStateLabel.textContent = "🌊 Submerso";
        oxygen = Math.max(0, oxygen - 14 * dt);
        if (oxygen <= 0) {
          drownDamageAccum += dt;
          if (drownDamageAccum >= 1.1) {
            drownDamageAccum = 0;
            health = Math.max(0, health - 2);
            renderVitals();
            if (health <= 0) {
              triggerDeath();
              return { inWater, submerged };
            }
            showStatus("💧 Sem oxigênio! Suba para respirar!");
          }
        } else {
          drownDamageAccum = 0;
        }
      } else if (inWater) {
        swimStateLabel.textContent = "🏊 Nadando";
        drownDamageAccum = 0;
        oxygen = Math.min(MAX_OXYGEN, oxygen + 38 * dt);
      } else {
        swimStateLabel.textContent = "Em terra";
        drownDamageAccum = 0;
        oxygen = Math.min(MAX_OXYGEN, oxygen + 42 * dt);
      }

      updateOxygenUI(submerged);
      return { inWater, submerged };
    }

    function updatePlayer(dt) {
      if (isMenuOpen()) return;

      const { inWater } = updateOxygenAndWaterState(dt);
      if (isDead) return;

      const speed = inWater ? 3.5 : 6.0;
      const forward = new THREE.Vector3(0, 0, -1).applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
      const right = new THREE.Vector3(1, 0, 0).applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw);

      const move = new THREE.Vector3();
      if (keys["KeyW"] || keys["ArrowUp"]) move.add(forward);
      if (keys["KeyS"] || keys["ArrowDown"]) move.sub(forward);
      if (keys["KeyD"] || keys["ArrowRight"]) move.add(right);
      if (keys["KeyA"] || keys["ArrowLeft"]) move.sub(right);

      const isMoving = move.lengthSq() > 0;
      if (isMoving) {
        move.normalize().multiplyScalar(speed * dt);
        camera.position.x += move.x;
        resolveHorizontalCollisions("x");
        camera.position.z += move.z;
        resolveHorizontalCollisions("z");
        walkBobTime += dt * (inWater ? 5.5 : 9);

        hungerDrainAccum += dt;
        if (hungerDrainAccum >= 22 && hunger > 0) {
          hungerDrainAccum = 0;
          hunger = Math.max(0, hunger - 1);
          renderVitals();
        }
      }

      resolveVerticalCollisions(dt, inWater);

      if (keys["Space"]) {
        if (inWater) {
          velY = Math.min(3.8, velY + 13.5 * dt);
          grounded = false;
        } else if (grounded) {
          velY = JUMP_VELOCITY;
          grounded = false;
          hungerDrainAccum += 0.6;
        }
      }

      let swingPitch = 0;
      let swingYaw = 0;
      let swingZ = 0;
      if (armSwingTimer > 0) {
        armSwingTimer = Math.max(0, armSwingTimer - dt);
        const t = 1 - armSwingTimer / ARM_SWING_DURATION;
        const arc = Math.sin(t * Math.PI);
        swingPitch = -arc * 0.78;
        swingYaw = -arc * 0.35;
        swingZ = -arc * 0.14;
      }

      const bobY = isMoving ? Math.sin(walkBobTime) * (inWater ? 0.016 : 0.025) : 0;
      armPivot.position.set(0.46, -0.36 + bobY, -0.58 + swingZ);
      armPivot.rotation.set(0.15 + swingPitch, -0.25 + swingYaw, 0.08);
    }

    function updateBreaking(dt) {
      if (isMenuOpen()) return;
      const target = getAimTarget();
      if (!target) {
        targetLabel.textContent = "Nenhum";
        breakingBlock = null;
        breakingGrassKey = null;
        breakProgress = 0;
        breakBarWrap.style.display = "none";
        return;
      }

      if (target.kind === "mob") {
        targetLabel.textContent = `${target.mob.userData.kind.toUpperCase()} (HP ${target.mob.userData.hp})`;
        breakingBlock = null;
        breakingGrassKey = null;
        breakProgress = 0;
        breakBarWrap.style.display = "none";
        return;
      }

      if (target.kind === "tall_grass") {
        targetLabel.textContent = "Planta: Grama Alta";
        if (leftMouseDown) {
          if (armSwingTimer <= 0.04) triggerArmSwing();
          if (breakingGrassKey !== target.key) {
            breakingGrassKey = target.key;
            breakingBlock = null;
            breakProgress = 0;
          }
          breakProgress += dt * 3.0;
          breakBarWrap.style.display = "block";
          breakBar.style.width = `${Math.min(100, (breakProgress / 0.35) * 100)}%`;

          if (breakProgress >= 0.35) {
            removeTallGrassByKey(target.key);
            spawnDroppedItem(target.x, target.y, target.z, "tall_grass");
            showStatus("Grama Alta coletada!");
            breakingGrassKey = null;
            breakProgress = 0;
            breakBarWrap.style.display = "none";
          }
        } else {
          breakBarWrap.style.display = "none";
        }
        return;
      }

      const blk = target.block;
      targetLabel.textContent = `Bloco: ${getItemMeta(blk.type).label}`;

      if (leftMouseDown) {
        if (armSwingTimer <= 0.04) triggerArmSwing();

        if (breakingBlock !== blk) {
          breakingBlock = blk;
          breakingGrassKey = null;
          breakProgress = 0;
        }
        breakProgress += dt * getMiningSpeedMultiplier(blk);
        breakBarWrap.style.display = "block";
        const ratio = Math.min(1, breakProgress / blk.hp);
        breakBar.style.width = `${ratio * 100}%`;

        if (breakProgress >= blk.hp) {
          const bType = blk.type;
          const dropPos = { x: blk.x, y: blk.y, z: blk.z };
          removeBlock(blk);
          spawnDroppedItem(dropPos.x, dropPos.y, dropPos.z, bType);
          showStatus(`${getItemMeta(bType).label} dropou no chão — chegue perto para pegar!`);
          breakingBlock = null;
          breakProgress = 0;
          breakBarWrap.style.display = "none";
        }
      } else {
        breakBarWrap.style.display = "none";
      }
    }

    function updateMobs(dt) {
      for (const mob of mobs) {
        mob.userData.moveTimer -= dt;
        if (mob.userData.moveTimer <= 0) {
          mob.userData.walking = !mob.userData.walking;
          mob.userData.moveTimer = Math.random() * 2.5 + 1;
          if (mob.userData.walking) {
            mob.rotation.y = Math.random() * Math.PI * 2;
          }
        }

        if (mob.userData.walking) {
          const step = mob.userData.speed * dt;
          const nextX = Math.max(-WORLD_RADIUS + 2, Math.min(WORLD_RADIUS - 2, mob.position.x + Math.sin(mob.rotation.y) * step));
          const nextZ = Math.max(-WORLD_RADIUS + 2, Math.min(WORLD_RADIUS - 2, mob.position.z + Math.cos(mob.rotation.y) * step));

          const groundAhead = terrainHeight(Math.round(nextX), Math.round(nextZ)) + 0.5;
          const hasTrunkAhead = blockDataMap.has(blockKey(Math.round(nextX), Math.round(groundAhead + 0.5), Math.round(nextZ)));
          const isWaterAhead = isLakeCell(Math.round(nextX), Math.round(nextZ));

          if (!hasTrunkAhead && !isWaterAhead) {
            mob.position.x = nextX;
            mob.position.z = nextZ;
            mob.userData.walkCycle += dt * (mob.userData.kind === "galinha" ? 14 : 9);
          } else {
            mob.rotation.y += Math.PI * 0.6;
          }
        }

        for (const leg of mob.userData.legs) {
          if (mob.userData.walking) {
            leg.mesh.rotation.x = Math.sin(mob.userData.walkCycle + leg.phase) * 0.65;
          } else {
            leg.mesh.rotation.x = 0;
          }
        }

        mob.position.y = terrainHeight(Math.round(mob.position.x), Math.round(mob.position.z)) + 0.5;
      }
    }

    let lastTime = performance.now();
    function animate(now) {
      const dt = Math.min(0.05, (now - lastTime) / 1000);
      lastTime = now;

      updateDayNightCycle(dt);
      updatePlayer(dt);
      updateBreaking(dt);
      updateDroppedItems(dt);
      updateMobs(dt);

      renderer.render(scene, camera);
      requestAnimationFrame(animate);
    }

    requestAnimationFrame(animate);
  </script>
</body>
</html>
"""

components.html(GAME_HTML, height=670, scrolling=False)
