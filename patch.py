import os, re, glob, math, wave
import numpy as np
import cairosvg
from PIL import Image, ImageDraw

gv_p = "app/src/main/java/com/sweet/blockhole/GameView.kt"
gv = open(gv_p).read()
gv = gv.replace('arrayOf("Castellano", "English", "Português", "中文")', 'arrayOf("English", "Castellano", "Português", "中文")')
gv = gv.replace('arrayOf("JUGAR", "PLAY", "JOGAR", "开始游戏")', 'arrayOf("PLAY", "JUGAR", "JOGAR", "开始游戏")')
gv = gv.replace('arrayOf("Nivel", "Level", "Nível", "关卡")', 'arrayOf("Level", "Nivel", "Nível", "关卡")')
gv = gv.replace('arrayOf("Líneas", "Lines", "Linhas", "消除行")', 'arrayOf("Lines", "Líneas", "Linhas", "消除行")')
gv = gv.replace('arrayOf("Puntos", "Score", "Pontos", "分数")', 'arrayOf("Score", "Puntos", "Pontos", "分数")')
gv = gv.replace('arrayOf("¡Nivel Superado!", "Level Clear!", "Nível Concluído!", "关卡完成！")', 'arrayOf("Level Clear!", "¡Nivel Superado!", "Nível Concluído!", "关卡完成！")')
gv = gv.replace('arrayOf("Siguiente Nivel", "Next Level", "Próximo Nível", "下一关")', 'arrayOf("Next Level", "Siguiente Nivel", "Próximo Nível", "下一关")')
gv = gv.replace('arrayOf("¡Sin espacio!", "No Moves Left!", "Sem Espaço!", "没有空间了！")', 'arrayOf("No Moves Left!", "¡Sin espacio!", "Sem Espaço!", "没有空间了！")')
gv = gv.replace('arrayOf("Reintentar", "Retry", "Tentar de Novo", "重试")', 'arrayOf("Retry", "Reintentar", "Tentar de Novo", "重试")')
gv = gv.replace("private var screenState = 0", "var screenState = 0\n    var lang = 0\n    fun launchFromIntro(selLang: Int) { lang = selLang; sound.stopBgm(); sound.bgmMode = 1; sound.startBgm(); startNewGame() }")
gv = gv.replace("private var lang = 0", "")
gv = gv.replace("private fun startNewGame()", "fun startNewGame()")
gv = gv.replace("var filledCount: Int = 1", "var filledCount: Int = 0")
gv = gv.replace("private fun onCakeEaten(cake: PitCake) {", "private fun onCakeEaten(cake: PitCake) {\n        val match = slots.firstOrNull { it != null && it.filledCount < it.template.cells.size && it.flavor == cake.flavor }\n        if (match != null) { match.filledCount++; sound.playEat(); if (pitCakes.size < 7) refillPit(); return }\n        if (slots.any { it != null && it.filledCount < it.template.cells.size }) { score += 5; sound.playEat(); if (pitCakes.size < 7) refillPit(); return }")
gv = gv.replace('if (false && screenState == 1 && !checkAnyMovePossible()) if (!playedCry) { sound.playWhimper(); playedCry = true }; screenState = 3', 'if (screenState == 1 && !checkAnyMovePossible()) { if (!playedCry) { sound.playWhimper(); playedCry = true }; screenState = 3 }')
gv = gv.replace("private fun checkAnyMovePossible(): Boolean {", "private fun checkAnyMovePossible(): Boolean {\n        if (slots.any { it != null && it.filledCount == 0 }) return true")
gv = gv.replace("private var holeMouthOpen = 0f", "private var holeMouthOpen = 0f\n    private var holdingHole = false\n    private var zoom3D = 0f\n    private var lastTouchX = 0f\n    private var lastTouchY = 0f\n    private var anchorX = 0f\n    private var anchorY = 0f\n    private var joyVX = 0f\n    private var joyVY = 0f\n    private var camOffX = 0f\n    private var camOffY = 0f")
gv = gv.replace("if (pitRect.contains(x, y)) {", "if (pitRect.contains(x, y)) {\n                    holdingHole = true; lastTouchX = x; lastTouchY = y; anchorX = width * 0.5f; anchorY = height * 0.54f; joyVX = 0f; joyVY = 0f; sound.bgmMode = 2; sound.startBgm()")
gv = gv.replace("} else if (event.action == MotionEvent.ACTION_MOVE && screenState == 1) {", "} else if (event.action == MotionEvent.ACTION_MOVE && screenState == 1) {\n            if (holdingHole) {\n                val dx = x - lastTouchX; val dy = y - lastTouchY\n                lastTouchX = x; lastTouchY = y\n                val maxOffX = ((width * 1.15f - holeRadius * 1.6f) / 2.4f).coerceAtLeast(20f)\n                val maxOffY = ((height * 0.78f * 1.15f - holeRadius * 1.6f) / 2.4f).coerceAtLeast(20f)\n                camOffX = (camOffX + dx * 0.45f).coerceIn(-maxOffX, maxOffX)\n                camOffY = (camOffY + dy * 0.45f).coerceIn(-maxOffY, maxOffY)\n                val ox = x - anchorX; val oy = y - anchorY\n                val dist = kotlin.math.hypot(ox, oy)\n                if (dist > 35f) { val sp = ((dist - 35f) / 140f).coerceIn(0f, 1.4f); joyVX = (ox / dist) * sp; joyVY = (oy / dist) * sp } else { joyVX = 0f; joyVY = 0f }\n                return true\n            }")
gv = gv.replace("else if (event.action == MotionEvent.ACTION_UP && screenState == 1) {", "else if ((event.action == MotionEvent.ACTION_UP || event.action == MotionEvent.ACTION_CANCEL) && screenState == 1) {\n            if (holdingHole) { holdingHole = false; zoom3D = 0f; joyVX = 0f; joyVY = 0f; camOffX = 0f; camOffY = 0f; holeX = pitRect.centerX(); holeY = pitRect.centerY(); sound.bgmMode = 1; sound.startBgm(); return true }")
gv = gv.replace("if (holeMouthOpen > 0f)", "val tz = if (holdingHole && screenState == 1) 1f else 0f; zoom3D += (tz - zoom3D) * kotlin.math.min(1f, dt * 11f); if (holeMouthOpen > 0f)")
ov3d = """
        if (zoom3D > 0.05f && screenState == 1) {
            val wf = width.toFloat(); val hf = height.toFloat()
            paint.style = Paint.Style.FILL; paint.color = Color.argb((zoom3D * 252).toInt(), 36, 18, 66); canvas.drawRect(0f, 0f, wf, hf, paint)
            val topY = hf * 0.145f; val arenaH = hf * 0.78f
            val arenaBox = Path().apply { moveTo(wf * 0.14f, topY); lineTo(wf * 0.86f, topY); lineTo(wf * 0.97f, topY + arenaH); lineTo(wf * 0.03f, topY + arenaH); close() }
            canvas.save()
            if (android.os.Build.VERSION.SDK_INT >= 26) canvas.clipOutPath(arenaBox)
            for (k in 0 until 5) {
                val prog = ((animTime * (0.42f + k * 0.09f) + k * 0.37f) % 1.4f) - 0.2f
                val sx = wf * (1.15f - prog * 1.35f)
                val sy = hf * (0.06f + k * 0.20f + prog * 0.28f)
                paint.style = Paint.Style.STROKE; paint.strokeWidth = 6f; paint.strokeCap = Paint.Cap.ROUND
                paint.shader = LinearGradient(sx, sy, sx + 120f, sy - 42f, Color.parseColor("#FF4D94"), Color.TRANSPARENT, Shader.TileMode.CLAMP)
                canvas.drawLine(sx, sy, sx + 120f, sy - 42f, paint)
                paint.shader = null; paint.style = Paint.Style.FILL
                paint.color = Color.parseColor("#FF2E7E"); canvas.drawCircle(sx, sy, 10f, paint)
            }
            canvas.restore()
            val cxScreen = wf * 0.5f; val cyScreen = topY + arenaH * 0.54f
            val scaleWorld = 2.4f
            val shiftX = -camOffX * scaleWorld; val shiftY = -camOffY * scaleWorld
            val mapHalfW = wf * 1.15f; val mapHalfH = arenaH * 1.15f
            val mL = cxScreen + shiftX - mapHalfW; val mR = cxScreen + shiftX + mapHalfW
            val mT = cyScreen + shiftY - mapHalfH; val mB = cyScreen + shiftY + mapHalfH
            canvas.save(); canvas.clipPath(arenaBox)
            paint.style = Paint.Style.FILL
            paint.shader = LinearGradient(mL, mT, mR, mB, intArrayOf(Color.parseColor("#070216"), Color.parseColor("#18083B"), Color.parseColor("#350C5C"), Color.parseColor("#12052E")), floatArrayOf(0f, 0.35f, 0.72f, 1f), Shader.TileMode.CLAMP)
            canvas.drawRect(mL, mT, mR, mB, paint); paint.shader = null
            paint.shader = RadialGradient(mL + mapHalfW * 0.55f, mT + mapHalfH * 0.45f, wf * 0.52f, Color.argb(135, 192, 38, 211), Color.TRANSPARENT, Shader.TileMode.CLAMP)
            canvas.drawCircle(mL + mapHalfW * 0.55f, mT + mapHalfH * 0.45f, wf * 0.52f, paint)
            paint.shader = RadialGradient(mL + mapHalfW * 1.45f, mT + mapHalfH * 0.85f, wf * 0.58f, Color.argb(125, 124, 58, 237), Color.TRANSPARENT, Shader.TileMode.CLAMP)
            canvas.drawCircle(mL + mapHalfW * 1.45f, mT + mapHalfH * 0.85f, wf * 0.58f, paint); paint.shader = null
            for (ds in 0 until 36) {
                val sx = mL + (mapHalfW * 2f) * (((ds * 41 + 19) % 94 + 3) / 100f)
                val sy = mT + (mapHalfH * 2f) * (((ds * 59 + 13) % 94 + 3) / 100f)
                paint.color = Color.argb(170, 255, 255, 255); canvas.drawCircle(sx, sy, if (ds % 3 == 0) 3.5f else 2f, paint)
            }
            paint.style = Paint.Style.STROKE; paint.strokeWidth = 12f; paint.color = Color.parseColor("#FF4D94")
            canvas.drawRoundRect(RectF(mL, mT, mR, mB), 40f, 40f, paint); paint.style = Paint.Style.FILL
            val hr3 = holeRadius * 4.2f
            canvas.save(); canvas.translate(cxScreen, cyScreen); canvas.scale(1.18f, 0.74f)
            drawAnimeBlackHole(canvas, 0f, 0f, hr3)
            canvas.restore()
            for (fItem in falling3D) {
                val p = fItem[2].coerceIn(0f, 1f); val ang = p * 5.2f; val rem = (1f - p)
                val rx = fItem[0] * rem; val ry = fItem[1] * rem
                val fx = cxScreen + rx * kotlin.math.cos(ang) - ry * kotlin.math.sin(ang)
                val fy = cyScreen + rx * kotlin.math.sin(ang) + ry * kotlin.math.cos(ang) + p * 26f
                val flv = CakeFlavor.values()[fItem[3].toInt().coerceIn(0, CakeFlavor.values().size - 1)]
                drawKawaiiCake(canvas, fx, fy, 64f * rem.coerceAtLeast(0.05f), flv)
            }
            for (ck in pitCakes.toList().sortedBy { it.y }) {
                val cx3 = (cxScreen + shiftX + (ck.x - pitRect.centerX()) * scaleWorld * 1.1f).coerceIn(mL + 75f, mR - 75f)
                val cy3 = (cyScreen + shiftY + (ck.y - pitRect.centerY()) * scaleWorld * 1.0f).coerceIn(mT + 75f, mB - 75f)
                drawKawaiiCake(canvas, cx3, cy3, 68f * ck.scale, ck.flavor)
            }
            canvas.restore()
            paint.style = Paint.Style.STROKE; paint.strokeWidth = 6f; paint.color = Color.argb(235, 255, 255, 255); canvas.drawPath(arenaBox, paint); paint.style = Paint.Style.FILL
            if (holdingHole) {
                val wf3 = width.toFloat(); val hf3 = height.toFloat()
                val hudT = hf3 * 0.020f; val hudB = hf3 * 0.128f; val hudL = wf3 * 0.05f; val hudR = wf3 * 0.95f
                paint.color = Color.argb(242, 255, 240, 248); canvas.drawRoundRect(RectF(hudL, hudT, hudR, hudB), 24f, 24f, paint)
                paint.style = Paint.Style.STROKE; paint.strokeWidth = 4.5f; paint.color = Color.parseColor("#FF85B3"); canvas.drawRoundRect(RectF(hudL, hudT, hudR, hudB), 24f, 24f, paint)
                val slotW = (hudR - hudL) / 3f; val cs3 = (hudB - hudT) * 0.24f
                for (idx in 0 until 3) {
                    val s = slots[idx]; val scx = hudL + slotW * (idx + 0.5f); val scy = (hudT + hudB) * 0.5f
                    val cardR = RectF(hudL + slotW * idx + 10f, hudT + 8f, hudL + slotW * (idx + 1) - 10f, hudB - 8f)
                    val ready = s != null && s.filledCount >= s.template.cells.size
                    paint.style = Paint.Style.FILL; paint.color = if (ready) Color.parseColor("#E6F9EE") else Color.WHITE; canvas.drawRoundRect(cardR, 18f, 18f, paint)
                    paint.style = Paint.Style.STROKE; paint.strokeWidth = 3.5f; paint.color = if (ready) Color.parseColor("#1ED760") else Color.parseColor("#FFB3D1"); canvas.drawRoundRect(cardR, 18f, 18f, paint)
                    if (s != null) {
                        val maxC = s.template.cells.maxOf { it.first } + 1; val maxR = s.template.cells.maxOf { it.second } + 1
                        val ox = scx - (maxC * cs3) * 0.5f; val oy = scy - (maxR * cs3) * 0.5f
                        for (ci in s.template.cells.indices) {
                            val cell = s.template.cells[ci]; val ccx = ox + (cell.first + 0.5f) * cs3; val ccy = oy + (cell.second + 0.5f) * cs3
                            if (ci < s.filledCount) drawKawaiiCake(canvas, ccx, ccy, cs3 * 0.42f, s.flavor)
                            else { paint.style = Paint.Style.STROKE; paint.strokeWidth = 2.5f; paint.color = Color.parseColor("#FF85B3"); canvas.drawCircle(ccx, ccy, cs3 * 0.38f, paint) }
                        }
                    }
                }
            }
        }
        drawSparkles(canvas)"""

gv = gv.replace("        drawSparkles(canvas)", ov3d)
gv = gv.replace("private var lineFlashAlpha = 0f", "private var lineFlashAlpha = 0f\n    private var kissTimer = 0f\n    private var moveTimer = 15f\n    private val maxMoveTime: Float get() = (16 - level).coerceAtLeast(5).toFloat()\n    private var playedCry = false\n    var pauseDialogOpen = false\n    private var tutDone = false\n    private var showHowToPlay = false\n    private var feverTimer = 0f\n    private var streakWindow = 0f\n    private var comboBannerText = \"\"\n    private var comboBannerTimer = 0f\n    private var bestScore = 0\n    private var sweetCoins = 0\n    private var isNewBest = false\n    private var eatNoteStep = 0\n    private var dogSkin = 0\n    private var holeSkin = 0\n    private var unlockedMask = 0\n    private var selLang = 0\n    private var menuClock = 0f\n    private var holeEatPulse = 0f\n    private val falling3D = mutableListOf<FloatArray>()\n    private var levelCutsceneTimer = 0f\n    private var loseCutsceneTimer = 0f\n    private var prevScreenCut = 0")
gv = gv.replace("init {", 'init { SoundEngine.appCtx = context.applicationContext; try { val sp = context.getSharedPreferences("sbh_save", android.content.Context.MODE_PRIVATE); bestScore = sp.getInt("best", 0); sweetCoins = sp.getInt("coins", 0); dogSkin = sp.getInt("dskin", 0); holeSkin = sp.getInt("hskin", 0); unlockedMask = sp.getInt("umask", 0); tutDone = sp.getBoolean("tut_done", false); for (bi in 0 until 6) mgBest[bi] = sp.getInt("mgbest_$bi", 0) } catch (_: Exception) {}; ')
gv = gv.replace("if (lineFlashAlpha > 0f) lineFlashAlpha = max(0f, lineFlashAlpha - dt * 2.2f)", "if (lineFlashAlpha > 0f) lineFlashAlpha = max(0f, lineFlashAlpha - dt * 2.2f)\n        if (kissTimer > 0f) kissTimer = max(0f, kissTimer - dt)\n        if (feverTimer > 0f) feverTimer = max(0f, feverTimer - dt)\n        if (streakWindow > 0f) streakWindow = max(0f, streakWindow - dt)\n        if (comboBannerTimer > 0f) comboBannerTimer = max(0f, comboBannerTimer - dt)")

gv = gv.replace("val match = slots.firstOrNull { it != null && it.filledCount < it.template.cells.size && it.flavor == cake.flavor }", "val match = slots.firstOrNull { it != null && it.filledCount < it.template.cells.size && (it.flavor == cake.flavor || feverTimer > 0f) }")
gv = gv.replace("match.filledCount++; sound.playEat()", "match.filledCount++; eatNoteStep++; sound.playComboEat(eatNoteStep); if (feverTimer > 0f) { score += 15; sweetCoins += 1 }")
gv = gv.replace("sound.playPlace()", 'sound.playPlace(); eatNoteStep = 0; moveTimer = maxMoveTime; if (!tutDone) { tutDone = true; try { context.getSharedPreferences("sbh_save", android.content.Context.MODE_PRIVATE).edit().putBoolean("tut_done", true).apply() } catch (_: Exception) {} }')

combo_hook = """sound.playClear(total); sound.playKiss(); kissTimer = 1.0f; repeat(3){ k -> sparkles.add(Sparkle(boardLeft + cellSize * 7.2f, boardTop - width * 0.06f, -150f - k * 45f, -35f - k * 25f, 1.2f, Color.parseColor("#FF2E7E"), true)) }
                        if (feverTimer > 0f) score += total * 120
                        sweetCoins += total * 5
                        if (total >= 2 || streakWindow > 0f) { feverTimer = 10f; comboBannerText = "SWEET FEVER! x3"; comboBannerTimer = 1.6f; sound.playBark() }
                        streakWindow = 7.5f
                        if (score > bestScore) { bestScore = score; isNewBest = true }
                        try { context.getSharedPreferences("sbh_save", android.content.Context.MODE_PRIVATE).edit().putInt("best", bestScore).putInt("coins", sweetCoins).apply() } catch (_: Exception) {}"""
gv = gv.replace('sound.playClear(total)', combo_hook, 1)

fix3d_eat = """if (screenState == 2 && prevScreenCut == 1) { levelCutsceneTimer = 0.01f; sound.playBark() }
        prevScreenCut = screenState
        if (screenState == 2) { levelCutsceneTimer += kotlin.math.min(dt, 0.05f); return }
        if (screenState == 3) { loseCutsceneTimer += kotlin.math.min(dt, 0.05f); return }
        if (screenState != 1 || pauseDialogOpen) return
        val safeDt = kotlin.math.min(dt, 0.05f)
        moveTimer -= safeDt
        if (moveTimer <= 0f) { moveTimer = 0f; holdingHole = false; draggingSlotIndex = -1; if (!playedCry) { sound.playWhimper(); playedCry = true }; screenState = 3; return }
        if (holeEatPulse > 0f) holeEatPulse = (holeEatPulse - safeDt * 2.2f).coerceAtLeast(0f)
        val fIt = falling3D.iterator()
        while (fIt.hasNext()) { val item = fIt.next(); item[2] += safeDt * 1.8f; if (item[2] >= 1f) fIt.remove() }
        if (holdingHole) {
            val wf3 = width.toFloat(); val hf3 = height.toFloat(); val topY3 = hf3 * 0.145f; val arenaH3 = hf3 * 0.78f; val scaleW = 2.4f
            val maxOX = ((wf3 * 1.15f - holeRadius * 4.1f) / scaleW).coerceAtLeast(20f); val maxOY = ((arenaH3 * 1.15f - holeRadius * 4.1f) / scaleW).coerceAtLeast(20f)
            camOffX = (camOffX + joyVX * 280f * safeDt).coerceIn(-maxOX, maxOX); camOffY = (camOffY + joyVY * 280f * safeDt).coerceIn(-maxOY, maxOY)
            val cxS = wf3 * 0.5f; val cyS = topY3 + arenaH3 * 0.54f; val sX = -camOffX * scaleW; val sY = -camOffY * scaleW
            val mL3 = cxS + sX - wf3 * 1.15f + 75f; val mR3 = cxS + sX + wf3 * 1.15f - 75f; val mT3 = cyS + sY - arenaH3 * 1.15f + 75f; val mB3 = cyS + sY + arenaH3 * 1.15f - 75f
            val snap3D = pitCakes.toList(); var ate3D = false
            for (ck in snap3D) {
                val ckX3 = (cxS + sX + (ck.x - pitRect.centerX()) * scaleW * 1.1f).coerceIn(mL3, mR3)
                val ckY3 = (cyS + sY + (ck.y - pitRect.centerY()) * scaleW * 1.0f).coerceIn(mT3, mB3)
                if (kotlin.math.hypot(ckX3 - cxS, (ckY3 - cyS) / 0.72f) < holeRadius * 3.8f) {
                    falling3D.add(floatArrayOf(ckX3 - cxS, ckY3 - cyS, 0f, ck.flavor.ordinal.toFloat()))
                    holeEatPulse = 1f; pitCakes.remove(ck); onCakeEaten(ck); ate3D = true
                }
            }
            if (ate3D && pitCakes.size < 18) refillPit()
        }"""
gv = gv.replace("if (screenState != 1) return", fix3d_eat, 1)

pos_cf = gv.find("enum class CakeFlavor")
if pos_cf != -1:
    brace_cf = gv.find("{", pos_cf); d_cf = 0; end_cf = brace_cf
    for k in range(brace_cf, len(gv)):
        if gv[k] == "{": d_cf += 1
        elif gv[k] == "}":
            d_cf -= 1
            if d_cf == 0: end_cf = k + 1; break
    gv = gv[:brace_cf] + """{ STRAWBERRY(Color.parseColor("#FF85B3"), Color.parseColor("#FFC2DC"), Color.parseColor("#FF4D94")), CHOCOLATE(Color.parseColor("#8D5524"), Color.parseColor("#C68642"), Color.parseColor("#5C2E14")), MINT(Color.parseColor("#6EE7B7"), Color.parseColor("#A7F3D0"), Color.parseColor("#10B981")), ORANGE(Color.parseColor("#FFB347"), Color.parseColor("#FFD194"), Color.parseColor("#FF7A1A")), BLUEBERRY(Color.parseColor("#818CF8"), Color.parseColor("#C7D2FE"), Color.parseColor("#4F46E5")), LEMON(Color.parseColor("#FDE047"), Color.parseColor("#FEF08A"), Color.parseColor("#EAB308")) }""" + gv[end_cf:]
os.makedirs("app/src/main/assets", exist_ok=True)
os.makedirs("app/src/main/res/drawable", exist_ok=True)
os.makedirs("app/src/main/res/raw", exist_ok=True)
ns_svg = "http://www." + "w3.org" + "/2000/svg"

pup_defs = '''<defs><g id="pup_body">
  <ellipse cx="256" cy="378" rx="92" ry="88" fill="#FFF8F0" stroke="#3D1A0A" stroke-width="12"/>
  <rect x="174" y="302" width="164" height="32" rx="16" fill="#FF2E63" stroke="#3D1A0A" stroke-width="11"/>
  <circle cx="256" cy="336" r="22" fill="#FACC15" stroke="#3D1A0A" stroke-width="10"/>
  <ellipse cx="122" cy="238" rx="38" ry="74" transform="rotate(16 122 238)" fill="#A47148" stroke="#3D1A0A" stroke-width="12"/>
  <ellipse cx="390" cy="238" rx="38" ry="74" transform="rotate(-16 390 238)" fill="#A47148" stroke="#3D1A0A" stroke-width="12"/>
  <circle cx="256" cy="212" r="118" fill="#FFFDF9" stroke="#3D1A0A" stroke-width="13"/>
  <circle cx="304" cy="202" r="46" fill="#A47148"/>
  <polygon points="196,108 184,48 226,82 256,34 286,82 328,48 316,108" fill="#FACC15" stroke="#3D1A0A" stroke-width="12" stroke-linejoin="round"/>
  <circle cx="256" cy="84" r="12" fill="#FF2E63"/>
</g></defs>'''

for fn_p, extra_p in [
    ("pup_happy.png", '<circle cx="208" cy="206" r="21" fill="#3D1A0A"/><circle cx="304" cy="206" r="21" fill="#3D1A0A"/><circle cx="201" cy="198" r="8" fill="#FFF"/><circle cx="297" cy="198" r="8" fill="#FFF"/><ellipse cx="174" cy="236" rx="22" ry="13" fill="#FF75A8" opacity="0.85"/><ellipse cx="338" cy="236" rx="22" ry="13" fill="#FF75A8" opacity="0.85"/><ellipse cx="256" cy="234" rx="15" ry="10" fill="#3D1A0A"/><path d="M234 252 Q245 268 256 252 Q267 268 278 252" stroke="#3D1A0A" stroke-width="9" fill="none" stroke-linecap="round"/>'),
    ("pup_cry.png", '<rect x="186" y="210" width="32" height="125" rx="14" fill="#38BDF8" opacity="0.88"/><rect x="294" y="210" width="32" height="125" rx="14" fill="#38BDF8" opacity="0.88"/><polyline points="186,192 222,208 186,224" fill="none" stroke="#3D1A0A" stroke-width="11" stroke-linecap="round"/><polyline points="326,192 290,208 326,224" fill="none" stroke="#3D1A0A" stroke-width="11" stroke-linecap="round"/><ellipse cx="256" cy="268" rx="26" ry="20" fill="#FF4D8D" stroke="#3D1A0A" stroke-width="9"/>')
]:
    s = f'<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{pup_defs}<g stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round"><use href="#pup_body"/></g><use href="#pup_body"/>{extra_p}</svg>'
    cairosvg.svg2png(bytestring=s.encode(), write_to=f"app/src/main/res/drawable/{fn_p}", output_width=512, output_height=512)

hole_defs = '<defs><radialGradient id="hg" cx="50%" cy="45%" r="55%"><stop offset="0%" stop-color="#05010D"/><stop offset="68%" stop-color="#19073B"/><stop offset="90%" stop-color="#6D28D9"/><stop offset="100%" stop-color="#F472B6"/></radialGradient><g id="hole_core"><circle cx="256" cy="256" r="184" fill="url(#hg)" stroke="#3B0764" stroke-width="14"/><ellipse cx="256" cy="256" rx="218" ry="62" transform="rotate(-16 256 256)" fill="none" stroke="#7DD3FC" stroke-width="16"/></g></defs>'
s_hi = f'<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{hole_defs}<g stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round"><use href="#hole_core"/></g><use href="#hole_core"/><circle cx="196" cy="236" r="32" fill="#FFFFFF" stroke="#1E0636" stroke-width="8"/><circle cx="316" cy="236" r="32" fill="#FFFFFF" stroke="#1E0636" stroke-width="8"/><circle cx="202" cy="238" r="17" fill="#1E0636"/><circle cx="322" cy="238" r="17" fill="#1E0636"/><path d="M224 286 Q256 326 288 286 Z" fill="#FF3D85"/></svg>'
cairosvg.svg2png(bytestring=s_hi.encode(), write_to="app/src/main/res/drawable/hole_idle.png", output_width=512, output_height=512)

for cname, cm, cl, cd in [("cake_0","#FF5C9D","#FFC2DC","#D81B60"),("cake_1","#8D5524","#D4A373","#4A2511"),("cake_2","#10B981","#A7F3D0","#065F46"),("cake_3","#F97316","#FED7AA","#9A3412"),("cake_4","#6366F1","#C7D2FE","#312E81"),("cake_5","#EAB308","#FEF08A","#854D0E")]:
    s_ck = f'<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512"><defs><g id="ck_g"><ellipse cx="256" cy="340" rx="164" ry="82" fill="{cd}" stroke="#3D1A0A" stroke-width="13"/><rect x="92" y="216" width="328" height="124" fill="{cm}" stroke="#3D1A0A" stroke-width="13"/><ellipse cx="256" cy="216" rx="166" ry="84" fill="{cl}" stroke="#3D1A0A" stroke-width="13"/><circle cx="256" cy="154" r="38" fill="#FF1E56" stroke="#3D1A0A" stroke-width="11"/><circle cx="204" cy="322" r="16" fill="#3D1A0A"/><circle cx="308" cy="322" r="16" fill="#3D1A0A"/></g></defs><g stroke="#FFFFFF" stroke-width="32" stroke-linejoin="round"><use href="#ck_g"/></g><use href="#ck_g"/></svg>'
    cairosvg.svg2png(bytestring=s_ck.encode(), write_to=f"app/src/main/res/drawable/{cname}.png", output_width=512, output_height=512)

s_bg = f'<svg xmlns="{ns_svg}" width="720" height="1560" viewBox="0 0 720 1560"><defs><linearGradient id="skyCandy" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#1E0E45"/><stop offset="35%" stop-color="#5B21B6"/><stop offset="68%" stop-color="#EC4899"/><stop offset="100%" stop-color="#FEF3C7"/></linearGradient></defs><rect width="720" height="1560" fill="url(#skyCandy)"/><circle cx="585" cy="145" r="46" fill="#FEF08A" opacity="0.92"/><circle cx="564" cy="133" r="39" fill="#32146B"/><g fill="none" stroke-linecap="round" opacity="0.78"><path d="M-40 860 A400 380 0 0 1 760 860" stroke="#FF75A8" stroke-width="34"/><path d="M-6 860 A366 346 0 0 1 726 860" stroke="#FDBA74" stroke-width="34"/><path d="M28 860 A332 312 0 0 1 692 860" stroke="#FEF08A" stroke-width="34"/><path d="M62 860 A298 278 0 0 1 658 860" stroke="#6EE7B7" stroke-width="34"/><path d="M96 860 A264 244 0 0 1 624 860" stroke="#7DD3FC" stroke-width="34"/></g><path d="M-30 820 Q180 690 390 790 Q570 865 750 750 L750 1560 L-30 1560 Z" fill="#E9D5FF"/><path d="M-30 885 Q240 965 480 845 Q610 785 750 855 L750 1560 L-30 1560 Z" fill="#FCE7F3"/><path d="M-30 965 Q190 905 380 965 Q560 1020 750 945 L750 1560 L-30 1560 Z" fill="#FFF1F7"/></svg>'
cairosvg.svg2png(bytestring=s_bg.encode(), write_to="app/src/main/res/drawable/start_palace_bg.png", output_width=720, output_height=1560)

p_nc = '<defs><g id="pnc"><ellipse cx="256" cy="378" rx="92" ry="88" fill="#FFF8F0" stroke="#3D1A0A" stroke-width="12"/><rect x="174" y="302" width="164" height="32" rx="16" fill="#FF2E63" stroke="#3D1A0A" stroke-width="11"/><circle cx="256" cy="336" r="22" fill="#FACC15" stroke="#3D1A0A" stroke-width="10"/><ellipse cx="122" cy="242" rx="38" ry="72" transform="rotate(16 122 242)" fill="#A47148" stroke="#3D1A0A" stroke-width="12"/><ellipse cx="390" cy="242" rx="38" ry="72" transform="rotate(-16 390 242)" fill="#A47148" stroke="#3D1A0A" stroke-width="12"/><circle cx="256" cy="218" r="116" fill="#FFFDF9" stroke="#3D1A0A" stroke-width="13"/><circle cx="304" cy="208" r="45" fill="#A47148"/></g></defs>'
f_nc = '<circle cx="208" cy="212" r="20" fill="#3D1A0A"/><circle cx="304" cy="212" r="20" fill="#3D1A0A"/><ellipse cx="256" cy="240" rx="15" ry="10" fill="#3D1A0A"/><path d="M234 258 Q245 274 256 258 Q267 274 278 258" stroke="#3D1A0A" stroke-width="9" fill="none" stroke-linecap="round"/>'

skins_svg = [
    f'<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{p_nc}<use href="#pnc"/>{f_nc}<circle cx="198" cy="76" r="44" fill="#FFF" stroke="#3D1A0A" stroke-width="11"/><circle cx="314" cy="76" r="44" fill="#FFF" stroke="#3D1A0A" stroke-width="11"/><circle cx="256" cy="60" r="52" fill="#FFF" stroke="#3D1A0A" stroke-width="11"/><rect x="184" y="84" width="144" height="44" rx="14" fill="#FFF" stroke="#3D1A0A" stroke-width="11"/><rect x="188" y="108" width="136" height="16" fill="#FF2E63"/></svg>',
    f'<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{p_nc}<use href="#pnc"/>{f_nc}<polygon points="196,114 184,54 226,88 256,40 286,88 328,54 316,114" fill="#FACC15" stroke="#3D1A0A" stroke-width="12"/><rect x="164" y="186" width="82" height="46" rx="12" fill="#0F172A" stroke="#00F0FF" stroke-width="9"/><rect x="266" y="186" width="82" height="46" rx="12" fill="#0F172A" stroke="#00F0FF" stroke-width="9"/><line x1="246" y1="204" x2="266" y2="204" stroke="#00F0FF" stroke-width="9"/></svg>',
    f'<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{p_nc}<ellipse cx="212" cy="76" rx="28" ry="74" transform="rotate(-10 212 76)" fill="#FF6B9D" stroke="#3D1A0A" stroke-width="12"/><ellipse cx="300" cy="76" rx="28" ry="74" transform="rotate(10 300 76)" fill="#FF6B9D" stroke="#3D1A0A" stroke-width="12"/><use href="#pnc"/>{f_nc}<circle cx="256" cy="116" r="16" fill="#FACC15" stroke="#3D1A0A" stroke-width="8"/></svg>',
    f'<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{hole_defs}<circle cx="256" cy="256" r="224" fill="#FFFDF9"/><circle cx="256" cy="256" r="206" fill="#7C3F1D" stroke="#3D1A0A" stroke-width="12"/><g transform="translate(256 256) scale(0.76) translate(-256 -256)"><use href="#hole_core"/><circle cx="196" cy="236" r="32" fill="#FFF"/><circle cx="316" cy="236" r="32" fill="#FFF"/><circle cx="202" cy="238" r="17" fill="#1E0636"/><circle cx="322" cy="238" r="17" fill="#1E0636"/></g></svg>',
    f'<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{hole_defs}<circle cx="256" cy="256" r="224" fill="#FFFDF9"/><circle cx="256" cy="256" r="206" fill="none" stroke="#FF4D94" stroke-width="16"/><circle cx="256" cy="256" r="190" fill="none" stroke="#FACC15" stroke-width="16"/><circle cx="256" cy="256" r="174" fill="none" stroke="#34D399" stroke-width="16"/><circle cx="256" cy="256" r="158" fill="none" stroke="#38BDF8" stroke-width="16"/><g transform="translate(256 256) scale(0.74) translate(-256 -256)"><use href="#hole_core"/><circle cx="196" cy="236" r="32" fill="#FFF"/><circle cx="316" cy="236" r="32" fill="#FFF"/><circle cx="202" cy="238" r="17" fill="#1E0636"/><circle cx="322" cy="238" r="17" fill="#1E0636"/></g></svg>',
    f'<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{hole_defs}<g fill="#FFF"><circle cx="256" cy="86" r="64"/><circle cx="376" cy="136" r="64"/><circle cx="426" cy="256" r="64"/><circle cx="376" cy="376" r="64"/><circle cx="256" cy="426" r="64"/><circle cx="136" cy="376" r="64"/><circle cx="86" cy="256" r="64"/><circle cx="136" cy="136" r="64"/></g><g fill="#FF9EC7"><circle cx="256" cy="96" r="46"/><circle cx="426" cy="256" r="46"/><circle cx="256" cy="416" r="46"/><circle cx="86" cy="256" r="46"/></g><g fill="#93C5FD"><circle cx="372" cy="140" r="46"/><circle cx="372" cy="372" r="46"/><circle cx="140" cy="372" r="46"/><circle cx="140" cy="140" r="46"/></g><g transform="translate(256 256) scale(0.74) translate(-256 -256)"><use href="#hole_core"/><circle cx="196" cy="236" r="32" fill="#FFF"/><circle cx="316" cy="236" r="32" fill="#FFF"/><circle cx="202" cy="238" r="17" fill="#1E0636"/><circle cx="322" cy="238" r="17" fill="#1E0636"/></g></svg>'
]
for si, s_svg in enumerate(skins_svg):
    cairosvg.svg2png(bytestring=s_svg.encode(), write_to=f"app/src/main/res/drawable/shop_skin_{si}.png", output_width=512, output_height=512)

cairosvg.svg2png(bytestring=s_hi.encode(), write_to="app/src/main/res/drawable/cut_hole_worried.png", output_width=512, output_height=512)
cairosvg.svg2png(bytestring=skins_svg[1].encode(), write_to="app/src/main/res/drawable/cut_pup_run1.png", output_width=512, output_height=512)
cairosvg.svg2png(bytestring=skins_svg[1].encode(), write_to="app/src/main/res/drawable/cut_pup_run2.png", output_width=512, output_height=512)

bitmaps_decl = """private val bmpPupHappy by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.pup_happy) }
    private val bmpPupCry by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.pup_cry) }
    private val bmpHoleIdle by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.hole_idle) }
    private val bmpPalaceBg by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.start_palace_bg) }
    private val bmpHoleWorried by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cut_hole_worried) }
    private val bmpPupRun1 by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cut_pup_run1) }
    private val bmpPupRun2 by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cut_pup_run2) }
    private val bmpCakes by lazy { arrayOf(android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_0), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_1), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_2), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_3), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_4), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_5)) }
    private val bmpShopSkins by lazy { arrayOf(android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_0), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_1), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_2), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_3), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_4), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_5)) }"""
gv = gv.replace("private var animTime = 0f", "private var animTime = 0f\n    " + bitmaps_decl)

for fn_name, bmp_code in [
    ("fun drawAnimePuppy(", "val curPupBmp = if (screenState == 3) bmpPupCry else if (dogSkin in 1..3) bmpShopSkins[dogSkin - 1] else bmpPupHappy; if (curPupBmp != null) { paint.alpha = 255; val r = size * 1.18f; canvas.drawBitmap(curPupBmp, null, RectF(x - r, y - r, x + r, y + r), paint); return }; "),
    ("fun drawAnimeBlackHole(", "val curHoleBmp = if (holeSkin in 1..3) bmpShopSkins[holeSkin + 2] else bmpHoleIdle; if (curHoleBmp != null) { paint.alpha = 255; paint.style = Paint.Style.FILL; paint.color = Color.BLACK; canvas.drawCircle(x, y, r * 0.92f, paint); val hr = r * 1.32f; canvas.drawBitmap(curHoleBmp, null, RectF(x - hr, y - hr, x + hr, y + hr), paint); return }; "),
    ("fun drawKawaiiCake(", "val bCk = bmpCakes.getOrNull(flavor.ordinal % bmpCakes.size); if (bCk != null) { paint.alpha = 255; val rr = r * 1.24f; canvas.drawBitmap(bCk, null, RectF(x - rr, y - rr, x + rr, y + rr), paint); return }; ")
]:
    p_fn = gv.find(fn_name)
    if p_fn != -1:
        b_fn = gv.find("{", p_fn)
        gv = gv[:b_fn+1] + "\n        " + bmp_code + gv[b_fn+1:]

gv = gv.replace("private var dogSkin = 0", "private var dogSkin = 0\n    private val mgBest = IntArray(6) { 0 }")

SR = 44100
def save_wav(fname, sig, rev_mix=0.18, vol=0.85):
    sig = np.asarray(sig, dtype=np.float32)
    if rev_mix > 0.0:
        wet = np.zeros_like(sig)
        for d_ms, g in [(37, 0.45), (67, 0.32), (103, 0.22), (149, 0.14)]:
            sh = int(SR * d_ms / 1000)
            if sh < len(sig): wet[sh:] += sig[:-sh] * g
        sig = sig * (1.0 - rev_mix) + wet * rev_mix
    mx = np.max(np.abs(sig))
    if mx > 1e-6: sig = (sig / mx) * vol
    pcm = np.int16(np.clip(sig, -1.0, 1.0) * 32767)
    with wave.open(f"app/src/main/res/raw/{fname}.wav", "wb") as wf_out:
        wf_out.setnchannels(1); wf_out.setsampwidth(2); wf_out.setframerate(SR)
        wf_out.writeframes(pcm.tobytes())

t_m = np.linspace(0, 4.0, int(SR * 4.0), endpoint=False)
save_wav("bgm_menu", np.sin(2 * np.pi * 523.25 * t_m) * np.exp(-t_m * 0.5) * 0.4, 0.2, 0.6)
save_wav("bgm_game", np.sin(2 * np.pi * 659.25 * t_m) * np.exp(-t_m * 0.5) * 0.4, 0.18, 0.6)
t_s = np.linspace(0, 0.22, int(SR * 0.22), endpoint=False)
save_wav("sfx_eat", np.sin(2 * np.pi * 780.0 * t_s) * np.exp(-t_s * 14.0), 0.15, 0.88)
save_wav("sfx_place", np.sin(2 * np.pi * 420.0 * t_s) * np.exp(-t_s * 18.0), 0.14, 0.88)
save_wav("sfx_clear", np.sin(2 * np.pi * 1046.5 * t_s) * np.exp(-t_s * 10.0), 0.22, 0.90)
shift = 2.0 ** (5.0 / 12.0); tb = np.linspace(0, 0.42, int(SR * 0.42), endpoint=False); bark_sig = np.zeros_like(tb)
t1 = tb[tb < 0.14]; f1 = (540.0 * shift) + (260.0 * shift) * np.sin(np.pi * t1 / 0.14); ph1 = 2 * np.pi * np.cumsum(f1) / SR
bark_sig[:len(t1)] += (np.sin(ph1) + 0.45 * np.sin(2 * ph1)) * np.sin(np.pi * t1 / 0.14) * np.exp(-t1 * 8.5) * 0.85
for j_off, j_amp in [(0.06, 0.45), (0.14, 0.38), (0.23, 0.25)]:
    mask_j = tb >= j_off; tj = tb[mask_j] - j_off
    bark_sig[mask_j] += (np.sin(2 * np.pi * 2480.0 * shift * tj) + 0.65 * np.sin(2 * np.pi * 3720.0 * shift * tj)) * np.exp(-tj * 24.0) * j_amp
save_wav("sfx_bark", bark_sig, 0.10, 0.90)
t_emp = np.linspace(0, 0.36, int(SR * 0.36), endpoint=False); f_emp = 420.0 * (0.14 ** (t_emp / 0.36))
save_wav("sfx_emp_spark", np.sin(2 * np.pi * np.cumsum(f_emp) / SR) * np.exp(-t_emp * 9.5) * 0.65, 0.22, 0.92)

open("app/src/main/java/com/sweet/blockhole/SoundEngine.kt", "w").write("""package com.sweet.blockhole
import android.content.Context
import android.media.*
class SoundEngine(private val ctx: Context? = null) {
    companion object { var appCtx: Context? = null }
    private val context: Context get() = ctx ?: appCtx!!
    var bgmMode = 0
    var muted = false
        set(value) { field = value; if (value) stopBgm() else startBgm() }
    private val attrs = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()
    private val sp by lazy { SoundPool.Builder().setMaxStreams(8).setAudioAttributes(attrs).build() }
    private val idEat by lazy { sp.load(context, R.raw.sfx_eat, 1) }
    private val idPlace by lazy { sp.load(context, R.raw.sfx_place, 1) }
    private val idClear by lazy { sp.load(context, R.raw.sfx_clear, 1) }
    private val idBark by lazy { sp.load(context, R.raw.sfx_bark, 1) }
    private val idEmp by lazy { sp.load(context, R.raw.sfx_emp_spark, 1) }
    private var mpBgm: MediaPlayer? = null
    private var curResId = 0
    fun isMuted(): Boolean = muted
    fun startBgm() {
        if (muted) return
        val targetRes = if (bgmMode == 0) R.raw.bgm_menu else R.raw.bgm_game
        if (mpBgm != null && curResId == targetRes) { try { if (mpBgm?.isPlaying == false) mpBgm?.start() } catch (_: Exception) {}; return }
        try { mpBgm?.stop(); mpBgm?.release(); mpBgm = MediaPlayer.create(context, targetRes); mpBgm?.isLooping = true; mpBgm?.setVolume(0.55f, 0.55f); mpBgm?.start(); curResId = targetRes } catch (_: Exception) {}
    }
    fun stopBgm() { try { mpBgm?.pause() } catch (_: Exception) {} }
    fun playEat() { if (!muted) sp.play(idEat, 0.90f, 0.90f, 1, 0, 1.0f) }
    fun playComboEat(step: Int) { if (!muted) sp.play(idEat, 0.92f, 0.92f, 1, 0, Math.pow(1.059463, (step % 8).toDouble()).toFloat().coerceIn(0.8f, 1.8f)) }
    fun playPlace() { if (!muted) sp.play(idPlace, 0.90f, 0.90f, 1, 0, 1.0f) }
    fun playClear(lines: Int) { if (!muted) sp.play(idClear, 0.95f, 0.95f, 2, 0, 1.0f) }
    fun playBark() { if (!muted) sp.play(idBark, 0.90f, 0.90f, 2, 0, 1.0f) }
    fun playSingleBark(pitch: Number = 1.0f) { playBark() }
    fun playKiss() { if (!muted) sp.play(idClear, 0.70f, 0.70f, 1, 0, 1.25f) }
    fun playWhimper() { if (!muted) sp.play(idPlace, 0.75f, 0.75f, 1, 0, 0.65f) }
    fun playSparkleCrack() { if (!muted) sp.play(idEmp, 0.92f, 0.92f, 2, 0, 1.0f) }
}
""")





open(gv_p, "w").write(gv)
print("FULL_GAME_PATCHED_OK")
