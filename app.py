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
    "1-6/Scroll: trocar item | 0 ou X: desequipar | E: inventário/craft | Botão direito na Bancada: 3x3"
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
      bottom: 136px;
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
      gap: 6px;
      z-index: 15;
    }
    #oxygen-wrap {
      display: none;
      align-items: center;
      gap: 8px;
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid rgba(56, 189, 248, 0.45);
      padding: 5px 10px;
      border-radius: 8px;
      font-size: 11px;
      font-weight: 700;
      color: #7dd3fc;
    }
    #oxygen-wrap.active { display: flex; }
    #oxygen-track {
      flex: 1;
      height: 8px;
      background: rgba(15, 23, 42, 0.95);
      border-radius: 999px;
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
      padding: 0 4px;
      pointer-events: none;
    }
    .vital-bar {
      display: flex;
      align-items: center;
      gap: 3px;
      background: rgba(15, 23, 42, 0.65);
      padding: 3px 6px;
      border-radius: 6px;
      border: 1px solid rgba(148, 163, 184, 0.2);
    }
    .pixel-icon {
      width: 16px;
      height: 16px;
      image-rendering: pixelated;
      display: block;
    }
    #hotbar-wrap {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    #hotbar {
      display: flex;
      gap: 8px;
      background: rgba(15, 23, 42, 0.88);
      border: 1px solid rgba(148, 163, 184, 0.3);
      padding: 8px 10px;
      border-radius: 12px;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
    }
    #open-inv-btn {
      height: 74px;
      padding: 0 14px;
      border-radius: 12px;
      border: 2px solid #475569;
      background: rgba(15, 23, 42, 0.9);
      color: #f8fafc;
      font-size: 12px;
      font-weight: 700;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 4px;
      cursor: pointer;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
      transition: transform 0.1s ease, border-color 0.12s ease, background 0.12s ease;
    }
    #open-inv-btn:hover {
      border-color: #4ade80;
      background: rgba(30, 41, 59, 0.95);
      transform: translateY(-2px);
    }
    .slot {
      position: relative;
      width: 58px;
      height: 58px;
      border-radius: 8px;
      background: rgba(30, 41, 59, 0.85);
      border: 2px solid #334155;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: transform 0.1s ease, border-color 0.12s ease, background 0.12s ease;
    }
    .slot:hover { border-color: #94a3b8; }
    .slot.active {
      border-color: #4ade80;
      background: rgba(34, 197, 94, 0.2);
      transform: translateY(-3px);
    }
    .slot-key {
      position: absolute;
      top: 3px;
      left: 5px;
      font-size: 10px;
      font-weight: 700;
      color: #94a3b8;
    }
    .slot-count {
      position: absolute;
      bottom: 2px;
      right: 5px;
      font-size: 10px;
      font-weight: 800;
      color: #f8fafc;
      text-shadow: 0 1px 2px #000;
    }
    .slot-swatch {
      width: 24px;
      height: 24px;
      border-radius: 4px;
      border: 1px solid rgba(255, 255, 255, 0.35);
      margin-top: 2px;
    }
    .slot-name {
      font-size: 9px;
      color: #e2e8f0;
      margin-top: 2px;
      font-weight: 600;
      text-align: center;
      max-width: 54px;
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
      <div id="hotbar-wrap">
        <div id="hotbar"></div>
        <button id="open-inv-btn" type="button" title="Abrir Inventário e Craft (E)">
          <span style="font-size:20px;">🎒</span>
          <span>Inventário</span>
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
      hotbarIds = [null, null, null, null, null, null];
      selectedSlot = -1;
    }

    function revivePlayer() {
      isDead = false;
      deathOverlay.classList.remove("open");
      clearInventoryCompletely();
      health = 20;
      hunger = 20;
      hungerDrainAccum = 0;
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
      { id: "dirt", label: "Terra", color: "#854d0e", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "wood", label: "Madeira", color: "#92400e", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "leaves", label: "Folhas", color: "#15803d", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "tall_grass", label: "Grama Alta", color: "#4ade80", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "stone", label: "Pedra", color: "#64748b", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
      { id: "grass", label: "Grama", color: "#22c55e", placeable: true, interactiveKind: null, toolType: null, miningMult: 1 },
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

    let hotbarIds = ["dirt", "wood", "stone", "crafting_table", "chest", "lever"];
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

    let dayPhase = 0.25;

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

    function updateDayNightCycle(dt) {
      if (settings.dayMode === "cycle") {
        dayPhase = (dayPhase + dt * 0.025 * settings.cycleSpeed) % 1.0;
      } else if (settings.dayMode === "day") {
        dayPhase = 0.25;
      } else if (settings.dayMode === "night") {
        dayPhase = 0.75;
      }

      const sunAngle = dayPhase * Math.PI * 2;
      const sunHeight = Math.sin(sunAngle);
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
      dayPhase = 0.25;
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
      ctx.fillStyle = "#22c55e";
      ctx.fillRect(0, 0, 16, 16);
      const shades = ["#16a34a", "#4ade80", "#15803d"];
      for (let i = 0; i < 42; i++) {
        ctx.fillStyle = shades[i % shades.length];
        ctx.fillRect((i * 7) % 16, (i * 11) % 16, 1, 1);
      }
    });

    const dirtTex = makePixelTexture((ctx) => {
      ctx.fillStyle = "#7c4a1c";
      ctx.fillRect(0, 0, 16, 16);
      const shades = ["#5c3310", "#925a27", "#6b3d15"];
      for (let i = 0; i < 46; i++) {
        ctx.fillStyle = shades[i % shades.length];
        ctx.fillRect((i * 5) % 16, (i * 9) % 16, 2, 1);
      }
    });

    const grassSideTex = makePixelTexture((ctx) => {
      ctx.fillStyle = "#7c4a1c";
      ctx.fillRect(0, 0, 16, 16);
      for (let i = 0; i < 36; i++) {
        ctx.fillStyle = i % 2 === 0 ? "#5c3310" : "#925a27";
        ctx.fillRect((i * 5) % 16, 4 + ((i * 7) % 12), 2, 1);
      }
      ctx.fillStyle = "#22c55e";
      ctx.fillRect(0, 0, 16, 4);
      for (let x = 0; x < 16; x++) {
        const drop = (x * 3) % 3;
        ctx.fillStyle = x % 2 === 0 ? "#16a34a" : "#4ade80";
        ctx.fillRect(x, 3, 1, drop);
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
      ctx.fillRect
