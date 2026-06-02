package com.ai.enrobort.network

import com.ai.enrobort.model.AdvanceSessionResponse
import com.ai.enrobort.model.FreeTalkResponse
import com.ai.enrobort.model.FreeTalkTextRequest
import com.ai.enrobort.model.ParseScriptRequest
import com.ai.enrobort.model.ParseScriptResponse
import com.ai.enrobort.model.PronunciationScoreResponse
import com.ai.enrobort.model.StartSessionRequest
import com.ai.enrobort.model.StartSessionResponse
import com.ai.enrobort.model.TtsRequest
import com.ai.enrobort.model.TtsResponse
import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.http.Body
import retrofit2.http.Multipart
import retrofit2.http.POST
import retrofit2.http.Part
import retrofit2.http.Path

interface ApiService {

    @POST("scripts/parse")
    suspend fun parseScript(
        @Body request: ParseScriptRequest,
    ): ParseScriptResponse

    @POST("scripts/session/start")
    suspend fun startSession(
        @Body request: StartSessionRequest,
    ): StartSessionResponse

    @POST("scripts/session/{session_id}/advance")
    suspend fun advanceSession(
        @Path("session_id") sessionId: String,
    ): AdvanceSessionResponse

    @Multipart
    @POST("pronunciation/score")
    suspend fun scorePronunciation(
        @Part audio: MultipartBody.Part,
        @Part("reference_text") referenceText: RequestBody,
    ): PronunciationScoreResponse

    @Multipart
    @POST("free-talk/turn")
    suspend fun freeTalkTurn(
        @Part audio: MultipartBody.Part,
        @Part("scenario") scenario: RequestBody,
    ): FreeTalkResponse

    @POST("free-talk/text")
    suspend fun freeTalkText(
        @Body request: FreeTalkTextRequest,
    ): FreeTalkResponse

    @POST("tts/speak")
    suspend fun speak(
        @Body request: TtsRequest,
    ): TtsResponse
}
