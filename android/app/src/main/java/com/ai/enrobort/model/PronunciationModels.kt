package com.ai.enrobort.model

data class PronunciationScores(
    val pronunciation: Double,
    val accuracy: Double,
    val fluency: Double,
    val completeness: Double,
    val prosody: Double? = null,
)

data class WordFeedback(
    val word: String,
    val accuracy: Double,
    val error_type: String? = null,
)

data class PronunciationScoreResponse(
    val reference_text: String,
    val recognized_text: String,
    val scores: PronunciationScores,
    val words: List<WordFeedback> = emptyList(),
)

data class FreeTalkScores(
    val grammar: Int,
    val naturalness: Int,
)

data class FreeTalkTextRequest(
    val text: String,
    val scenario: String = "daily_conversation",
)

data class FreeTalkResponse(
    val transcript: String,
    val ai_reply: String,
    val correction: String,
    val natural_version: String,
    val explanation_cn: String,
    val scores: FreeTalkScores,
)

data class TtsRequest(
    val text: String,
    val voice: String? = null,
)

data class TtsResponse(
    val audio_url: String,
)
