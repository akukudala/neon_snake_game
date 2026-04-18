import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Neon Snake", page_icon="🐍", layout="centered")

st.markdown(
    """
    <style>
    .stApp { background: #0a0014; }
    h1 {
        color: #00fff0;
        text-align: center;
        font-family: 'Courier New', monospace;
        text-shadow: 0 0 10px #00fff0, 0 0 20px #00fff0, 0 0 40px #ff00ff;
        letter-spacing: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("NEON SNAKE")

GAME_HTML = """
<!DOCTYPE html>
<html>
<head>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: #0a0014;
    font-family: 'Courier New', monospace;
    color: #00fff0;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 10px;
    user-select: none;
  }
  .hud {
    display: flex;
    gap: 40px;
    margin-bottom: 12px;
    font-size: 18px;
    letter-spacing: 3px;
  }
  .hud span.label { color: #ff00ff; text-shadow: 0 0 8px #ff00ff; }
  .hud span.value { color: #00fff0; text-shadow: 0 0 8px #00fff0; }
  canvas {
    background: #05000f;
    border: 2px solid #ff00ff;
    border-radius: 8px;
    box-shadow:
      0 0 20px #ff00ff,
      0 0 40px rgba(255, 0, 255, 0.5),
      inset 0 0 30px rgba(255, 0, 255, 0.15);
  }
  .controls {
    margin-top: 14px;
    font-size: 12px;
    letter-spacing: 2px;
    color: #7a7a9a;
    text-align: center;
  }
  .overlay {
    position: absolute;
    pointer-events: none;
    color: #fff;
    font-size: 36px;
    letter-spacing: 6px;
    text-shadow: 0 0 15px #00fff0, 0 0 30px #ff00ff;
  }
  button.restart {
    margin-top: 10px;
    background: transparent;
    color: #00fff0;
    border: 2px solid #00fff0;
    padding: 8px 20px;
    font-family: 'Courier New', monospace;
    letter-spacing: 3px;
    cursor: pointer;
    box-shadow: 0 0 10px #00fff0;
  }
  button.restart:hover {
    background: #00fff0;
    color: #0a0014;
  }
</style>
</head>
<body>
  <div class="hud">
    <div><span class="label">SCORE</span> <span class="value" id="score">0</span></div>
    <div><span class="label">BEST</span> <span class="value" id="best">0</span></div>
  </div>
  <canvas id="game" width="480" height="480" tabindex="0"></canvas>
  <button class="restart" id="restart">RESTART</button>
  <div class="controls">ARROW KEYS / WASD &nbsp;·&nbsp; SPACE TO PAUSE</div>

<script>
(() => {
  const canvas = document.getElementById('game');
  const ctx = canvas.getContext('2d');
  const scoreEl = document.getElementById('score');
  const bestEl = document.getElementById('best');
  const restartBtn = document.getElementById('restart');

  const CELL = 20;
  const COLS = canvas.width / CELL;
  const ROWS = canvas.height / CELL;

  let snake, dir, nextDir, food, score, best, alive, paused, tickMs, lastTick;

  best = parseInt(localStorage.getItem('neon_snake_best') || '0', 10);
  bestEl.textContent = best;

  function reset() {
    snake = [{x: 10, y: 12}, {x: 9, y: 12}, {x: 8, y: 12}];
    dir = {x: 1, y: 0};
    nextDir = dir;
    score = 0;
    alive = true;
    paused = false;
    tickMs = 110;
    placeFood();
    scoreEl.textContent = score;
    lastTick = performance.now();
  }

  function placeFood() {
    while (true) {
      const f = {
        x: Math.floor(Math.random() * COLS),
        y: Math.floor(Math.random() * ROWS),
      };
      if (!snake.some(s => s.x === f.x && s.y === f.y)) {
        food = f;
        return;
      }
    }
  }

  function step() {
    dir = nextDir;
    const head = {x: snake[0].x + dir.x, y: snake[0].y + dir.y};

    if (head.x < 0 || head.x >= COLS || head.y < 0 || head.y >= ROWS) {
      alive = false; return;
    }
    if (snake.some(s => s.x === head.x && s.y === head.y)) {
      alive = false; return;
    }

    snake.unshift(head);
    if (head.x === food.x && head.y === food.y) {
      score += 10;
      scoreEl.textContent = score;
      if (score > best) {
        best = score;
        bestEl.textContent = best;
        localStorage.setItem('neon_snake_best', best);
      }
      if (tickMs > 55) tickMs -= 2;
      placeFood();
    } else {
      snake.pop();
    }
  }

  function drawGrid() {
    ctx.fillStyle = '#05000f';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = 'rgba(255, 0, 255, 0.06)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= COLS; i++) {
      ctx.beginPath();
      ctx.moveTo(i * CELL, 0);
      ctx.lineTo(i * CELL, canvas.height);
      ctx.stroke();
    }
    for (let j = 0; j <= ROWS; j++) {
      ctx.beginPath();
      ctx.moveTo(0, j * CELL);
      ctx.lineTo(canvas.width, j * CELL);
      ctx.stroke();
    }
  }

  function neonRect(x, y, color, glow) {
    ctx.shadowColor = glow;
    ctx.shadowBlur = 18;
    ctx.fillStyle = color;
    ctx.fillRect(x * CELL + 2, y * CELL + 2, CELL - 4, CELL - 4);
    ctx.shadowBlur = 0;
  }

  function draw() {
    drawGrid();

    // food — magenta pulse
    const t = performance.now() / 300;
    const pulse = 0.6 + 0.4 * Math.sin(t);
    ctx.shadowColor = '#ff00ff';
    ctx.shadowBlur = 25 * pulse;
    ctx.fillStyle = '#ff00ff';
    ctx.beginPath();
    ctx.arc(
      food.x * CELL + CELL / 2,
      food.y * CELL + CELL / 2,
      CELL / 2 - 3,
      0, Math.PI * 2
    );
    ctx.fill();
    ctx.shadowBlur = 0;

    // snake — cyan, head brighter
    snake.forEach((seg, i) => {
      if (i === 0) {
        neonRect(seg.x, seg.y, '#aaffff', '#00fff0');
      } else {
        const fade = 1 - i / (snake.length + 4);
        ctx.shadowColor = '#00fff0';
        ctx.shadowBlur = 12;
        ctx.fillStyle = `rgba(0, 255, 240, ${Math.max(0.35, fade)})`;
        ctx.fillRect(seg.x * CELL + 3, seg.y * CELL + 3, CELL - 6, CELL - 6);
        ctx.shadowBlur = 0;
      }
    });

    if (!alive || paused) {
      ctx.fillStyle = 'rgba(10, 0, 20, 0.55)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.textAlign = 'center';
      ctx.font = 'bold 40px Courier New';
      ctx.shadowColor = alive ? '#00fff0' : '#ff00ff';
      ctx.shadowBlur = 20;
      ctx.fillStyle = alive ? '#00fff0' : '#ff00ff';
      ctx.fillText(
        alive ? 'PAUSED' : 'GAME OVER',
        canvas.width / 2, canvas.height / 2
      );
      ctx.font = '16px Courier New';
      ctx.fillStyle = '#ffffff';
      ctx.fillText(
        alive ? 'press space' : 'press restart or any arrow',
        canvas.width / 2, canvas.height / 2 + 30
      );
      ctx.shadowBlur = 0;
    }
  }

  function loop(now) {
    if (alive && !paused && now - lastTick >= tickMs) {
      step();
      lastTick = now;
    }
    draw();
    requestAnimationFrame(loop);
  }

  function setDir(nx, ny) {
    if (nx === -dir.x && ny === -dir.y) return; // no 180°
    nextDir = {x: nx, y: ny};
  }

  window.addEventListener('keydown', (e) => {
    const k = e.key.toLowerCase();
    if (['arrowup','arrowdown','arrowleft','arrowright',' '].includes(e.key.toLowerCase()) ||
        ['w','a','s','d',' '].includes(k)) {
      e.preventDefault();
    }
    if (!alive && (k.startsWith('arrow') || 'wasd'.includes(k))) {
      reset();
      return;
    }
    if (k === 'arrowup' || k === 'w') setDir(0, -1);
    else if (k === 'arrowdown' || k === 's') setDir(0, 1);
    else if (k === 'arrowleft' || k === 'a') setDir(-1, 0);
    else if (k === 'arrowright' || k === 'd') setDir(1, 0);
    else if (k === ' ') { if (alive) paused = !paused; }
  });

  restartBtn.addEventListener('click', () => {
    reset();
    canvas.focus();
  });

  canvas.focus();
  reset();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=620, scrolling=False)

st.caption("Click the board once, then use arrow keys or WASD. Space to pause.")
