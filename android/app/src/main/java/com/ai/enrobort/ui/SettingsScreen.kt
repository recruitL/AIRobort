package com.ai.enrobort.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.ai.enrobort.network.ApiConfig
import com.ai.enrobort.network.ApiRepository
import com.ai.enrobort.network.ApiResult
import kotlinx.coroutines.launch

@Composable
fun SettingsScreen(modifier: Modifier = Modifier) {
    val scope = rememberCoroutineScope()
    var isLoading by remember { mutableStateOf(false) }
    var statusMessage by remember { mutableStateOf<String?>(null) }

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp),
    ) {
        Text(
            text = "Settings",
            style = MaterialTheme.typography.titleMedium,
        )

        Text(
            text = "Backend URL",
            style = MaterialTheme.typography.labelLarge,
            modifier = Modifier.padding(top = 16.dp, bottom = 4.dp),
        )
        Text(
            text = ApiConfig.BASE_URL,
            style = MaterialTheme.typography.bodyMedium,
        )
        Text(
            text = "真机调试请修改 network/ApiConfig.kt 为电脑局域网 IP，例如 http://192.168.1.10:8000/",
            style = MaterialTheme.typography.bodySmall,
            modifier = Modifier.padding(top = 8.dp),
        )

        Button(
            onClick = {
                scope.launch {
                    isLoading = true
                    statusMessage = null
                    when (
                        val result = ApiRepository.parseScript(
                            "A: Good morning.\nB: Hello.",
                        )
                    ) {
                        is ApiResult.Success -> {
                            statusMessage =
                                "Connected. Roles: ${result.data.roles.joinToString()}"
                        }
                        is ApiResult.Error -> {
                            statusMessage = "Error: ${result.message}"
                        }
                    }
                    isLoading = false
                }
            },
            enabled = !isLoading,
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 24.dp),
        ) {
            Text("Test Backend (/scripts/parse)")
        }

        if (isLoading) {
            CircularProgressIndicator(modifier = Modifier.padding(top = 16.dp))
        }

        statusMessage?.let { message ->
            Text(
                text = message,
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.padding(top = 16.dp),
            )
        }
    }
}
