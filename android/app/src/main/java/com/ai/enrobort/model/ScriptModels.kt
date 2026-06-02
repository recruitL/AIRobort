package com.ai.enrobort.model

data class ScriptTurn(
    val index: Int,
    val role: String,
    val line: String,
)

data class ParsedScript(
    val roles: List<String>,
    val turns: List<ScriptTurn>,
)

data class ParseScriptRequest(
    val raw_text: String,
)

data class ParseScriptResponse(
    val roles: List<String>,
    val turns: List<ScriptTurn>,
)

data class StartSessionRequest(
    val script: ParsedScript,
    val user_role: String,
)

data class SessionTurnState(
    val current_turn_index: Int,
    val next_action: String? = null,
    val line: String? = null,
    val reference_text: String? = null,
    val finished: Boolean,
)

data class StartSessionResponse(
    val session_id: String,
    val current_turn_index: Int,
    val next_action: String? = null,
    val line: String? = null,
    val reference_text: String? = null,
    val finished: Boolean,
)

data class AdvanceSessionResponse(
    val current_turn_index: Int,
    val next_action: String? = null,
    val line: String? = null,
    val reference_text: String? = null,
    val finished: Boolean,
)
