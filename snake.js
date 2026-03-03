const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");
const scoreNode = document.getElementById("score");
const bestNode = document.getElementById("best");
const statusNode = document.getElementById("status");

const gridSize = 20;
const tileCount = canvas.width / gridSize;
const gameSpeed = 120;

let snake;
let food;
let direction;
let nextDirection;
let score;
let bestScore = Number(localStorage.getItem("snakeBest") || 0);
let gameOver;
let paused;
let started;

bestNode.textContent = String(bestScore);

function resetGame() {
  snake = [
    { x: 10, y: 10 },
    { x: 9, y: 10 },
    { x: 8, y: 10 },
  ];
  direction = { x: 0, y: 0 };
  nextDirection = { x: 0, y: 0 };
  score = 0;
  gameOver = false;
  paused = false;
  started = false;
  scoreNode.textContent = "0";
  statusNode.textContent = "Нажмите любую стрелку, чтобы начать.";
  placeFood();
  draw();
}

function placeFood() {
  do {
    food = {
      x: Math.floor(Math.random() * tileCount),
      y: Math.floor(Math.random() * tileCount),
    };
  } while (snake.some((segment) => segment.x === food.x && segment.y === food.y));
}

function drawCell(x, y, color) {
  ctx.fillStyle = color;
  ctx.fillRect(x * gridSize + 1, y * gridSize + 1, gridSize - 2, gridSize - 2);
}

function draw() {
  ctx.fillStyle = "#14213d";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  drawCell(food.x, food.y, "#ef476f");
  snake.forEach((segment, index) => {
    drawCell(segment.x, segment.y, index === 0 ? "#06d6a0" : "#4cc9f0");
  });
}

function tick() {
  if (gameOver || paused || !started) {
    draw();
    return;
  }

  direction = nextDirection;
  const head = {
    x: snake[0].x + direction.x,
    y: snake[0].y + direction.y,
  };

  const hitWall = head.x < 0 || head.x >= tileCount || head.y < 0 || head.y >= tileCount;
  const hitSelf = snake.some((segment) => segment.x === head.x && segment.y === head.y);

  if (hitWall || hitSelf) {
    gameOver = true;
    statusNode.textContent = "Игра окончена. Нажмите Enter, чтобы сыграть ещё раз.";
    draw();
    return;
  }

  snake.unshift(head);

  if (head.x === food.x && head.y === food.y) {
    score += 1;
    if (score > bestScore) {
      bestScore = score;
      localStorage.setItem("snakeBest", String(bestScore));
      bestNode.textContent = String(bestScore);
    }
    scoreNode.textContent = String(score);
    statusNode.textContent = "Отлично!";
    placeFood();
  } else {
    snake.pop();
  }

  draw();
}

function setDirection(newDirection) {
  if (!started) {
    started = true;
    statusNode.textContent = "Удачи!";
  }

  const isReverse = newDirection.x === -direction.x && newDirection.y === -direction.y;
  if (!isReverse) {
    nextDirection = newDirection;
  }
}

window.addEventListener("keydown", (event) => {
  const key = event.key.toLowerCase();

  if (key === " " || key === "spacebar") {
    if (!gameOver && started) {
      paused = !paused;
      statusNode.textContent = paused ? "Пауза" : "Игра продолжается";
    }
    return;
  }

  if (key === "enter" && gameOver) {
    resetGame();
    return;
  }

  if (paused || gameOver) {
    return;
  }

  if (key === "arrowup" || key === "w") setDirection({ x: 0, y: -1 });
  if (key === "arrowdown" || key === "s") setDirection({ x: 0, y: 1 });
  if (key === "arrowleft" || key === "a") setDirection({ x: -1, y: 0 });
  if (key === "arrowright" || key === "d") setDirection({ x: 1, y: 0 });
});

resetGame();
setInterval(tick, gameSpeed);
