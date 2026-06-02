package com.ai.enrobort.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.ai.enrobort.audio.AudioPlayerController
import com.ai.enrobort.model.AdvanceSessionResponse
import com.ai.enrobort.model.PronunciationScoreResponse
import com.ai.enrobort.network.ApiConfig
import com.ai.enrobort.network.ApiRepository
import com.ai.enrobort.network.ApiResult
import kotlinx.coroutines.launch
import java.io.File

private data class PracticeTurnState(
    val currentTurnIndex: Int,
    val nextAction: String?,
    val line: String?,
    val referenceText: String?,
    val finished: Boolean,
)

private fun AdvanceSessionResponse.toPracticeTurnState() = PracticeTurnState(
    currentTurnIndex = current_turn_index,
    nextAction = next_action,
    line = line,
    referenceText = reference_text,
    finished = finished,
)

@Composable
fun ScriptPracticeScreen(
    sessionId: String,
    onNavigateHome: () -> Unit,
    onNavigateScriptInput: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val audioPlayer = remember { AudioPlayerController(context) }

    var turnState by remember { mutableStateOf<PracticeTurnState?>(null) }
    var isLoading by remember { mutableStateOf(false) }
    var errorMessage by remember { mutableStateOf<String?>(null) }
    var isTtsLoading by remember { mutableStateOf(false) }
    var ttsErrorMessage by remember { mutableStateOf<String?>(null) }

    var recordedFile by remember { mutableStateOf<File?>(null) }
    var isScoring by remember { mutableStateOf(false) }
    var scoringError by remember { mutableStateOf<String?>(null) }
    var scoreResult by remember { mutableStateOf<PronunciationScoreResponse?>(null) }

    DisposableEffect(audioPlayer) {
        audioPlayer.onPlaybackError = { message ->
            ttsErrorMessage = message
        }
        onDispose {
            audioPlayer.onPlaybackError = null
            audioPlayer.release()
        }
    }

    fun clearRecordingAndScoreState() {
        recordedFile = null
        scoringError = null
        scoreResult = null
        isScoring = false
    }

    fun clearTtsState() {
        audioPlayer.stop()
        isTtsLoading = false
        ttsErrorMessage = null
    }

    fun advanceSession() {
        scope.launch {
            clearTtsState()
            isLoading = true
            errorMessage = null

            when (val result = ApiRepository.advanceSession(sessionId)) {
                is ApiResult.Success -> {
                    clearRecordingAndScoreState()
                    turnState = result.data.toPracticeTurnState()
                }
                is ApiResult.Error -> {
                    errorMessage = result.message
                }
            }

            isLoading = false
        }
    }

    fun scorePronunciation(referenceText: String) {
        val audioFile = recordedFile ?: return

        scope.launch {
            isScoring = true
            scoringError = null

            when (val result = ApiRepository.scorePronunciation(audioFile, referenceText)) {
                is ApiResult.Success -> scoreResult = result.data
                is ApiResult.Error -> scoringError = result.message
            }

            isScoring = false
        }
    }

    LaunchedEffect(sessionId) {
        advanceSession()
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Text(
            text = "Session: $sessionId",
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )

        when {
            isLoading && turnState == null -> {
                CircularProgressIndicator()
            }

            errorMessage != null && turnState == null -> {
                Text(
                    text = errorMessage.orEmpty(),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.error,
                )
                Button(
                    onClick = { advanceSession() },
                    enabled = !isLoading,
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Text("Retry")
                }
            }

            turnState?.finished == true -> {
                Text(
                    text = "Practice finished",
                    style = MaterialTheme.typography.headlineSmall,
                )
                Button(
                    onClick = onNavigateHome,
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Text("Back to Home")
                }
                Button(
                    onClick = onNavigateScriptInput,
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Text("New Script")
                }
            }

            turnState != null -> {
                val state = turnState!!

                Text(
                    text = "Turn ${state.currentTurnIndex + 1}",
                    style = MaterialTheme.typography.labelLarge,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )

                when (state.nextAction) {
                    "ai_speak" -> {
                        val aiLine = state.line.orEmpty()

                        Text(
                            text = "AI says:",
                            style = MaterialTheme.typography.titleMedium,
                        )
                        Text(
                            text = aiLine,
                            style = MaterialTheme.typography.bodyLarge,
                        )

                        if (aiLine.isNotBlank()) {
                            OutlinedButton(
                                onClick = {
                                    scope.launch {
                                        isTtsLoading = true
                                        ttsErrorMessage = null

                                        when (val result = ApiRepository.speakText(text = aiLine)) {
                                            is ApiResult.Success -> {
                                                val absoluteUrl = ApiConfig.resolveAudioUrl(result.data.audio_url)
                                                audioPlayer.play(absoluteUrl)
                                            }
                                            is ApiResult.Error -> ttsErrorMessage = result.message
                                        }

                                        isTtsLoading = false
                                    }
                                },
                                enabled = !isTtsLoading && !isLoading,
                                modifier = Modifier.fillMaxWidth(),
                            ) {
                                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                    if (isTtsLoading) {
                                        CircularProgressIndicator(
                                            modifier = Modifier.size(18.dp),
                                            strokeWidth = 2.dp,
                                        )
                                    }
                                    Text(if (isTtsLoading) "Loading TTS..." else "Play AI Line")
                                }
                            }
                        }

                        ttsErrorMessage?.let { message ->
                            Text(
                                text = message,
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.error,
                            )
                        }

                        ActionButton(
                            label = "Next",
                            isLoading = isLoading || isTtsLoading,
                            onClick = { advanceSession() },
                        )
                    }

                    "user_speak" -> {
                        val referenceText = state.referenceText ?: state.line.orEmpty()

                        Text(
                            text = "Your line:",
                            style = MaterialTheme.typography.titleMedium,
                        )
                        Text(
                            text = referenceText,
                            style = MaterialTheme.typography.bodyLarge,
                        )

                        key(state.currentTurnIndex) {
                            LaunchedEffect(state.currentTurnIndex) {
                                clearRecordingAndScoreState()
                            }

                            Column(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .verticalScroll(rememberScrollState()),
                                verticalArrangement = Arrangement.spacedBy(12.dp),
                            ) {
                                RecordingControls(
                                    modifier = Modifier.fillMaxWidth(),
                                    onRecordingStarted = { clearRecordingAndScoreState() },
                                    onRecordingSaved = { file ->
                                        recordedFile = file
                                        scoringError = null
                                        scoreResult = null
                                    },
                                )

                                if (recordedFile != null) {
                                    Button(
                                        onClick = { scorePronunciation(referenceText) },
                                        enabled = !isScoring && !isLoading,
                                        modifier = Modifier.fillMaxWidth(),
                                    ) {
                                        Text("Score Pronunciation")
                                    }
                                }

                                if (isScoring) {
                                    CircularProgressIndicator()
                                }

                                scoringError?.let { message ->
                                    Text(
                                        text = message,
                                        style = MaterialTheme.typography.bodyMedium,
                                        color = MaterialTheme.colorScheme.error,
                                    )
                                }

                                scoreResult?.let { result ->
                                    PronunciationScoreSection(result)
                                }
                            }
                        }

                        ActionButton(
                            label = "Mark as spoken",
                            isLoading = isLoading,
                            onClick = { advanceSession() },
                        )
                    }

                    else -> {
                        Text(
                            text = "Waiting for the next turn...",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                }

                if (isLoading) {
                    CircularProgressIndicator()
                }
            }
        }
    }
}

@Composable
private fun PronunciationScoreSection(result: PronunciationScoreResponse) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(
            text = "Pronunciation Score",
            style = MaterialTheme.typography.titleSmall,
        )
        ScoreLine("Recognized Text", result.recognized_text)
        ScoreLine("Pronunciation", result.scores.pronunciation)
        ScoreLine("Accuracy", result.scores.accuracy)
        ScoreLine("Fluency", result.scores.fluency)
        ScoreLine("Completeness", result.scores.completeness)
        result.scores.prosody?.let { prosody ->
            ScoreLine("Prosody", prosody)
        }

        if (result.words.isNotEmpty()) {
            Text(
                text = "Word Feedback",
                style = MaterialTheme.typography.titleSmall,
                modifier = Modifier.padding(top = 4.dp),
            )
            result.words.forEach { word ->
                Text(
                    text = buildString {
                        append(word.word)
                        append(" — accuracy: ")
                        append(word.accuracy)
                        word.error_type?.let { errorType ->
                            append(", error: ")
                            append(errorType)
                        }
                    },
                    style = MaterialTheme.typography.bodySmall,
                )
            }
        }
    }
}

@Composable
private fun ScoreLine(label: String, value: Any) {
    Text(
        text = "$label: $value",
        style = MaterialTheme.typography.bodyMedium,
    )
}

@Composable
private fun ActionButton(
    label: String,
    isLoading: Boolean,
    onClick: () -> Unit,
) {
    Button(
        onClick = onClick,
        enabled = !isLoading,
        modifier = Modifier.fillMaxWidth(),
    ) {
        Text(label)
    }
}
