package com.ai.enrobort.audio

import android.content.Context
import android.media.MediaRecorder
import android.os.Build
import java.io.File

class AudioRecorder(
    private val context: Context,
) {
    private var mediaRecorder: MediaRecorder? = null
    private var currentOutputFile: File? = null

    var isRecording: Boolean = false
        private set

    fun startRecording(outputFile: File) {
        if (isRecording) {
            stopRecording()
        }

        outputFile.parentFile?.mkdirs()

        val recorder = createMediaRecorder().apply {
            setAudioSource(MediaRecorder.AudioSource.MIC)
            setOutputFormat(MediaRecorder.OutputFormat.MPEG_4)
            setAudioEncoder(MediaRecorder.AudioEncoder.AAC)
            setOutputFile(outputFile.absolutePath)
            prepare()
            start()
        }

        mediaRecorder = recorder
        currentOutputFile = outputFile
        isRecording = true
    }

    fun stopRecording(): File? {
        if (!isRecording) {
            return null
        }

        val savedFile = currentOutputFile
        try {
            mediaRecorder?.stop()
        } catch (_: RuntimeException) {
            savedFile?.delete()
            releaseRecorder()
            return null
        }

        releaseRecorder()
        return savedFile?.takeIf { it.exists() && it.length() > 0L }
    }

    fun release() {
        if (isRecording) {
            try {
                mediaRecorder?.stop()
            } catch (_: RuntimeException) {
                // Ignore stop failures during cleanup.
            }
        }
        releaseRecorder()
    }

    private fun releaseRecorder() {
        mediaRecorder?.release()
        mediaRecorder = null
        currentOutputFile = null
        isRecording = false
    }

    private fun createMediaRecorder(): MediaRecorder {
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            MediaRecorder(context)
        } else {
            @Suppress("DEPRECATION")
            MediaRecorder()
        }
    }

    companion object {
        fun createOutputFile(context: Context): File {
            val directory = File(context.cacheDir, "recordings")
            directory.mkdirs()
            return File(directory, "recording_${System.currentTimeMillis()}.m4a")
        }
    }
}
