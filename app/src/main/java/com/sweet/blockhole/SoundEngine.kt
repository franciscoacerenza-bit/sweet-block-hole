package com.sweet.blockhole

import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import kotlin.concurrent.thread
import kotlin.math.*
import kotlin.random.Random

class SoundEngine {
    var muted = false
    private val sampleRate = 22050
    private var bgmRunning = false

    fun startBgm() {
        if (bgmRunning) return
        bgmRunning = true
        thread(isDaemon = true) {
            // Melodía dulce estilo piano/celesta animé (Do mayor / La menor)
            val notes = doubleArrayOf(
                523.25, 659.25, 783.99, 1046.50, 987.77, 783.99, 659.25, 587.33,
                440.00, 523.25, 659.25, 880.00, 783.99, 659.25, 587.33, 493.88,
                349.23, 440.00, 523.25, 698.46, 659.25, 523.25, 440.00, 392.00,
                392.00, 493.88, 587.33, 783.99, 659.25, 587.33, 493.88, 523.25
            )
            var idx = 0
            while (bgmRunning) {
                if (!muted) {
                    playPianoNote(notes[idx % notes.size], 0.36, 0.14)
                }
                idx++
                try {
                    Thread.sleep(340)
                } catch (_: InterruptedException) {
                    break
                }
            }
        }
    }

    fun stopBgm() {
        bgmRunning = false
    }

    private fun playPianoNote(freq: Double, durationSec: Double, volume: Double) {
        val numSamples = (sampleRate * durationSec).toInt()
        val buffer = ShortArray(numSamples)
        for (i in 0 until numSamples) {
            val t = i.toDouble() / sampleRate
            // Envolvente acústica: ataque rápido y decaimiento exponencial suave
            val attack = min(1.0, t / 0.015)
            val decay = exp(-t * 5.5)
            val env = attack * decay * volume
            // Armónicos de piano / celesta (fundamental + octava + quinta suave)
            val wave = sin(2.0 * PI * freq * t) * 0.65 +
                       sin(2.0 * PI * freq * 2.0 * t) * 0.25 * exp(-t * 8.0) +
                       sin(2.0 * PI * freq * 3.0 * t) * 0.10 * exp(-t * 12.0)
            buffer[i] = (wave * env * Short.MAX_VALUE).toInt().coerceIn(-32767, 32767).toShort()
        }
        playBuffer(buffer)
    }

    fun playEat() {
        if (muted) return
        thread(isDaemon = true) {
            val dur = 0.14
            val n = (sampleRate * dur).toInt()
            val buf = ShortArray(n)
            for (i in 0 until n) {
                val t = i.toDouble() / sampleRate
                val f = 380.0 + (t / dur) * 420.0
                val env = sin((t / dur) * PI) * 0.25
                val s = sin(2.0 * PI * f * t) + 0.3 * sin(2.0 * PI * f * 1.5 * t)
                buf[i] = (s * env * Short.MAX_VALUE).toInt().coerceIn(-32767, 32767).toShort()
            }
            playBuffer(buf)
        }
    }

    fun playPlace() {
        if (muted) return
        thread(isDaemon = true) {
            val dur = 0.12
            val n = (sampleRate * dur).toInt()
            val buf = ShortArray(n)
            for (i in 0 until n) {
                val t = i.toDouble() / sampleRate
                val f = 520.0 * exp(-t * 8.0) + 220.0
                val env = exp(-t * 22.0) * 0.30
                buf[i] = (sin(2.0 * PI * f * t) * env * Short.MAX_VALUE).toInt().coerceIn(-32767, 32767).toShort()
            }
            playBuffer(buf)
        }
    }

    fun playClear(combo: Int = 1) {
        if (muted) return
        thread(isDaemon = true) {
            val baseFreqs = doubleArrayOf(523.25, 659.25, 783.99, 1046.50, 1318.51)
            val pitchBoost = 1.0 + (combo - 1) * 0.08
            for ((step, f) in baseFreqs.withIndex()) {
                playPianoNote(f * pitchBoost, 0.22, 0.24)
                try { Thread.sleep(55) } catch (_: Exception) {}
            }
        }
    }

    fun playBark() {
        if (muted) return
        thread(isDaemon = true) {
            // Dos ladridos cortos de cachorrito usando síntesis de formantes vocales
            repeat(2) { barkIdx ->
                val dur = 0.17
                val n = (sampleRate * dur).toInt()
                val buf = ShortArray(n)
                val basePitch = if (barkIdx == 0) 410.0 else 445.0
                for (i in 0 until n) {
                    val t = i.toDouble() / sampleRate
                    val progress = t / dur
                    // Curva de tono natural del ladrido: sube rápido y cae al final
                    val pitch = basePitch * (1.0 + 0.35 * sin(progress * PI) - 0.25 * progress)
                    val env = sin(progress * PI).pow(0.7) * 0.42
                    // Pulsos glóticos + formantes resonantes de garganta/hocico (850 Hz y 1650 Hz)
                    val glottal = sin(2.0 * PI * pitch * t) + 0.5 * sin(2.0 * PI * pitch * 2.0 * t)
                    val formant1 = sin(2.0 * PI * 860.0 * t) * 0.55
                    val formant2 = sin(2.0 * PI * 1680.0 * t) * 0.30
                    val breath = (Random.nextDouble() * 2.0 - 1.0) * 0.12 * (1.0 - progress)
                    val sample = (glottal * 0.5 + formant1 + formant2 + breath) * env
                    buf[i] = (sample * Short.MAX_VALUE).toInt().coerceIn(-32767, 32767).toShort()
                }
                playBuffer(buf)
                try { Thread.sleep(160) } catch (_: Exception) {}
            }
        }
    }

    private fun playBuffer(buffer: ShortArray) {
        try {
            val minBuf = AudioTrack.getMinBufferSize(
                sampleRate,
                AudioFormat.CHANNEL_OUT_MONO,
                AudioFormat.ENCODING_PCM_16BIT
            )
            val track = AudioTrack.Builder()
                .setAudioAttributes(
                    AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_GAME)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                        .build()
                )
                .setAudioFormat(
                    AudioFormat.Builder()
                        .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                        .setSampleRate(sampleRate)
                        .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
                        .build()
                )
                .setBufferSizeInBytes(max(minBuf, buffer.size * 2))
                .setTransferMode(AudioTrack.MODE_STATIC)
                .build()
            track.write(buffer, 0, buffer.size)
            track.play()
            thread(isDaemon = true) {
                try {
                    Thread.sleep((buffer.size * 1000L / sampleRate) + 60)
                    track.stop()
                    track.release()
                } catch (_: Exception) {}
            }
        } catch (_: Exception) {}
    }
}
