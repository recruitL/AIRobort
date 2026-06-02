package com.ai.enrobort.audio

import android.content.Context
import androidx.media3.common.MediaItem
import androidx.media3.common.PlaybackException
import androidx.media3.common.Player
import androidx.media3.exoplayer.ExoPlayer

class AudioPlayerController(
    context: Context,
) {
    private val player = ExoPlayer.Builder(context.applicationContext).build()

    var onPlaybackError: ((String) -> Unit)? = null

    init {
        player.addListener(
            object : Player.Listener {
                override fun onPlayerError(error: PlaybackException) {
                    onPlaybackError?.invoke(error.message ?: "Playback failed.")
                }
            },
        )
    }

    fun play(url: String) {
        stop()
        player.setMediaItem(MediaItem.fromUri(url))
        player.prepare()
        player.play()
    }

    fun stop() {
        player.stop()
        player.clearMediaItems()
    }

    fun release() {
        stop()
        player.release()
    }
}
