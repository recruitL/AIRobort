package com.ai.enrobort.network

object ApiConfig {
    /**
     * 模拟器访问本机后端: http://10.0.2.2:8000/
     * 真机访问本机后端: http://<电脑局域网IP>:8000/  例如 http://192.168.1.10:8000/
     */
    const val BASE_URL = "http://192.168.124.9:8000/"

    fun resolveAudioUrl(audioUrl: String): String {
        if (audioUrl.startsWith("http://") || audioUrl.startsWith("https://")) {
            return audioUrl
        }

        val base = BASE_URL.trimEnd('/')
        val path = if (audioUrl.startsWith("/")) audioUrl else "/$audioUrl"
        return base + path
    }
}
