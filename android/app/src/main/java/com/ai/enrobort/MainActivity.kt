package com.ai.enrobort

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.ai.enrobort.ui.navigation.EnRobortNavHost
import com.ai.enrobort.ui.theme.EnRobortTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            EnRobortTheme {
                EnRobortNavHost()
            }
        }
    }
}
