package com.ai.enrobort.network

import com.ai.enrobort.model.AdvanceSessionResponse
import com.ai.enrobort.model.FreeTalkResponse
import com.ai.enrobort.model.FreeTalkTextRequest
import com.ai.enrobort.model.ParseScriptRequest
import com.ai.enrobort.model.ParseScriptResponse
import com.ai.enrobort.model.ParsedScript
import com.ai.enrobort.model.PronunciationScoreResponse
import com.ai.enrobort.model.StartSessionRequest
import com.ai.enrobort.model.StartSessionResponse
import com.ai.enrobort.model.TtsRequest
import com.ai.enrobort.model.TtsResponse
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import retrofit2.HttpException
import java.io.File
import java.io.IOException
import java.net.ConnectException
import java.net.SocketTimeoutException
import java.net.UnknownHostException

sealed class ApiResult<out T> {
    data class Success<T>(val data: T) : ApiResult<T>()
    data class Error(val message: String, val code: Int? = null) : ApiResult<Nothing>()
}

object ApiRepository {

    private val api = ApiClient.apiService

    suspend fun parseScript(rawText: String): ApiResult<ParseScriptResponse> = safeApiCall {
        api.parseScript(ParseScriptRequest(raw_text = rawText))
    }

    suspend fun startSession(
        script: ParsedScript,
        userRole: String,
    ): ApiResult<StartSessionResponse> = safeApiCall {
        api.startSession(StartSessionRequest(script = script, user_role = userRole))
    }

    suspend fun advanceSession(sessionId: String): ApiResult<AdvanceSessionResponse> = safeApiCall {
        api.advanceSession(sessionId)
    }

    suspend fun scorePronunciation(
        audioFile: File,
        referenceText: String,
    ): ApiResult<PronunciationScoreResponse> = safeApiCall {
        val audioPart = MultipartBody.Part.createFormData(
            name = "audio",
            filename = audioFile.name,
            body = audioFile.asRequestBody("audio/*".toMediaTypeOrNull()),
        )
        val referencePart = referenceText.toRequestBody("text/plain".toMediaTypeOrNull())
        api.scorePronunciation(audio = audioPart, referenceText = referencePart)
    }

    suspend fun freeTalkTurn(
        audioFile: File,
        scenario: String = "daily_conversation",
    ): ApiResult<FreeTalkResponse> = safeApiCall {
        val audioPart = MultipartBody.Part.createFormData(
            name = "audio",
            filename = audioFile.name,
            body = audioFile.asRequestBody("audio/*".toMediaTypeOrNull()),
        )
        val scenarioPart = scenario.toRequestBody("text/plain".toMediaTypeOrNull())
        api.freeTalkTurn(audio = audioPart, scenario = scenarioPart)
    }

    suspend fun freeTalkText(
        text: String,
        scenario: String = "daily_conversation",
    ): ApiResult<FreeTalkResponse> = safeApiCall {
        api.freeTalkText(FreeTalkTextRequest(text = text, scenario = scenario))
    }

    suspend fun speakText(
        text: String,
        voice: String? = null,
    ): ApiResult<TtsResponse> = safeApiCall {
        api.speak(TtsRequest(text = text, voice = voice))
    }

    private suspend fun <T> safeApiCall(block: suspend () -> T): ApiResult<T> {
        return try {
            ApiResult.Success(block())
        } catch (exception: HttpException) {
            ApiResult.Error(
                message = parseErrorMessage(exception),
                code = exception.code(),
            )
        } catch (exception: IOException) {
            ApiResult.Error(message = mapNetworkError(exception))
        } catch (exception: Exception) {
            ApiResult.Error(message = exception.message ?: "Unexpected error")
        }
    }

    private fun mapNetworkError(exception: IOException): String {
        return when (exception) {
            is SocketTimeoutException ->
                "请求超时。语音上传 + 转写 + LLM 可能较慢，请确认后端在运行并重试。"
            is ConnectException ->
                "无法连接后端。请确认 uvicorn 已启动（--host 0.0.0.0）且 ApiConfig.BASE_URL 为当前电脑局域网 IP。"
            is UnknownHostException ->
                "无法解析服务器地址，请检查 ApiConfig.BASE_URL。"
            else -> "Network error: ${exception.message ?: "unknown"}"
        }
    }

    private fun parseErrorMessage(exception: HttpException): String {
        val raw = exception.response()?.errorBody()?.string()
        if (raw.isNullOrBlank()) {
            return "HTTP ${exception.code()}"
        }

        return try {
            val detail = JSONObject(raw).optString("detail")
            if (detail.isNotBlank()) detail else raw
        } catch (_: Exception) {
            raw
        }
    }
}
