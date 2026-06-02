package com.ai.enrobort.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.ai.enrobort.model.ParseScriptResponse
import com.ai.enrobort.model.ParsedScript
import com.ai.enrobort.network.ApiRepository
import com.ai.enrobort.network.ApiResult
import kotlinx.coroutines.launch

private const val SAMPLE_SCRIPT = """A: Good morning. How can I help you?
B: I'd like to make a reservation.
A: Certainly. For how many people?
B: For two people."""

private enum class LoadingAction {
    NONE,
    PARSING,
    STARTING,
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun ScriptInputScreen(
    onStartPracticeClick: (sessionId: String) -> Unit,
    modifier: Modifier = Modifier,
) {
    val scope = rememberCoroutineScope()
    val scrollState = rememberScrollState()

    var scriptText by rememberSaveable { mutableStateOf(SAMPLE_SCRIPT) }
    var parsedScript by remember { mutableStateOf<ParseScriptResponse?>(null) }
    var selectedRole by rememberSaveable { mutableStateOf<String?>(null) }
    var loadingAction by remember { mutableStateOf(LoadingAction.NONE) }
    var errorMessage by remember { mutableStateOf<String?>(null) }

    val isLoading = loadingAction != LoadingAction.NONE

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp),
    ) {
        Text(
            text = "Paste your dialogue script here.",
            style = MaterialTheme.typography.titleMedium,
            modifier = Modifier.padding(bottom = 12.dp),
        )

        OutlinedTextField(
            value = scriptText,
            onValueChange = {
                scriptText = it
                parsedScript = null
                selectedRole = null
                errorMessage = null
            },
            modifier = Modifier
                .fillMaxWidth()
                .weight(1f),
            placeholder = { Text("A: Good morning.\nB: Hello.") },
            enabled = !isLoading,
        )

        Column(
            modifier = Modifier
                .fillMaxWidth()
                .verticalScroll(scrollState)
                .padding(top = 16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Button(
                onClick = {
                    scope.launch {
                        loadingAction = LoadingAction.PARSING
                        errorMessage = null
                        parsedScript = null
                        selectedRole = null

                        when (val result = ApiRepository.parseScript(scriptText.trim())) {
                            is ApiResult.Success -> {
                                parsedScript = result.data
                                selectedRole = result.data.roles.firstOrNull()
                            }
                            is ApiResult.Error -> {
                                errorMessage = result.message
                            }
                        }
                        loadingAction = LoadingAction.NONE
                    }
                },
                enabled = scriptText.isNotBlank() && !isLoading,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text("Parse Script")
            }

            if (loadingAction == LoadingAction.PARSING) {
                CircularProgressIndicator()
            }

            errorMessage?.let { message ->
                Text(
                    text = message,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.error,
                )
            }

            parsedScript?.let { script ->
                Text(
                    text = "Detected roles:",
                    style = MaterialTheme.typography.titleSmall,
                )
                Text(
                    text = script.roles.joinToString(", "),
                    style = MaterialTheme.typography.bodyMedium,
                )

                Text(
                    text = "Choose your role:",
                    style = MaterialTheme.typography.titleSmall,
                    modifier = Modifier.padding(top = 4.dp),
                )
                FlowRow(
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    script.roles.forEach { role ->
                        FilterChip(
                            selected = selectedRole == role,
                            onClick = { selectedRole = role },
                            label = { Text(role) },
                            enabled = !isLoading,
                        )
                    }
                }

                Button(
                    onClick = {
                        val role = selectedRole ?: return@Button
                        scope.launch {
                            loadingAction = LoadingAction.STARTING
                            errorMessage = null

                            val scriptPayload = ParsedScript(
                                roles = script.roles,
                                turns = script.turns,
                            )
                            when (
                                val result = ApiRepository.startSession(
                                    script = scriptPayload,
                                    userRole = role,
                                )
                            ) {
                                is ApiResult.Success -> {
                                    onStartPracticeClick(result.data.session_id)
                                }
                                is ApiResult.Error -> {
                                    errorMessage = result.message
                                }
                            }
                            loadingAction = LoadingAction.NONE
                        }
                    },
                    enabled = selectedRole != null && !isLoading,
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Text("Start Practice")
                }

                if (loadingAction == LoadingAction.STARTING) {
                    CircularProgressIndicator()
                }
            }
        }
    }
}
