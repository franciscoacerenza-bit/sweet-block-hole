package com.sweet.blockhole

import android.content.Context
import android.graphics.*
import android.view.MotionEvent
import android.view.View
import kotlin.math.*
import kotlin.random.Random

enum class CakeFlavor(val primary: Int, val secondary: Int, val accent: Int, val sideColor: Int) {
    STRAWBERRY(Color.parseColor("#FF7EB3"), Color.parseColor("#FFF5F8"), Color.parseColor("#FF2E63"), Color.parseColor("#D94E86")),
    CHOCOLATE(Color.parseColor("#6B3E26"), Color.parseColor("#3E2012"), Color.parseColor("#E63946"), Color.parseColor("#472615")),
    CREAM(Color.parseColor("#FFF3D6"), Color.parseColor("#F5C97B"), Color.parseColor("#FF4D6D"), Color.parseColor("#D9B26F")),
    MINT(Color.parseColor("#7AE582"), Color.parseColor("#E8FFF0"), Color.parseColor("#2EC4B6"), Color.parseColor("#4EB857")),
    BLUEBERRY(Color.parseColor("#A084E8"), Color.parseColor("#EDE4FF"), Color.parseColor("#4361EE"), Color.parseColor("#7357BD")),
    PEACH(Color.parseColor("#FFB570"), Color.parseColor("#FFF0E0"), Color.parseColor("#FF7B00"), Color.parseColor("#D68842"))
}

data class PieceTemplate(val cells: List<Pair<Int, Int>>)

class TraySlot(
    val template: PieceTemplate,
    val flavor: CakeFlavor,
    var filledCount: Int = 0
) {
    val isReady: Boolean get() = filledCount >= template.cells.size
}

data class PitCake(
    var nx: Float, // Coordenada normalizada 0..1 dentro de la arena
    var ny: Float,
    var vx: Float,
    var vy: Float,
    val flavor: CakeFlavor,
    var scale: Float = 1f
)

data class Sparkle(
    var x: Float,
    var y: Float,
    var vx: Float,
    var vy: Float,
    var life: Float,
    val color: Int,
    val isHeart: Boolean = false
)

class GameView(context: Context, private val sound: SoundEngine) : View(context) {

    private var lang = 0
    private val langNames = arrayOf("Castellano", "English", "Português", "中文")
    private val tPlay = arrayOf("JUGAR", "PLAY", "JOGAR", "开始游戏")
    private val tLevel = arrayOf("Nivel", "Level", "Nível", "关卡")
    private val tLines = arrayOf("Líneas", "Lines", "Linhas", "消除行")
    private val tScore = arrayOf("Puntos", "Score", "Pontos", "分数")
    private val tClear = arrayOf("¡Nivel Superado!", "Level Clear!", "Nível Concluído!", "关卡完成！")
    private val tNext = arrayOf("Siguiente Nivel", "Next Level", "Próximo Nível", "下一关")
    private val tGameOver = arrayOf("¡Sin espacio!", "No Moves Left!", "Sem Espaço!", "没有空间了！")
    private val tRetry = arrayOf("Reintentar", "Retry", "Tentar de Novo", "重试")

    private var screenState = 0 // 0=Inicio, 1=Jugando, 2=Nivel Superado, 3=Game Over

    private val gridCols = 8
    private val gridRows = 8
    private val grid = Array(gridRows) { Array<CakeFlavor?>(gridCols) { null } }

    private val shapes = listOf(
        PieceTemplate(listOf(0 to 0)),
        PieceTemplate(listOf(0 to 0, 1 to 0)),
        PieceTemplate(listOf(0 to 0, 0 to 1)),
        PieceTemplate(listOf(0 to 0, 1 to 0, 2 to 0)),
        PieceTemplate(listOf(0 to 0, 0 to 1, 0 to 2)),
        PieceTemplate(listOf(0 to 0, 1 to 0, 0 to 1)),
        PieceTemplate(listOf(0 to 0, 1 to 0, 1 to 1)),
        PieceTemplate(listOf(0 to 0, 1 to 0, 0 to 1, 1 to 1))
    )

    private val slots = arrayOfNulls<TraySlot>(3)
    private val pitCakes = mutableListOf<PitCake>()
    private val sparkles = mutableListOf<Sparkle>()

    private var level = 1
    private var linesCleared = 0
    private var linesTarget = 3
    private var score = 0
    private var animTime = 0f
    private var barkTimer = 0f
    private var lineFlashAlpha = 0f
    private var flashedRows = listOf<Int>()
    private var flashedCols = listOf<Int>()

    // Agujero negro (coordenadas normalizadas 0..1 dentro de la arena)
    private var holeNx = 0.5f
    private var holeNy = 0.5f
    private val baseHoleRadius = 36f
    private var holeRadius = 36f
    private var holeMouthOpen = 0f
    private var isHoldingHole = false
    private var zoom3D = 0f // 0f = vista 2D normal, 1f = pantalla completa 3D

    // Arrastrando ficha
    private var draggingSlotIndex = -1
    private var dragX = 0f
    private var dragY = 0f

    // Áreas en pantalla
    private var boardLeft = 0f
    private var boardTop = 0f
    private var cellSize = 0f
    private val trayRects = Array(3) { RectF() }
    private val pitRect = RectF()
    private val langBtnRects = Array(4) { RectF() }
    private val playBtnRect = RectF()
    private val nextBtnRect = RectF()
    private val muteBtnRect = RectF()

    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private var lastFrameMs = System.currentTimeMillis()

    init {
        isFocusable = true
    }

    private fun startNewGame() {
        level = 1
        score = 0
        sound.startBgm()
        setupLevel(1)
        screenState = 1
    }

    private fun setupLevel(lvl: Int) {
        level = lvl
        linesCleared = 0
        linesTarget = 2 + lvl
        holeRadius = baseHoleRadius
        isHoldingHole = false
        zoom3D = 0f
        for (r in 0 until gridRows) {
            for (c in 0 until gridCols) {
                grid[r][c] = null
            }
        }
        val prefill = min(14, (lvl - 1) * 2)
        val flavors = CakeFlavor.values()
        repeat(prefill) {
            val r = Random.nextInt(gridRows)
            val c = Random.nextInt(gridCols)
            if (r != 3 && c != 3) {
                grid[r][c] = flavors[Random.nextInt(flavors.size)]
            }
        }
        // Todas las ranuras empiezan vacías (filledCount = 0)
        for (i in 0 until 3) {
            slots[i] = createEmptySlot()
        }
        pitCakes.clear()
        sparkles.clear()
        holeNx = 0.5f
        holeNy = 0.5f
        refillPit()
    }

    private fun createEmptySlot(): TraySlot {
        val tpl = shapes[Random.nextInt(shapes.size)]
        val flv = CakeFlavor.values()[Random.nextInt(CakeFlavor.values().size)]
        return TraySlot(tpl, flv, 0)
    }

    private fun refillPit() {
        while (pitCakes.size < 8) {
            val neededFlavors = slots.filterNotNull().filter { !it.isReady }.map { it.flavor }
            val flavor = if (neededFlavors.isNotEmpty() && Random.nextFloat() < 0.78f) {
                neededFlavors[Random.nextInt(neededFlavors.size)]
            } else {
                CakeFlavor.values()[Random.nextInt(CakeFlavor.values().size)]
            }
            var nx = 0.12f + Random.nextFloat() * 0.76f
            var ny = 0.14f + Random.nextFloat() * 0.72f
            if (hypot(nx - holeNx, ny - holeNy) < 0.25f) {
                nx = if (holeNx < 0.5f) 0.82f else 0.18f
            }
            pitCakes.add(
                PitCake(
                    nx = nx,
                    ny = ny,
                    vx = (Random.nextFloat() - 0.5f) * 0.08f,
                    vy = (Random.nextFloat() - 0.5f) * 0.08f,
                    flavor = flavor
                )
            )
        }
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        super.onSizeChanged(w, h, oldw, oldh)
        val wf = w.toFloat()
        val hf = h.toFloat()

        muteBtnRect.set(wf - 125f, 28f, wf - 28f, 92f)

        val boardMaxW = wf * 0.88f
        val boardMaxH = hf * 0.42f
        val boardDim = min(boardMaxW, boardMaxH)
        cellSize = boardDim / gridCols
        boardLeft = (wf - boardDim) / 2f
        boardTop = hf * 0.115f

        val trayTop = boardTop + boardDim + hf * 0.025f
        val trayH = hf * 0.135f
        val slotW = (wf * 0.88f) / 3f
        val trayStartX = wf * 0.06f
        for (i in 0 until 3) {
            trayRects[i].set(
                trayStartX + i * slotW + 8f,
                trayTop,
                trayStartX + (i + 1) * slotW - 8f,
                trayTop + trayH
            )
        }

        val pitTop = trayTop + trayH + hf * 0.022f
        pitRect.set(wf * 0.06f, pitTop, wf * 0.94f, hf - 28f)
        if (pitCakes.isEmpty()) refillPit()

        val btnW = wf * 0.38f
        val btnH = 86f
        val startY = hf * 0.54f
        for (i in 0 until 4) {
            val col = i % 2
            val row = i / 2
            val bx = wf * 0.5f + (if (col == 0) -btnW - 14f else 14f)
            val by = startY + row * (btnH + 22f)
            langBtnRects[i].set(bx, by, bx + btnW, by + btnH)
        }
        playBtnRect.set(wf * 0.22f, startY + 2 * (btnH + 22f) + 26f, wf * 0.78f, startY + 2 * (btnH + 22f) + 126f)
        nextBtnRect.set(wf * 0.24f, hf * 0.66f, wf * 0.76f, hf * 0.74f)
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val now = System.currentTimeMillis()
        val dt = ((now - lastFrameMs).coerceIn(1, 50)) / 1000f
        lastFrameMs = now
        animTime += dt

        updateSimulation(dt)

        val bgGrad = LinearGradient(
            0f, 0f, 0f, height.toFloat(),
            Color.parseColor("#FFD6E7"),
            Color.parseColor("#FFEBF3"),
            Shader.TileMode.CLAMP
        )
        paint.shader = bgGrad
        canvas.drawRect(0f, 0f, width.toFloat(), height.toFloat(), paint)
        paint.shader = null

        if (screenState == 0) {
            drawStartScreen(canvas)
        } else {
            if (zoom3D < 0.98f) {
                drawGameplay2D(canvas)
            }
            if (zoom3D > 0.02f) {
                drawFullScreen3DPit(canvas, zoom3D)
            }
            if (screenState == 2) {
                drawLevelCompleteOverlay(canvas)
            } else if (screenState == 3) {
                drawGameOverOverlay(canvas)
            }
        }

        drawSparkles(canvas)
        postInvalidateOnAnimation()
    }

    private fun updateSimulation(dt: Float) {
        val targetZoom = if (isHoldingHole && screenState == 1) 1f else 0f
        zoom3D += (targetZoom - zoom3D) * min(1f, dt * 11f)

        if (lineFlashAlpha > 0f) lineFlashAlpha = max(0f, lineFlashAlpha - dt * 2.2f)
        MotionEvent.ACTION_CANCEL) && screenState == 1) {
if (isHoldingHole) {
isHoldingHole = false
return true
}
if (draggingSlotIndex in 0..2) {
val slot = slots[draggingSlotIndex]
if (slot != null) {
val pos = getDropGridPos(slot)
if (pos != null && canPlace(slot.template, pos.first, pos.second)) {
for ((dc, dr) in slot.template.cells) {
grid[pos.second + dr][pos.first + dc] = slot.flavor
}
sound.playPlace()
slots[draggingSlotIndex] = createEmptySlot()
refillPit()
checkAndClearLines()
if (screenState == 1 && !checkAnyMovePossible()) {
screenState = 3
}
}
}
draggingSlotIndex = -1
return true
}
}
return true
}
}
