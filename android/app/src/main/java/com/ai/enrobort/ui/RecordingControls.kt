package com.ai.enrobort.ui

import android.Manifest
import android.content.pm.PackageManager
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import com.ai.enrobort.audio.AudioRecorder
import java.io.File

@Composable
fun RecordingControls(
    modifier: Modifier = Modifier,
    onRecordingStarted: () -> Unit = {},
    onRecordingSaved: (File) -> Unit = {},
) {
    val context = LocalContext.current
    val audioRecorder = remember { AudioRecorder(context) }

    var hasPermission by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(
                context,
                Manifest.permission.RECORD_AUDIO,
            ) == PackageManager.PERMISSION_GRANTED,
        )
    }
    var isRecording by remember { mutableStateOf(false) }
    var savedFileName by remember { mutableStateOf<String?>(null) }
    var errorMessage by remember { mutableStateOf<String?>(null) }

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission(),
    ) { granted ->
        hasPermission = granted
        if (!granted) {
            errorMessage = "Microphone permission is required to record."
        }
    }

    DisposableEffect(Unit) {
        onDispose {
            audioRecorder.release()
        }
    }

    Column(modifier = modifier) {
        if (!hasPermission) {
            Button(
                onClick = { permissionLauncher.launch(Manifest.permission.RECORD_AUDIO) },
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text("Grant Microphone Permission")
            }
        } else if (isRecording) {
            Button(
                onClick = {
                    errorMessage = null
                    val savedFile = audioRecorder.stopRecording()
                    isRecording = audioRecorder.isRecording

                    if (savedFile != null) {
                        savedFileName = savedFile.name
                        onRecordingSaved(savedFile)
                    } else {
                        savedFileName = null
                        errorMessage = "Recording failed. Please try again."
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text("Stop Recording")
            }
            Text(
                text = "Recording...",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.primary,
                modifier = Modifier.padding(top = 8.dp),
            )
        } else {
            Button(
                onClick = {
                    errorMessage = null
                    savedFileName = null
                    onRecordingStarted()
                    val outputFile = AudioRecorder.createOutputFile(context)
                    try {
                        audioRecorder.startRecording(outputFile)
                        isRecording = audioRecorder.isRecording
                    } catch (exception: Exception) {
                        errorMessage = exception.message ?: "Unable to start recording."
                        isRecording = false
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text("Start Recording")
            }
        }

        savedFileName?.let { fileName ->
            Text(
                text = "Recording saved: $fileName",
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.padding(top = 8.dp),
            )
        }

        errorMessage?.let { message ->
            Text(
                text = message,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.error,
                modifier = Modifier.padding(top = 8.dp),
            )
        }
    }
}
