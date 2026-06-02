package com.ai.enrobort.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.ai.enrobort.audio.AudioPlayerController
import com.ai.enrobort.model.FreeTalkResponse
import com.ai.enrobort.network.ApiConfig
import com.ai.enrobort.network.ApiRepository
import com.ai.enrobort.network.ApiResult
import kotlinx.coroutines.launch
import java.io.File

private const val SAMPLE_TEXT = "I want practice English."
private const val DEFAULT_SCENARIO = "daily_conversation"

private enum class FreeTalkInputMode {
    TEXT,
    VOICE,
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun FreeTalkScreen(modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val scrollState = rememberScrollState()
    val audioPlayer = remember { AudioPlayerController(context) }

    var inputMode by rememberSaveable { mutableStateOf(FreeTalkInputMode.TEXT) }
    var inputText by rememberSaveable { mutableStateOf(SAMPLE_TEXT) }
    var scenario by rememberSaveable { mutableStateOf(DEFAULT_SCENARIO) }
    var isLoading by remember { mutableStateOf(false) }
    var isTtsLoading by remember { mutableStateOf(false) }
    var errorMessage by remember { mutableStateOf<String?>(null) }
    var ttsErrorMessage by remember { mutableStateOf<String?>(null) }
    var response by remember { mutableStateOf<FreeTalkResponse?>(null) }
    var recordedFile by remember { mutableStateOf<File?>(null) }

    DisposableEffect(audioPlayer) {
        audioPlayer.onPlaybackError = { message ->
            ttsErrorMessage = message
        }
        onDispose {
            audioPlayer.onPlaybackError = null
            audioPlayer.release()
        }
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp),
    ) {
        Text(
            text = "Free Talk",
            style = MaterialTheme.typography.titleMedium,
            modifier = Modifier.padding(bottom = 12.dp),
        )

        FlowRow(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier.padding(bottom = 12.dp),
        ) {
            FilterChip(
                selected = inputMode == FreeTalkInputMode.TEXT,
                onClick = {
                    inputMode = FreeTalkInputMode.TEXT
                    errorMessage = null
                },
                label = { Text("Text") },
                enabled = !isLoading && !isTtsLoading,
            )
            FilterChip(
                selected = inputMode == FreeTalkInputMode.VOICE,
                onClick = {
                    inputMode = FreeTalkInputMode.VOICE
                    errorMessage = null
                },
                label = { Text("Voice") },
                enabled = !isLoading && !isTtsLoading,
            )
        }

        OutlinedTextField(
            value = scenario,
            onValueChange = { scenario = it },
            modifier = Modifier.fillMaxWidth(),
            label = { Text("Scenario") },
            enabled = !isLoading && !isTtsLoading,
            singleLine = true,
        )

        when (inputMode) {
            FreeTalkInputMode.TEXT -> {
                OutlinedTextField(
                    value = inputText,
                    onValueChange = {
                        inputText = it
                        errorMessage = null
                    },
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(top = 8.dp),
                    label = { Text("Your English") },
                    placeholder = { Text("Type something in English...") },
                    minLines = 3,
                    enabled = !isLoading && !isTtsLoading,
                )

                Button(
                    onClick = {
                        scope.launch {
                            isLoading = true
                            errorMessage = null
                            ttsErrorMessage = null
                            response = null

                            when (
                                val result = ApiRepository.freeTalkText(
                                    text = inputText.trim(),
                                    scenario = scenario.trim().ifBlank { DEFAULT_SCENARIO },
                                )
                            ) {
                                is ApiResult.Success -> response = result.data
                                is ApiResult.Error -> errorMessage = result.message
                            }

                            isLoading = false
                        }
                    },
                    enabled = inputText.isNotBlank() && !isLoading && !isTtsLoading,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(top = 12.dp),
                ) {
                    Text("Submit")
                }
            }

            FreeTalkInputMode.VOICE -> {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(top = 8.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    RecordingControls(
                        modifier = Modifier.fillMaxWidth(),
                        onRecordingStarted = {
                            recordedFile = null
                            response = null
                            errorMessage = null
                            ttsErrorMessage = null
                        },
                        onRecordingSaved = { file ->
                            recordedFile = file
                            response = null
                            errorMessage = null
                            ttsErrorMessage = null
                        },
                    )

                    if (recordedFile != null) {
                        Button(
                            onClick = {
                                val audioFile = recordedFile ?: return@Button
                                scope.launch {
                                    isLoading = true
                                    errorMessage = null
                                    ttsErrorMessage = null
                                    response = null

                                    when (
                                        val result = ApiRepository.freeTalkTurn(
                                            audioFile = audioFile,
                                            scenario = scenario.trim().ifBlank { DEFAULT_SCENARIO },
                                        )
                                    ) {
                                        is ApiResult.Success -> response = result.data
                                        is ApiResult.Error -> errorMessage = result.message
                                    }

                                    isLoading = false
                                }
                            },
                            enabled = !isLoading && !isTtsLoading,
                            modifier = Modifier.fillMaxWidth(),
                        ) {
                            Text("Submit Voice")
                        }
                    }
                }
            }
        }

        Column(
            modifier = Modifier
                .fillMaxWidth()
                .weight(1f)
                .verticalScroll(scrollState)
                .padding(top = 16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            if (isLoading) {
                CircularProgressIndicator()
            }

            errorMessage?.let { message ->
                Text(
                    text = message,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.error,
                )
            }

            response?.let { data ->
                FreeTalkResultSections(
                    data = data,
                    isTtsLoading = isTtsLoading,
                    ttsErrorMessage = ttsErrorMessage,
                    onPlayAiReply = {
                        val aiReply = data.ai_reply.trim()
                        if (aiReply.isBlank()) {
                            return@FreeTalkResultSections
                        }

                        scope.launch {
                            isTtsLoading = true
                            ttsErrorMessage = null

                            when (val result = ApiRepository.speakText(text = aiReply)) {
                                is ApiResult.Success -> {
                                    val absoluteUrl = ApiConfig.resolveAudioUrl(result.data.audio_url)
                                    audioPlayer.play(absoluteUrl)
                                }
                                is ApiResult.Error -> ttsErrorMessage = result.message
                            }

                            isTtsLoading = false
                        }
                    },
                )
            }
        }
    }
}

@Composable
private fun FreeTalkResultSections(
    data: FreeTalkResponse,
    isTtsLoading: Boolean,
    ttsErrorMessage: String?,
    onPlayAiReply: () -> Unit,
) {
    ResultSection(title = "Transcript", content = data.transcript)
    ResultSection(title = "AI Reply", content = data.ai_reply)

    if (data.ai_reply.isNotBlank()) {
        OutlinedButton(
            onClick = onPlayAiReply,
            enabled = !isTtsLoading,
            modifier = Modifier.fillMaxWidth(),
        ) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                if (isTtsLoading) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(18.dp),
                        strokeWidth = 2.dp,
                    )
                }
                Text(if (isTtsLoading) "Loading TTS..." else "Play AI Reply")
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

    ResultSection(title = "Correction", content = data.correction)
    ResultSection(title = "Natural Version", content = data.natural_version)
    ResultSection(title = "中文解释", content = data.explanation_cn)
    ResultSection(title = "Grammar Score", content = data.scores.grammar.toString())
    ResultSection(title = "Naturalness Score", content = data.scores.naturalness.toString())
}

@Composable
private fun ResultSection(title: String, content: String) {
    Column {
        Text(
            text = title,
            style = MaterialTheme.typography.labelLarge,
        )
        Text(
            text = content,
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.padding(top = 4.dp),
        )
    }
}
